"""The refresh job's checkout keeps no push credentials; only the saving step is given the job token.

SLICE-030 (FR-02, INV-02, ADR-0005): the steps that build the feed and the page run feed and dependency
code, so they must not find the job token in `.git/config`. The step that saves the working memory gets the
token through a named setting (never inside the shell command) and `refresh-git.sh` sends it with its push.
"""

from __future__ import annotations

import base64
import stat
import time
from pathlib import Path

import pytest

from git_sandbox import Sandbox, make_sandbox
from refresh_workflow import load_workflow, step_key
from test_slice004_scenarios import steps_of

TOKEN_SETTING = "GIT_PUSH_TOKEN"  # noqa: S105
TOKEN_VALUE = "${{ github.token }}"  # noqa: S105
FAKE_TOKEN = "sample-" + "job-" + "token"  # built at run time; grants nothing
EXTRA_HEADER_KEY = "http.https://github.com/.extraheader"
QUIET_FOR_SIXTY_DAYS = str(int(time.time()) + 60 * 86400)


def test_inv02_the_refresh_checkout_keeps_no_credentials_in_the_checked_out_repository() -> None:
    """FR-02, INV-02: the refresh job's checkout sets `persist-credentials: false`."""
    steps = steps_of(load_workflow("refresh.yml"), "refresh")
    checkout = next(s for s in steps.values() if str(s.get("uses", "")).startswith("actions/checkout"))

    assert checkout["with"] == {"persist-credentials": False}


def test_inv02_only_the_saving_step_of_the_refresh_job_is_given_the_job_token() -> None:
    """FR-02, INV-02: `save-memory` reads the token from its `env`; no other step or level has it."""
    workflow = load_workflow("refresh.yml")
    job = workflow["jobs"]["refresh"]
    assert "github.token" not in str(workflow.get("env", {}))
    assert "github.token" not in str(job.get("env", {}))

    holders = [step_key(step) for step in job["steps"] if "github.token" in str(step.get("env", {}))]

    assert holders == ["save-memory"]
    save = steps_of(workflow, "refresh")["save-memory"]
    assert save["env"] == {TOKEN_SETTING: TOKEN_VALUE}
    assert "${{" not in save["run"]


def with_recording_hook(sandbox: Sandbox) -> Path:
    """Install a pre-push hook that records the git setting the push was given through its environment."""
    record = sandbox.root / "push-settings.txt"
    hook = sandbox.work / ".git" / "hooks" / "pre-push"
    hook.write_text(
        '#!/bin/sh\nprintf \'%s\\n%s\\n\' "$GIT_CONFIG_KEY_0" "$GIT_CONFIG_VALUE_0" >"$PUSH_SETTINGS_FILE"\n',
        encoding="utf-8",
    )
    hook.chmod(hook.stat().st_mode | stat.S_IXUSR)
    return record


def script_arguments(sandbox: Sandbox, command: str) -> list[str]:
    """The arguments that make the script push: save a state file, or keep a project that went quiet alive."""
    if command == "keepalive":
        return ["keepalive", "main"]
    state = sandbox.work / "state" / "items.json"
    state.parent.mkdir(parents=True, exist_ok=True)
    state.write_text('{"version": 1, "items": {}}\n', encoding="utf-8")
    return [command]


def push_settings(tmp_path: Path, command: str, extra_env: dict[str, str]) -> tuple[list[str], str]:
    """Run `command` in a sandbox with the recording hook; return the setting the push carried and stderr."""
    sandbox = make_sandbox(tmp_path)
    record = with_recording_hook(sandbox)
    env = {"PUSH_SETTINGS_FILE": str(record), "REFRESH_NOW": QUIET_FOR_SIXTY_DAYS, **extra_env}

    result = sandbox.run_script(*script_arguments(sandbox, command), env=env)

    assert result.returncode == 0, result.stderr
    return record.read_text(encoding="utf-8").splitlines(), result.stdout + result.stderr


@pytest.mark.parametrize("command", ["save-state", "keepalive"])
def test_inv02_the_script_sends_the_job_token_with_its_push(tmp_path: Path, command: str) -> None:
    """INV-02, ADR-0005: with the token setting present, the push carries it as git's basic-auth header."""
    carried, output = push_settings(tmp_path, command, {TOKEN_SETTING: FAKE_TOKEN})

    expected = "AUTHORIZATION: basic " + base64.b64encode(f"x-access-token:{FAKE_TOKEN}".encode()).decode()
    assert carried == [EXTRA_HEADER_KEY, expected]
    assert FAKE_TOKEN not in output


@pytest.mark.parametrize("command", ["save-state", "keepalive"])
def test_inv02_the_script_pushes_without_a_header_when_no_token_setting_is_present(
    tmp_path: Path, command: str
) -> None:
    """INV-02: with no token setting the push is the plain one, as for a checkout that kept credentials."""
    carried, _ = push_settings(tmp_path, command, {})

    assert carried == ["", ""]
