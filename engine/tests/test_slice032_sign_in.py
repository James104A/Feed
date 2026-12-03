"""The sign-in the refresh scripts send and the hooks they never run (SLICE-032: FR-04 to FR-12, INV-04)."""

from __future__ import annotations

import base64
import subprocess
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from git_host_stand_in import GitHostStandIn
from git_sandbox import Sandbox, make_sandbox

NOW = datetime(2026, 12, 3, 12, 0, tzinfo=UTC)
TOKEN = "test-token-123"  # noqa: S105 (a made-up value for a stand-in host on this machine)
STATE_PATH = "state/items.json"
HEARTBEAT = ".github/heartbeat"
SEEDED = b'{"version": 1, "items": {"a": 1}}\n'
CHANGED = b'{"version": 1, "items": {"a": 1, "b": 2}}\n'


def write_state(folder: Path, content: bytes) -> None:
    target = folder / STATE_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)


def test_each_fetch_and_push_sends_exactly_one_sign_in_made_with_the_steps_own_token(
    tmp_path: Path, git_host: Callable[..., GitHostStandIn]
) -> None:
    """AC-09, FR-04, FR-09, FR-10, INV-04: load, save and keepalive each sign in once with the token."""
    sandbox = make_sandbox(tmp_path, committed_at=NOW - timedelta(days=46))
    write_state(sandbox.work, SEEDED)
    assert sandbox.run_script("save-state").returncode == 0
    host = git_host(sandbox, require_sign_in=True)
    env = {"REFRESH_GIT_TOKEN": TOKEN, "REFRESH_NOW": str(int(NOW.timestamp()))}
    expected = "Basic " + base64.b64encode(f"x-access-token:{TOKEN}".encode()).decode()

    (sandbox.work / STATE_PATH).unlink()
    seen = len(host.requests)
    loaded = sandbox.run_script("load-state", env=env)
    assert loaded.returncode == 0, loaded.stderr
    assert (sandbox.work / STATE_PATH).read_bytes() == SEEDED
    assert len(host.requests) > seen

    write_state(sandbox.work, CHANGED)
    seen = len(host.requests)
    saved = sandbox.run_script("save-state", env=env)
    assert saved.returncode == 0, saved.stderr
    assert sandbox.origin_commit_count("refs/heads/data") == 2
    assert len(host.requests) > seen

    seen = len(host.requests)
    kept = sandbox.run_script("keepalive", "main", env=env)
    assert kept.returncode == 0, kept.stderr
    assert sandbox.origin_commit_count("refs/heads/main") == 2
    assert sandbox.origin_changed_files("refs/heads/main") == [HEARTBEAT]
    assert len(host.requests) > seen

    assert all(request.authorization == [expected] for request in host.requests)


EXISTING_SIGN_IN = (
    "refresh-git.sh: the checkout already holds a sign-in for origin; refusing to send a second one"
)
COMMANDS = {
    "load-state": ("load-state",),
    "save-state": ("save-state",),
    "keepalive": ("keepalive", "main"),
}


def run_with_token(sandbox: Sandbox, command: tuple[str, ...]) -> subprocess.CompletedProcess[str]:
    env = {"REFRESH_GIT_TOKEN": TOKEN, "REFRESH_NOW": str(int(NOW.timestamp()))}
    return sandbox.run_script(*command, env=env)


def assert_refused_before_any_request(
    result: subprocess.CompletedProcess[str], sandbox: Sandbox, host: GitHostStandIn, refs_before: str
) -> None:
    assert result.returncode != 0
    assert result.stderr == EXISTING_SIGN_IN + "\n"
    assert host.requests == []
    assert sandbox.origin_refs() == refs_before


@pytest.mark.parametrize("command", COMMANDS.values(), ids=COMMANDS.keys())
def test_a_checkout_that_holds_a_sign_in_header_is_refused_instead_of_sending_two(
    tmp_path: Path, git_host: Callable[..., GitHostStandIn], command: tuple[str, ...]
) -> None:
    """AC-10, FR-11, INV-03, INV-04: an `extraheader` in the checkout's own configuration is refused."""
    sandbox = make_sandbox(tmp_path, committed_at=NOW - timedelta(days=46))
    write_state(sandbox.work, SEEDED)
    host = git_host(sandbox)
    sandbox.git(
        "config", f"http.{host.url.removesuffix('origin.git')}.extraheader", "AUTHORIZATION: basic abc"
    )
    refs_before = sandbox.origin_refs()

    result = run_with_token(sandbox, command)

    assert_refused_before_any_request(result, sandbox, host, refs_before)


def test_an_origin_address_with_a_user_and_password_is_refused_instead_of_sending_two(
    tmp_path: Path, git_host: Callable[..., GitHostStandIn]
) -> None:
    """AC-10, FR-11, INV-03, INV-04: a user part in the address of `origin` is refused the same way."""
    sandbox = make_sandbox(tmp_path, committed_at=NOW - timedelta(days=46))
    write_state(sandbox.work, SEEDED)
    host = git_host(sandbox)
    user_part = "x" + ":" + "y"
    sandbox.git("remote", "set-url", "origin", host.url.replace("://", f"://{user_part}@"))
    refs_before = sandbox.origin_refs()

    result = run_with_token(sandbox, ("save-state",))

    assert_refused_before_any_request(result, sandbox, host, refs_before)


def test_with_no_token_the_scripts_send_no_sign_in_of_their_own(
    tmp_path: Path, git_host: Callable[..., GitHostStandIn]
) -> None:
    """AC-11, FR-12, INV-04: without `REFRESH_GIT_TOKEN` a save and a load send no `Authorization` header."""
    sandbox = make_sandbox(tmp_path)
    write_state(sandbox.work, SEEDED)
    host = git_host(sandbox)
    fresh = sandbox.clone("fresh-checkout")
    sandbox.git("remote", "set-url", "origin", host.url, cwd=fresh)

    saved = sandbox.run_script("save-state")
    loaded = sandbox.run_script("load-state", cwd=fresh)

    assert saved.returncode == 0, saved.stderr
    assert loaded.returncode == 0, loaded.stderr
    assert (fresh / STATE_PATH).read_bytes() == (sandbox.work / STATE_PATH).read_bytes()
    assert len(host.requests) > 0
    assert all(request.authorization == [] for request in host.requests)


def plant_hooks(folder: Path, markers: Path) -> list[Path]:
    """Write executable `pre-push` and `pre-commit` hooks in `folder`; each makes its own marker file."""
    folder.mkdir(parents=True, exist_ok=True)
    markers.mkdir(parents=True, exist_ok=True)
    planted = []
    for name in ("pre-push", "pre-commit"):
        marker = markers / name
        hook = folder / name
        hook.write_text(f"#!/bin/sh\ntouch '{marker}'\nexit 0\n", encoding="utf-8")
        hook.chmod(0o700)
        planted.append(marker)
    return planted


def test_a_hook_planted_in_the_checkout_never_runs(tmp_path: Path, engine_state: bytes) -> None:
    """AC-08, INV-07: hooks in `.git/hooks` run for neither a save nor a keepalive."""
    sandbox = make_sandbox(tmp_path, committed_at=NOW - timedelta(days=46))
    markers = plant_hooks(sandbox.work / ".git" / "hooks", tmp_path / "markers")
    write_state(sandbox.work, engine_state)

    assert_hooks_stay_quiet(sandbox, markers)


def test_a_hook_in_a_folder_named_by_core_hooks_path_never_runs(tmp_path: Path, engine_state: bytes) -> None:
    """AC-08, INV-07: hooks in the folder `core.hooksPath` names never run."""
    sandbox = make_sandbox(tmp_path, committed_at=NOW - timedelta(days=46))
    hooks = tmp_path / "planted-hooks"
    markers = plant_hooks(hooks, tmp_path / "markers")
    sandbox.git("config", "core.hooksPath", str(hooks))
    write_state(sandbox.work, engine_state)

    assert_hooks_stay_quiet(sandbox, markers)


def assert_hooks_stay_quiet(sandbox: Sandbox, markers: list[Path]) -> None:
    env = {"REFRESH_NOW": str(int(NOW.timestamp()))}

    saved = sandbox.run_script("save-state", env=env)
    kept = sandbox.run_script("keepalive", "main", env=env)

    assert saved.returncode == 0, saved.stderr
    assert kept.returncode == 0, kept.stderr
    assert sandbox.origin_files("refs/heads/data") == [STATE_PATH]
    assert sandbox.origin_commit_count("refs/heads/main") == 2
    assert [marker.exists() for marker in markers] == [False, False]
