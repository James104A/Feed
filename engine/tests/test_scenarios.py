"""Acceptance scenarios for SLICE-001, run through the `feed-engine refresh` command in sample-feeds mode."""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from feed_engine.cli import main

FIXTURES = Path(__file__).resolve().parent / "fixtures"
NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)


def write_workspace(tmp_path: Path, samples: Mapping[str, bytes]) -> tuple[Path, Path]:
    """Write a source list naming each sample's source id (topic `ai`) and the saved samples.

    Returns the source list path and the sample-feeds folder.
    """
    lines = [
        "settings: { window_hours: 36, max_items: 60, source_share: 100 }",
        "topics:",
        "  - id: ai",
        "    label: AI",
        "    sources:",
        *(f'      - {{ id: {sid}, url: "https://example.com/{sid}.xml" }}' for sid in samples),
    ]
    config = tmp_path / "feeds.yaml"
    config.write_text("\n".join(lines) + "\n", encoding="utf-8")
    sample_dir = tmp_path / "samples"
    sample_dir.mkdir()
    for source_id, data in samples.items():
        (sample_dir / f"{source_id}.xml").write_bytes(data)
    return config, sample_dir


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
    """AC-01: two sample sources of 3 recent entries each give 6 items, fully described.

    The items are in rank order (newest first when nothing else differs), except that SLICE-045 puts the
    last blog post above the last sports story, so that no two neighbours share a source (FR-03).
    """
    feed, summary = run_refresh_command(
        FIXTURES / "sources.yaml", FIXTURES / "feeds", tmp_path / "feed.json", capsys
    )

    assert [item["title"] for item in feed["items"]] == [
        "Blog post one",
        "Sports story one",
        "Blog post two",
        "Sports story two",
        "Blog post three",
        "Sports story three",
    ]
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


def test_ac03_old_items_are_left_out(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], rss: Callable[..., bytes]
) -> None:
    """AC-03 (INV-02): of an entry 2 hours old and one 40 hours old, only the 2-hour-old item is kept."""
    entries = [
        {
            "title": "Two hours old",
            "link": "https://example.com/recent",
            "published": NOW - timedelta(hours=2),
            "description": "Recent.",
        },
        {
            "title": "Forty hours old",
            "link": "https://example.com/old",
            "published": NOW - timedelta(hours=40),
            "description": "Old.",
        },
    ]
    config, samples = write_workspace(tmp_path, {"example-blog": rss("Example Blog", entries)})

    feed, _ = run_refresh_command(config, samples, tmp_path / "feed.json", capsys)

    assert [item["title"] for item in feed["items"]] == ["Two hours old"]


def test_ac04_the_feed_stops_at_60_items(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], rss: Callable[..., bytes]
) -> None:
    """AC-04 (INV-01, FR-02): 75 entries across three sources give exactly the 60 newest items.

    SLICE-044 INV-02: the cut counts articles; game cards come on top of it, and none is listed here.
    """
    source_ids = ["source-a", "source-b", "source-c"]
    entries: dict[str, list[dict[str, Any]]] = {source_id: [] for source_id in source_ids}
    for n in range(75):
        entries[source_ids[n % 3]].append(
            {
                "title": f"Story {n:02d}",
                "link": f"https://example.com/story-{n:02d}",
                "published": NOW - timedelta(minutes=10 * n + 5),
                "description": "Teaser.",
            }
        )
    samples = {source_id: rss(source_id, listed) for source_id, listed in entries.items()}
    config, sample_dir = write_workspace(tmp_path, samples)

    feed, summary = run_refresh_command(config, sample_dir, tmp_path / "feed.json", capsys)

    assert [item["title"] for item in feed["items"]] == [f"Story {n:02d}" for n in range(60)]
    assert feed["status"]["item_count"] == 60
    assert summary["item_count"] == 60


def test_ac05_teasers_are_plain_and_short(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], rss: Callable[..., bytes]
) -> None:
    """AC-05 (INV-03): a teaser with markup, a script and 2,000 characters becomes short plain text."""
    teaser = (
        '<div class="lead"><p>Opening <a href="https://example.com/x">paragraph</a>.</p></div>'
        "<script>document.location='https://evil.example.com/'</script>" + "abcdefghi " * 200
    )
    assert len(teaser) > 2000
    entry = {
        "title": "Long teaser",
        "link": "https://example.com/long-teaser",
        "published": NOW - timedelta(hours=1),
        "description": teaser,
    }
    config, samples = write_workspace(tmp_path, {"example-blog": rss("Example Blog", [entry])})

    feed, _ = run_refresh_command(config, samples, tmp_path / "feed.json", capsys)

    (item,) = feed["items"]
    assert item["summary"].startswith("Opening paragraph. abcdefghi")
    assert "<" not in item["summary"]
    assert ">" not in item["summary"]
    assert "evil" not in item["summary"]
    assert "document" not in item["summary"]
    assert len(item["summary"]) <= 600


def test_ac06_repeated_links_from_one_source_appear_once(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], rss: Callable[..., bytes]
) -> None:
    """AC-06 (FR-06): a link listed twice by one source gives one item."""
    entries = [
        {
            "title": "Story, first listing",
            "link": "https://example.com/story",
            "published": NOW - timedelta(hours=3),
            "description": "First.",
        },
        {
            "title": "Story, second listing",
            "link": "https://example.com/story",
            "published": NOW - timedelta(hours=2),
            "description": "Second.",
        },
    ]
    config, samples = write_workspace(tmp_path, {"example-blog": rss("Example Blog", entries)})

    feed, _ = run_refresh_command(config, samples, tmp_path / "feed.json", capsys)

    assert [item["url"] for item in feed["items"]] == ["https://example.com/story"]
    assert [item["title"] for item in feed["items"]] == ["Story, first listing"]


def test_ac07_entries_without_a_title_or_web_link_are_skipped(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], rss: Callable[..., bytes]
) -> None:
    """AC-07 (FR-05, INV-04): an entry with no title and one with a mailto: link are both left out."""
    entries = [
        {
            "link": "https://example.com/untitled",
            "published": NOW - timedelta(hours=1),
            "description": "No title.",
        },
        {
            "title": "Write to the editor",
            "link": "mailto:editor@example.com",
            "published": NOW - timedelta(hours=1),
            "description": "Not a web link.",
        },
    ]
    config, samples = write_workspace(tmp_path, {"example-blog": rss("Example Blog", entries)})

    feed, _ = run_refresh_command(config, samples, tmp_path / "feed.json", capsys)

    assert feed["items"] == []
    assert feed["status"]["sources_failing"] == []
