"""The save job's check of the passed-on working memory (SLICE-032: FR-05, FR-06, FR-07, INV-05)."""

from __future__ import annotations

import json
import os
from collections.abc import Callable
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from feed_engine.cli import main

CONTRACTS_DIR = Path(__file__).resolve().parents[2] / "contracts"
STATE_SCHEMA = CONTRACTS_DIR / "data" / "engine-state.schema.json"
CHECK_SCHEMA = json.loads(
    (CONTRACTS_DIR / "cli" / "feed-engine-check-state.schema.json").read_text(encoding="utf-8")
)

LIMIT = 5_000_000
NOT_SINGLE = "The working memory to save must be the single file state/items.json; nothing was saved."
TOO_LARGE = "The working memory to save is larger than 5000000 bytes; nothing was saved."
MISMATCH = "The working memory to save does not match its contract; nothing was saved."
PREVIOUS = "the file that was here before"

Run = tuple[int, str, str]


@pytest.fixture
def artifact(tmp_path: Path) -> Path:
    """The folder the working memory is downloaded into (it does not exist until a test makes it)."""
    return tmp_path / "working-memory"


@pytest.fixture
def out(tmp_path: Path) -> Path:
    """Where a checked working memory is copied: under a folder that does not exist yet."""
    return tmp_path / "checkout" / "state" / "items.json"


@pytest.fixture
def run(artifact: Path, out: Path, capsys: pytest.CaptureFixture[str]) -> Callable[..., Run]:
    """Call `feed-engine check-state` through `main`; return the exit code, stdout and stderr."""

    def call(schema: Path = STATE_SCHEMA) -> Run:
        capsys.readouterr()
        code = main(["check-state", "--artifact", str(artifact), "--schema", str(schema), "--out", str(out)])
        captured = capsys.readouterr()
        return code, captured.out, captured.err

    return call


def _put_memory(artifact: Path, content: bytes) -> Path:
    artifact.mkdir(parents=True, exist_ok=True)
    path = artifact / "items.json"
    path.write_bytes(content)
    return path


def _refused(result: Run, message: str, out: Path) -> None:
    code, stdout, stderr = result
    assert code == 1
    assert stdout == ""
    assert stderr == message + "\n"
    assert out.read_text(encoding="utf-8") == PREVIOUS


def test_the_contract_file_is_a_valid_json_schema() -> None:
    """FR-05, FR-06, FR-07: the new contract is a valid draft 2020-12 JSON Schema."""
    Draft202012Validator.check_schema(CHECK_SCHEMA)


def test_the_engine_state_fixture_matches_its_contract(engine_state: bytes) -> None:
    """FR-07: the fixture's bytes are a working memory that matches the engine state contract."""
    schema = json.loads(STATE_SCHEMA.read_text(encoding="utf-8"))
    assert list(Draft202012Validator(schema).iter_errors(json.loads(engine_state))) == []


def test_a_folder_holding_only_the_state_file_is_checked_and_copied(
    artifact: Path, out: Path, engine_state: bytes, run: Callable[..., Run]
) -> None:
    """FR-05, FR-06, FR-07, INV-05: a valid single file passes and is copied byte for byte."""
    _put_memory(artifact, engine_state)
    code, stdout, stderr = run()
    assert code == 0
    assert stderr == ""
    assert len(stdout.splitlines()) == 1
    summary = json.loads(stdout)
    assert list(Draft202012Validator(CHECK_SCHEMA).iter_errors(summary)) == []
    assert summary == {"path": str(out), "bytes": len(engine_state)}
    assert out.read_bytes() == engine_state


def _missing_folder(artifact: Path, state: bytes) -> None:
    assert not artifact.exists()


def _empty_folder(artifact: Path, state: bytes) -> None:
    artifact.mkdir()


def _with_hook(artifact: Path, state: bytes) -> None:
    _put_memory(artifact, state)
    (artifact / "hooks").mkdir()
    (artifact / "hooks" / "pre-push").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")


def _with_notes(artifact: Path, state: bytes) -> None:
    _put_memory(artifact, state)
    (artifact / "notes.txt").write_text("notes", encoding="utf-8")


def _with_a_thousand_files(artifact: Path, state: bytes) -> None:
    _put_memory(artifact, state)
    for number in range(1000):
        (artifact / f"other-{number}.txt").write_text("x", encoding="utf-8")


def _only_nested_state_file(artifact: Path, state: bytes) -> None:
    (artifact / "state").mkdir(parents=True)
    (artifact / "state" / "items.json").write_bytes(state)


def _items_as_a_link(artifact: Path, state: bytes) -> None:
    artifact.mkdir()
    target = artifact.parent / "real-items.json"
    target.write_bytes(state)
    (artifact / "items.json").symlink_to(target)


def _items_as_a_folder(artifact: Path, state: bytes) -> None:
    (artifact / "items.json").mkdir(parents=True)


def _only_memory_json(artifact: Path, state: bytes) -> None:
    artifact.mkdir()
    (artifact / "memory.json").write_bytes(state)


NOT_SINGLE_CASES = {
    "missing folder": _missing_folder,
    "empty folder": _empty_folder,
    "items.json plus hooks/pre-push": _with_hook,
    "items.json plus notes.txt": _with_notes,
    "items.json plus 1000 other files": _with_a_thousand_files,
    "only state/items.json": _only_nested_state_file,
    "items.json as a link": _items_as_a_link,
    "items.json as a folder": _items_as_a_folder,
    "only memory.json": _only_memory_json,
}


@pytest.mark.parametrize("build", NOT_SINGLE_CASES.values(), ids=NOT_SINGLE_CASES.keys())
def test_anything_but_the_single_state_file_is_refused(
    build: Callable[[Path, bytes], None],
    artifact: Path,
    out: Path,
    engine_state: bytes,
    run: Callable[..., Run],
) -> None:
    """FR-05, INV-05, R2: no other shape of folder is saved, and the --out file is left as it was."""
    build(artifact, engine_state)
    out.parent.mkdir(parents=True)
    out.write_text(PREVIOUS, encoding="utf-8")
    _refused(run(), NOT_SINGLE, out)


def test_a_state_file_one_byte_over_the_limit_is_refused(
    artifact: Path, out: Path, engine_state: bytes, run: Callable[..., Run]
) -> None:
    """FR-06, INV-05, R3: 5,000,001 bytes is too large."""
    _put_memory(artifact, engine_state + b" " * (LIMIT + 1 - len(engine_state)))
    out.parent.mkdir(parents=True)
    out.write_text(PREVIOUS, encoding="utf-8")
    _refused(run(), TOO_LARGE, out)


def test_a_four_gib_sparse_state_file_is_refused_without_reading_it_all(
    artifact: Path, out: Path, run: Callable[..., Run]
) -> None:
    """FR-06, INV-05, R3: a file far over the limit is refused after reading at most the limit plus one."""
    path = _put_memory(artifact, b"")
    os.truncate(path, 4 * 1024**3)
    out.parent.mkdir(parents=True)
    out.write_text(PREVIOUS, encoding="utf-8")
    _refused(run(), TOO_LARGE, out)


def test_a_state_file_of_exactly_the_limit_is_accepted(
    artifact: Path, out: Path, engine_state: bytes, run: Callable[..., Run]
) -> None:
    """FR-06, INV-05: 5,000,000 bytes of valid JSON is not refused for its size."""
    padded = engine_state + b" " * (LIMIT - len(engine_state))
    assert len(padded) == LIMIT
    _put_memory(artifact, padded)
    code, stdout, stderr = run()
    assert code == 0
    assert stderr == ""
    assert json.loads(stdout) == {"path": str(out), "bytes": LIMIT}
    assert out.read_bytes() == padded


def _not_json(state: bytes) -> bytes:
    return b"this is not json"


def _not_utf8(state: bytes) -> bytes:
    return b"\xff\xfe\x00\x80 not utf-8"


def _without_budget(state: bytes) -> bytes:
    document = json.loads(state)
    del document["budget"]
    return json.dumps(document).encode("utf-8")


MISMATCH_CASES = {
    "not JSON": _not_json,
    "not UTF-8": _not_utf8,
    "no budget": _without_budget,
}


@pytest.mark.parametrize("damage", MISMATCH_CASES.values(), ids=MISMATCH_CASES.keys())
def test_a_state_file_that_breaks_its_contract_is_refused(
    damage: Callable[[bytes], bytes],
    artifact: Path,
    out: Path,
    engine_state: bytes,
    run: Callable[..., Run],
) -> None:
    """FR-07, INV-05, R4: not JSON, not UTF-8 or a missing budget does not match the contract."""
    _put_memory(artifact, damage(engine_state))
    out.parent.mkdir(parents=True)
    out.write_text(PREVIOUS, encoding="utf-8")
    _refused(run(), MISMATCH, out)


def test_an_extra_file_beside_an_oversized_state_file_gives_the_single_file_message(
    artifact: Path, out: Path, run: Callable[..., Run]
) -> None:
    """FR-05, FR-06, R2: the single-file check comes before the size check."""
    _put_memory(artifact, b" " * (LIMIT + 1))
    (artifact / "notes.txt").write_text("notes", encoding="utf-8")
    out.parent.mkdir(parents=True)
    out.write_text(PREVIOUS, encoding="utf-8")
    _refused(run(), NOT_SINGLE, out)


def test_an_oversized_file_that_is_not_json_gives_the_size_message(
    artifact: Path, out: Path, run: Callable[..., Run]
) -> None:
    """FR-06, FR-07, R3: the size check comes before the contract check."""
    _put_memory(artifact, b"x" * (LIMIT + 1))
    out.parent.mkdir(parents=True)
    out.write_text(PREVIOUS, encoding="utf-8")
    _refused(run(), TOO_LARGE, out)


def test_a_missing_state_contract_stops_the_check_with_exit_2(
    artifact: Path, out: Path, tmp_path: Path, engine_state: bytes, run: Callable[..., Run]
) -> None:
    """FR-07, INV-05: nothing is checked when the engine state contract cannot be read."""
    _put_memory(artifact, engine_state)
    code, stdout, stderr = run(schema=tmp_path / "no-such-contract.json")
    assert code == 2
    assert stdout == ""
    assert len(stderr.splitlines()) == 1
    assert not out.exists()
    assert not out.parent.exists()


def test_a_state_contract_that_is_not_json_stops_the_check_with_exit_2(
    artifact: Path, out: Path, tmp_path: Path, engine_state: bytes, run: Callable[..., Run]
) -> None:
    """FR-07, INV-05: nothing is checked when the engine state contract is not JSON."""
    _put_memory(artifact, engine_state)
    broken = tmp_path / "broken-contract.json"
    broken.write_text("{not json", encoding="utf-8")
    code, stdout, stderr = run(schema=broken)
    assert code == 2
    assert stdout == ""
    assert len(stderr.splitlines()) == 1
    assert not out.exists()
    assert not out.parent.exists()
