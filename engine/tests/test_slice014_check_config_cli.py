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
from test_slice014_decision_matrix import (
    MARK,
    NEW_INTERESTS,
    NINE,
    OLD_FEEDS,
    OLD_INTERESTS,
    OLD_NINE_TITLES,
    TEN_THIRTY,
    RssBuilder,
    good_pair_at,
    read_feed,
    read_state,
    refresh,
    snapshot,
    write_samples,
    write_settings,
)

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


DEPTH = 5000  # far past Python's recursion limit, and a few KB, well inside the 100000-byte bound
# Source lists that YAML reads but cannot build: each raises a plain ValueError or a RecursionError inside
# PyYAML, not a YAMLError. Each has a word the plain-English reason must carry.
UNBUILDABLE_SOURCE_LISTS = {
    "impossible-date": (BASE.replace("window_hours: 36", "window_hours: 2026-02-30"), "out of range"),
    "over-limit-integer": (BASE.replace("window_hours: 36", f"window_hours: {'9' * 4301}"), "digits"),
    "deeply-nested-lists": ("[" * DEPTH + "]" * DEPTH + "\n", "too deeply"),
    "deeply-nested-mappings": ("{a: " * DEPTH + "1" + "}" * DEPTH + "\n", "too deeply"),
}


@pytest.mark.parametrize("name", sorted(UNBUILDABLE_SOURCE_LISTS))
def test_fr01_a_source_list_yaml_cannot_build_is_one_plain_line_not_a_traceback(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], name: str
) -> None:
    """FR-01 (R2): an impossible date, an over-limit integer or deep nesting gives a line and exit 1."""
    text, reason = UNBUILDABLE_SOURCE_LISTS[name]
    feeds = settings_in(tmp_path, text)

    code = main(["check-config", "--config", str(feeds)])

    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    assert captured.err.endswith("\n")
    assert captured.err.count("\n") == 1
    assert captured.err.startswith(f"{feeds} line ")
    assert ": this is not valid YAML (" in captured.err
    assert reason in captured.err
    assert "Traceback" not in captured.err


@pytest.mark.parametrize("name", ["deeply-nested-lists", "deeply-nested-mappings"])
def test_fr02_a_deeply_nested_source_list_falls_back_to_the_last_good_settings(
    tmp_path: Path, rss: RssBuilder, capsys: pytest.CaptureFixture[str], name: str
) -> None:
    """FR-02, R2: a source list nested past the recursion limit is broken, so the refresh falls back."""
    write_samples(tmp_path, rss, "old-blog", OLD_NINE_TITLES)
    write_settings(tmp_path, OLD_FEEDS, OLD_INTERESTS)
    assert refresh(tmp_path, NINE) == 0
    write_settings(tmp_path, UNBUILDABLE_SOURCE_LISTS[name][0], NEW_INTERESTS)
    capsys.readouterr()

    code = refresh(tmp_path, TEN_THIRTY)

    captured = capsys.readouterr()
    assert code == 0
    assert captured.err == ""
    feed = read_feed(tmp_path)
    assert {item["source"]["id"] for item in feed["items"]} == {"old-blog"}
    assert feed["status"]["config_note"] == MARK
    assert read_state(tmp_path)["last_good_config"] == good_pair_at(NINE, OLD_FEEDS, OLD_INTERESTS)


@pytest.mark.parametrize("name", ["deeply-nested-lists", "deeply-nested-mappings"])
def test_fr02_a_deeply_nested_source_list_with_no_last_good_settings_is_refused_in_one_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], name: str
) -> None:
    """FR-02, R3: with no last good settings a deeply nested source list is refused and nothing is written."""
    write_settings(tmp_path, UNBUILDABLE_SOURCE_LISTS[name][0], NEW_INTERESTS)
    before = snapshot(tmp_path)

    code = refresh(tmp_path, TEN_THIRTY)

    captured = capsys.readouterr()
    assert code == 2
    assert captured.out == ""
    assert captured.err.startswith(f"The source list {tmp_path / 'feeds.yaml'} is not valid YAML: ")
    assert captured.err.count("\n") == 1
    assert snapshot(tmp_path) == before
