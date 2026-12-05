"""The decision matrix of SLICE-030: all 64 cases, replayed against the real workflow files (ADR-0004).

Refresh rows (R1 to R4) replay `refresh.yml` with the simulator in `refresh_workflow.py`; check rows (R5 to
R7) run `check_workflow` over copies of the real workflow texts. The rows are copied from
`decision_matrix.cases` in the slice spec: case ID, the six conditions, the expected outcome and the side
effects. Nothing here needs GitHub or a secret.
"""

from __future__ import annotations

import pytest

from refresh_workflow import (
    SHELL_VALUE,
    UV_REFERENCE,
    WORKFLOWS_DIR,
    check_workflow,
    keepalive_run,
    load_workflow,
    simulate,
    workflow_files,
)

UNFIXED = (
    "refresh.yml: step Set up uv uses astral-sh/setup-uv@v5 without a full commit identifier and its tag"
)
SHELL = "refresh.yml: step keepalive puts a workflow value inside its shell command"

R1_OUTCOME = "Last published feed stays; working memory not saved"
R1_EFFECTS = "Refresh recorded as failed"
R2_OUTCOME = "Last published feed stays; nothing uploaded or published"
R2_EFFECTS = "Refresh recorded as failed"
R3_OUTCOME = "Last published feed stays"
R3_EFFECTS = "Working memory saved separately; refresh recorded as failed"
R4_OUTCOME = "New feed and page published"
R4_EFFECTS = "Working memory saved separately before publishing"
R5_OUTCOME = (
    'Checks fail with "<file>: step <step> uses <action> without a full commit identifier and its tag"'
)
R5_EFFECTS = "None"
R6_OUTCOME = 'Checks fail with "<file>: step <step> puts a workflow value inside its shell command"'
R6_EFFECTS = "None"
R7_OUTCOME = "Checks pass; No message shown"
R7_EFFECTS = "None"

CASES = [
    ("R1-1", "Refresh", "No", "Yes", "Yes", "Yes", "Yes", R1_OUTCOME, R1_EFFECTS),
    ("R1-2", "Refresh", "No", "Yes", "Yes", "Yes", "No", R1_OUTCOME, R1_EFFECTS),
    ("R1-3", "Refresh", "No", "Yes", "Yes", "No", "Yes", R1_OUTCOME, R1_EFFECTS),
    ("R1-4", "Refresh", "No", "Yes", "Yes", "No", "No", R1_OUTCOME, R1_EFFECTS),
    ("R1-5", "Refresh", "No", "Yes", "No", "Yes", "Yes", R1_OUTCOME, R1_EFFECTS),
    ("R1-6", "Refresh", "No", "Yes", "No", "Yes", "No", R1_OUTCOME, R1_EFFECTS),
    ("R1-7", "Refresh", "No", "Yes", "No", "No", "Yes", R1_OUTCOME, R1_EFFECTS),
    ("R1-8", "Refresh", "No", "Yes", "No", "No", "No", R1_OUTCOME, R1_EFFECTS),
    ("R1-9", "Refresh", "No", "No", "Yes", "Yes", "Yes", R1_OUTCOME, R1_EFFECTS),
    ("R1-10", "Refresh", "No", "No", "Yes", "Yes", "No", R1_OUTCOME, R1_EFFECTS),
    ("R1-11", "Refresh", "No", "No", "Yes", "No", "Yes", R1_OUTCOME, R1_EFFECTS),
    ("R1-12", "Refresh", "No", "No", "Yes", "No", "No", R1_OUTCOME, R1_EFFECTS),
    ("R1-13", "Refresh", "No", "No", "No", "Yes", "Yes", R1_OUTCOME, R1_EFFECTS),
    ("R1-14", "Refresh", "No", "No", "No", "Yes", "No", R1_OUTCOME, R1_EFFECTS),
    ("R1-15", "Refresh", "No", "No", "No", "No", "Yes", R1_OUTCOME, R1_EFFECTS),
    ("R1-16", "Refresh", "No", "No", "No", "No", "No", R1_OUTCOME, R1_EFFECTS),
    ("R2-1", "Refresh", "Yes", "No", "Yes", "Yes", "Yes", R2_OUTCOME, R2_EFFECTS),
    ("R2-2", "Refresh", "Yes", "No", "Yes", "Yes", "No", R2_OUTCOME, R2_EFFECTS),
    ("R2-3", "Refresh", "Yes", "No", "Yes", "No", "Yes", R2_OUTCOME, R2_EFFECTS),
    ("R2-4", "Refresh", "Yes", "No", "Yes", "No", "No", R2_OUTCOME, R2_EFFECTS),
    ("R2-5", "Refresh", "Yes", "No", "No", "Yes", "Yes", R2_OUTCOME, R2_EFFECTS),
    ("R2-6", "Refresh", "Yes", "No", "No", "Yes", "No", R2_OUTCOME, R2_EFFECTS),
    ("R2-7", "Refresh", "Yes", "No", "No", "No", "Yes", R2_OUTCOME, R2_EFFECTS),
    ("R2-8", "Refresh", "Yes", "No", "No", "No", "No", R2_OUTCOME, R2_EFFECTS),
    ("R3-1", "Refresh", "Yes", "Yes", "No", "Yes", "Yes", R3_OUTCOME, R3_EFFECTS),
    ("R3-2", "Refresh", "Yes", "Yes", "No", "Yes", "No", R3_OUTCOME, R3_EFFECTS),
    ("R3-3", "Refresh", "Yes", "Yes", "No", "No", "Yes", R3_OUTCOME, R3_EFFECTS),
    ("R3-4", "Refresh", "Yes", "Yes", "No", "No", "No", R3_OUTCOME, R3_EFFECTS),
    ("R4-1", "Refresh", "Yes", "Yes", "Yes", "Yes", "Yes", R4_OUTCOME, R4_EFFECTS),
    ("R4-2", "Refresh", "Yes", "Yes", "Yes", "Yes", "No", R4_OUTCOME, R4_EFFECTS),
    ("R4-3", "Refresh", "Yes", "Yes", "Yes", "No", "Yes", R4_OUTCOME, R4_EFFECTS),
    ("R4-4", "Refresh", "Yes", "Yes", "Yes", "No", "No", R4_OUTCOME, R4_EFFECTS),
    ("R5-1", "Workflow check", "Yes", "Yes", "Yes", "No", "Yes", R5_OUTCOME, R5_EFFECTS),
    ("R5-2", "Workflow check", "Yes", "Yes", "Yes", "No", "No", R5_OUTCOME, R5_EFFECTS),
    ("R5-3", "Workflow check", "Yes", "Yes", "No", "No", "Yes", R5_OUTCOME, R5_EFFECTS),
    ("R5-4", "Workflow check", "Yes", "Yes", "No", "No", "No", R5_OUTCOME, R5_EFFECTS),
    ("R5-5", "Workflow check", "Yes", "No", "Yes", "No", "Yes", R5_OUTCOME, R5_EFFECTS),
    ("R5-6", "Workflow check", "Yes", "No", "Yes", "No", "No", R5_OUTCOME, R5_EFFECTS),
    ("R5-7", "Workflow check", "Yes", "No", "No", "No", "Yes", R5_OUTCOME, R5_EFFECTS),
    ("R5-8", "Workflow check", "Yes", "No", "No", "No", "No", R5_OUTCOME, R5_EFFECTS),
    ("R5-9", "Workflow check", "No", "Yes", "Yes", "No", "Yes", R5_OUTCOME, R5_EFFECTS),
    ("R5-10", "Workflow check", "No", "Yes", "Yes", "No", "No", R5_OUTCOME, R5_EFFECTS),
    ("R5-11", "Workflow check", "No", "Yes", "No", "No", "Yes", R5_OUTCOME, R5_EFFECTS),
    ("R5-12", "Workflow check", "No", "Yes", "No", "No", "No", R5_OUTCOME, R5_EFFECTS),
    ("R5-13", "Workflow check", "No", "No", "Yes", "No", "Yes", R5_OUTCOME, R5_EFFECTS),
    ("R5-14", "Workflow check", "No", "No", "Yes", "No", "No", R5_OUTCOME, R5_EFFECTS),
    ("R5-15", "Workflow check", "No", "No", "No", "No", "Yes", R5_OUTCOME, R5_EFFECTS),
    ("R5-16", "Workflow check", "No", "No", "No", "No", "No", R5_OUTCOME, R5_EFFECTS),
    ("R6-1", "Workflow check", "Yes", "Yes", "Yes", "Yes", "Yes", R6_OUTCOME, R6_EFFECTS),
    ("R6-2", "Workflow check", "Yes", "Yes", "No", "Yes", "Yes", R6_OUTCOME, R6_EFFECTS),
    ("R6-3", "Workflow check", "Yes", "No", "Yes", "Yes", "Yes", R6_OUTCOME, R6_EFFECTS),
    ("R6-4", "Workflow check", "Yes", "No", "No", "Yes", "Yes", R6_OUTCOME, R6_EFFECTS),
    ("R6-5", "Workflow check", "No", "Yes", "Yes", "Yes", "Yes", R6_OUTCOME, R6_EFFECTS),
    ("R6-6", "Workflow check", "No", "Yes", "No", "Yes", "Yes", R6_OUTCOME, R6_EFFECTS),
    ("R6-7", "Workflow check", "No", "No", "Yes", "Yes", "Yes", R6_OUTCOME, R6_EFFECTS),
    ("R6-8", "Workflow check", "No", "No", "No", "Yes", "Yes", R6_OUTCOME, R6_EFFECTS),
    ("R7-1", "Workflow check", "Yes", "Yes", "Yes", "Yes", "No", R7_OUTCOME, R7_EFFECTS),
    ("R7-2", "Workflow check", "Yes", "Yes", "No", "Yes", "No", R7_OUTCOME, R7_EFFECTS),
    ("R7-3", "Workflow check", "Yes", "No", "Yes", "Yes", "No", R7_OUTCOME, R7_EFFECTS),
    ("R7-4", "Workflow check", "Yes", "No", "No", "Yes", "No", R7_OUTCOME, R7_EFFECTS),
    ("R7-5", "Workflow check", "No", "Yes", "Yes", "Yes", "No", R7_OUTCOME, R7_EFFECTS),
    ("R7-6", "Workflow check", "No", "Yes", "No", "Yes", "No", R7_OUTCOME, R7_EFFECTS),
    ("R7-7", "Workflow check", "No", "No", "Yes", "Yes", "No", R7_OUTCOME, R7_EFFECTS),
    ("R7-8", "Workflow check", "No", "No", "No", "Yes", "No", R7_OUTCOME, R7_EFFECTS),
]

# What each refresh row fails in the replay: the build, the save, or the publish (one run per step named).
FAILING = {
    "R1": [["build-feed"], ["build-page"]],
    "R2": [["save-memory"]],
    "R3": [["upload"], ["deploy"]],
    "R4": [[]],
}


def refresh_text() -> str:
    return (WORKFLOWS_DIR / "refresh.yml").read_text(encoding="utf-8")


def with_unfixed_uv(text: str) -> str:
    return UV_REFERENCE.sub("astral-sh/setup-uv@v5", text)


def with_shell_value(text: str) -> str:
    return text.replace(keepalive_run(text).strip(), SHELL_VALUE)


def check_refresh_row(rule: str, outcome: str, effects: str) -> None:
    """INV-06, INV-03, AC-18: each step is read from its own job, through `step_status`."""
    workflow = load_workflow("refresh.yml")
    said = f"{outcome}; {effects}".lower()
    for failing in FAILING[rule]:
        run = simulate(
            workflow,
            event="schedule",
            job_outputs={"guard": {"due": "true"}},
            failing_steps=failing,
        )
        if "last published feed stays" in said:
            assert run.step_status("publish", "deploy") != "success", failing
        if "nothing uploaded or published" in said:
            assert run.step_status("publish", "upload") == "skipped", failing
            assert run.step_status("publish", "deploy") == "skipped", failing
        if "working memory not saved" in said:
            assert run.step_status("save", "save-memory") == "skipped", failing
        if "working memory saved separately" in said:
            assert run.step_status("save", "save-memory") == "success", failing
        if "before publishing" in said:
            ran = run.ran_steps()
            assert ran.index(("save", "save-memory")) < ran.index(("publish", "upload"))
        if "refresh recorded as failed" in said:
            assert run.conclusion == "failure", failing
        if outcome == "New feed and page published":
            assert run.conclusion == "success"
            assert run.step_status("publish", "deploy") == "success", failing


@pytest.mark.parametrize(
    ("case", "step", "build", "memory", "publish", "fixed", "shell", "outcome", "effects"), CASES
)
def test_the_decision_matrix(
    case: str,
    step: str,
    build: str,
    memory: str,
    publish: str,
    fixed: str,
    shell: str,
    outcome: str,
    effects: str,
) -> None:
    """INV-01, INV-02, INV-03, FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, FR-07: one case of the matrix."""
    rule = case.split("-")[0]
    if step == "Refresh":
        check_refresh_row(rule, outcome, effects)
        return

    text = refresh_text()
    if fixed == "No":
        text = with_unfixed_uv(text)
    if shell == "Yes":
        text = with_shell_value(text)
    messages = check_workflow("refresh.yml", text)

    if rule == "R5":
        assert messages[0].endswith("without a full commit identifier and its tag")
        assert UNFIXED in messages
        assert effects == "None"
    elif rule == "R6":
        assert messages == [SHELL]
    else:
        assert outcome == "Checks pass; No message shown"
        assert messages == []
        for path in workflow_files():
            assert check_workflow(path.name, path.read_text(encoding="utf-8")) == [], path.name
