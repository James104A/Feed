"""Acceptance scenarios for SLICE-005: no duplicates and no junk, through a refresh."""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from feed_engine.cli import main
from feed_engine.config import Config, Source, Topic
from feed_engine.refresh import run_refresh

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)

Builder = Callable[..., bytes]


def write_workspace(
    tmp_path: Path, samples: Mapping[str, bytes], min_scores: Mapping[str, int] | None = None
) -> tuple[Path, Path]:
    """Write a source list naming each sample's source id (topic `nfl`) and the saved samples.

    A source named in `min_scores` gets that `min_score`. Returns the source list path and the
    sample-feeds folder.
    """
    minimums = min_scores or {}
    lines = [
        "settings: { window_hours: 36, max_items: 60 }",
        "topics:",
        "  - id: nfl",
        "    label: NFL",
        "    sources:",
        *(
            f'      - {{ id: {sid}, url: "https://example.com/{sid}.xml"'
            + (f", min_score: {minimums[sid]}" if sid in minimums else "")
            + " }"
            for sid in samples
        ),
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
) -> dict[str, Any]:
    """Run the command, expect exit 0, and return the written feed."""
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
    capsys.readouterr()
    feed: dict[str, Any] = json.loads(out.read_text(encoding="utf-8"))
    return feed


def test_ac01_the_same_link_from_two_sources_appears_once(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    rss: Builder,
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-01 (FR-01, INV-01, INV-02): a link shared by two sources gives one item naming the other source."""
    sports = rss(
        "Example Sports",
        [
            {
                "title": "Steelers make a trade",
                "link": "https://www.example.com/trade?utm_source=x",
                "published": NOW - timedelta(hours=4),
                "description": "The sports teaser.",
            }
        ],
    )
    daily = rss(
        "Example Daily",
        [
            {
                "title": "A deal is struck",
                "link": "https://example.com/trade/",
                "published": NOW - timedelta(hours=2),
                "description": "The daily teaser.",
            }
        ],
    )
    config, samples = write_workspace(tmp_path, {"example-sports": sports, "example-daily": daily})

    feed = run_refresh_command(config, samples, tmp_path / "feed.json", capsys)

    assert_valid_feed(feed)
    (item,) = feed["items"]
    assert item["source"]["name"] == "Example Sports"
    assert item["also_covered_by"] == ["Example Daily"]


def two_sources() -> Config:
    return Config(
        window_hours=36,
        max_items=60,
        topics=(Topic(id="nfl", label="NFL"),),
        sources=(
            Source(id="example-sports", url="https://example.com/example-sports.xml", topic="nfl"),
            Source(id="example-daily", url="https://example.com/example-daily.xml", topic="nfl"),
        ),
    )


def test_ac02_near_identical_headlines_merge_into_the_one_with_more_engagement(
    rss: Builder,
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-02 (FR-02, FR-03): of two near-identical headlines, the 900-point item is kept, though later."""
    sports = rss(
        "Example Sports",
        [
            {
                "title": "Steelers trade for star receiver",
                "link": "https://sports.example.com/trade",
                "published": NOW - timedelta(hours=2),
                "description": "Points: 900 # Comments: 40",
            }
        ],
    )
    daily = rss(
        "Example Daily",
        [
            {
                "title": "Steelers trade for a star receiver",
                "link": "https://daily.example.com/steelers-deal",
                "published": NOW - timedelta(hours=5),
                "description": "Points: 120 # Comments: 9",
            }
        ],
    )
    fetcher = fake_fetcher({"example-sports": sports, "example-daily": daily})

    feed = run_refresh(two_sources(), fetcher, NOW)

    assert_valid_feed(feed)
    (item,) = feed["items"]
    assert item["source"]["name"] == "Example Sports"
    assert item["engagement"]["score"] == 900
    assert item["also_covered_by"] == ["Example Daily"]


def test_ac03_the_same_headline_30_hours_apart_stays_two_items(
    rss: Builder,
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-03 (FR-02): the same headline 30 hours apart, both inside the window, gives both items."""
    sports = rss(
        "Example Sports",
        [
            {
                "title": "Steelers trade for star receiver",
                "link": "https://sports.example.com/trade",
                "published": NOW - timedelta(hours=2),
                "description": "The sports teaser.",
            }
        ],
    )
    daily = rss(
        "Example Daily",
        [
            {
                "title": "Steelers trade for star receiver",
                "link": "https://daily.example.com/steelers-deal",
                "published": NOW - timedelta(hours=32),
                "description": "The daily teaser.",
            }
        ],
    )
    fetcher = fake_fetcher({"example-sports": sports, "example-daily": daily})

    feed = run_refresh(two_sources(), fetcher, NOW)

    assert_valid_feed(feed)
    assert [item["source"]["name"] for item in feed["items"]] == ["Example Sports", "Example Daily"]
    assert [item["also_covered_by"] for item in feed["items"]] == [[], []]


def test_ac04_a_post_below_the_source_minimum_score_is_dropped(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    rss: Builder,
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-04 (FR-04): with a minimum of 50, the post scoring 49 is dropped and the post scoring 51 stays."""
    news = rss(
        "Example News",
        [
            {
                "title": "Low scoring post about kickers",
                "link": "https://example.com/kickers",
                "published": NOW - timedelta(hours=3),
                "description": "Points: 49 # Comments: 2",
            },
            {
                "title": "High scoring post about draft picks",
                "link": "https://example.com/draft",
                "published": NOW - timedelta(hours=4),
                "description": "Points: 51 # Comments: 5",
            },
        ],
    )
    config, samples = write_workspace(tmp_path, {"example-news": news}, {"example-news": 50})

    feed = run_refresh_command(config, samples, tmp_path / "feed.json", capsys)

    assert_valid_feed(feed)
    assert [item["title"] for item in feed["items"]] == ["High scoring post about draft picks"]


def test_ac05_removed_and_picture_only_posts_are_dropped(
    rss: Builder,
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-05 (FR-05): a "[removed]" post and a post linking a picture are dropped; the ordinary post stays."""
    news = rss(
        "Example News",
        [
            {
                "title": "[removed]",
                "link": "https://example.com/gone",
                "published": NOW - timedelta(hours=1),
                "description": "A short teaser.",
            },
            {
                "title": "Cat on a couch",
                "link": "https://i.redd.it/cat.jpg",
                "published": NOW - timedelta(hours=2),
                "description": "A short teaser.",
            },
            {
                "title": "Ordinary post about draft picks",
                "link": "https://example.com/draft",
                "published": NOW - timedelta(hours=3),
                "description": "A short teaser.",
            },
        ],
    )
    config = Config(
        window_hours=36,
        max_items=60,
        topics=(Topic(id="nfl", label="NFL"),),
        sources=(Source(id="example-news", url="https://example.com/example-news.xml", topic="nfl"),),
    )

    feed = run_refresh(config, fake_fetcher({"example-news": news}), NOW)

    assert_valid_feed(feed)
    assert [item["title"] for item in feed["items"]] == ["Ordinary post about draft picks"]


def test_fr04_a_huge_points_or_comments_number_does_not_stop_the_refresh(
    rss: Builder,
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """FR-04 (review finding 1): a 5000-digit score or comment count is unknown, not a crash; other entries stay."""
    huge = "9" * 5000
    news = rss(
        "Example News",
        [
            {
                "title": "Hostile post about trades",
                "link": "https://example.com/hostile",
                "published": NOW - timedelta(hours=1),
                "description": f"Points: {huge} # Comments: {huge}",
            },
            {
                "title": "Ordinary post about draft picks",
                "link": "https://example.com/draft",
                "published": NOW - timedelta(hours=3),
                "description": "Points: 51 # Comments: 5",
            },
        ],
    )
    config = Config(
        window_hours=36,
        max_items=60,
        topics=(Topic(id="nfl", label="NFL"),),
        sources=(Source(id="example-news", url="https://example.com/example-news.xml", topic="nfl"),),
    )

    feed = run_refresh(config, fake_fetcher({"example-news": news}), NOW)

    assert_valid_feed(feed)
    assert [item["title"] for item in feed["items"]] == [
        "Hostile post about trades",
        "Ordinary post about draft picks",
    ]
