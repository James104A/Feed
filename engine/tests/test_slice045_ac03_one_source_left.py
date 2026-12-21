"""AC-03 of SLICE-045: when only one source is left, its items may sit together at the end.

Runs the real `run_refresh` with a fake fetcher and the fixed time NOW (ADR-0004); nothing reaches a network.
Judging is off, so items rank by freshness alone, the newest first (ADR-0009).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from test_slice037_decision_matrix import blog_link
from test_slice037_reddit_limits import refresh

FakeFetcherMaker = Callable[[Mapping[str, bytes | Exception]], Any]


def test_ac03_the_last_items_of_the_only_source_left_sit_together_newest_first(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-03 (FR-04): "steelers-depot" has 4 items that rank above every other item and "good-blog" has 1;
    with limits that cut nothing the feed order is a "steelers-depot" item, the "good-blog" item, then the
    other 3 "steelers-depot" items newest first.
    """
    blogs = {"steelers-depot": [1, 2, 3, 4], "good-blog": [600]}  # minutes before NOW

    feed, _ = refresh(fake_fetcher, {}, blogs)

    assert_valid_feed(feed)
    assert [item["url"] for item in feed["items"]] == [
        blog_link("steelers-depot", 1),
        blog_link("good-blog", 1),
        # FR-04: every item still unplaced is from "steelers-depot", so they fill the end in rank order.
        blog_link("steelers-depot", 2),
        blog_link("steelers-depot", 3),
        blog_link("steelers-depot", 4),
    ]
