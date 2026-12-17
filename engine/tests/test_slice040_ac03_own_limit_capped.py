"""SLICE-040 AC-03: a source's own max_items cannot raise its limit past the feed's source limit.

Runs the real `run_refresh` with a fake fetcher and the fixed `NOW`; nothing reaches a network (ADR-0004).
Judging is off, so items rank by freshness alone and the newest rank first (ADR-0009).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from feed_engine.config import Config, Source, Topic
from feed_engine.refresh import run_refresh
from shared_scaffolding import NOW
from test_slice037_decision_matrix import blog_feed, blog_link

FakeFetcherMaker = Callable[[Mapping[str, bytes | Exception]], Any]
AI = Topic(id="ai", label="AI")
HACKER_NEWS = "hacker-news"
OTHERS = ("simon-willison", "good-blog", "steelers-depot")


def test_ac03_own_max_items_of_15_cannot_raise_hacker_news_past_the_source_limit_of_9(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-03 (FR-04, INV-02, INV-01): max_items 60 and no source_share setting give a source limit of 9
    (15% of 60); "hacker-news" has its own max_items of 15 and 20 eligible items, and three other sources
    have 10 each. The feed holds exactly 9 "hacker-news" items, the 9 highest-ranked of its 20, in rank
    order, and the 9 best of each other source's 10, as the source limit of 9 holds for every source
    (FR-04: the smaller of the two limits; INV-02: its own setting does not raise the limit; INV-01: no
    source holds more than its limit).
    """
    hn_minutes = [number * 4 for number in range(1, 21)]
    feeds: dict[str, bytes] = {HACKER_NEWS: blog_feed(HACKER_NEWS, hn_minutes)}
    sources = [
        Source(id=HACKER_NEWS, url=f"https://{HACKER_NEWS}.example/feed.xml", topic="ai", max_items=15)
    ]
    for offset, source_id in enumerate(OTHERS, start=1):
        feeds[source_id] = blog_feed(source_id, [number * 4 + offset for number in range(1, 11)])
        sources.append(Source(id=source_id, url=f"https://{source_id}.example/feed.xml", topic="ai"))
    config = Config(window_hours=36, max_items=60, topics=(AI,), sources=tuple(sources))

    feed = run_refresh(config, fake_fetcher(feeds), NOW)

    assert_valid_feed(feed)
    items = feed["items"]
    held = [item["url"] for item in items if item["source"]["id"] == HACKER_NEWS]
    assert held == [blog_link(HACKER_NEWS, number) for number in range(1, 10)]
    for source_id in OTHERS:
        assert sum(1 for item in items if item["source"]["id"] == source_id) == 9
    assert len(items) == 9 + 27
