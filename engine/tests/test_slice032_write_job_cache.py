"""No job with write access restores a cache the untrusted build could have written (SLICE-032: INV-02).

The refresh job runs the untrusted feed build and `npm ci`; on the same branch it can write cache entries.
A job with `contents: write` that restored such an entry could run its content before the save step.
"""

from __future__ import annotations

import copy
from typing import Any

import pytest

from refresh_workflow import cache_restores, load_workflow, step_key

UV_STEP = "Set up uv"


def save_job(workflow: dict[str, Any]) -> dict[str, Any]:
    job: dict[str, Any] = workflow["jobs"]["save"]
    return job


def uv_step(workflow: dict[str, Any]) -> dict[str, Any]:
    step: dict[str, Any] = next(step for step in save_job(workflow)["steps"] if step_key(step) == UV_STEP)
    return step


def test_inv02_the_save_job_sets_up_uv_with_its_cache_switched_off_in_the_real_workflow() -> None:
    """INV-02: `setup-uv` in the save job says `enable-cache: false`, and no write job restores a cache."""
    workflow = load_workflow("refresh.yml")

    assert uv_step(workflow)["uses"].startswith("astral-sh/setup-uv@")
    assert uv_step(workflow).get("with", {}).get("enable-cache") is False
    assert cache_restores(workflow) == []


@pytest.mark.parametrize("setting", [None, True, "auto"], ids=["unset", "true", "auto"])
def test_inv02_a_save_job_whose_setup_uv_does_not_switch_its_cache_off_is_reported(
    setting: object,
) -> None:
    """INV-02: only an explicit `enable-cache: false` counts; unset, true and any other value are reported."""
    workflow = copy.deepcopy(load_workflow("refresh.yml"))
    settings = uv_step(workflow).setdefault("with", {})
    if setting is None:
        settings.pop("enable-cache", None)
    else:
        settings["enable-cache"] = setting

    assert cache_restores(workflow) == [f"save: step {UV_STEP} may restore an Actions cache"]


def test_inv02_a_cache_step_in_a_job_that_can_write_is_reported() -> None:
    """INV-02: an `actions/cache` step (or its restore form) in the save or keepalive job is reported."""
    workflow = copy.deepcopy(load_workflow("refresh.yml"))
    save_job(workflow)["steps"].append(
        {"name": "Restore", "uses": "actions/cache/restore@" + "0" * 40, "with": {"key": "k", "path": "p"}}
    )
    workflow["jobs"]["keepalive"]["steps"].append(
        {"name": "Cache", "uses": "actions/cache@" + "0" * 40, "with": {"key": "k", "path": "p"}}
    )

    assert cache_restores(workflow) == [
        "save: step Restore may restore an Actions cache",
        "keepalive: step Cache may restore an Actions cache",
    ]


def test_inv02_a_setup_action_with_a_cache_setting_in_a_write_job_is_reported() -> None:
    """INV-02: `cache:` on `actions/setup-python` in the save job restores a cache, so it is reported."""
    workflow = copy.deepcopy(load_workflow("refresh.yml"))
    python_step = next(step for step in save_job(workflow)["steps"] if step_key(step) == "Set up Python")
    python_step["with"]["cache"] = "pip"

    assert cache_restores(workflow) == ["save: step Set up Python may restore an Actions cache"]


def test_inv02_a_job_that_only_reads_may_use_a_cache() -> None:
    """INV-02: the guard and refresh jobs do not hold write access, so a cache there is not reported."""
    workflow = copy.deepcopy(load_workflow("refresh.yml"))
    for name in ("guard", "refresh"):
        workflow["jobs"][name]["steps"].append(
            {"name": "Cache", "uses": "actions/cache@" + "0" * 40, "with": {"key": "k", "path": "p"}}
        )

    assert cache_restores(workflow) == []
