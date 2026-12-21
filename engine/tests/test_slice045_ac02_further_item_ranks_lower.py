"""AC-02 of SLICE-045: each further item from a source ranks lower than the one before.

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


def test_ac02_the_second_item_of_a_source_ranks_at_sixty_percent(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-02 (FR-01, FR-03): "a" has two items of base rank 1.0 and 0.9, "b" one of 0.6 and "c" one of 0.58;
    the feed order is "a" 1.0, "b" 0.6, "c" 0.58, "a" 0.9, because the second "a" item's spread rank is 0.54.
    """
    feed = judged_refresh(fake_fetcher, {"a": [100, 90], "b": [60], "c": [58]})

    assert_valid_feed(feed)
    items = feed["items"]
    # FR-01: the second "a" item's spread rank 0.9 x 0.6 = 0.54 is below "c"'s 0.58, so it comes last.
    assert [item["url"] for item in items] == [
        blog_link("a", 1),
        blog_link("b", 1),
        blog_link("c", 1),
        blog_link("a", 2),
    ]
    # FR-03: no two neighbours share a source.
    assert [item["source"]["id"] for item in items] == ["a", "b", "c", "a"]
    # The base ranks published are the ones the scenario names.
    assert [item["rank_score"] for item in items] == pytest.approx([1.0, 0.6, 0.58, 0.9])
