"""Building and writing the feed file (FR-01, FR-02, FR-07, INV-01)."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from feed_engine.build import write_feed
from feed_engine.config import Config, Source, Topic
from feed_engine.fetch import FetchError
from feed_engine.refresh import run_refresh

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
BLOG = Source(id="example-blog", url="https://example.com/blog.xml", topic="ai", paywalled=False)
SPORTS = Source(id="example-sports", url="https://example.com/sports.xml", topic="nfl", paywalled=True)
DOWN = Source(id="down-source", url="https://example.com/down.xml", topic="ai", paywalled=False)
CONFIG = Config(
    window_hours=36,
    max_items=60,
    topics=(Topic(id="ai", label="AI"), Topic(id="nfl", label="NFL")),
    sources=(BLOG, SPORTS, DOWN),
)


def entry(title: str, hours_ago: float, teaser: str = "A teaser.") -> dict[str, Any]:
    slug = title.lower().replace(" ", "-")
    return {
        "title": title,
        "link": f"https://example.com/{slug}",
        "published": NOW - timedelta(hours=hours_ago),
        "description": teaser,
    }


def make_feed(rss: Callable[..., bytes], fake_fetcher: Callable[..., Any]) -> tuple[dict[str, Any], Any]:
    fetcher = fake_fetcher(
        {
            BLOG.id: rss("Example Blog", [entry("Blog one", 3), entry("Blog two", 5)]),
            SPORTS.id: rss("Example Sports", [entry("Sports one", 1, "Sports teaser.")]),
            DOWN.id: FetchError("The source timed out after 15 seconds"),
        }
    )
    return run_refresh(CONFIG, fetcher, NOW), fetcher


def test_fr01_every_loaded_source_is_read_exactly_once(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any]
) -> None:
    """FR-01: a refresh reads every source on the list, once."""
    _, fetcher = make_feed(rss, fake_fetcher)

    assert sorted(fetcher.calls) == sorted(source.id for source in CONFIG.sources)


def test_fr07_the_feed_records_when_it_was_built_and_how_many_items_and_sources_it_holds(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any], assert_valid_feed: Callable[[object], None]
) -> None:
    """FR-07: build time, item count, source count (failing included) and AI status are recorded."""
    feed, _ = make_feed(rss, fake_fetcher)

    assert_valid_feed(feed)
    assert feed["version"] == 1
    assert datetime.fromisoformat(feed["generated_at"]) == NOW
    assert feed["status"]["item_count"] == 3
    assert feed["status"]["item_count"] == len(feed["items"])
    assert feed["status"]["source_count"] == 3
    assert feed["status"]["ai"] == "off"
    assert feed["next_refresh_at"] is None


def test_fr07_a_failing_source_is_listed_with_its_id_and_reason(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any]
) -> None:
    """FR-07: sources_failing names the source and gives the one-line reason."""
    feed, _ = make_feed(rss, fake_fetcher)

    assert feed["status"]["sources_failing"] == [
        {"id": "down-source", "error": "The source timed out after 15 seconds"}
    ]


def test_fr07_topics_come_from_the_source_list(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any]
) -> None:
    """FR-07: the feed file lists the source list's topics."""
    feed, _ = make_feed(rss, fake_fetcher)

    assert feed["topics"] == [{"id": "ai", "label": "AI"}, {"id": "nfl", "label": "NFL"}]


def test_fr02_items_are_newest_first_links_with_paywalled_from_the_source_list_and_the_teaser(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any]
) -> None:
    """FR-02: each item is a link item, in rank order (newest first when nothing else differs).

    It carries the source's paywalled flag and its teaser.
    """
    feed, _ = make_feed(rss, fake_fetcher)

    assert [(item["title"], item["kind"], item["paywalled"], item["summary"]) for item in feed["items"]] == [
        ("Sports one", "link", True, "Sports teaser."),
        ("Blog one", "link", False, "A teaser."),
        ("Blog two", "link", False, "A teaser."),
    ]


def test_inv01_the_feed_holds_no_more_items_than_max_items(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any], assert_valid_feed: Callable[[object], None]
) -> None:
    """INV-01: the selection of articles is cut to the configured maximum (SLICE-044 INV-02: game cards come
    on top of it, and none is listed here)."""
    config = Config(window_hours=36, max_items=2, source_share=100, topics=CONFIG.topics, sources=(BLOG,))
    fetcher = fake_fetcher({BLOG.id: rss("Example Blog", [entry(f"Story {n}", n + 1) for n in range(5)])})

    feed = run_refresh(config, fetcher, NOW)

    assert_valid_feed(feed)
    assert [item["title"] for item in feed["items"]] == ["Story 0", "Story 1"]
    assert feed["status"]["item_count"] == 2


def test_fr02_the_file_is_written_to_the_given_path_creating_parent_folders(
    rss: Callable[..., bytes],
    fake_fetcher: Callable[..., Any],
    assert_valid_feed: Callable[[object], None],
    tmp_path: Path,
) -> None:
    """FR-02: write_feed puts the feed at the path, creating missing folders; the output is valid."""
    feed, _ = make_feed(rss, fake_fetcher)
    path = tmp_path / "site" / "data" / "feed.json"

    write_feed(feed, path)

    written = json.loads(path.read_text(encoding="utf-8"))
    assert written == feed
    assert_valid_feed(written)
    assert sorted(child.name for child in path.parent.iterdir()) == ["feed.json"]


def test_fr02_an_earlier_file_is_replaced(tmp_path: Path) -> None:
    """FR-02: a new feed file replaces the earlier one."""
    path = tmp_path / "feed.json"
    path.write_text('{"old": true}', encoding="utf-8")

    write_feed({"new": True}, path)

    assert json.loads(path.read_text(encoding="utf-8")) == {"new": True}
