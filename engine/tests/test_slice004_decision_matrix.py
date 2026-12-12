"""Decision matrix R1 to R5: what a refresh run does, from the workflow's own rules (SLICE-004).

The cases are copied from `decision_matrix.cases` in the slice spec. The guard's decision comes from the
real `feed-engine due` command with an injected time; the run is replayed from `refresh.yml` by the
simulator in `refresh_workflow.py`, so nothing here needs GitHub or a secret (ADR-0004).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from feed_engine.cli import main
from refresh_workflow import load_workflow, simulate

EVENTS = {"Schedule": "schedule", "Reader": "workflow_dispatch"}
TIMES = {
    "6am to midnight": "2026-11-24T14:00:00+00:00",  # 09:00 EST
    "Midnight to 6am": "2026-11-24T07:00:00+00:00",  # 02:00 EST
}
BUILD_STEPS = ("build-feed", "build-page")

# (case id, Started by, Eastern time, Build succeeds, expected outcome, side effects)
CASES = [
    ("R1-1", "Schedule", "Midnight to 6am", "Yes", "No refresh runs; No message shown", "None"),
    ("R1-2", "Schedule", "Midnight to 6am", "No", "No refresh runs; No message shown", "None"),
    (
        "R2-1",
        "Schedule",
        "6am to midnight",
        "Yes",
        "New feed and page published",
        "Working memory saved separately",
    ),
    (
        "R3-1",
        "Reader",
        "6am to midnight",
        "Yes",
        "New feed and page published",
        "Working memory saved separately",
    ),
    (
        "R3-2",
        "Reader",
        "Midnight to 6am",
        "Yes",
        "New feed and page published",
        "Working memory saved separately",
    ),
    ("R4-1", "Schedule", "6am to midnight", "No", "Last published feed stays", "Refresh recorded as failed"),
    ("R5-1", "Reader", "6am to midnight", "No", "Last published feed stays", "Refresh recorded as failed"),
    ("R5-2", "Reader", "Midnight to 6am", "No", "Last published feed stays", "Refresh recorded as failed"),
]


def guard_step(workflow: dict[str, Any]) -> dict[str, Any]:
    steps = workflow["jobs"]["guard"]["steps"]
    return next(step for step in steps if step.get("id") == "due")


def guard_decision(
    workflow: dict[str, Any], event: str, now: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> str:
    """Run the guard step's command through the engine and return the `due` value it wrote."""
    run = guard_step(workflow)["run"]
    assert "feed-engine due" in run
    assert guard_step(workflow)["env"]["EVENT_NAME"] == "${{ github.event_name }}"
    assert '"$EVENT_NAME"' in run
    assert "--github-output" in run
    assert "due" in workflow["jobs"]["guard"]["outputs"]

    output = tmp_path / "github-output"
    assert main(["due", "--event", event, "--now", now, "--github-output", str(output)]) == 0
    assert capsys.readouterr().err == ""  # no message is shown (R1)
    values = dict(line.split("=", 1) for line in output.read_text(encoding="utf-8").splitlines())
    return values["due"]


@pytest.mark.parametrize(("case_id", "started_by", "eastern", "build_ok", "outcome", "side_effects"), CASES)
def test_the_refresh_run_follows_the_decision_matrix(
    case_id: str,
    started_by: str,
    eastern: str,
    build_ok: str,
    outcome: str,
    side_effects: str,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """INV-01, FR-01, FR-02, FR-03, FR-04, FR-07: R1 to R5, every case of the decision matrix."""
    workflow = load_workflow("refresh.yml")
    event = EVENTS[started_by]
    due = guard_decision(workflow, event, TIMES[eastern], tmp_path, capsys)
    failing = [] if build_ok == "Yes" else list(BUILD_STEPS)

    if outcome == "No refresh runs; No message shown":
        result = simulate(
            workflow, event=event, job_outputs={"guard": {"due": due}}, failing_steps=failing[:1]
        )
        assert side_effects == "None"
        assert result.jobs["refresh"].status == "skipped", case_id
        assert result.jobs["keepalive"].status == "skipped", case_id
        assert [ran for ran in result.ran_steps() if ran[0] != "guard"] == [], case_id
        assert result.conclusion == "success", case_id
        return

    assert due == "true", case_id
    if outcome == "New feed and page published":
        assert build_ok == "Yes"
        assert side_effects == "Working memory saved separately"
        result = simulate(workflow, event=event, job_outputs={"guard": {"due": due}})
        refresh = result.jobs["refresh"]
        assert refresh.status == "success", case_id
        # INV-06, AC-18, FR-01, FR-04: the save and the publish now run in their own jobs.
        assert result.jobs["publish"].steps["deploy"] == "success", case_id
        assert result.jobs["save"].steps["save-memory"] == "success", case_id
        assert result.conclusion == "success", case_id
        return

    assert outcome == "Last published feed stays"
    assert build_ok == "No"
    assert side_effects == "Refresh recorded as failed"
    for failing_step in BUILD_STEPS:
        result = simulate(
            workflow, event=event, job_outputs={"guard": {"due": due}}, failing_steps=[failing_step]
        )
        refresh = result.jobs["refresh"]
        assert refresh.steps[failing_step] == "failure", (case_id, failing_step)
        for job, later in (("publish", "upload"), ("publish", "deploy"), ("save", "save-memory")):
            assert result.step_status(job, later) == "skipped", (case_id, failing_step, later)
        assert refresh.status == "failure", (case_id, failing_step)
        assert result.conclusion == "failure", (case_id, failing_step)
