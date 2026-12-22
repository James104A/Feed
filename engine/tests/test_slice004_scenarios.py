"""Scenarios AC-01 to AC-07: the refresh workflow, replayed without GitHub (SLICE-004).

The workflow file is parsed and its job and step rules replayed by `refresh_workflow.simulate`; the
guard and feed-check decisions come from the real engine commands with an injected time, and every git
step runs for real against a throwaway local `origin` (ADR-0004).
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from feed_engine.cli import main
from git_sandbox import REPO_ROOT, make_sandbox
from refresh_workflow import WORKFLOWS_DIR, load_workflow, simulate, step_key, triggers
from test_slice004_cron import cron_matches

FEED_SCHEMA = REPO_ROOT / "contracts" / "feed.schema.json"
SOURCE_LIST = """\
settings: { window_hours: 36, max_items: 60 }
topics:
  - id: ai
    label: AI
    sources:
      - { id: example-blog, url: "https://example.com/blog.xml" }
"""


def steps_of(workflow: dict[str, Any], job: str) -> dict[str, dict[str, Any]]:
    """The steps of `job` by key, in file order."""
    return {step_key(step): step for step in workflow["jobs"][job]["steps"]}


def due_decision(event: str, now: str, output: Path) -> str:
    """Run `feed-engine due` and return the `due` value it wrote for the workflow."""
    assert main(["due", "--event", event, "--now", now, "--github-output", str(output)]) == 0
    return output.read_text(encoding="utf-8").strip().removeprefix("due=")


def test_ac01_a_daytime_scheduled_refresh_publishes_and_saves_memory(
    tmp_path: Path, rss: Callable[..., bytes], capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-01: at 09:00 EST on a Tuesday the refresh publishes and saves memory off the main history."""
    now = datetime(2026, 11, 24, 14, 0, tzinfo=UTC)
    assert now.weekday() == 1
    workflow = load_workflow("refresh.yml")

    # The timetable starts it, the guard lets it through and the run deploys and saves memory.
    assert cron_matches(triggers(workflow)["schedule"][0]["cron"], now)
    decision = due_decision("schedule", now.isoformat(), tmp_path / "github-output")
    assert decision == "true"
    result = simulate(workflow, event="schedule", job_outputs={"guard": {"due": decision}})
    assert result.conclusion == "success"
    assert result.jobs["publish"].steps["deploy"] == "success"
    assert result.jobs["save"].steps["save-memory"] == "success"

    # The steps are wired in the order the scenario needs (INV-06, AC-18, FR-03, FR-08: now across the jobs).
    steps = steps_of(workflow, "refresh")
    order = list(steps)
    assert order.index("load-memory") < order.index("build-feed")
    ran = result.ran_steps()
    assert (
        ran.index(("refresh", "build-page"))
        < ran.index(("save", "save-memory"))
        < ran.index(("publish", "upload"))
    )
    assert "refresh-git.sh load-state" in steps["load-memory"]["run"]
    assert "refresh-git.sh save-state" in steps_of(workflow, "save")["save-memory"]["run"]
    build = steps["build-feed"]["run"]
    assert "feed-engine refresh --config feeds.yaml --out site/data/feed.json" in build
    assert "feed-engine check-feed" in build
    assert "--feed site/data/feed.json" in build
    assert "--schema contracts/feed.schema.json" in build
    assert build.index("feed-engine refresh") < build.index("feed-engine check-feed")

    # The same steps for real: load memory, build the feed, check it, save memory.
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
    refresh_args = [
        "refresh",
        "--config",
        str(work / "feeds.yaml"),
        "--sample-feeds",
        str(samples),
        "--out",
        str(feed_file),
        "--now",
        now.isoformat(),
    ]
    assert main(refresh_args) == 0
    assert main(["check-feed", "--feed", str(feed_file), "--schema", str(FEED_SCHEMA)]) == 0
    assert json.loads(feed_file.read_text(encoding="utf-8"))["items"]
    assert capsys.readouterr().err == ""
    assert sandbox.run_script("save-state").returncode == 0

    state = work / "state" / "items.json"
    assert sandbox.origin_files("refs/heads/data") == ["state/items.json"]
    assert sandbox.origin_bytes("refs/heads/data", "state/items.json") == state.read_bytes()
    assert sandbox.origin_rev("refs/heads/main") == main_before
    assert sandbox.origin_commit_count("refs/heads/main") == 1


@pytest.mark.parametrize("now", ["2026-07-15T06:00:00+00:00", "2026-01-15T07:00:00+00:00"])
def test_ac02_no_scheduled_refresh_runs_at_2am_eastern_in_summer_or_winter(
    now: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-02: at 02:00 Eastern in July and in January the schedule's run skips the refresh and succeeds."""
    workflow = load_workflow("refresh.yml")

    decision = due_decision("schedule", now, tmp_path / "github-output")
    result = simulate(workflow, event="schedule", job_outputs={"guard": {"due": decision}})

    assert decision == "false"
    assert capsys.readouterr().err == ""
    assert result.jobs["refresh"].status == "skipped"
    assert result.jobs["keepalive"].status == "skipped"
    assert [ran for ran in result.ran_steps() if ran[0] != "guard"] == []
    assert result.conclusion == "success"


def test_ac03_a_refresh_started_by_hand_runs_at_once_at_1am(tmp_path: Path) -> None:
    """AC-03: the reader starts a refresh at 01:00 EST; the guard says due and the run deploys."""
    workflow = load_workflow("refresh.yml")
    assert "workflow_dispatch" in triggers(workflow)

    decision = due_decision("workflow_dispatch", "2026-11-24T06:00:00+00:00", tmp_path / "github-output")
    result = simulate(workflow, event="workflow_dispatch", job_outputs={"guard": {"due": decision}})

    assert decision == "true"
    assert result.jobs["refresh"].status == "success"
    assert result.jobs["publish"].steps["deploy"] == "success"
    assert result.conclusion == "success"


def test_ac04_a_quiet_repository_gets_one_heartbeat_commit_from_the_keepalive_job(tmp_path: Path) -> None:
    """AC-04: the keepalive job is wired as the scenario needs and adds one one-line commit to `main`."""
    workflow = load_workflow("refresh.yml")
    keepalive_job = workflow["jobs"]["keepalive"]
    default_branch = "${{ github.event.repository.default_branch }}"

    # It needs only the guard, and runs only when the guard says due.
    assert keepalive_job["needs"] in ("guard", ["guard"])
    for decision, status in (("true", "success"), ("false", "skipped")):
        result = simulate(workflow, event="schedule", job_outputs={"guard": {"due": decision}})
        assert result.jobs["keepalive"].status == status

    # It checks out the default branch and may write to the repository.
    steps = steps_of(workflow, "keepalive")
    checkout = next(
        step for step in steps.values() if str(step.get("uses", "")).startswith("actions/checkout")
    )
    assert checkout["with"]["ref"] == default_branch
    assert keepalive_job["permissions"]["contents"] == "write"
    command = steps["keepalive"]["run"]
    assert "refresh-git.sh keepalive" in command
    assert steps["keepalive"]["env"]["DEFAULT_BRANCH"] == default_branch
    assert '"$DEFAULT_BRANCH"' in command

    # It is the only step of any job that pushes to the default branch.
    pushing = [
        (job_name, key)
        for job_name, job in workflow["jobs"].items()
        for key, step in steps_of(workflow, job_name).items()
        if "git push" in str(step.get("run", "")) or "refresh-git.sh keepalive" in str(step.get("run", ""))
    ]
    assert pushing == [("keepalive", "keepalive")]

    # Run for real, the command adds exactly one one-line heartbeat commit to `main`.
    now = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
    sandbox = make_sandbox(tmp_path, committed_at=now - timedelta(days=46))
    tip_before = sandbox.origin_rev("refs/heads/main")
    result_run = sandbox.run_script("keepalive", "main", env={"REFRESH_NOW": str(int(now.timestamp()))})
    assert result_run.returncode == 0, result_run.stderr
    assert sandbox.origin_commit_count("refs/heads/main") == 2
    assert sandbox.origin_parents("refs/heads/main") == [tip_before]
    assert sandbox.origin_changed_files("refs/heads/main") == [".github/heartbeat"]
    heartbeat = sandbox.origin_bytes("refs/heads/main", ".github/heartbeat").decode("utf-8")
    assert len(heartbeat.splitlines()) == 1


def test_ac05_every_refresh_joins_one_queue_and_none_is_cancelled() -> None:
    """AC-05, FR-08, INV-02: one constant concurrency group, nothing cancelled, and no trigger outside it."""
    workflow = load_workflow("refresh.yml")

    concurrency = workflow["concurrency"]
    assert concurrency["group"] == "refresh"
    assert "${{" not in concurrency["group"]
    assert concurrency.get("cancel-in-progress", False) is False
    assert [name for name, job in workflow["jobs"].items() if "concurrency" in job] == []
    assert set(triggers(workflow)) == {"schedule", "workflow_dispatch"}


def test_ac06_a_feed_that_fails_the_check_leaves_the_last_deployment_in_place(
    tmp_path: Path, rss: Callable[..., bytes], capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-06, FR-07: the 09:30 run's bad feed fails `build-feed`, so only the 09:00 run deployed."""
    workflow = load_workflow("refresh.yml")
    first = datetime(2026, 11, 24, 14, 0, tzinfo=UTC)
    second = first + timedelta(minutes=30)

    # 09:00 EST: nothing fails, so the run deploys.
    first_decision = due_decision("schedule", first.isoformat(), tmp_path / "output-first")
    first_run = simulate(workflow, event="schedule", job_outputs={"guard": {"due": first_decision}})
    assert first_run.jobs["publish"].steps["deploy"] == "success"

    # 09:30 EST: the feed the engine wrote has lost `generated_at`, so the check fails the build.
    (tmp_path / "feeds.yaml").write_text(SOURCE_LIST, encoding="utf-8")
    samples = tmp_path / "samples"
    samples.mkdir()
    entry = {
        "title": "Blog one",
        "link": "https://example.com/blog-one",
        "published": second - timedelta(hours=3),
        "description": "A teaser.",
    }
    (samples / "example-blog.xml").write_bytes(rss("Example Blog", [entry]))
    feed_file = tmp_path / "site" / "data" / "feed.json"
    refresh_args = ["refresh", "--config", str(tmp_path / "feeds.yaml"), "--sample-feeds", str(samples)]
    assert main([*refresh_args, "--out", str(feed_file), "--now", second.isoformat()]) == 0
    feed = json.loads(feed_file.read_text(encoding="utf-8"))
    del feed["generated_at"]
    feed_file.write_text(json.dumps(feed), encoding="utf-8")
    capsys.readouterr()
    check_code = main(["check-feed", "--feed", str(feed_file), "--schema", str(FEED_SCHEMA)])
    assert check_code == 1

    second_decision = due_decision("schedule", second.isoformat(), tmp_path / "output-second")
    failing = ["build-feed"] if check_code != 0 else []
    second_run = simulate(
        workflow,
        event="schedule",
        job_outputs={"guard": {"due": second_decision}},
        failing_steps=failing,
    )
    refresh = second_run.jobs["refresh"]
    assert refresh.steps["build-feed"] == "failure"
    for job, later in (("publish", "upload"), ("publish", "deploy"), ("save", "save-memory")):
        assert second_run.step_status(job, later) == "skipped", later
    assert second_run.conclusion == "failure"
    deployed = [run for run in (first_run, second_run) if run.step_status("publish", "deploy") == "success"]
    assert deployed == [first_run]

    # `deploy` is the only publishing step, comes after both build steps, and nothing in the job
    # carries on past a failure.
    steps = steps_of(workflow, "refresh")
    publishing = [
        (job_name, key)
        for job_name in workflow["jobs"]
        for key, step in steps_of(workflow, job_name).items()
        if str(step.get("uses", "")).startswith("actions/deploy-pages")
    ]
    assert publishing == [("publish", "deploy")]
    ran = first_run.ran_steps()
    assert ran.index(("publish", "deploy")) > ran.index(("refresh", "build-feed"))
    assert ran.index(("publish", "deploy")) > ran.index(("refresh", "build-page"))
    for step in steps.values():
        condition = str(step.get("if", ""))
        assert "always()" not in condition
        assert "failure()" not in condition
        assert "continue-on-error" not in step


def secret_names(name: str) -> list[str]:
    """Every `secrets.NAME` a workflow file reads; any other use of `secrets` fails the test."""
    text = (WORKFLOWS_DIR / name).read_text(encoding="utf-8")
    names = []
    for match in re.finditer(r"\bsecrets\b(?:\.([A-Za-z0-9_]+))?", text):
        assert match.group(1), f"{name} uses `secrets` in a form this check cannot read: {match.group(0)!r}"
        names.append(match.group(1))
    return names


def test_ac07_changes_and_proposed_changes_are_checked_without_any_stored_key() -> None:
    """AC-07, FR-06, INV-04: `ci` checks every change with no stored key; `refresh` never runs on one."""
    ci = load_workflow("ci.yml")

    # `ci` runs on every push and pull request, with no filters, and only reads the repository.
    ci_triggers = triggers(ci)
    assert set(ci_triggers) == {"push", "pull_request"}
    assert not ci_triggers["push"]
    assert not ci_triggers["pull_request"]
    assert ci["permissions"] == {"contents": "read"}
    steps = [step for job in ci["jobs"].values() for step in job["steps"]]
    commands = [str(step.get("run", "")).strip() for step in steps]
    for command in ("make lint", "make test", "make build"):
        assert command in commands, command
    browser = next(index for index, command in enumerate(commands) if "playwright install" in command)
    assert browser < commands.index("make test")

    # No workflow uses `pull_request_target`, and a workflow a change can trigger reads no stored key.
    forbidden = {"ANTHROPIC_API_KEY", "REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET", "X_BEARER_TOKEN"}
    names = sorted(path.name for path in WORKFLOWS_DIR.iterdir() if path.suffix in (".yml", ".yaml"))
    assert "refresh.yml" in names
    for name in names:
        workflow_triggers = triggers(load_workflow(name))
        assert "pull_request_target" not in workflow_triggers, name
        if {"push", "pull_request"} & set(workflow_triggers):
            used = set(secret_names(name))
            assert used <= {"GITHUB_TOKEN"}, (name, used)
            assert not used & forbidden, name

    # `refresh` is triggered only by the schedule and by hand, and its one secret goes to `build-feed` alone.
    refresh = load_workflow("refresh.yml")
    assert set(triggers(refresh)) == {"schedule", "workflow_dispatch"}
    assert sorted(secret_names("refresh.yml")) == [
        "ANTHROPIC_API_KEY",
        "REDDIT_CLIENT_ID",
        "REDDIT_CLIENT_SECRET",
        "VERCEL_TOKEN",  # INV-07, AC-10: SLICE-041 stores one more key, for the Vercel publish.
        "X_BEARER_TOKEN",  # ADR-0014: the key X sources are read with.
    ]
    holders = [
        (job_name, key)
        for job_name, job in refresh["jobs"].items()
        for key, step in steps_of(refresh, job_name).items()
        if "secrets.ANTHROPIC_API_KEY" in str(step.get("env", {}))
    ]
    assert holders == [("refresh", "build-feed")]
