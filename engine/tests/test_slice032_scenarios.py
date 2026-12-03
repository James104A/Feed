"""Scenarios of SLICE-032: the write token never meets untrusted code, replayed without GitHub.

The workflow file is parsed and replayed by `refresh_workflow` (`load_workflow`, `simulate`); the guard
decision, the memory check and the git work come from the real engine commands and `refresh-git.sh` in a
throwaway sandbox (ADR-0004). Nothing here reaches the network.
"""

from __future__ import annotations

import ast
import json
import shutil
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from feed_engine.cli import main
from git_sandbox import make_sandbox
from refresh_workflow import (
    WORKFLOWS_DIR,
    RunResult,
    check_workflow,
    load_workflow,
    simulate,
    triggers,
    uses_lines,
    workflow_files,
)
from test_slice004_scenarios import FEED_SCHEMA, SOURCE_LIST, due_decision, secret_names, steps_of
from test_slice030_scenarios import PINNED, SIGN_IN_KEYS, SLICE004_TESTS
from test_slice032_check_state import LIMIT, MISMATCH, NOT_SINGLE, STATE_SCHEMA, TOO_LARGE

OWN_CREDENTIAL = "${{ github.token }}"


def names_a_job_token(step: dict[str, object]) -> bool:
    """Whether the step's `env` or `with` names the job's token, in either of its spellings."""
    text = str(step.get("env", {})) + str(step.get("with", {}))
    return "github.token" in text or "secrets.GITHUB_TOKEN" in text


def test_ac01_the_build_runs_in_a_job_that_can_only_read() -> None:
    """AC-01, FR-01, FR-10, INV-01: the build steps are in `refresh`, which only reads."""
    workflow = load_workflow("refresh.yml")
    job = workflow["jobs"]["refresh"]
    steps = steps_of(workflow, "refresh")

    assert {"build-feed", "build-page"} <= set(steps)
    assert job["permissions"] == {"contents": "read"}
    assert steps["Check out"]["with"]["persist-credentials"] is False
    assert [key for key, step in steps.items() if names_a_job_token(step)] == ["load-memory"]
    assert steps["load-memory"]["env"]["REFRESH_GIT_TOKEN"] == OWN_CREDENTIAL
    assert [key for key, step in steps.items() if "token" in step.get("with", {})] == []


def test_ac02_only_the_save_job_and_the_keepalive_job_can_write_and_one_step_in_each_holds_the_token() -> (
    None
):
    """AC-02, INV-02, FR-04, FR-09: write access is held by `save` and `keepalive`, one token step each."""
    workflow = load_workflow("refresh.yml")
    assert workflow["permissions"] == {"contents": "read"}

    writers = [
        name
        for name, job in workflow["jobs"].items()
        if job.get("permissions", {}).get("contents") == "write"
    ]
    assert sorted(writers) == ["keepalive", "save"]

    for job_name in writers:
        for key, step in steps_of(workflow, job_name).items():
            command = str(step.get("run", ""))
            for forbidden in ("feed-engine refresh", "npm ci", "npm install", "npm run"):
                assert forbidden not in command, (job_name, key)
            assert not str(step.get("uses", "")).startswith("actions/setup-node"), (job_name, key)

    for job_name, holder in (("save", "save-memory"), ("keepalive", "keepalive")):
        steps = steps_of(workflow, job_name)
        assert [key for key, step in steps.items() if names_a_job_token(step)] == [holder]
        assert steps[holder]["env"]["REFRESH_GIT_TOKEN"] == OWN_CREDENTIAL

    assert workflow["jobs"]["publish"]["permissions"] == {"pages": "write", "id-token": "write"}


def test_ac03_no_checkout_keeps_a_sign_in() -> None:
    """AC-03, INV-03: every checkout step sets `persist-credentials` to false; four jobs have exactly one."""
    workflow = load_workflow("refresh.yml")
    checkouts: dict[str, list[dict[str, object]]] = {}
    for job_name, job in workflow["jobs"].items():
        checkouts[job_name] = [
            step for step in job["steps"] if str(step.get("uses", "")).startswith("actions/checkout@")
        ]
        for step in checkouts[job_name]:
            assert step.get("with", {}).get("persist-credentials") is False, job_name
    for job_name in ("guard", "refresh", "save", "keepalive"):
        assert len(checkouts.get(job_name, [])) == 1, job_name


RUNNER_MEMORY_DIR = "${{ runner.temp }}/working-memory"
CHECK_MEMORY_COMMAND = (
    'uv run --frozen --project engine feed-engine check-state --artifact "$MEMORY_DIR" '
    "--schema contracts/data/engine-state.schema.json --out state/items.json"
)
JOBS = ("guard", "refresh", "save", "publish", "keepalive")


def settings_of(step: dict[str, Any]) -> dict[str, Any]:
    """The step's `with` settings."""
    settings: dict[str, Any] = step.get("with", {})
    return settings


def steps_using(workflow: dict[str, Any], job: str, action: str) -> dict[str, dict[str, Any]]:
    """The steps of `job` that use `action`, by key, in file order."""
    return {
        key: step
        for key, step in steps_of(workflow, job).items()
        if str(step.get("uses", "")).startswith(action + "@")
    }


def test_ac04_a_daytime_refresh_saves_the_checked_memory_in_its_own_job_and_then_publishes(
    tmp_path: Path, rss: Callable[..., bytes]
) -> None:
    """AC-04, FR-02, FR-03, FR-04, FR-08: build, pass on two files, check, save, then upload and publish."""
    now = datetime(2026, 11, 24, 14, 0, tzinfo=UTC)
    assert now.weekday() == 1
    workflow = load_workflow("refresh.yml")

    decision = due_decision("schedule", now.isoformat(), tmp_path / "github-output")
    assert decision == "true"
    result = simulate(workflow, event="schedule", job_outputs={"guard": {"due": decision}})
    assert result.conclusion == "success"
    assert {name: job.status for name, job in result.jobs.items()} == dict.fromkeys(JOBS, "success")

    # The refresh job passes on the working memory file and the built site, and nothing else.
    refresh_steps = steps_of(workflow, "refresh")
    order = list(refresh_steps)
    uploads = steps_using(workflow, "refresh", "actions/upload-artifact")
    assert list(uploads) == ["pass-memory", "pass-site"]
    assert (
        settings_of(uploads["pass-memory"]).items()
        >= {
            "name": "working-memory",
            "path": "state/items.json",
            "if-no-files-found": "error",
        }.items()
    )
    assert settings_of(uploads["pass-site"]).items() >= {"name": "site", "path": "site"}.items()
    assert min(order.index("pass-memory"), order.index("pass-site")) > order.index("build-page")

    # The save job checks out fresh, takes only the memory, checks it and saves it.
    save = workflow["jobs"]["save"]
    assert save["needs"] == "refresh"
    save_steps = steps_of(workflow, "save")
    assert list(save_steps) == [
        "Check out",
        "Set up uv",
        "Set up Python",
        "take-memory",
        "check-memory",
        "save-memory",
    ]
    assert (
        settings_of(save_steps["take-memory"]).items()
        >= {
            "name": "working-memory",
            "path": RUNNER_MEMORY_DIR,
        }.items()
    )
    assert save_steps["take-memory"]["uses"].startswith("actions/download-artifact@")
    assert save_steps["check-memory"]["env"]["MEMORY_DIR"] == RUNNER_MEMORY_DIR
    assert save_steps["check-memory"]["run"].strip() == CHECK_MEMORY_COMMAND
    assert save_steps["save-memory"]["run"].strip() == "bash .github/scripts/refresh-git.sh save-state"

    # The publish job waits for both and uploads and publishes the site.
    publish = workflow["jobs"]["publish"]
    assert sorted(publish["needs"]) == ["refresh", "save"]
    publish_steps = steps_of(workflow, "publish")
    assert list(publish_steps) == ["take-site", "upload", "deploy"]
    assert settings_of(publish_steps["take-site"]).items() >= {"name": "site", "path": "site"}.items()
    assert publish_steps["take-site"]["uses"].startswith("actions/download-artifact@")
    assert settings_of(publish_steps["upload"])["path"] == "site"
    assert publish_steps["upload"]["uses"].startswith("actions/upload-pages-artifact@")

    for job_name in workflow["jobs"]:
        for key, step in steps_using(workflow, job_name, "actions/download-artifact").items():
            assert "name" in settings_of(step), (job_name, key)

    # The same steps for real: build, check, pass on one file, check it in a fresh checkout, save it.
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
    built = (work / "state" / "items.json").read_bytes()
    artifact = tmp_path / "working-memory"
    artifact.mkdir()
    shutil.copy(work / "state" / "items.json", artifact / "items.json")

    checkout = sandbox.clone("save-checkout")
    assert "extraheader" not in sandbox.git("config", "--list", "--local", cwd=checkout)
    check = ["check-state", "--artifact", str(artifact), "--schema", str(STATE_SCHEMA)]
    assert main([*check, "--out", str(checkout / "state" / "items.json")]) == 0
    assert sandbox.run_script("save-state", cwd=checkout).returncode == 0

    assert sandbox.origin_files("refs/heads/data") == ["state/items.json"]
    assert sandbox.origin_bytes("refs/heads/data", "state/items.json") == built
    assert sandbox.origin_rev("refs/heads/main") == main_before
    assert sandbox.origin_commit_count("refs/heads/main") == 1


def run_that_fails(workflow: dict[str, Any], *failing: str) -> RunResult:
    """Replay a scheduled run that the guard lets through, with the named steps failing."""
    return simulate(workflow, event="schedule", job_outputs={"guard": {"due": "true"}}, failing_steps=failing)


def assert_nothing_saved_or_published(run: RunResult) -> None:
    """The save step and the whole publish job were skipped and the run concluded `failure`."""
    assert run.step_status("save", "save-memory") == "skipped"
    assert run.jobs["publish"].status == "skipped"
    assert run.conclusion == "failure"


def test_ac05_extra_files_passed_on_as_working_memory_are_refused(
    tmp_path: Path, engine_state: bytes, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-05, FR-05: a second file beside `items.json` is refused and nothing is saved or published."""
    artifact = tmp_path / "working-memory"
    (artifact / "hooks").mkdir(parents=True)
    (artifact / "items.json").write_bytes(engine_state)
    (artifact / "hooks" / "pre-push").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    out = tmp_path / "checkout" / "state" / "items.json"
    (tmp_path / "sandbox").mkdir()
    sandbox = make_sandbox(tmp_path / "sandbox")
    refs_before = sandbox.origin_refs()
    capsys.readouterr()

    code = main(
        ["check-state", "--artifact", str(artifact), "--schema", str(STATE_SCHEMA), "--out", str(out)]
    )

    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    assert captured.err == NOT_SINGLE + "\n"
    assert not out.exists()
    assert sandbox.origin_refs() == refs_before

    run = run_that_fails(load_workflow("refresh.yml"), "check-memory")
    assert run.jobs["save"].steps["check-memory"] == "failure"
    assert_nothing_saved_or_published(run)


def check_memory_in(folder: Path, out: Path, capsys: pytest.CaptureFixture[str]) -> tuple[int, str, str]:
    """Run `feed-engine check-state` on `folder`; return the exit code, stdout and stderr."""
    capsys.readouterr()
    code = main(["check-state", "--artifact", str(folder), "--schema", str(STATE_SCHEMA), "--out", str(out)])
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def test_ac06_an_oversized_working_memory_is_refused_and_the_run_still_ends(
    tmp_path: Path, engine_state: bytes, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-06, FR-06, INV-05: 5,000,001 bytes is refused, 5,000,000 bytes that match the contract is not."""
    artifact = tmp_path / "working-memory"
    artifact.mkdir()
    out = tmp_path / "checkout" / "state" / "items.json"

    (artifact / "items.json").write_bytes(engine_state + b" " * (LIMIT + 1 - len(engine_state)))
    code, stdout, stderr = check_memory_in(artifact, out, capsys)
    assert (code, stdout, stderr) == (1, "", TOO_LARGE + "\n")
    assert not out.exists()

    run = run_that_fails(load_workflow("refresh.yml"), "check-memory")
    assert run.jobs["save"].steps["check-memory"] == "failure"
    assert_nothing_saved_or_published(run)

    (artifact / "items.json").write_bytes(engine_state + b" " * (LIMIT - len(engine_state)))
    code, stdout, stderr = check_memory_in(artifact, out, capsys)
    assert (code, stderr) == (0, "")
    assert out.stat().st_size == LIMIT


def test_ac07_a_working_memory_that_breaks_its_contract_is_refused(
    tmp_path: Path, engine_state: bytes, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-07, FR-07: a memory with no `budget` is refused and nothing is saved or published."""
    document = json.loads(engine_state)
    del document["budget"]
    artifact = tmp_path / "working-memory"
    artifact.mkdir()
    (artifact / "items.json").write_text(json.dumps(document), encoding="utf-8")
    out = tmp_path / "checkout" / "state" / "items.json"

    code, stdout, stderr = check_memory_in(artifact, out, capsys)

    assert (code, stdout, stderr) == (1, "", MISMATCH + "\n")
    assert not out.exists()
    run = run_that_fails(load_workflow("refresh.yml"), "check-memory")
    assert run.jobs["save"].steps["check-memory"] == "failure"
    assert_nothing_saved_or_published(run)


FIRST_RUN = datetime(2026, 11, 24, 14, 0, tzinfo=UTC)
SECOND_RUN = FIRST_RUN + timedelta(minutes=30)


def run_at(workflow: dict[str, Any], tmp_path: Path, when: datetime, *failing: str) -> RunResult:
    """Replay the scheduled run at `when`, after the real guard decided, with the named steps failing."""
    decision = due_decision("schedule", when.isoformat(), tmp_path / f"output-{when:%H%M}-{len(failing)}")
    assert decision == "true"
    return simulate(
        workflow, event="schedule", job_outputs={"guard": {"due": decision}}, failing_steps=failing
    )


def test_ac12_a_failed_save_publishes_nothing(tmp_path: Path) -> None:
    """AC-12, FR-13: the 09:30 save fails, so the publish job is skipped and only 09:00 is deployed."""
    workflow = load_workflow("refresh.yml")
    first_run = run_at(workflow, tmp_path, FIRST_RUN)
    assert first_run.step_status("publish", "deploy") == "success"

    second_run = run_at(workflow, tmp_path, SECOND_RUN, "save-memory")

    assert second_run.jobs["save"].steps["save-memory"] == "failure"
    assert second_run.jobs["publish"].status == "skipped"
    assert second_run.step_status("publish", "upload") == "skipped"
    assert second_run.step_status("publish", "deploy") == "skipped"
    assert second_run.conclusion == "failure"
    deployed = [run for run in (first_run, second_run) if run.step_status("publish", "deploy") == "success"]
    assert deployed == [first_run]


@pytest.mark.parametrize("failing", ["upload", "deploy"])
def test_ac13_a_failed_publish_keeps_the_saved_memory(tmp_path: Path, failing: str) -> None:
    """AC-13, FR-04, FR-08: the save succeeded, the publish did not, and the publish job cannot save."""
    workflow = load_workflow("refresh.yml")

    run = run_at(workflow, tmp_path, SECOND_RUN, failing)

    assert run.jobs["save"].steps["save-memory"] == "success"
    assert run.step_status("publish", "deploy") != "success"
    assert run.conclusion == "failure"
    for key, step in steps_of(workflow, "publish").items():
        condition = str(step.get("if", ""))
        assert "always()" not in condition, key
        assert "failure()" not in condition, key
        assert "continue-on-error" not in step, key
        command = str(step.get("run", ""))
        assert "save-state" not in command, key
        assert "git push" not in command, key
        assert not names_a_job_token(step), key
    assert "contents" not in workflow["jobs"]["publish"].get("permissions", {})


@pytest.mark.parametrize("failing", ["build-feed", "build-page"])
def test_ac14_a_failed_build_saves_nothing_and_publishes_nothing(tmp_path: Path, failing: str) -> None:
    """AC-14, FR-01: a failed build skips the hand-over, the save job and the publish job."""
    workflow = load_workflow("refresh.yml")
    first_run = run_at(workflow, tmp_path, FIRST_RUN)

    second_run = run_at(workflow, tmp_path, SECOND_RUN, failing)

    assert second_run.jobs["refresh"].steps[failing] == "failure"
    assert second_run.jobs["save"].status == "skipped"
    assert second_run.jobs["publish"].status == "skipped"
    assert second_run.step_status("refresh", "pass-memory") == "skipped"
    assert second_run.conclusion == "failure"
    deployed = [run for run in (first_run, second_run) if run.step_status("publish", "deploy") == "success"]
    assert deployed == [first_run]


def test_ac15_the_stored_keys_still_reach_only_the_feed_building_step(
    tmp_path: Path, rss: Callable[..., bytes], monkeypatch: pytest.MonkeyPatch
) -> None:
    """AC-15, INV-01: only `build-feed` names the stored keys, and a feed builds without the Reddit keys."""
    holders = []
    for path in workflow_files():
        workflow = load_workflow(path.name)
        for job_name, job in workflow["jobs"].items():
            for step in job["steps"]:
                if any(key in str(step.get("env", {})) for key in SIGN_IN_KEYS):
                    holders.append((path.name, job_name, step["id"]))
    assert holders == [("refresh.yml", "refresh", "build-feed")]

    refresh = load_workflow("refresh.yml")
    assert "secrets." not in str(refresh.get("env", {}))
    for job_name in ("save", "publish", "keepalive"):
        assert job_name in refresh["jobs"], job_name
        assert "secrets." not in str(refresh["jobs"][job_name]), job_name
    assert not set(secret_names("ci.yml")) & set(SIGN_IN_KEYS)

    monkeypatch.setenv("REDDIT_CLIENT_ID", "")
    monkeypatch.setenv("REDDIT_CLIENT_SECRET", "")
    now = FIRST_RUN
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


def test_ac16_the_schedule_the_guard_the_queue_and_the_keepalive_still_behave_as_before(
    tmp_path: Path,
) -> None:
    """AC-16, FR-09: a hand-started run publishes, a 2am one is held back, the keepalive adds one change."""
    workflow = load_workflow("refresh.yml")

    by_hand = due_decision("workflow_dispatch", "2026-11-24T06:00:00+00:00", tmp_path / "by-hand")
    assert by_hand == "true"
    run = simulate(workflow, event="workflow_dispatch", job_outputs={"guard": {"due": by_hand}})
    assert run.step_status("publish", "deploy") == "success"

    scheduled = due_decision("schedule", "2026-11-24T07:00:00+00:00", tmp_path / "scheduled")
    assert scheduled == "false"
    held_back = simulate(workflow, event="schedule", job_outputs={"guard": {"due": scheduled}})
    assert [ran for ran in held_back.ran_steps() if ran[0] != "guard"] == []

    keepalive = workflow["jobs"]["keepalive"]
    assert keepalive["needs"] == "guard"
    checkout = steps_using(workflow, "keepalive", "actions/checkout")
    assert [settings_of(step) for step in checkout.values()] == [
        {"ref": "${{ github.event.repository.default_branch }}", "persist-credentials": False}
    ]
    assert steps_of(workflow, "keepalive")["keepalive"]["env"] == {
        "DEFAULT_BRANCH": "${{ github.event.repository.default_branch }}",
        "REFRESH_GIT_TOKEN": OWN_CREDENTIAL,
    }

    sandbox = make_sandbox(tmp_path, committed_at=FIRST_RUN - timedelta(days=46))
    kept = sandbox.run_script("keepalive", "main", env={"REFRESH_NOW": str(int(FIRST_RUN.timestamp()))})
    assert kept.returncode == 0, kept.stderr
    assert sandbox.origin_commit_count("refs/heads/main") == 2
    assert sandbox.origin_changed_files("refs/heads/main") == [".github/heartbeat"]

    concurrency = workflow["concurrency"]
    assert concurrency["group"] == "refresh"
    assert concurrency.get("cancel-in-progress", False) is False
    assert [name for name, job in workflow["jobs"].items() if "concurrency" in job] == []
    for path in workflow_files():
        messages = check_workflow(path.name, path.read_text(encoding="utf-8"))
        assert [m for m in messages if "inside its shell command" in m] == [], path.name


PASSING_ACTIONS = ("actions/upload-artifact", "actions/download-artifact")


def test_ac17_every_action_the_new_ones_included_is_fixed_to_an_exact_commit() -> None:
    """AC-17, INV-02: the two actions that pass files between jobs are fixed like the rest."""
    assert PINNED["actions/upload-artifact"] == ("v4", "ea165f8d65b6e75b540449e92b4886f43607fa02")
    assert PINNED["actions/download-artifact"] == ("v4", "d3f86a106a0bac45b974a628896c90dbdf5c8093")

    text = (WORKFLOWS_DIR / "refresh.yml").read_text(encoding="utf-8")
    for action in PASSING_ACTIONS:
        tag, commit = PINNED[action]
        used = [line for step, line in uses_lines(text) if step["uses"].startswith(action + "@")]
        assert used, action
        for line in used:
            assert line.split("uses:", 1)[1].strip() == f"{action}@{commit} # {tag}", line
    assert check_workflow("refresh.yml", text) == []

    # A copy whose `take-memory` step names the tag alone fails the checks.
    lines = text.splitlines(keepends=True)
    first = next(i for i, line in enumerate(lines) if "take-memory" in line)
    uses = next(i for i in range(first, len(lines)) if "uses:" in lines[i])
    indent = lines[uses][: len(lines[uses]) - len(lines[uses].lstrip())]
    lines[uses] = f"{indent}uses: actions/download-artifact@v4\n"
    assert check_workflow("refresh.yml", "".join(lines)) == [
        "refresh.yml: step take-memory uses actions/download-artifact@v4 "
        "without a full commit identifier and its tag"
    ]

    ci = load_workflow("ci.yml")
    assert set(triggers(ci)) == {"push", "pull_request"}
    commands = [str(step.get("run", "")).strip() for job in ci["jobs"].values() for step in job["steps"]]
    for command in ("make lint", "make test", "make build"):
        assert command in commands, command


# The test functions of the SLICE-030 files as they were at the integration branch's commit eee1567.
SLICE030_TESTS = {
    "test_slice030_scenarios.py": [
        "test_ac01_every_outside_action_is_fixed_to_the_commit_listed_for_its_tag",
        "test_inv01_the_checks_workflow_reads_no_stored_key_and_still_runs_its_commands",
        "test_ac02_workflow_values_reach_shell_commands_only_through_named_settings",
        "test_ac10_only_the_feed_building_step_receives_the_scoring_and_reddit_keys",
        "test_ac11_a_refresh_with_no_reddit_keys_stored_still_builds_the_feed",
        "test_ac03_a_daytime_refresh_saves_its_memory_before_it_publishes",
        "test_ac04_a_failed_save_publishes_nothing",
        "test_ac05_a_failed_publish_keeps_the_saved_memory",
        "test_ac09_a_failed_build_saves_nothing_and_publishes_nothing",
        "test_inv04_every_other_slice004_workflow_check_still_holds",
    ],
    "test_slice030_decision_matrix.py": ["test_the_decision_matrix"],
    "test_slice030_workflow_rules.py": [
        "test_ac06_fr06_an_action_named_by_tag_only_is_caught_in_the_real_refresh_workflow",
        "test_fr06_a_full_identifier_with_no_tag_comment_is_caught",
        "test_fr06_a_seven_character_identifier_is_caught",
        "test_fr06_an_action_inside_the_project_is_not_reported",
        "test_fr06_a_fixed_action_with_its_tag_comment_is_not_reported",
        "test_fr06_the_same_pinned_action_on_two_steps_is_caught_when_only_the_second_has_no_tag",
        "test_fr06_the_same_pinned_action_on_two_steps_is_caught_when_only_the_first_has_no_tag",
        "test_fr06_the_keepalive_checkout_without_its_tag_comment_is_caught_in_the_real_refresh_workflow",
        "test_fr06_unfixed_action_messages_come_before_shell_value_messages",
        "test_ac07_fr07_a_workflow_value_in_the_keepalive_command_is_caught",
        "test_fr07_a_workflow_value_outside_a_shell_command_is_not_reported",
    ],
}
REPOINTED_CHECKS = {
    "test_slice004_scenarios.py": [
        'assert ran.index(("refresh", "build-page")) < ran.index(("save", "save-memory")) '
        '< ran.index(("publish", "upload"))',
        'assert publishing == [("publish", "deploy")]',
    ],
    "test_slice030_scenarios.py": [
        'assert keepalive["keepalive"]["env"] == {'
        '"DEFAULT_BRANCH": "${{ github.event.repository.default_branch }}", '
        '"REFRESH_GIT_TOKEN": "${{ github.token }}"}',
    ],
}
NEW_PINNED_ROWS = {
    "actions/upload-artifact": ("v4", "ea165f8d65b6e75b540449e92b4886f43607fa02"),
    "actions/download-artifact": ("v4", "d3f86a106a0bac45b974a628896c90dbdf5c8093"),
}


def test_ac18_every_other_slice004_and_slice030_workflow_check_still_holds() -> None:
    """AC-18, INV-06: no check is removed, renamed or skipped, and the re-pointed checks are in place."""
    here = Path(__file__).parent
    expected = {**SLICE004_TESTS, **SLICE030_TESTS}
    modules = {name: ast.parse((here / name).read_text(encoding="utf-8")) for name in expected}
    for file_name, names in expected.items():
        module = modules[file_name]
        defined = [
            node.name
            for node in ast.walk(module)
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
        ]
        assert sorted(defined) == sorted(names), file_name
        for node in ast.walk(module):
            if isinstance(node, ast.FunctionDef):
                marks = " ".join(ast.unparse(decorator) for decorator in node.decorator_list)
                assert "skip" not in marks, (file_name, node.name)
                assert "xfail" not in marks, (file_name, node.name)
            if isinstance(node, ast.Assign):
                assert [t for t in node.targets if getattr(t, "id", "") == "pytestmark"] == [], file_name

    for file_name, sources in REPOINTED_CHECKS.items():
        assertions = {
            ast.unparse(node) for node in ast.walk(modules[file_name]) if isinstance(node, ast.Assert)
        }
        for source in sources:
            assert ast.unparse(ast.parse(source)) in assertions, (file_name, source)

    rows = [
        ast.literal_eval(node.value)
        for node in ast.walk(modules["test_slice030_scenarios.py"])
        if isinstance(node, ast.Assign)
        and any(getattr(target, "id", "") == "PINNED" for target in node.targets)
    ]
    assert len(rows) == 1
    for action, row in NEW_PINNED_ROWS.items():
        assert rows[0][action] == row, action
        assert PINNED[action] == row, action
