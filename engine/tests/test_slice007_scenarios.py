"""Scenarios of SLICE-007: the feed reshuffles by what is good and fresh."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from feed_engine import rank as ranking
from feed_engine.normalize import Item

NOW = datetime(2026, 11, 26, 12, 0, tzinfo=UTC)


def make_item(
    item_id: str,
    *,
    hours_ago: float = 1.0,
    source_id: str = "blog",
    points: int | None = None,
    covered_by: int = 0,
) -> Item:
    return Item(
        id=item_id,
        title=f"Title {item_id}",
        url=f"https://example.com/{item_id}",
        source_id=source_id,
        source_name=source_id,
        topic="ai",
        published_at=NOW - timedelta(hours=hours_ago),
        summary="",
        score=points,
        also_covered_by=tuple(f"other-{number}" for number in range(covered_by)),
    )


def rank(items: list[Item], scores: dict[str, int]) -> list[ranking.Ranked]:
    return ranking.rank_items(
        items,
        now=NOW,
        scores=scores,
        priors={},
        kinds={},
        quality_floor=35,
        max_items=60,
    )


def hot_of(ranked: list[ranking.Ranked], item_id: str) -> float:
    return next(entry.hot for entry in ranked if entry.item.id == item_id)


def test_ac04_boosts_are_capped() -> None:
    """AC-04, INV-01: engagement adds at most 50% and coverage at most 30%, so the rank is q x f x 1.8."""
    # Given an item with points a billion times its kind's median, covered by 10 sources
    huge = make_item("huge", source_id="s1", points=10**9, covered_by=10)
    crowd = [make_item(f"crowd-{number}", source_id=f"c{number}", points=1) for number in range(3)]
    only_engagement = make_item("only-engagement", source_id="s2", points=10**9)
    only_coverage = make_item("only-coverage", source_id="s3", covered_by=10)
    scores = {"huge": 80, "only-engagement": 80, "only-coverage": 80}

    # When the ranks are computed
    ranked = rank([huge, only_engagement, only_coverage, *crowd], scores)

    # Then engagement adds exactly 50%, coverage exactly 30%, and together 80%
    base = 0.8 * ranking.freshness(huge.published_at, now=NOW)
    assert hot_of(ranked, "only-engagement") == pytest.approx(base * 1.5)
    assert hot_of(ranked, "only-coverage") == pytest.approx(base * 1.3)
    assert hot_of(ranked, "huge") == pytest.approx(base * 1.8)


def test_ac05_same_inputs_same_order() -> None:
    """AC-05, INV-02: the same 20 items at the same moment give the same order and the same ranks."""
    # Given 20 items with mixed scores, ages, engagement and coverage
    items = [
        make_item(
            f"item-{number}",
            hours_ago=(number * 7 % 11) + 0.5,
            source_id=f"s{number % 4}",
            points=None if number % 3 == 0 else number * 13,
            covered_by=number % 5,
        )
        for number in range(20)
    ]
    scores = {item.id: 20 + (number * 17 % 80) for number, item in enumerate(items) if number % 6 != 0}

    # When the order is computed twice, the second time from a reversed list
    first = rank(items, scores)
    second = rank(items[::-1], scores)

    # Then both orders and all rank values are identical
    assert [entry.item.id for entry in first] == [entry.item.id for entry in second]
    assert [entry.hot for entry in first] == [entry.hot for entry in second]


def test_ac10_engagement_is_compared_within_one_kind_of_source() -> None:
    """AC-10, FR-09: Hacker News items are compared with each other, and a blog item gets no boost."""
    # Given two Hacker News items (300 and 30 points) and a blog item with no engagement, all scored 70
    popular = make_item("popular", source_id="hn-top", points=300)
    quiet = make_item("quiet", source_id="hn-new", points=30)
    blog = make_item("blog-post", source_id="blog")
    kinds = {"hn-top": "hn", "hn-new": "hn", "blog": "feed"}

    # When the ranks are computed
    ranked = ranking.rank_items(
        [popular, quiet, blog],
        now=NOW,
        scores={"popular": 70, "quiet": 70, "blog-post": 70},
        priors={},
        kinds=kinds,
        quality_floor=35,
        max_items=60,
    )

    # Then the 300-point item has the larger boost and the blog item has none
    base = 0.7 * ranking.freshness(popular.published_at, now=NOW)
    boosts = {entry.item.id: entry.hot / base - 1 for entry in ranked}
    assert boosts["popular"] > boosts["quiet"] > 0
    assert boosts["blog-post"] == pytest.approx(0.0)
