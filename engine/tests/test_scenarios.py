"""Acceptance scenarios for SLICE-001, run through the `feed-engine refresh` command in sample-feeds mode."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from feed_engine.cli import main

FIXTURES = Path(__file__).resolve().parent / "fixtures"
NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)


def run_refresh_command(
    config: Path, samples: Path, out: Path, capsys: pytest.CaptureFixture[str]
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Run the command, expect exit 0, and return the written feed and the printed summary."""
    exit_code = main(
        [
            "refresh",
            "--config",
            str(config),
            "--sample-feeds",
            str(samples),
            "--out",
            str(out),
            "--now",
            NOW.isoformat(),
        ]
    )
    assert exit_code == 0
    summary: dict[str, Any] = json.loads(capsys.readouterr().out)
    feed: dict[str, Any] = json.loads(out.read_text(encoding="utf-8"))
    return feed, summary


def test_ac01_recent_items_from_two_sources_become_one_newest_first_feed(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-01: two sample sources of 3 recent entries each give 6 items, newest first, fully described."""
    feed, summary = run_refresh_command(
        FIXTURES / "sources.yaml", FIXTURES / "feeds", tmp_path / "feed.json", capsys
    )

    assert [item["title"] for item in feed["items"]] == [
        "Blog post one",
        "Sports story one",
        "Blog post two",
        "Sports story two",
        "Sports story three",
        "Blog post three",
    ]
    published = [item["published_at"] for item in feed["items"]]
    assert published == sorted(published, reverse=True)
    first, second = feed["items"][0], feed["items"][1]
    assert first["url"] == "https://example.com/blog/post-one"
    assert first["source"] == {"id": "example-blog", "name": "Example Blog"}
    assert first["topic"] == "ai"
    assert datetime.fromisoformat(first["published_at"]) == datetime(2026, 11, 24, 11, 0, tzinfo=UTC)
    assert first["summary"] == "The first blog teaser."
    assert second["source"] == {"id": "example-sports", "name": "Example Sports"}
    assert second["topic"] == "nfl"
    assert second["summary"] == "The first sports teaser."
    assert datetime.fromisoformat(feed["generated_at"]) == NOW
    assert feed["status"]["item_count"] == 6
    assert feed["status"]["source_count"] == 2
    assert feed["status"]["sources_failing"] == []
    assert (summary["item_count"], summary["source_count"], summary["sources_failing"]) == (6, 2, [])


def test_ac02_a_broken_source_does_not_stop_the_feed(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-02: the unreadable "Broken Feed" is listed as failing; the items of "Example Blog" are kept."""
    feed, summary = run_refresh_command(
        FIXTURES / "sources-with-broken.yaml", FIXTURES / "feeds", tmp_path / "feed.json", capsys
    )

    assert [item["title"] for item in feed["items"]] == ["Blog post one", "Blog post two", "Blog post three"]
    assert {item["source"]["id"] for item in feed["items"]} == {"example-blog"}
    (failing,) = feed["status"]["sources_failing"]
    assert failing["id"] == "broken-feed"
    assert failing["error"].strip()
    assert "\n" not in failing["error"]
    assert summary["sources_failing"] == ["broken-feed"]
