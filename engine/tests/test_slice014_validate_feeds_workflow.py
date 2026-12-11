"""The weekly and on-demand link check workflow (SLICE-014, FR-04)."""

from __future__ import annotations

import re

from refresh_workflow import (
    WORKFLOWS_DIR,
    cache_restores,
    check_workflow,
    load_workflow,
    triggers,
    uses_lines,
)
from test_slice004_scenarios import secret_names
from test_slice030_scenarios import PINNED, SIGN_IN_KEYS

NAME = "validate-feeds.yml"
COMMAND = (
    "uv run --frozen --project engine feed-engine check-links --config feeds.yaml"
    ' --summary "$GITHUB_STEP_SUMMARY"'
)


def test_fr04_it_runs_every_week_and_when_the_reader_starts_it() -> None:
    """FR-04: the triggers are exactly one weekly schedule and workflow_dispatch."""
    found = triggers(load_workflow(NAME))

    assert set(found) == {"schedule", "workflow_dispatch"}
    (entry,) = found["schedule"]
    fields = entry["cron"].split()
    assert len(fields) == 5
    assert re.fullmatch(r"[0-6]", fields[4])
    assert fields[2] == "*"
    assert fields[3] == "*"


def test_fr04_it_only_reads_the_repository_and_holds_no_sign_in_key() -> None:
    """FR-04: read-only contents, no secret, no sign-in key in any step's env, and a job time limit."""
    workflow = load_workflow(NAME)

    assert workflow["permissions"] == {"contents": "read"}
    assert secret_names(NAME) == []
    steps = [step for job in workflow["jobs"].values() for step in job["steps"]]
    assert not any(key in str(step.get("env", {})) for step in steps for key in SIGN_IN_KEYS)
    assert all(job["timeout-minutes"] <= 60 for job in workflow["jobs"].values())


def test_fr04_the_merged_workflow_checks_hold_for_this_file() -> None:
    """FR-04: every action is pinned as the other workflows pin it, with no value inside a `run`."""
    text = (WORKFLOWS_DIR / NAME).read_text(encoding="utf-8")

    assert check_workflow(NAME, text) == []
    assert cache_restores(load_workflow(NAME)) == []
    lines = uses_lines(text)
    assert lines
    for step, line in lines:
        action, _, commit = step["uses"].partition("@")
        tag, expected = PINNED[action]
        assert commit == expected
        assert line.rstrip().endswith(f"# {tag}")


def test_fr04_one_step_runs_the_link_check_with_no_sample_feeds() -> None:
    """FR-04: exactly one step runs the check command, writing its report to the job summary."""
    steps = [step for job in load_workflow(NAME)["jobs"].values() for step in job["steps"]]

    assert [step["run"] for step in steps if step.get("run") == COMMAND] == [COMMAND]
    assert "--sample-feeds" not in COMMAND
    assert not any("--sample-feeds" in str(step.get("run", "")) for step in steps)
