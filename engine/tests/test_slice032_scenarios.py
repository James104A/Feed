"""Scenarios of SLICE-032: the write token never meets untrusted code, replayed without GitHub.

The workflow file is parsed and replayed by `refresh_workflow` (`load_workflow`, `simulate`); the guard
decision, the memory check and the git work come from the real engine commands and `refresh-git.sh` in a
throwaway sandbox (ADR-0004). Nothing here reaches the network.
"""

from __future__ import annotations

from refresh_workflow import load_workflow
from test_slice004_scenarios import steps_of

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
