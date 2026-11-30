"""The pure ranking module (SLICE-007): freshness, floor, middle quality, boosts, order and cut."""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta

import pytest
from feed_engine.rank import Ranked, freshness, rank_items

from feed_engine.normalize import Item

NOW = datetime(2026, 11, 26, 12, 0, tzinfo=UTC)


def make_item(
    item_id: str,
    *,
    hours_ago: float = 1.0,
    source_id: str = "blog",
    points: int | None = None,
    comments: int | None = None,
    covered_by: int = 0,
    published_at: datetime | None = None,
) -> Item:
    return Item(
        id=item_id,
        title=f"Title {item_id}",
        url=f"https://example.com/{item_id}",
        source_id=source_id,
        source_name=source_id,
        topic="ai",
        published_at=published_at or NOW - timedelta(hours=hours_ago),
        summary="",
        score=points,
        comments=comments,
        also_covered_by=tuple(f"other-{number}" for number in range(covered_by)),
    )


def rank(
    items: list[Item],
    *,
    scores: dict[str, int] | None,
    priors: dict[str, float] | None = None,
    kinds: dict[str, str] | None = None,
    quality_floor: int = 35,
    max_items: int = 60,
) -> list[Ranked]:
    return rank_items(
        items,
        now=NOW,
        scores=scores,
        priors=priors or {},
        kinds=kinds or {},
        quality_floor=quality_floor,
        max_items=max_items,
    )


def hot_of(ranked: list[Ranked], item_id: str) -> float:
    return next(entry.hot for entry in ranked if entry.item.id == item_id)


def ids_of(ranked: list[Ranked]) -> list[str]:
    return [entry.item.id for entry in ranked]


def test_fr01_freshness_is_one_at_age_zero_and_decays_with_age() -> None:
    """FR-01: freshness is 1 / (1 + age_h / 8) ^ 1.4."""
    assert freshness(NOW, now=NOW) == pytest.approx(1.0)
    assert freshness(NOW - timedelta(hours=8), now=NOW) == pytest.approx(2**-1.4)
    assert freshness(NOW - timedelta(hours=1), now=NOW) == pytest.approx(1 / (1 + 1 / 8) ** 1.4)


def test_fr01_a_future_time_counts_as_age_zero() -> None:
    """FR-01: an item dated in the future has freshness 1."""
    assert freshness(NOW + timedelta(hours=5), now=NOW) == pytest.approx(1.0)


def test_fr01_hot_is_quality_times_freshness_times_one_plus_the_boosts() -> None:
    """FR-01: hot = (score / 100) x freshness x (1 + engagement boost + coverage boost)."""
    items = [
        make_item("a", hours_ago=2, points=100, covered_by=2),
        make_item("b", hours_ago=4, points=400),
    ]

    ranked = rank(items, scores={"a": 80, "b": 60})

    # The median of 100 and 400 is 250, so the engagement figures are 40 and 160.
    a_boost = 0.1 * math.log10(1 + 40) + 0.2
    b_boost = 0.1 * math.log10(1 + 160)
    assert hot_of(ranked, "a") == pytest.approx(
        0.8 * freshness(items[0].published_at, now=NOW) * (1 + a_boost)
    )
    assert hot_of(ranked, "b") == pytest.approx(
        0.6 * freshness(items[1].published_at, now=NOW) * (1 + b_boost)
    )


def test_fr02_a_score_of_34_is_left_out_and_35_is_kept_with_a_floor_of_35() -> None:
    """FR-02: an item scored below the floor is left out; one at the floor is kept."""
    items = [make_item("low"), make_item("edge", source_id="news")]

    ranked = rank(items, scores={"low": 34, "edge": 35}, quality_floor=35)

    assert ids_of(ranked) == ["edge"]


def test_fr03_fr05_with_judging_off_every_item_ranks_at_middle_quality_with_no_floor() -> None:
    """FR-03, FR-05: with no scores at all every item is kept and ranks at 0.5 x freshness."""
    items = [make_item("a", hours_ago=1), make_item("b", hours_ago=3, source_id="news")]

    ranked = rank(items, scores=None)

    assert ids_of(ranked) == ["a", "b"]
    assert hot_of(ranked, "a") == pytest.approx(0.5 * freshness(items[0].published_at, now=NOW))
    assert hot_of(ranked, "b") == pytest.approx(0.5 * freshness(items[1].published_at, now=NOW))


def test_fr03_fr05_with_judging_off_a_score_that_would_fall_below_the_floor_is_not_read() -> None:
    """FR-03, FR-05: with scores None the floor is not applied, whatever a score would have been."""
    items = [make_item("a")]

    ranked = rank(items, scores=None, quality_floor=100)

    assert ids_of(ranked) == ["a"]
    assert hot_of(ranked, "a") == pytest.approx(0.5 * freshness(items[0].published_at, now=NOW))


def test_fr07_with_judging_on_an_item_with_no_usable_score_ranks_at_middle_quality_with_no_floor() -> None:
    """FR-07: judging is on, one item has no score and is kept at 0.5; one scored 20 is left out."""
    items = [make_item("unscored"), make_item("scored", source_id="news")]

    ranked = rank(items, scores={"scored": 20}, quality_floor=35)

    assert ids_of(ranked) == ["unscored"]
    assert hot_of(ranked, "unscored") == pytest.approx(0.5 * freshness(items[0].published_at, now=NOW))


def test_fr08_a_source_with_a_prior_of_0_1_gives_quality_0_6_and_one_with_none_gives_0_5() -> None:
    """FR-08: middle quality is 0.5 plus the source's prior."""
    items = [make_item("adjusted", source_id="blog"), make_item("plain", source_id="news")]

    ranked = rank(items, scores=None, priors={"blog": 0.1})

    fresh = freshness(items[0].published_at, now=NOW)
    assert hot_of(ranked, "adjusted") == pytest.approx(0.6 * fresh)
    assert hot_of(ranked, "plain") == pytest.approx(0.5 * fresh)


def test_fr09_engagement_is_compared_only_with_items_of_the_same_kind() -> None:
    """FR-09: an item of another kind with huge engagement leaves the first kind's boosts unchanged."""
    first_kind = [
        make_item("a", source_id="hn-one", points=100),
        make_item("b", source_id="hn-two", points=400),
    ]
    kinds = {"hn-one": "hn", "hn-two": "hn", "blog-one": "feed", "blog-two": "feed"}
    scores = {"a": 70, "b": 70, "x": 70, "y": 70}
    before = rank(first_kind, scores=scores, kinds=kinds)

    other_kind = [
        make_item("x", source_id="blog-one", points=10**9),
        make_item("y", source_id="blog-two", points=1),
    ]
    after = rank(first_kind + other_kind, scores=scores, kinds=kinds)

    assert hot_of(after, "a") == pytest.approx(hot_of(before, "a"))
    assert hot_of(after, "b") == pytest.approx(hot_of(before, "b"))
    assert hot_of(after, "b") > hot_of(after, "a")


def test_fr09_an_item_with_no_points_uses_its_comments_and_one_with_neither_has_no_boost() -> None:
    """FR-09: engagement is points when known, else comments, else none."""
    items = [
        make_item("points", source_id="s1", points=50),
        make_item("comments", source_id="s2", comments=50),
        make_item("none", source_id="s3"),
    ]

    ranked = rank(items, scores={"points": 70, "comments": 70, "none": 70})

    fresh = freshness(items[0].published_at, now=NOW)
    # Both engaged items have 50, so the median is 50 and the engagement figure is 100.
    boost = 0.1 * math.log10(1 + 100)
    assert hot_of(ranked, "points") == pytest.approx(0.7 * fresh * (1 + boost))
    assert hot_of(ranked, "comments") == pytest.approx(0.7 * fresh * (1 + boost))
    assert hot_of(ranked, "none") == pytest.approx(0.7 * fresh)


def test_inv01_coverage_of_10_sources_gives_a_boost_of_0_3_and_2_sources_gives_0_2() -> None:
    """INV-01: the coverage boost is 0.1 per other source and never more than 0.3."""
    items = [
        make_item("ten", source_id="s1", covered_by=10),
        make_item("two", source_id="s2", covered_by=2),
        make_item("none", source_id="s3"),
    ]

    ranked = rank(items, scores={"ten": 80, "two": 80, "none": 80})

    base = 0.8 * freshness(items[0].published_at, now=NOW)
    assert hot_of(ranked, "ten") == pytest.approx(base * 1.3)
    assert hot_of(ranked, "two") == pytest.approx(base * 1.2)
    assert hot_of(ranked, "none") == pytest.approx(base)


def test_inv02_a_shuffled_copy_of_the_input_gives_the_identical_result() -> None:
    """INV-02: the order and the rank values do not depend on the order of the input."""
    items = [
        make_item(f"item-{number}", hours_ago=number / 2, source_id=f"s{number % 3}", points=number * 10)
        for number in range(1, 13)
    ]
    scores = {item.id: 30 + 5 * number for number, item in enumerate(items)}
    shuffled = items[5::2] + items[:5][::-1] + items[6::2]

    first = rank(items, scores=scores)
    second = rank(shuffled, scores=scores)

    assert [(entry.item.id, entry.hot) for entry in first] == [(entry.item.id, entry.hot) for entry in second]


def test_inv02_equal_ranks_fall_back_to_newest_first() -> None:
    """INV-02: two items dated in the future both have freshness 1; the later one comes first."""
    older = make_item("older", source_id="a", published_at=NOW + timedelta(hours=1))
    newer = make_item("newer", source_id="b", published_at=NOW + timedelta(hours=2))

    ranked = rank([older, newer], scores=None)

    assert ids_of(ranked) == ["newer", "older"]


def test_inv02_equal_ranks_and_times_fall_back_to_source_id_then_link() -> None:
    """INV-02: with equal rank and time the lower source id comes first, then the lower link."""
    stamp = NOW + timedelta(hours=1)
    items = [
        make_item("2", source_id="b", published_at=stamp),
        make_item("2", source_id="a", published_at=stamp),
        make_item("1", source_id="a", published_at=stamp),
    ]

    ranked = rank(items, scores=None)

    assert [(entry.item.source_id, entry.item.url) for entry in ranked] == [
        ("a", "https://example.com/1"),
        ("a", "https://example.com/2"),
        ("b", "https://example.com/2"),
    ]


def test_fr01_the_result_is_cut_at_max_items_keeping_the_best() -> None:
    """FR-01: only the `max_items` best-ranked items are returned."""
    items = [make_item(f"item-{number}", hours_ago=number) for number in range(1, 6)]

    ranked = rank(items, scores=None, max_items=3)

    assert ids_of(ranked) == ["item-1", "item-2", "item-3"]
