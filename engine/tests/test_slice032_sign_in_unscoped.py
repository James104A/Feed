"""A sign-in header set for every address is refused like a scoped one (SLICE-032: R9, FR-11, INV-04)."""

from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta
from pathlib import Path

import pytest

from git_host_stand_in import GitHostStandIn
from git_sandbox import make_sandbox
from test_slice004_state_branch import FIRST_STATE, write_state
from test_slice032_sign_in import COMMANDS, NOW, assert_refused_before_any_request, run_with_token

UNSCOPED_KEYS = ["http.extraheader", "http.extraHeader", "HTTP.EXTRAHEADER"]


@pytest.mark.parametrize("key", UNSCOPED_KEYS)
@pytest.mark.parametrize("command", COMMANDS.values(), ids=COMMANDS.keys())
def test_a_checkout_with_an_unscoped_sign_in_header_is_refused_instead_of_sending_two(
    tmp_path: Path, git_host: Callable[..., GitHostStandIn], command: tuple[str, ...], key: str
) -> None:
    """R9, AC-10, FR-11, INV-03, INV-04: `http.extraheader`, in any letter case, is refused up front."""
    sandbox = make_sandbox(tmp_path, committed_at=NOW - timedelta(days=46))
    write_state(sandbox.work, FIRST_STATE)
    host = git_host(sandbox)
    sandbox.git("config", key, "AUTHORIZATION: basic abc")
    refs_before = sandbox.origin_refs()

    result = run_with_token(sandbox, command)

    assert_refused_before_any_request(result, sandbox, host, refs_before)
