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
