"""The `feed-engine check-config` command and AC-01 (SLICE-014, FR-01, AC-01)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from feed_engine.cli import main
from feed_engine.config import load_config
from shared_scaffolding import CONTRACTS_DIR
from test_slice014_config_check import BASE, BOUND, BROKEN_SOURCE_LISTS, INTERESTS, settings_in

SCHEMA = json.loads(
    (CONTRACTS_DIR / "cli" / "feed-engine-check-config.schema.json").read_text(encoding="utf-8")
)
NO_LINK = (
    "settings: { window_hours: 36, max_items: 60 }\n"  # 1
    "topics:\n"  # 2
    "  - id: ai\n"  # 3
    "    label: AI\n"  # 4
    "    sources:\n"  # 5
    '      - { id: other-blog, url: "https://example.com/other.xml" }\n'  # 6
    "      - id: example-blog\n"  # 7
    "        prior: 0.1\n"  # 8
)


def test_fr01_a_valid_pair_exits_0_with_one_summary_line_and_nothing_on_stderr(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """FR-01: valid settings print one JSON line that matches the contract, and nothing on stderr."""
    feeds = settings_in(tmp_path)

    code = main(["check-config", "--config", str(feeds)])

    captured = capsys.readouterr()
    assert code == 0
    assert captured.err == ""
    assert captured.out.count("\n") == 1
    summary = json.loads(captured.out)
    assert not list(Draft202012Validator(SCHEMA).iter_errors(summary))
    assert summary == {
        "config": str(feeds),
        "interests": str(tmp_path / "interests.md"),
        "source_count": len(load_config(feeds).sources),
        "valid": True,
    }


def test_fr01_problems_exit_1_with_one_line_each_on_stderr_and_nothing_on_stdout(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """FR-01: each problem is one line on stderr, and stdout stays empty."""
    feeds = settings_in(tmp_path, BROKEN_SOURCE_LISTS["both-out-of-range"][0])

    code = main(["check-config", "--config", str(feeds)])

    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    assert captured.err == (
        f"{feeds} line 2: window_hours must be a whole number from 1 to 168, not 0\n"
        f"{feeds} line 3: max_items must be a whole number from 1 to 60, not 61\n"
    )


def test_ac01_a_source_with_no_link_is_named_with_its_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-01 (FR-01): the check fails and names source example-blog, whose entry starts on line 7."""
    settings_in(tmp_path, NO_LINK)
    monkeypatch.chdir(tmp_path)

    code = main(["check-config", "--config", "feeds.yaml"])

    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    assert captured.err == "feeds.yaml line 7: source example-blog is missing its link (url)\n"


def test_fr01_files_of_100001_bytes_are_reported_and_the_command_completes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """FR-01: a source list and an interests file of 100,001 bytes each give their two lines."""
    (tmp_path / "feeds.yaml").write_bytes(BASE.encode() + b"#" * (BOUND + 1 - len(BASE.encode())))
    (tmp_path / "interests.md").write_bytes(INTERESTS.encode() + b"a" * (BOUND + 1 - len(INTERESTS.encode())))
    monkeypatch.chdir(tmp_path)

    code = main(["check-config", "--config", "feeds.yaml"])

    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    assert captured.err == (
        "feeds.yaml: the source list is larger than 100000 bytes\n"
        "interests.md: the interests file is larger than 100000 bytes\n"
    )
