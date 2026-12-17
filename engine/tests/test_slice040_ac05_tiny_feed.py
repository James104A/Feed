"""A tiny feed still gives each source one place: AC-05 of SLICE-040 (FR-02, INV-01).

Runs the real `run_refresh` with a fake fetcher and a fixed time, so nothing reaches a network (ADR-0004).
Judging is off, so items rank by freshness alone and the newest rank first (ADR-0009).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from feed_engine.config import Config, Source, Topic
from feed_engine.rank import source_limit
from feed_engine.refresh import run_refresh
from shared_scaffolding import NOW
from test_slice037_decision_matrix import blog_feed, blog_link

FakeFetcherMaker = Callable[[Mapping[str, bytes | Exception]], Any]


def test_ac05_a_tiny_feed_still_gives_each_source_one_place(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-05 (FR-02, INV-01): max_items 5 and source_share 15 make the source limit 1 (15% of 5 is 0.75,
    which FR-02 raises to 1). "steelers-depot" sends 4 items that rank above every other item and
    "good-blog" sends 4; the feed holds 2 items: the highest-ranked of each source, in rank order.
    """
    # FR-02: rounded down gives 0, so the limit is 1.
    assert source_limit(15, 5) == 1
    feeds = {
        # Published 1 to 4 minutes ago: above every item of good-blog.
        "steelers-depot": blog_feed("steelers-depot", [1, 2, 3, 4]),
        "good-blog": blog_feed("good-blog", [30, 40, 50, 60]),
    }
    config = Config(
        window_hours=36,
        max_items=5,
        source_share=15,
        topics=(Topic(id="ai", label="AI"),),
        sources=tuple(
            Source(id=source_id, url=f"https://{source_id}.example/feed.xml", topic="ai")
            for source_id in feeds
        ),
    )

    feed = run_refresh(config, fake_fetcher(feeds), NOW)

    assert_valid_feed(feed)
    assert feed["status"]["sources_failing"] == []
    links = [item["url"] for item in feed["items"]]
    assert links == [blog_link("steelers-depot", 1), blog_link("good-blog", 1)]  # AC-05
    # INV-01: no source holds more items than its limit of 1.
    sources = [item["source"]["id"] for item in feed["items"]]
    assert sorted(sources) == ["good-blog", "steelers-depot"]
