"""The `feed-engine refresh` command line (FR-02, FR-08)."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from feed_engine.cli import main

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
CLI_SCHEMA = Path(__file__).resolve().parents[2] / "contracts" / "cli" / "feed-engine-refresh.schema.json"

SOURCE_LIST = """\
settings: { window_hours: 36, max_items: 60 }
topics:
  - id: ai
    label: AI
    sources:
      - { id: example-blog, url: "https://example.com/blog.xml" }
      - { id: no-sample, url: "https://example.com/none.xml" }
"""


@pytest.fixture
def workspace(tmp_path: Path, rss: Callable[..., bytes]) -> Path:
    """A source list and a sample-feeds folder holding one saved sample (none for `no-sample`)."""
    (tmp_path / "feeds.yaml").write_text(SOURCE_LIST, encoding="utf-8")
    samples = tmp_path / "samples"
    samples.mkdir()
    entry = {
        "title": "Blog one",
        "link": "https://example.com/blog-one",
        "published": NOW - timedelta(hours=3),
        "description": "A teaser.",
    }
    (samples / "example-blog.xml").write_bytes(rss("Example Blog", [entry]))
    return tmp_path


def refresh_args(workspace: Path, *extra: str) -> list[str]:
    return [
        "refresh",
        "--config",
        str(workspace / "feeds.yaml"),
        "--sample-feeds",
        str(workspace / "samples"),
        "--out",
        str(workspace / "out" / "feed.json"),
        "--now",
        NOW.isoformat(),
        *extra,
    ]


def test_fr02_a_refresh_exits_0_writes_the_file_and_prints_one_summary_line(
    workspace: Path,
    capsys: pytest.CaptureFixture[str],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """FR-02, FR-08: exit 0, the feed file is written, and one JSON line matches the CLI contract."""
    assert main(refresh_args(workspace)) == 0

    out = workspace / "out" / "feed.json"
    feed = json.loads(out.read_text(encoding="utf-8"))
    assert_valid_feed(feed)
    assert [item["title"] for item in feed["items"]] == ["Blog one"]

    stdout_lines = capsys.readouterr().out.splitlines()
    assert len(stdout_lines) == 1
    summary: dict[str, Any] = json.loads(stdout_lines[0])
    schema = json.loads(CLI_SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(summary)
    assert summary == {
        "path": str(out),
        "generated_at": feed["generated_at"],
        "item_count": 1,
        "source_count": 2,
        "sources_failing": ["no-sample"],
    }


def test_fr02_without_arguments_the_defaults_are_feeds_yaml_and_site_data_feed_json(
    workspace: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """FR-02: --config defaults to feeds.yaml and --out to site/data/feed.json."""
    monkeypatch.chdir(workspace)

    assert main(["refresh", "--sample-feeds", str(workspace / "samples"), "--now", NOW.isoformat()]) == 0

    assert (workspace / "site" / "data" / "feed.json").is_file()
    assert json.loads(capsys.readouterr().out)["path"] == str(Path("site") / "data" / "feed.json")


def assert_refused(
    workspace: Path, code: int, capsys: pytest.CaptureFixture[str], *, reason_needed: bool = True
) -> None:
    captured = capsys.readouterr()
    assert code == 2
    assert captured.out == ""
    assert len(captured.err.splitlines()) == 1
    assert bool(captured.err.strip()) is reason_needed
    assert not (workspace / "out").exists()


def test_fr08_a_missing_source_list_exits_2_and_writes_nothing(
    workspace: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Precondition: the source list must exist."""
    (workspace / "feeds.yaml").unlink()

    assert_refused(workspace, main(refresh_args(workspace)), capsys)


def test_fr08_a_source_list_with_no_sources_exits_2_and_writes_nothing(
    workspace: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Precondition: the source list must name at least one source."""
    (workspace / "feeds.yaml").write_text(
        "settings: { window_hours: 36, max_items: 60 }\ntopics: []\n", encoding="utf-8"
    )

    assert_refused(workspace, main(refresh_args(workspace)), capsys)


@pytest.mark.parametrize("bad_now", ["not-a-date", "2026-11-24T12:00:00"], ids=["not-a-date", "no-offset"])
def test_fr08_a_bad_now_exits_2_and_writes_nothing(
    workspace: Path, bad_now: str, capsys: pytest.CaptureFixture[str]
) -> None:
    """--now must be an ISO 8601 date-time with an offset."""
    args = refresh_args(workspace)
    args[args.index("--now") + 1] = bad_now

    assert_refused(workspace, main(args), capsys)
