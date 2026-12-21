"""AC-01 of SLICE-040: with no source_share setting one busy source holds at most 9 of 60 places.

Runs the real `run_refresh` with a fake fetcher and a fixed time, so nothing reaches a network
(ADR-0004). Judging is off, so items rank by freshness alone and the newest rank first (ADR-0009).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from feed_engine.config import DEFAULT_SOURCE_SHARE, Config, Source, Topic
from feed_engine.normalize import normalize_source
from feed_engine.rank import source_limit
from feed_engine.refresh import run_refresh
from shared_scaffolding import NOW
from slice045_scaffolding import assert_spread
from test_slice037_decision_matrix import blog_feed, blog_link
from test_slice037_reddit_limits import spread_ranked

FakeFetcherMaker = Callable[[Mapping[str, bytes | Exception]], Any]
BUSY = "steelers-depot"
TOPICS = (Topic(id="ai", label="AI"),)


def test_ac01_fr03_the_default_source_share_is_15_and_fr02_gives_9_of_60() -> None:
    """FR-03: with no source_share setting the share is 15; FR-02: 15 percent of 60 rounds down to 9."""
    config = Config(window_hours=36, max_items=60, topics=TOPICS, sources=())

    assert DEFAULT_SOURCE_SHARE == 15
    assert config.source_share == 15
    assert source_limit(config.source_share, config.max_items) == 9


def test_ac01_with_no_source_share_setting_one_busy_source_holds_9_of_60_places(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-01 (FR-01, FR-02, FR-03, INV-01): max_items 60, no source_share setting, "steelers-depot" with no
    max_items and 25 items all ranked above 70 items of other sources (none with more than 9); the feed holds
    exactly 9 items from "steelers-depot", its 9 highest-ranked, and 60 items in all, the other 51 being the
    51 of the others with the highest spread rank (SLICE-045), the busy source's items opening the feed.
    """
    busy_minutes = list(range(1, 26))  # published 1 to 25 minutes ago: all newer than every other item
    # Seven other sources of 9 items and one of 7: 70 items, none from one source above 9.
    others = {f"blog-{letter}": 9 for letter in "abcdefg"} | {"blog-h": 7}
    other_minutes: dict[str, list[int]] = {}
    ages = iter(range(100, 100 + 70))  # every age is different, so the rank order is unambiguous
    for source_id, count in others.items():
        other_minutes[source_id] = [next(ages) for _ in range(count)]
    assert sum(len(minutes) for minutes in other_minutes.values()) == 70

    feeds = {BUSY: blog_feed(BUSY, busy_minutes)} | {
        source_id: blog_feed(source_id, minutes) for source_id, minutes in other_minutes.items()
    }
    sources = tuple(
        Source(id=source_id, url=f"https://{source_id}.example/feed.xml", topic="ai") for source_id in feeds
    )
    assert all(source.max_items is None for source in sources)
    config = Config(window_hours=36, max_items=60, topics=TOPICS, sources=sources)

    feed = run_refresh(config, fake_fetcher(feeds), NOW)

    assert_valid_feed(feed)
    urls = [item["url"] for item in feed["items"]]
    from_busy = [item["url"] for item in feed["items"] if item["source"]["id"] == BUSY]
    assert len(from_busy) == 9  # INV-01: no more than the source's limit
    assert from_busy == [blog_link(BUSY, number) for number in range(1, 10)]  # the 9 highest-ranked of 25
    assert len(urls) == 60
    # SLICE-045 FR-01, FR-02: the other 51 are the 51 of highest spread rank; the busy source's 9 are placed
    # between them, so its first item still opens the feed and no two neighbours share a source (FR-03).
    items = [item for source in sources for item in normalize_source(source, feeds[source.id])]
    spread = spread_ranked(items, [])
    ranked_others = [entry.item.url for entry in spread if entry.item.source_id != BUSY][:51]
    assert sorted(urls) == sorted(from_busy + ranked_others)
    assert urls[0] == blog_link(BUSY, 1)
    assert_spread(feed["items"])
