"""Test scaffolding the SLICE-032 tests share: the check-state runner, artifact builders and sign-in header.

Everything here is offline (ADR-0004). The working-memory state file helpers (`write_state` and its
constants) stay in `test_slice004_state_branch.py`, and the stand-in code host starter is
`git_host_stand_in.serve_origin_of`.
"""

from __future__ import annotations

import base64
import contextlib
import io
from pathlib import Path
from typing import NamedTuple

from feed_engine.cli import main


class CheckRun(NamedTuple):
    """What `feed-engine check-state` left behind: its exit code, stdout and stderr."""

    code: int
    stdout: str
    stderr: str


def run_check_state(artifact: Path, out: Path, schema: Path) -> CheckRun:
    """Call `feed-engine check-state` on `artifact` through `main`, keeping its output."""
    stdout, stderr = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = main(["check-state", "--artifact", str(artifact), "--schema", str(schema), "--out", str(out)])
    return CheckRun(code, stdout.getvalue(), stderr.getvalue())


def put_memory(artifact: Path, content: bytes) -> Path:
    """Write `content` as the `items.json` in the folder `artifact` (made if missing); return the file."""
    artifact.mkdir(parents=True, exist_ok=True)
    path = artifact / "items.json"
    path.write_bytes(content)
    return path


def put_memory_with_hook(artifact: Path, content: bytes) -> None:
    """The artifact of AC-05: the state file and a second file, `hooks/pre-push`."""
    put_memory(artifact, content)
    (artifact / "hooks").mkdir()
    (artifact / "hooks" / "pre-push").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")


def sign_in_header(token: str) -> str:
    """The `Authorization` header the refresh scripts send for `token`: Basic, user `x-access-token`."""
    return "Basic " + base64.b64encode(f"x-access-token:{token}".encode()).decode()
