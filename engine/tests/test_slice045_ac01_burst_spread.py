"""AC-01 of SLICE-045: a burst from one busy source is spread through the feed.

Runs the real `run_refresh` with a fake fetcher and the fixed time NOW (ADR-0004); nothing reaches a network.
Judging is off, so items rank by freshness alone, the newest first (ADR-0009). The feeds are built with the
helpers of `test_slice037_decision_matrix.py`.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from slice045_scaffolding import assert_spread
from test_slice037_decision_matrix import blog_link
from test_slice037_reddit_limits import refresh

FakeFetcherMaker = Callable[[Mapping[str, bytes | Exception]], Any]

# Minutes before NOW: "steelers-depot" posts 1 to 6 minutes ago; the other two blogs 6, 8 and 10 hours ago.
BURST: dict[str, list[int]] = {
    "steelers-depot": [1, 2, 3, 4, 5, 6],
    "good-blog": [360, 480, 600],
    "simon-willison": [360, 480, 600],
}


def test_ac01_a_burst_from_one_busy_source_is_spread_through_the_feed(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-01 (FR-02, FR-03, INV-01, INV-04): "steelers-depot" has 6 eligible items 1 to 6 minutes old and
    "good-blog" and "simon-willison" 3 each 6 to 10 hours old; the feed holds all 12 items, no two neighbours
    share a source while another source is left, and the "steelers-depot" items open the feed newest first.
    """
    feed, _ = refresh(fake_fetcher, {}, BURST)

    assert_valid_feed(feed)
    items = feed["items"]
    # FR-02: the limits cut nothing here, so the feed holds all 12 items.
    assert len(items) == 12
    # FR-03, INV-01: no two neighbours share a source, except where every item left was from that source.
    assert_spread(items)
    # The first item is the newest "steelers-depot" item.
    assert items[0]["url"] == blog_link("steelers-depot", 1)
    # INV-04: within one source, the item with the higher base rank (the newer one) appears above the older.
    steelers = [item["url"] for item in items if item["source"]["id"] == "steelers-depot"]
    assert steelers == [blog_link("steelers-depot", number) for number in range(1, 7)]
    for source_id in ("good-blog", "simon-willison"):
        own = [item["url"] for item in items if item["source"]["id"] == source_id]
        assert own == [blog_link(source_id, number) for number in range(1, 4)]
