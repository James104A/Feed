"""The refresh guard: `is_due` and `feed-engine due` (SLICE-004: FR-01, FR-02, INV-01)."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from feed_engine.cli import main
from feed_engine.schedule import is_due

CONTRACTS_DIR = Path(__file__).resolve().parents[2] / "contracts"
DUE_SCHEMA = json.loads((CONTRACTS_DIR / "cli" / "feed-engine-due.schema.json").read_text(encoding="utf-8"))

# (event, UTC instant, expected, local time it stands for)
DECISIONS = [
    ("schedule", "2026-07-15T09:59:00+00:00", False, "05:59 EDT"),
    ("schedule", "2026-07-15T10:00:00+00:00", True, "06:00 EDT"),
    ("schedule", "2026-07-16T03:59:00+00:00", True, "23:59 EDT"),
    ("schedule", "2026-07-16T04:00:00+00:00", False, "00:00 EDT"),
    ("schedule", "2026-01-15T10:59:00+00:00", False, "05:59 EST"),
    ("schedule", "2026-01-15T11:00:00+00:00", True, "06:00 EST"),
    ("schedule", "2026-01-16T04:59:00+00:00", True, "23:59 EST"),
    ("schedule", "2026-01-16T05:00:00+00:00", False, "00:00 EST"),
    ("schedule", "2026-03-08T09:30:00+00:00", False, "05:30 EDT, spring forward day"),
    ("schedule", "2026-03-08T10:00:00+00:00", True, "06:00 EDT, spring forward day"),
    ("schedule", "2026-11-01T10:30:00+00:00", False, "05:30 EST, fall back day"),
    ("schedule", "2026-11-01T11:00:00+00:00", True, "06:00 EST, fall back day"),
    ("workflow_dispatch", "2026-11-24T06:00:00+00:00", True, "01:00 EST"),
    ("workflow_dispatch", "2026-11-24T07:00:00+00:00", True, "02:00 EST"),
    ("workflow_dispatch", "2026-11-24T14:00:00+00:00", True, "09:00 EST"),
]


@pytest.mark.parametrize(("event", "now", "expected", "local"), DECISIONS)
def test_is_due_follows_the_eastern_window(event: str, now: str, expected: bool, local: str) -> None:
    """FR-01, FR-02, INV-01: a schedule run is due from 06:00 to midnight Eastern; a hand run always is."""
    assert is_due(event, datetime.fromisoformat(now).astimezone(UTC)) is expected, local


def test_is_due_refuses_any_other_event() -> None:
    """FR-01, FR-02: only `schedule` and `workflow_dispatch` are events the guard knows."""
    with pytest.raises(ValueError, match="push"):
        is_due("push", datetime(2026, 7, 15, 12, 0, tzinfo=UTC))


def test_due_schema_is_a_valid_json_schema() -> None:
    """FR-01: the contract for the `due` summary is itself a valid schema."""
    Draft202012Validator.check_schema(DUE_SCHEMA)


@pytest.mark.parametrize(("event", "now", "expected", "local"), DECISIONS)
def test_due_command_prints_one_summary_and_writes_the_output_line(
    event: str,
    now: str,
    expected: bool,
    local: str,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """FR-01, FR-02, INV-01: `due` exits 0, prints one valid JSON line, and appends one output line."""
    output = tmp_path / "github-output"
    output.write_text("earlier=1\n", encoding="utf-8")

    code = main(["due", "--event", event, "--now", now, "--github-output", str(output)])

    captured = capsys.readouterr()
    assert code == 0, local
    assert captured.err == ""
    lines = captured.out.splitlines()
    assert len(lines) == 1
    summary = json.loads(lines[0])
    Draft202012Validator(DUE_SCHEMA, format_checker=FormatChecker()).validate(summary)
    assert summary["due"] is expected
    assert summary["event"] == event
    offset = "-05:00" if now.startswith(("2026-01", "2026-11")) else "-04:00"
    assert summary["eastern_time"].endswith(offset), local
    assert output.read_text(encoding="utf-8") == f"earlier=1\ndue={'true' if expected else 'false'}\n"


@pytest.mark.parametrize(
    ("argv", "reason"),
    [
        (["--event", "push", "--now", "2026-07-15T12:00:00+00:00"], "push"),
        (["--event", "schedule", "--now", "2026-07-15T12:00:00"], "offset"),
    ],
)
def test_due_command_refuses_bad_arguments(
    argv: list[str], reason: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """FR-01, FR-02: an unknown event or a time with no offset exits 2, says why once, and appends nothing."""
    output = tmp_path / "github-output"
    output.write_text("earlier=1\n", encoding="utf-8")

    code = main(["due", *argv, "--github-output", str(output)])

    captured = capsys.readouterr()
    assert code == 2
    assert captured.out == ""
    assert len(captured.err.splitlines()) == 1
    assert reason in captured.err
    assert output.read_text(encoding="utf-8") == "earlier=1\n"
