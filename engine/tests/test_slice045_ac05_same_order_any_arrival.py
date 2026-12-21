"""AC-05 of SLICE-045: the same items always give the same order.

Runs the real `run_refresh` twice with a fake fetcher and the fixed time NOW (ADR-0004): once with the items
of AC-01 arriving in one order and once in the reverse order, in the sources and within each feed. Nothing
reaches a network. Judging is off (ADR-0009). INV-02 is shipped behaviour (SLICE-007) that this slice keeps,
so this test is expected to pass from the start.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import timedelta
from typing import Any

from conftest import build_rss
from feed_engine.config import Config
from feed_engine.refresh import run_refresh
from shared_scaffolding import NOW
from test_slice037_decision_matrix import blog_link, distinct_title
from test_slice037_reddit_limits import TOPICS, blog_source
from test_slice045_ac01_burst_spread import BURST

FakeFetcherMaker = Callable[[Mapping[str, bytes | Exception]], Any]


def links_after_refresh(fake_fetcher: FakeFetcherMaker, *, reverse: bool) -> list[str]:
    """The links of the feed `run_refresh` writes for the items of AC-01, arriving in the given order.

    Item `number` of a source keeps its link and its age whichever way the items arrive; `reverse` reverses
    the order of the sources and of the items within each feed.
    """
    source_ids = list(BURST)
    feeds: dict[str, bytes] = {}
    for source_id, minutes in BURST.items():
        entries = [
            {
                "title": distinct_title(f"{source_id}-{number}"),
                "link": blog_link(source_id, number),
                "published": NOW - timedelta(minutes=minute),
                "description": "A short teaser.",
            }
            for number, minute in enumerate(minutes, start=1)
        ]
        feeds[source_id] = build_rss(source_id, entries[::-1] if reverse else entries)
    if reverse:
        source_ids.reverse()
    config = Config(
        window_hours=36,
        max_items=60,
        topics=TOPICS,
        sources=tuple(blog_source(source_id) for source_id in source_ids),
    )
    feed = run_refresh(config, fake_fetcher(feeds), NOW)
    return [item["url"] for item in feed["items"]]


def test_ac05_the_same_items_in_any_arrival_order_give_the_same_feed_order(
    fake_fetcher: FakeFetcherMaker,
) -> None:
    """AC-05 (INV-02): the items of AC-01, arriving in one order and then in the reverse order, give two
    feeds that list the same 12 items in the same order.
    """
    forward = links_after_refresh(fake_fetcher, reverse=False)
    backward = links_after_refresh(fake_fetcher, reverse=True)

    assert len(forward) == 12
    assert backward == forward
