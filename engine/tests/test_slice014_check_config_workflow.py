"""A change to the source list or the interests file runs the check (SLICE-014, FR-01)."""

from __future__ import annotations

import shlex

import pytest

from feed_engine.cli import main
from refresh_workflow import (
    REPO_ROOT,
    WORKFLOWS_DIR,
    cache_restores,
    check_workflow,
    load_workflow,
    triggers,
    uses_lines,
)
from test_slice004_scenarios import secret_names
from test_slice030_scenarios import PINNED

NAME = "check-config.yml"
COMMAND = "uv run --frozen --project engine feed-engine check-config --config feeds.yaml"


def test_fr01_it_runs_on_push_and_pull_request_for_the_two_settings_files_only() -> None:
    """FR-01: the triggers are exactly push and pull_request, each limited to the two settings files."""
    found = triggers(load_workflow(NAME))

    assert set(found) == {"push", "pull_request"}
    assert "pull_request_target" not in found
    for event in ("push", "pull_request"):
        assert found[event]["paths"] == ["feeds.yaml", "interests.md"]


def test_fr01_it_only_reads_the_repository_and_uses_no_secret() -> None:
    """FR-01: the workflow holds read access to the contents and reads no stored key."""
    assert load_workflow(NAME)["permissions"] == {"contents": "read"}
    assert secret_names(NAME) == []


def test_fr01_the_merged_workflow_checks_hold_for_this_file() -> None:
    """FR-01: every action is pinned as the other workflows pin it, with no value inside a `run`."""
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


def test_fr01_one_step_runs_the_check_and_it_passes_on_the_projects_own_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """FR-01: exactly one step runs the check command, and its arguments pass on the repository's files."""
    steps = [step for job in load_workflow(NAME)["jobs"].values() for step in job["steps"]]
    commands = [step["run"] for step in steps if step.get("run") == COMMAND]
    assert commands == [COMMAND]

    monkeypatch.chdir(REPO_ROOT)
    assert main(shlex.split(COMMAND)[6:]) == 0
