"""Scenarios AC-01 to AC-08 of SLICE-041 (the Vercel publish), replayed offline (ADR-0004).

The workflow is replayed by `refresh_workflow.simulate`, the publishing script runs against a stand-in
`npx` (`slice041_scaffolding.run_deploy`); nothing here reaches Vercel, GitHub or the network.
"""

from __future__ import annotations

import json
import re
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from refresh_workflow import (
    WORKFLOWS_DIR,
    RunResult,
    check_workflow,
    load_workflow,
    simulate,
    workflow_files,
)
from slice041_scaffolding import (
    NOT_STORED_WARNING,
    SCRIPT,
    VERCEL_JOB,
    VERCEL_KEY,
    VERCEL_PROJECT,
    VERCEL_STEP,
    VERCEL_TEAM,
    files_under,
    run_deploy,
)
from test_slice004_scenarios import due_decision, secret_names, steps_of

TOOL = "vercel@66.6.0"  # INV-04: one exact release
FAILED_LINE = "vercel-publish.sh: the Vercel publish failed; the last Vercel deployment stays in place"
NINE = datetime(2026, 11, 24, 14, 0, tzinfo=UTC)  # 9:00am Eastern on a Tuesday
NINE_THIRTY = NINE + timedelta(minutes=30)
TEN = NINE + timedelta(hours=1)


def run_at(tmp_path: Path, when: datetime, *failing: str) -> RunResult:
    """Replay the scheduled run at `when`, after the real guard decided, with the named steps failing."""
    decision = due_decision("schedule", when.isoformat(), tmp_path / f"output-{when:%H%M}-{len(failing)}")
    assert decision == "true"
    return simulate(
        load_workflow("refresh.yml"),
        event="schedule",
        job_outputs={"guard": {"due": decision}},
        failing_steps=failing,
    )


def by_hand(*failing: str) -> RunResult:
    """Replay a refresh started by hand (the guard always lets it through)."""
    return simulate(
        load_workflow("refresh.yml"),
        event="workflow_dispatch",
        job_outputs={"guard": {"due": "true"}},
        failing_steps=failing,
    )


def test_ac01_a_daytime_refresh_publishes_to_both_addresses_after_the_memory_is_saved(
    tmp_path: Path,
) -> None:
    """AC-01, FR-01, FR-02, INV-03: save, then both publishes; the key is stored, the tool is called."""
    result = run_at(tmp_path, NINE)

    assert result.conclusion == "success"
    ran = result.ran_steps()
    save = ran.index(("save", "save-memory"))
    assert save < ran.index(("publish", "deploy"))  # FR-02, INV-03
    assert save < ran.index((VERCEL_JOB, VERCEL_STEP))  # FR-01, INV-03
    assert result.step_status("save", "save-memory") == "success"
    assert result.step_status("publish", "deploy") == "success"
    assert result.step_status(VERCEL_JOB, VERCEL_STEP) == "success"
    job = load_workflow("refresh.yml")["jobs"][VERCEL_JOB]
    assert sorted(job["needs"]) == ["refresh", "save"]  # INV-03
    env = steps_of(load_workflow("refresh.yml"), VERCEL_JOB)[VERCEL_STEP]["env"]
    assert (env["VERCEL_TEAM"], env["VERCEL_PROJECT"]) == (VERCEL_TEAM, VERCEL_PROJECT)  # FR-01

    out = tmp_path / "vercel"
    published = run_deploy(out, tmp_path, token=VERCEL_KEY, tool="succeeds")  # FR-01
    assert (published.returncode, published.stderr) == (0, "")
    deploy = [call for call in published.calls if "deploy" in call]
    assert deploy == [
        [
            "--yes",
            TOOL,
            "deploy",
            "--prebuilt",
            "--prod",
            "--yes",
            "--scope",
            VERCEL_TEAM,
            "--token",
            VERCEL_KEY,
        ]
    ]
    assert published.calls[0][:4] == ["--yes", TOOL, "link", "--yes"]
    assert published.calls[0][4:8] == ["--project", VERCEL_PROJECT, "--scope", VERCEL_TEAM]
    assert VERCEL_KEY not in published.stdout + published.stderr


def test_ac02_only_the_vercel_publishing_step_receives_the_vercel_key() -> None:
    """AC-02, FR-03, INV-01: only `refresh.yml` job `vercel` step `vercel-deploy` names `VERCEL_TOKEN`."""
    for path in workflow_files():
        text = path.read_text(encoding="utf-8")
        if path.name != "refresh.yml":
            assert "VERCEL_TOKEN" not in text, path.name
    refresh = load_workflow("refresh.yml")
    holders = [
        (job_name, key)
        for job_name, job in refresh["jobs"].items()
        for key, step in steps_of(refresh, job_name).items()
        if "VERCEL_TOKEN" in json.dumps(step)
    ]
    assert holders == [(VERCEL_JOB, VERCEL_STEP)]
    assert json.dumps(refresh).count("VERCEL_TOKEN") == json.dumps(
        steps_of(refresh, VERCEL_JOB)[VERCEL_STEP]
    ).count("VERCEL_TOKEN")  # no workflow-level or job-level setting names it either
    assert "VERCEL_TOKEN" in secret_names("refresh.yml")

    step = steps_of(refresh, VERCEL_JOB)[VERCEL_STEP]  # FR-03: through `env`, read inside double quotes
    assert step["env"]["VERCEL_TOKEN"] == "${{ secrets.VERCEL_TOKEN }}"  # noqa: S105
    assert "secrets" not in str(step["run"])
    assert "VERCEL_TOKEN" not in str(step["run"])  # the command passes only the folder
    script = [
        line for line in SCRIPT.read_text(encoding="utf-8").splitlines() if not line.lstrip().startswith("#")
    ]
    reads = [(line, m.start()) for line in script for m in re.finditer(r"VERCEL_TOKEN", line)]
    assert reads, "the script never reads VERCEL_TOKEN"
    for line, position in reads:
        before = line[:position]
        assert before.endswith(('"$', '"${')) or (
            before.count('"') % 2 == 1 and before.rstrip("{").endswith("$")
        ), line

    keys = ("ANTHROPIC_API_KEY", "REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET")
    for key in keys:  # the scoring and Reddit keys still reach only `build-feed`
        holders = [
            (job_name, step_name)
            for job_name, job in refresh["jobs"].items()
            for step_name, each in steps_of(refresh, job_name).items()
            if key in json.dumps(each)
        ]
        assert holders == [("refresh", "build-feed")], key
        assert json.dumps(refresh).count(key) == json.dumps(steps_of(refresh, "refresh")["build-feed"]).count(
            key
        ), key  # the name and the secret reference sit in that one step, nowhere else
    ci_text = (WORKFLOWS_DIR / "ci.yml").read_text(encoding="utf-8")
    assert set(secret_names("ci.yml")) <= {"GITHUB_TOKEN"}  # `ci.yml` names no stored key
    assert not any(name in ci_text for name in (*keys, "VERCEL_TOKEN"))


def test_ac03_the_vercel_publish_job_cannot_write_builds_nothing_and_uses_one_fixed_tool_release() -> None:
    """AC-03, INV-02, INV-04, INV-05: read-only, no build, fixed actions, one exact release, 10 minutes."""
    refresh = load_workflow("refresh.yml")
    job = refresh["jobs"][VERCEL_JOB]
    assert job["permissions"] == {"contents": "read"}  # INV-02
    steps = job["steps"]
    commands = " ".join(str(step.get("run", "")) for step in steps)
    for forbidden in ("feed-engine refresh", "npm ci", "npm install", "npm run", "--prefix web"):
        assert forbidden not in commands, forbidden  # INV-02

    text = (WORKFLOWS_DIR / "refresh.yml").read_text(encoding="utf-8")
    assert check_workflow("refresh.yml", text) == []  # every `uses` is fixed to a commit and its tag
    used = [step for step in steps if "uses" in step]
    assert used, "the vercel job uses no outside action at all"
    checkouts = [step for step in used if str(step["uses"]).startswith("actions/checkout@")]
    assert checkouts
    for step in checkouts:
        assert step["with"]["persist-credentials"] is False  # INV-02

    script = SCRIPT.read_text(encoding="utf-8")
    releases = set(re.findall(r"vercel@[^\s\"')]+", script))
    assert len(releases) == 1, releases  # INV-04
    assert re.fullmatch(r"vercel@\d+\.\d+\.\d+", next(iter(releases)))

    assert steps_of(refresh, VERCEL_JOB)[VERCEL_STEP]["timeout-minutes"] == 10  # INV-05


@pytest.mark.parametrize("token", [None, ""], ids=["absent", "empty"])
def test_ac04_a_refresh_with_no_vercel_key_stored_still_publishes_to_pages_and_does_not_fail(
    tmp_path: Path, token: str | None
) -> None:
    """AC-04, FR-02, FR-04: the refresh succeeds, Pages is published, the script warns and runs no tool."""
    result = run_at(tmp_path, NINE)
    assert result.conclusion == "success"
    assert result.step_status("publish", "deploy") == "success"  # FR-02

    out = tmp_path / "vercel"
    out.mkdir()
    before = files_under(out)
    published = run_deploy(out, tmp_path, token=token, tool="succeeds")
    assert published.returncode == 0  # FR-04: not failed
    assert published.stdout == f"::warning::{NOT_STORED_WARNING}\n"
    assert published.stderr == ""
    assert published.calls == []  # no tool call
    assert files_under(out) == before


def test_ac05_a_refused_vercel_publish_fails_the_refresh_but_keeps_the_memory_and_the_pages_publish(
    tmp_path: Path,
) -> None:
    """AC-05, FR-05: the tool refuses, the script exits 1 with its line and no key; the rest stays."""
    out = tmp_path / "vercel"
    out.mkdir()
    before = files_under(out)
    published = run_deploy(out, tmp_path, token=VERCEL_KEY, tool="refuses")
    assert published.returncode == 1
    assert published.stderr == FAILED_LINE + "\n"
    assert VERCEL_KEY not in published.stdout + published.stderr
    assert all("deploy" not in call for call in published.calls)  # nothing was deployed
    assert files_under(out) == before

    result = by_hand(VERCEL_STEP)  # a refresh started by hand
    assert result.step_status("save", "save-memory") == "success"
    assert result.step_status("publish", "deploy") == "success"
    assert result.step_status(VERCEL_JOB, VERCEL_STEP) == "failure"
    assert result.conclusion == "failure"


def test_ac06_a_vercel_publish_that_runs_past_10_minutes_is_stopped(tmp_path: Path) -> None:
    """AC-06, FR-06, INV-05: a 1 second limit stops a tool that never finishes; over-limit values mean 600."""
    started = time.monotonic()
    stopped = run_deploy(
        tmp_path / "vercel", tmp_path, token=VERCEL_KEY, tool="never-finishes", limit_seconds="1"
    )
    assert time.monotonic() - started < 20  # stopped within a few seconds
    assert stopped.returncode == 1
    assert stopped.stderr == (
        "vercel-publish.sh: the Vercel publish did not finish within 1 seconds and was stopped; "
        "the last Vercel deployment stays in place\n"
    )
    assert "Publishing to Vercel; it is stopped after 1 seconds." in stopped.stdout.splitlines()
    assert VERCEL_KEY not in stopped.stdout + stopped.stderr
    assert all("deploy" not in call for call in stopped.calls)

    for limit in ("99999999", "abc"):  # INV-05: an outside value is bounded, and the publish completes
        done = run_deploy(
            tmp_path / f"vercel-{limit}", tmp_path, token=VERCEL_KEY, tool="succeeds", limit_seconds=limit
        )
        assert (done.returncode, done.stderr) == (0, ""), limit
        assert "Publishing to Vercel; it is stopped after 600 seconds." in done.stdout.splitlines(), limit

    result = by_hand(VERCEL_STEP)
    assert result.step_status("save", "save-memory") == "success"  # the memory saved earlier is kept
    assert result.conclusion == "failure"


def test_ac07_a_failed_pages_publish_still_lets_the_vercel_publish_go_ahead() -> None:
    """AC-07, FR-07: `deploy` fails, `vercel-deploy` still runs to success, the refresh fails."""
    result = by_hand("deploy")
    assert result.step_status("publish", "deploy") == "failure"
    assert result.step_status(VERCEL_JOB, VERCEL_STEP) == "success"
    assert result.step_status("save", "save-memory") == "success"
    assert result.conclusion == "failure"
    assert "publish" not in load_workflow("refresh.yml")["jobs"][VERCEL_JOB]["needs"]


def test_ac08_a_failed_save_or_a_failed_build_publishes_nothing_anywhere(tmp_path: Path) -> None:
    """AC-08, FR-08, INV-03: no publish of either kind after a failed build (9:30) or save (10:00)."""
    first: RunResult = run_at(tmp_path, NINE)
    assert first.step_status("publish", "deploy") == "success"
    assert first.step_status(VERCEL_JOB, VERCEL_STEP) == "success"

    build_failed = run_at(tmp_path, NINE_THIRTY, "build-feed")
    save_failed = run_at(tmp_path, TEN, "save-memory")

    assert build_failed.jobs["save"].status == "skipped"
    assert save_failed.jobs["save"].steps["save-memory"] == "failure"
    for run in (build_failed, save_failed):
        assert run.jobs["publish"].status == "skipped"
        assert run.jobs[VERCEL_JOB].status == "skipped"
        assert run.step_status("publish", "deploy") == "skipped"
        assert run.step_status(VERCEL_JOB, VERCEL_STEP) == "skipped"
        assert run.conclusion == "failure"
    runs: list[RunResult] = [first, build_failed, save_failed]
    ok: list[Any] = [
        run
        for run in runs
        if run.step_status("publish", "deploy") == run.step_status(VERCEL_JOB, VERCEL_STEP) == "success"
    ]
    assert ok == [first]  # the 9:00am run is the only one that published
