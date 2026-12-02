"""Working memory on the `data` branch: `load-state` and `save-state` (SLICE-004: FR-04, INV-03)."""

from __future__ import annotations

from pathlib import Path

from git_sandbox import Sandbox, make_sandbox

STATE_PATH = "state/items.json"
FIRST_STATE = b'{"version": 1, "items": {"a": 1}}\n'
SECOND_STATE = b'{"version": 1, "items": {"a": 1, "b": 2}}\n'


def write_state(folder: Path, content: bytes) -> None:
    target = folder / STATE_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)


def saved_once(tmp_path: Path) -> Sandbox:
    sandbox = make_sandbox(tmp_path)
    write_state(sandbox.work, FIRST_STATE)
    assert sandbox.run_script("save-state").returncode == 0
    return sandbox


def test_the_first_save_creates_the_data_branch_with_one_file(tmp_path: Path) -> None:
    """FR-04: with no `data` branch, `save-state` makes a parentless commit holding only the state file."""
    sandbox = make_sandbox(tmp_path)
    write_state(sandbox.work, FIRST_STATE)

    result = sandbox.run_script("save-state")

    assert result.returncode == 0, result.stderr
    assert sandbox.origin_rev("refs/heads/data") is not None
    assert sandbox.origin_parents("refs/heads/data") == []
    assert sandbox.origin_files("refs/heads/data") == [STATE_PATH]
    assert sandbox.origin_bytes("refs/heads/data", STATE_PATH) == FIRST_STATE
    assert sandbox.origin_author("refs/heads/data") == "github-actions[bot]|github-actions[bot]"


def test_the_second_save_adds_one_commit_on_top_of_the_first(tmp_path: Path) -> None:
    """FR-04: a later `save-state` adds exactly one commit whose parent is the previous `data` tip."""
    sandbox = saved_once(tmp_path)
    first = sandbox.origin_rev("refs/heads/data")
    write_state(sandbox.work, SECOND_STATE)

    result = sandbox.run_script("save-state")

    assert result.returncode == 0, result.stderr
    second = sandbox.origin_rev("refs/heads/data")
    assert second is not None
    assert second != first
    assert sandbox.origin_parents("refs/heads/data") == [first]
    assert sandbox.origin_commit_count("refs/heads/data") == 2
    assert sandbox.origin_files("refs/heads/data") == [STATE_PATH]
    assert sandbox.origin_bytes("refs/heads/data", STATE_PATH) == SECOND_STATE


def test_saving_never_touches_the_main_history(tmp_path: Path) -> None:
    """INV-03: after two saves origin's `main` and the work checkout are unchanged."""
    sandbox = make_sandbox(tmp_path)
    main_before = sandbox.origin_rev("refs/heads/main")
    write_state(sandbox.work, FIRST_STATE)
    work_before = sandbox.work_snapshot()

    assert sandbox.run_script("save-state").returncode == 0
    write_state(sandbox.work, SECOND_STATE)
    work_before_second = sandbox.work_snapshot()
    assert sandbox.run_script("save-state").returncode == 0

    assert sandbox.origin_rev("refs/heads/main") == main_before
    assert sandbox.origin_commit_count("refs/heads/main") == 1
    assert sandbox.work_snapshot() == work_before_second
    assert work_before_second == work_before


def test_load_with_no_data_branch_does_nothing(tmp_path: Path) -> None:
    """FR-04: `load-state` in a fresh clone with no `data` branch exits 0 and creates no state file."""
    sandbox = make_sandbox(tmp_path)
    fresh = sandbox.clone("fresh")

    result = sandbox.run_script("load-state", cwd=fresh)

    assert result.returncode == 0, result.stderr
    assert not (fresh / STATE_PATH).exists()


def test_load_after_a_save_restores_the_state_file_byte_for_byte(tmp_path: Path) -> None:
    """FR-04: `load-state` in a fresh clone writes the saved `state/items.json` exactly."""
    sandbox = saved_once(tmp_path)
    write_state(sandbox.work, SECOND_STATE)
    assert sandbox.run_script("save-state").returncode == 0
    fresh = sandbox.clone("fresh")
    assert not (fresh / STATE_PATH).exists()

    result = sandbox.run_script("load-state", cwd=fresh)

    assert result.returncode == 0, result.stderr
    assert (fresh / STATE_PATH).read_bytes() == SECOND_STATE


def test_saving_with_no_state_file_fails_and_changes_no_ref(tmp_path: Path) -> None:
    """FR-04: `save-state` with no `state/items.json` exits non-zero and leaves every origin ref as it was."""
    sandbox = make_sandbox(tmp_path)
    refs_before = sandbox.origin_refs()

    result = sandbox.run_script("save-state")

    assert result.returncode != 0
    assert sandbox.origin_refs() == refs_before
    assert sandbox.origin_rev("refs/heads/data") is None


def test_an_unknown_subcommand_fails_with_one_line_on_stderr(tmp_path: Path) -> None:
    """FR-04: a subcommand the script does not know exits non-zero and says so on one line."""
    sandbox = make_sandbox(tmp_path)

    result = sandbox.run_script("frobnicate")

    assert result.returncode != 0
    assert len(result.stderr.splitlines()) == 1
    assert "frobnicate" in result.stderr
