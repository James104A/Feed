"""AC-06 of SLICE-040: a source_share of 100 leaves only the feed's own bottom and the Reddit limit.

Runs the real `run_refresh` with a fake fetcher and the fixed time NOW (ADR-0004); nothing reaches a
network. Judging is off, so items rank by freshness alone, the newest first (ADR-0009).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from feed_engine.rank import source_limit
from slice045_scaffolding import assert_spread
from test_slice037_decision_matrix import blog_link, reddit_thread
from test_slice037_reddit_limits import refresh, subreddit_source

FakeFetcherMaker = Callable[[Mapping[str, bytes | Exception]], Any]


def test_ac06_source_share_100_leaves_only_the_feed_bottom_and_the_reddit_limit(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-06 (FR-01, FR-02, INV-05): with max_items 60, source_share 100 and reddit_share 25, "reddit-nfl"
    sends 25 posts that all rank above the 70 items of "steelers-depot"; the feed holds 60 items: the 15
    highest-ranked posts from "reddit-nfl" and the 45 highest-ranked items from "steelers-depot", in rank
    order, placed so that no two neighbours share a source (SLICE-045).
    """
    # FR-02: the source limit is 100 percent of 60, so no source is held below the feed's own bottom.
    assert source_limit(100, 60) == 60
    reddit = {subreddit_source("nfl"): list(range(1, 26))}  # posts 1 to 25 minutes old
    blogs = {"steelers-depot": list(range(101, 171))}  # items 101 to 170 minutes old

    feed, _ = refresh(fake_fetcher, reddit, blogs, source_share=100, reddit_share=25)

    assert_valid_feed(feed)
    expected = [reddit_thread("nfl", number) for number in range(1, 16)] + [
        blog_link("steelers-depot", number) for number in range(1, 46)
    ]
    # FR-01: the same highest-ranked eligible items, up to max_items 60, as each source's best by spread rank
    # are its best by rank; SLICE-045 FR-03 places them so that no two neighbours share a source.
    assert sorted(item["url"] for item in feed["items"]) == sorted(expected)
    assert_spread(feed["items"])
    assert len(feed["items"]) == 60
    # INV-05: no more Reddit items than the Reddit limit (25 percent of 60 is 15).
    reddit_items = [item for item in feed["items"] if item["source"]["id"] == "reddit-nfl"]
    steelers_items = [item for item in feed["items"] if item["source"]["id"] == "steelers-depot"]
    assert len(reddit_items) == 15
    assert len(steelers_items) == 45
