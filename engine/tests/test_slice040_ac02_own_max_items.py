"""AC-02: a source's own max_items lowers its limit (FR-01, FR-04, INV-01).

Source list: max_items 60, source_share 15 (a feed limit of 9 per source). "simon-willison" has its
own max_items of 4 and 10 eligible items; three other sources hold 20 eligible items in all, none of
them more than 9. The refresh keeps exactly the 4 best of the 10 and all 20 others.

Each title is one word of its own, so no two items read as the same story and none is merged.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any

from feed_engine.config import Config, Source, Topic
from feed_engine.refresh import run_refresh

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
TOPICS = (Topic(id="ai", label="AI"),)
SIMON = Source(id="simon-willison", url="https://example.com/simon.xml", topic="ai", max_items=4)
# source id -> (title word, eligible item count)
OTHERS = {"other-a": ("alpha", 7), "other-b": ("bravo", 7), "other-c": ("charlie", 6)}
SOURCES = (
    SIMON,
    *(Source(id=name, url=f"https://example.com/{name}.xml", topic="ai") for name in OTHERS),
)
CONFIG = Config(window_hours=36, max_items=60, source_share=15, topics=TOPICS, sources=SOURCES)


def entries(word: str, count: int, first_hours_ago: float) -> list[dict[str, Any]]:
    """`count` entries, the newest `first_hours_ago` old, each 0.5 hour older than the one before."""
    return [
        {
            "title": f"{word}{n:02d}",
            "link": f"https://example.com/{word}/{n:02d}",
            "published": NOW - timedelta(hours=first_hours_ago + n * 0.5),
            "description": f"Teaser {word} {n:02d}.",
        }
        for n in range(count)
    ]


SIMON_ENTRIES = entries("simon", 10, 1)
OTHER_ENTRIES = {
    name: entries(word, count, 1.25 + index * 0.1)
    for index, (name, (word, count)) in enumerate(OTHERS.items())
}
PUBLISHED = {
    entry["title"]: entry["published"]
    for batch in (SIMON_ENTRIES, *OTHER_ENTRIES.values())
    for entry in batch
}


def run(rss: Callable[..., bytes], fake_fetcher: Callable[..., Any]) -> dict[str, Any]:
    pages = {SIMON.id: rss("Simon", SIMON_ENTRIES)}
    pages.update({name: rss(name, batch) for name, batch in OTHER_ENTRIES.items()})
    return run_refresh(CONFIG, fake_fetcher(pages), NOW)


def titles_of(feed: dict[str, Any], source_id: str) -> list[str]:
    return [item["title"] for item in feed["items"] if item["source"]["id"] == source_id]


def test_ac02_the_feed_holds_exactly_the_4_best_of_simon_willisons_10(
    rss: Callable[..., bytes],
    fake_fetcher: Callable[..., Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-02, FR-04, INV-01: its own max_items of 4 lowers the limit of 9 to 4; the best 4 stay."""
    feed = run(rss, fake_fetcher)

    assert_valid_feed(feed)
    assert titles_of(feed, SIMON.id) == [f"simon{n:02d}" for n in range(4)]


def test_ac02_the_feed_holds_all_20_items_from_the_other_sources(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any]
) -> None:
    """AC-02, FR-01: the places the capped source cannot take are not taken from anyone else."""
    feed = run(rss, fake_fetcher)

    expected = {entry["title"] for batch in OTHER_ENTRIES.values() for entry in batch}
    kept = {item["title"] for item in feed["items"] if item["source"]["id"] != SIMON.id}
    assert len(expected) == 20
    assert kept == expected
    assert len(feed["items"]) == 24


def test_ac02_the_items_are_in_rank_order_newest_first(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any]
) -> None:
    """AC-02, FR-01: the items kept stay in rank order (newest first when nothing else differs)."""
    feed = run(rss, fake_fetcher)

    order = [PUBLISHED[item["title"]] for item in feed["items"]]
    assert order == sorted(order, reverse=True)


def test_ac02_inv01_the_feed_holds_no_more_than_4_items_from_simon_willison(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any]
) -> None:
    """INV-01: a published feed holds no more items from one source than that source's limit."""
    feed = run(rss, fake_fetcher)

    counts: dict[str, int] = {}
    for item in feed["items"]:
        source_id = item["source"]["id"]
        counts[source_id] = counts.get(source_id, 0) + 1
    assert counts[SIMON.id] <= 4
    assert all(count <= 9 for count in counts.values())
