"""Scenarios of SLICE-030: the refresh is safe to run in public, replayed without GitHub.

The workflow files are parsed and checked by `refresh_workflow` (`check_workflow`, `simulate`); the guard
and feed-check decisions come from the real engine commands with an injected time (ADR-0004). Nothing here
reaches the network: the commit identifiers are checked against the table below, not against GitHub.
"""

from __future__ import annotations

import ast
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from feed_engine.cli import main
from git_sandbox import make_sandbox
from refresh_workflow import check_workflow, load_workflow, simulate, uses_lines, workflow_files
from test_slice004_scenarios import FEED_SCHEMA, SOURCE_LIST, due_decision, secret_names, steps_of

# The commit each tag in use points to (read with git ls-remote on 2026-12-02, peeled for annotated tags).
PINNED = {
    "actions/checkout": ("v4", "11d5960a326750d5838078e36cf38b85af677262"),
    "astral-sh/setup-uv": ("v5", "d4b2f3b6ecc6e67c4457f6d3e41ec42d3d0fcb86"),
    "actions/setup-python": ("v5", "a26af69be951a213d495a4c3e4e4022e16d87065"),
    "actions/setup-node": ("v4", "49933ea5288caeca8642d1e84afbd3f7d6820020"),
    "actions/upload-pages-artifact": ("v3", "56afc609e74202658d3ffba0e8f6dda462b719fa"),
    "actions/deploy-pages": ("v4", "d6db90164ac5ed86f2b6aed7e0febac5b3c0c03e"),
    "gitleaks/gitleaks-action": ("v2", "ff98106e4c7b2bc287b24eaf42907196329070c7"),
    # INV-06, AC-18: SLICE-032 passes the memory and the site between jobs with these two actions.
    "actions/upload-artifact": ("v4", "ea165f8d65b6e75b540449e92b4886f43607fa02"),
    "actions/download-artifact": ("v4", "d3f86a106a0bac45b974a628896c90dbdf5c8093"),
}


def test_ac01_every_outside_action_is_fixed_to_the_commit_listed_for_its_tag() -> None:
    """AC-01, FR-01, INV-01: each `uses` names `<action>@<commit>` with a `# <tag>` comment, in every file."""
    used: set[str] = set()
    for path in workflow_files():
        text = path.read_text(encoding="utf-8")
        for step, line in uses_lines(text):
            reference = step["uses"]
            action, _, commit = reference.partition("@")
            assert action in PINNED, (path.name, reference)
            tag, expected = PINNED[action]
            assert commit == expected, (path.name, reference)
            assert line.rstrip().endswith(f"# {tag}"), (path.name, line)
            used.add(action)
        assert not [m for m in check_workflow(path.name, text) if "without a full commit" in m], path.name
    assert used == set(PINNED)

    refresh = steps_of(load_workflow("refresh.yml"), "refresh")
    assert refresh["Set up uv"]["uses"] == "astral-sh/setup-uv@" + PINNED["astral-sh/setup-uv"][1]


def test_inv01_the_checks_workflow_reads_no_stored_key_and_still_runs_its_commands() -> None:
    """INV-01, AC-01: after the change `ci.yml` reads only GITHUB_TOKEN and runs lint, tests and the build."""
    assert set(secret_names("ci.yml")) <= {"GITHUB_TOKEN"}
    ci = load_workflow("ci.yml")
    commands = [str(step.get("run", "")).strip() for job in ci["jobs"].values() for step in job["steps"]]
    for command in ("make lint", "make test", "make build"):
        assert command in commands, command


def no_shell_value_messages(name: str, text: str) -> list[str]:
    return [m for m in check_workflow(name, text) if "inside its shell command" in m]


def test_ac02_workflow_values_reach_shell_commands_only_through_named_settings(tmp_path: Path) -> None:
    """AC-02, FR-02, INV-02, INV-04: the guard and keepalive commands read their values from `env`."""
    for path in workflow_files():
        text = path.read_text(encoding="utf-8")
        assert no_shell_value_messages(path.name, text) == [], path.name

    workflow = load_workflow("refresh.yml")
    guard = steps_of(workflow, "guard")["due"]
    assert guard["env"] == {"EVENT_NAME": "${{ github.event_name }}"}
    assert '--event "$EVENT_NAME"' in guard["run"]

    keepalive = steps_of(workflow, "keepalive")
    # INV-06, AC-18: the keepalive step now also gets the job's own token (SLICE-032: FR-09).
    assert keepalive["keepalive"]["env"] == {
        "DEFAULT_BRANCH": "${{ github.event.repository.default_branch }}",
        "REFRESH_GIT_TOKEN": "${{ github.token }}",
    }
    assert 'refresh-git.sh keepalive "$DEFAULT_BRANCH"' in keepalive["keepalive"]["run"]
    checkout = next(
        step for step in keepalive.values() if str(step.get("uses", "")).startswith("actions/checkout")
    )
    assert checkout["with"]["ref"] == "${{ github.event.repository.default_branch }}"

    # The guard still lets a hand-started run through at 01:00 EST and holds a scheduled one at 02:00 EST.
    assert due_decision("workflow_dispatch", "2026-11-24T06:00:00+00:00", tmp_path / "by-hand") == "true"
    assert due_decision("schedule", "2026-11-24T07:00:00+00:00", tmp_path / "scheduled") == "false"

    # A run the guard lets through still runs the keepalive job.
    result = simulate(workflow, event="schedule", job_outputs={"guard": {"due": "true"}})
    assert result.jobs["keepalive"].status == "success"


SIGN_IN_KEYS = ("ANTHROPIC_API_KEY", "REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET", "X_BEARER_TOKEN")


def test_ac10_only_the_feed_building_step_receives_the_scoring_and_reddit_keys() -> None:
    """AC-10, FR-08, INV-05, INV-04: the three keys are in `build-feed`'s `env` and nowhere else."""
    build_feed = steps_of(load_workflow("refresh.yml"), "refresh")["build-feed"]
    assert build_feed["env"] == {key: "${{ secrets." + key + " }}" for key in SIGN_IN_KEYS}

    holders = []
    for path in workflow_files():
        workflow = load_workflow(path.name)
        assert not any(key in str(workflow.get("env", {})) for key in SIGN_IN_KEYS), path.name
        for job_name, job in workflow["jobs"].items():
            assert not any(key in str(job.get("env", {})) for key in SIGN_IN_KEYS), (path.name, job_name)
            for step in job["steps"]:
                if any(key in str(step.get("env", {})) for key in SIGN_IN_KEYS):
                    holders.append((path.name, job_name, step["id"]))
    assert holders == [("refresh.yml", "refresh", "build-feed")]

    assert not set(secret_names("ci.yml")) & set(SIGN_IN_KEYS)


def test_ac11_a_refresh_with_no_reddit_keys_stored_still_builds_the_feed(
    tmp_path: Path, rss: Callable[..., bytes], monkeypatch: pytest.MonkeyPatch
) -> None:
    """AC-11, FR-09: both keys arrive as empty text, no condition reads them, and the feed is built."""
    workflow = load_workflow("refresh.yml")
    build_feed = steps_of(workflow, "refresh")["build-feed"]
    assert {"REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET"} <= set(build_feed["env"])
    conditions = [str(job.get("if", "")) for job in workflow["jobs"].values()] + [
        str(step.get("if", "")) for job in workflow["jobs"].values() for step in job["steps"]
    ]
    for condition in conditions:
        assert "REDDIT" not in condition
        assert "secrets" not in condition

    monkeypatch.setenv("REDDIT_CLIENT_ID", "")
    monkeypatch.setenv("REDDIT_CLIENT_SECRET", "")
    now = datetime(2026, 11, 24, 14, 0, tzinfo=UTC)
    config = tmp_path / "feeds.yaml"
    config.write_text(SOURCE_LIST, encoding="utf-8")
    samples = tmp_path / "samples"
    samples.mkdir()
    entry = {
        "title": "Blog one",
        "link": "https://example.com/blog-one",
        "published": now - timedelta(hours=3),
        "description": "A teaser.",
    }
    (samples / "example-blog.xml").write_bytes(rss("Example Blog", [entry]))
    feed_file = tmp_path / "site" / "data" / "feed.json"

    refresh_args = ["refresh", "--config", str(config), "--sample-feeds", str(samples)]
    assert main([*refresh_args, "--out", str(feed_file), "--now", now.isoformat()]) == 0
    assert main(["check-feed", "--feed", str(feed_file), "--schema", str(FEED_SCHEMA)]) == 0


def test_ac03_a_daytime_refresh_saves_its_memory_before_it_publishes(
    tmp_path: Path, rss: Callable[..., bytes]
) -> None:
    """AC-03, FR-03, INV-03, INV-04: at 09:00 EST the save sits between the page build and the upload."""
    now = datetime(2026, 11, 24, 14, 0, tzinfo=UTC)
    assert now.weekday() == 1
    workflow = load_workflow("refresh.yml")

    decision = due_decision("schedule", now.isoformat(), tmp_path / "github-output")
    assert decision == "true"
    result = simulate(workflow, event="schedule", job_outputs={"guard": {"due": decision}})
    assert result.conclusion == "success"
    # INV-06, AC-18, FR-03, FR-13, INV-03: each step is read from the job that now holds it.
    for job, key in (
        ("refresh", "build-feed"),
        ("refresh", "build-page"),
        ("save", "save-memory"),
        ("publish", "upload"),
        ("publish", "deploy"),
    ):
        assert result.jobs[job].steps[key] == "success", key

    ran = result.ran_steps()
    assert (
        ran.index(("refresh", "build-page"))
        < ran.index(("save", "save-memory"))
        < ran.index(("publish", "upload"))
        < ran.index(("publish", "deploy"))
    )
    assert "refresh-git.sh save-state" in steps_of(workflow, "save")["save-memory"]["run"]

    # The same steps for real: the data branch holds only the state file and `main` gains no commit.
    sandbox = make_sandbox(tmp_path)
    work = sandbox.work
    (work / "feeds.yaml").write_text(SOURCE_LIST, encoding="utf-8")
    samples = work / "samples"
    samples.mkdir()
    entry = {
        "title": "Blog one",
        "link": "https://example.com/blog-one",
        "published": now - timedelta(hours=3),
        "description": "A teaser.",
    }
    (samples / "example-blog.xml").write_bytes(rss("Example Blog", [entry]))
    feed_file = work / "site" / "data" / "feed.json"
    main_before = sandbox.origin_rev("refs/heads/main")

    assert sandbox.run_script("load-state").returncode == 0
    refresh_args = ["refresh", "--config", str(work / "feeds.yaml"), "--sample-feeds", str(samples)]
    assert main([*refresh_args, "--out", str(feed_file), "--now", now.isoformat()]) == 0
    assert main(["check-feed", "--feed", str(feed_file), "--schema", str(FEED_SCHEMA)]) == 0
    assert sandbox.run_script("save-state").returncode == 0

    assert sandbox.origin_files("refs/heads/data") == ["state/items.json"]
    assert sandbox.origin_rev("refs/heads/main") == main_before
    assert sandbox.origin_commit_count("refs/heads/main") == 1


def test_ac04_a_failed_save_publishes_nothing(tmp_path: Path) -> None:
    """AC-04, FR-04, INV-03: with no state file the real save fails and the run publishes nothing."""
    workflow = load_workflow("refresh.yml")
    first = datetime(2026, 11, 24, 14, 0, tzinfo=UTC)
    second = first + timedelta(minutes=30)

    # The real save step fails when the engine left no working memory behind.
    sandbox = make_sandbox(tmp_path)
    assert not (sandbox.work / "state" / "items.json").exists()
    assert sandbox.run_script("save-state").returncode != 0

    # 09:00 EST: nothing fails, so the run deploys.
    first_decision = due_decision("schedule", first.isoformat(), tmp_path / "output-first")
    first_run = simulate(workflow, event="schedule", job_outputs={"guard": {"due": first_decision}})
    assert first_run.jobs["publish"].steps["deploy"] == "success"

    # 09:30 EST: the save fails, so the job stops before anything is uploaded or published.
    second_decision = due_decision("schedule", second.isoformat(), tmp_path / "output-second")
    second_run = simulate(
        workflow,
        event="schedule",
        job_outputs={"guard": {"due": second_decision}},
        failing_steps=["save-memory"],
    )
    assert second_run.jobs["save"].steps["save-memory"] == "failure"
    assert second_run.step_status("publish", "upload") == "skipped"
    assert second_run.step_status("publish", "deploy") == "skipped"
    assert second_run.conclusion == "failure"
    deployed = [run for run in (first_run, second_run) if run.step_status("publish", "deploy") == "success"]
    assert deployed == [first_run]


@pytest.mark.parametrize("failing", ["deploy", "upload"])
def test_ac05_a_failed_publish_keeps_the_saved_memory(tmp_path: Path, failing: str) -> None:
    """AC-05, FR-05: when the upload or the publish fails, the memory is already saved."""
    workflow = load_workflow("refresh.yml")
    now = datetime(2026, 11, 24, 14, 30, tzinfo=UTC)

    decision = due_decision("schedule", now.isoformat(), tmp_path / "github-output")
    run = simulate(
        workflow,
        event="schedule",
        job_outputs={"guard": {"due": decision}},
        failing_steps=[failing],
    )
    assert run.jobs["save"].steps["save-memory"] == "success"
    assert run.jobs["publish"].steps["deploy"] != "success"
    assert run.conclusion == "failure"

    # No step after the save, in the save job or the publish job, runs on a failure or touches the
    # data branch (INV-06, AC-18).
    save_steps = steps_of(workflow, "save")
    save_order = list(save_steps)
    after_save = {key: save_steps[key] for key in save_order[save_order.index("save-memory") + 1 :]}
    after_save.update({f"publish/{key}": step for key, step in steps_of(workflow, "publish").items()})
    for key, step in after_save.items():
        condition = str(step.get("if", ""))
        assert "always()" not in condition, key
        assert "failure()" not in condition, key
        command = str(step.get("run", ""))
        assert "save-state" not in command, key
        assert "git push" not in command, key


@pytest.mark.parametrize("failing", ["build-feed", "build-page"])
def test_ac09_a_failed_build_saves_nothing_and_publishes_nothing(tmp_path: Path, failing: str) -> None:
    """AC-09, INV-03: a failed build skips the save, the upload and the publish, and fails the run."""
    workflow = load_workflow("refresh.yml")
    now = datetime(2026, 11, 24, 14, 30, tzinfo=UTC)

    decision = due_decision("schedule", now.isoformat(), tmp_path / "github-output")
    run = simulate(
        workflow,
        event="schedule",
        job_outputs={"guard": {"due": decision}},
        failing_steps=[failing],
    )
    assert run.jobs["refresh"].steps[failing] == "failure"
    for job, later in (("save", "save-memory"), ("publish", "upload"), ("publish", "deploy")):
        assert run.step_status(job, later) == "skipped", later
    assert run.conclusion == "failure"

    # INV-06, AC-18: in a successful run the save comes after both build steps.
    ran = simulate(workflow, event="schedule", job_outputs={"guard": {"due": decision}}).ran_steps()
    assert ran.index(("save", "save-memory")) > ran.index(("refresh", "build-feed"))
    assert ran.index(("save", "save-memory")) > ran.index(("refresh", "build-page"))


SLICE004_TESTS = {
    "test_slice004_check_feed.py": [
        "test_the_check_schema_is_a_valid_json_schema",
        "test_a_valid_feed_exits_0_and_prints_one_summary",
        "test_a_feed_without_generated_at_fails_the_build",
        "test_a_feed_with_a_javascript_link_fails_the_build",
        "test_every_problem_gets_its_own_stderr_line",
        "test_a_missing_feed_file_checks_nothing",
        "test_a_feed_file_that_is_not_json_checks_nothing",
        "test_a_missing_schema_file_checks_nothing",
    ],
    "test_slice004_cron.py": [
        "test_the_matcher_tells_the_window_hours_apart",
        "test_every_slot_from_6am_to_11_30pm_eastern_is_scheduled_and_due",
        "test_no_slot_from_midnight_to_6am_eastern_both_fires_and_is_due",
    ],
    "test_slice004_decision_matrix.py": ["test_the_refresh_run_follows_the_decision_matrix"],
    "test_slice004_due.py": [
        "test_is_due_follows_the_eastern_window",
        "test_is_due_refuses_any_other_event",
        "test_due_schema_is_a_valid_json_schema",
        "test_due_command_prints_one_summary_and_writes_the_output_line",
        "test_due_command_refuses_bad_arguments",
    ],
    "test_slice004_keepalive.py": [
        "test_a_quiet_repository_gains_one_heartbeat_commit",
        "test_a_repository_active_within_45_days_is_left_alone",
        "test_keepalive_never_touches_the_data_branch",
    ],
    "test_slice004_scenarios.py": [
        "test_ac01_a_daytime_scheduled_refresh_publishes_and_saves_memory",
        "test_ac02_no_scheduled_refresh_runs_at_2am_eastern_in_summer_or_winter",
        "test_ac03_a_refresh_started_by_hand_runs_at_once_at_1am",
        "test_ac04_a_quiet_repository_gets_one_heartbeat_commit_from_the_keepalive_job",
        "test_ac05_every_refresh_joins_one_queue_and_none_is_cancelled",
        "test_ac06_a_feed_that_fails_the_check_leaves_the_last_deployment_in_place",
        "test_ac07_changes_and_proposed_changes_are_checked_without_any_stored_key",
    ],
    "test_slice004_state_branch.py": [
        "test_the_first_save_creates_the_data_branch_with_one_file",
        "test_the_second_save_adds_one_commit_on_top_of_the_first",
        "test_saving_never_touches_the_main_history",
        "test_load_with_no_data_branch_does_nothing",
        "test_load_after_a_save_restores_the_state_file_byte_for_byte",
        "test_saving_with_no_state_file_fails_and_changes_no_ref",
        "test_an_unknown_subcommand_fails_with_one_line_on_stderr",
    ],
}
# The four checks the slice replaces, each in its new form.
REPLACED_CHECKS = {
    "test_slice004_scenarios.py": [
        'assert steps["keepalive"]["env"]["DEFAULT_BRANCH"] == default_branch',
        "assert '\"$DEFAULT_BRANCH\"' in command",
        'assert sorted(secret_names("refresh.yml")) == '
        '["ANTHROPIC_API_KEY", "REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET", "VERCEL_TOKEN", '
        '"X_BEARER_TOKEN"]',  # INV-07, AC-10
        'assert ran.index(("refresh", "build-page")) < ran.index(("save", "save-memory")) '
        '< ran.index(("publish", "upload"))',
    ],
    "test_slice004_decision_matrix.py": [
        'assert guard_step(workflow)["env"]["EVENT_NAME"] == "${{ github.event_name }}"',
        "assert '\"$EVENT_NAME\"' in run",
    ],
}


def test_inv04_every_other_slice004_workflow_check_still_holds() -> None:
    """INV-04, AC-08: the SLICE-004 tests keep their names, none is skipped, four checks changed."""
    here = Path(__file__).parent
    for file_name, expected in SLICE004_TESTS.items():
        module = ast.parse((here / file_name).read_text(encoding="utf-8"))
        defined = [
            node.name
            for node in ast.walk(module)
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
        ]
        assert sorted(defined) == sorted(expected), file_name
        for node in ast.walk(module):
            if isinstance(node, ast.FunctionDef):
                marks = " ".join(ast.unparse(decorator) for decorator in node.decorator_list)
                assert "skip" not in marks, (file_name, node.name)
                assert "xfail" not in marks, (file_name, node.name)
            if isinstance(node, ast.Assign):
                assert [t for t in node.targets if getattr(t, "id", "") == "pytestmark"] == [], file_name

        assertions = {ast.unparse(node) for node in ast.walk(module) if isinstance(node, ast.Assert)}
        for source in REPLACED_CHECKS.get(file_name, []):
            assert ast.unparse(ast.parse(source)) in assertions, (file_name, source)
