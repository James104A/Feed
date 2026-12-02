"""Keepalive: `refresh-git.sh keepalive` keeps the schedule switched on (SLICE-004: FR-05)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from git_sandbox import Sandbox, make_sandbox

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
HEARTBEAT = ".github/heartbeat"


def quiet_sandbox(tmp_path: Path, age: timedelta) -> Sandbox:
    """A sandbox whose only commit on `main` is `age` older than NOW."""
    return make_sandbox(tmp_path, committed_at=NOW - age)


def keepalive(sandbox: Sandbox) -> tuple[int, str]:
    result = sandbox.run_script("keepalive", "main", env={"REFRESH_NOW": str(int(NOW.timestamp()))})
    assert result.stderr == ""
    return result.returncode, result.stdout


@pytest.mark.parametrize(("age", "days"), [(timedelta(days=46), 46), (timedelta(days=45), 45)])
def test_a_quiet_repository_gains_one_heartbeat_commit(tmp_path: Path, age: timedelta, days: int) -> None:
    """FR-05: at 45 or more quiet days `main` gains one commit that only touches a one-line heartbeat file."""
    sandbox = quiet_sandbox(tmp_path, age)
    tip_before = sandbox.origin_rev("refs/heads/main")

    code, out = keepalive(sandbox)

    assert code == 0
    assert sandbox.origin_commit_count("refs/heads/main") == 2
    assert sandbox.origin_parents("refs/heads/main") == [tip_before]
    assert sandbox.origin_changed_files("refs/heads/main") == [HEARTBEAT]
    heartbeat = sandbox.origin_bytes("refs/heads/main", HEARTBEAT)
    assert len(heartbeat.decode("utf-8").splitlines()) == 1
    assert heartbeat.endswith(b"\n")
    assert sandbox.origin_author("refs/heads/main") == "github-actions[bot]|github-actions[bot]"
    lines = out.splitlines()
    assert len(lines) == 1
    assert "not needed" not in lines[0]
    assert "needed" in lines[0]
    assert str(days) in lines[0]


def test_a_repository_active_within_45_days_is_left_alone(tmp_path: Path) -> None:
    """FR-05: at 44 days 23 hours quiet no commit is made and no heartbeat file is created."""
    sandbox = quiet_sandbox(tmp_path, timedelta(days=44, hours=23))
    refs_before = sandbox.origin_refs()

    code, out = keepalive(sandbox)

    assert code == 0
    assert sandbox.origin_refs() == refs_before
    assert not (sandbox.work / HEARTBEAT).exists()
    lines = out.splitlines()
    assert len(lines) == 1
    assert "not needed" in lines[0]
    assert "44" in lines[0]


def test_keepalive_never_touches_the_data_branch(tmp_path: Path) -> None:
    """FR-05: the working memory on `data` is not part of a keepalive."""
    sandbox = quiet_sandbox(tmp_path, timedelta(days=46))
    state = sandbox.work / "state" / "items.json"
    state.parent.mkdir()
    state.write_text('{"version": 1}\n', encoding="utf-8")
    assert sandbox.run_script("save-state").returncode == 0
    data_before = sandbox.origin_rev("refs/heads/data")
    assert data_before is not None

    code, _ = keepalive(sandbox)

    assert code == 0
    assert sandbox.origin_rev("refs/heads/data") == data_before
    assert sandbox.origin_commit_count("refs/heads/main") == 2
