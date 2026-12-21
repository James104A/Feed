"""AC-06 of SLICE-045: spreading changes which items fill a short feed.

Runs the real `run_refresh` with a fake fetcher and the fixed time NOW (ADR-0004); a judging stand-in gives
each item a set quality and every item is published at NOW, so its base rank is its quality over 100.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

import pytest

from test_slice037_decision_matrix import blog_link
from test_slice045_decision_matrix import judged_refresh

FakeFetcherMaker = Callable[[Mapping[str, bytes | Exception]], Any]


def test_ac06_the_cut_keeps_the_best_spread_ranks_and_the_third_item_of_a_loses_its_place(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-06 (FR-01, FR-02): with max_items 3 and source_share 100, "a" has three items of base rank 1.0, 0.9
    and 0.8 and "b" has one of 0.5; the feed holds "a" 1.0, "b" 0.5 and "a" 0.9, in that order, and not
    "a" 0.8.
    """
    feed = judged_refresh(fake_fetcher, {"a": [100, 90, 80], "b": [50]}, max_items=3, source_share=100)

    assert_valid_feed(feed)
    items = feed["items"]
    # FR-02: "a" 0.8 has spread rank 0.8 x 0.4 = 0.32, below "b"'s 0.5, so the cut leaves it out.
    assert [item["url"] for item in items] == [blog_link("a", 1), blog_link("b", 1), blog_link("a", 2)]
    assert blog_link("a", 3) not in [item["url"] for item in items]
    # FR-01: the base ranks published are the ones the scenario names.
    assert [item["rank_score"] for item in items] == pytest.approx([1.0, 0.5, 0.9])
