"""AC-04 of SLICE-045: the source limit and the Reddit limit still hold with spreading.

Runs the real `run_refresh` with no Reddit reader, so every Reddit source is read from its public feed
through `fake_fetcher`, and nothing reaches Reddit or a network (ADR-0004, SLICE-012/INV-01). Judging is off
(ADR-0009). The feeds are built with the helpers of `test_slice037_reddit_limits.py`.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Mapping
from typing import Any

from slice045_scaffolding import assert_spread
from test_slice037_reddit_limits import refresh, subreddit_source

FakeFetcherMaker = Callable[[Mapping[str, bytes | Exception]], Any]


def test_ac04_the_source_limit_and_the_reddit_limit_still_hold_with_spreading(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-04 (FR-02, INV-03): with max_items 60, no source_share setting and reddit_share 25, "steelers-depot"
    sends 25 items, seven Reddit sources 25 posts each and ten blogs 8 items each; the feed holds 60 items, at
    most 9 from any one source and at most 15 Reddit items, and no two neighbours share a source while another
    source is left.
    """
    steelers = {"steelers-depot": list(range(1, 26))}  # items 1 to 25 minutes old: the burst
    reddit = {
        subreddit_source(f"sub{index}"): [30 + 7 * post + index for post in range(25)]
        for index in range(1, 8)
    }
    blogs = {f"blog-{index}": [40 + 11 * item + index for item in range(8)] for index in range(10)}
    assert sum(len(minutes) for minutes in blogs.values()) == 80

    feed, _ = refresh(fake_fetcher, reddit, {**steelers, **blogs}, reddit_share=25)

    assert_valid_feed(feed)
    items = feed["items"]
    # FR-02: the feed is filled to max_items.
    assert len(items) == 60
    per_source = Counter(item["source"]["id"] for item in items)
    # INV-03: no source holds more than 9 items (the default source_share of 15 percent of 60) ...
    assert max(per_source.values()) <= 9
    # ... and the feed holds no more than 15 Reddit items (25 percent of 60).
    assert sum(count for source_id, count in per_source.items() if source_id.startswith("reddit-")) <= 15
    # INV-01 of SLICE-045: no two neighbours share a source while another source is left.
    assert_spread(items)
