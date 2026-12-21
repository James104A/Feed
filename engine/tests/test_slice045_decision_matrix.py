"""The decision matrix of SLICE-045, rules R1 to R3: one row per case, read from the matrix's own cases.

The cases are `fixtures/slice045_matrix_cases.json`, a copy of the cell's `matrix-cases.json`. Each row builds
a refresh whose next place meets the case's conditions and runs the real `run_refresh` on it: every source is
a blog read through `fake_fetcher`, every item is published at NOW (so freshness is 1 and the base rank is
exactly the judged quality over 100), and a judging stand-in gives each item a set quality. Nothing reaches a
network or the judging service (ADR-0004).

`judged_refresh` is shared with the other SLICE-045 tests that set the qualities.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any, NamedTuple

import pytest

from feed_engine.config import Config
from feed_engine.rank import spread_multiplier
from feed_engine.refresh import Judging, run_refresh
from feed_engine.state import Budget, State
from shared_scaffolding import NOW
from slice045_scaffolding import assert_spread
from test_slice007_scenarios import StandInJudge
from test_slice037_decision_matrix import blog_feed, blog_link, distinct_title
from test_slice037_reddit_limits import TOPICS, blog_source

CASES: list[dict[str, Any]] = json.loads(
    (Path(__file__).parent / "fixtures" / "slice045_matrix_cases.json").read_text(encoding="utf-8")
)
FakeFetcherMaker = Callable[[Mapping[str, bytes | Exception]], Any]


def judged_refresh(
    fake_fetcher: FakeFetcherMaker,
    qualities: Mapping[str, Sequence[int]],
    *,
    max_items: int = 60,
    **settings: Any,
) -> dict[str, Any]:
    """Run `run_refresh` over one blog per key of `qualities`, every item published at NOW.

    Item `number` (from 1) of source `s` is the link `blog_link(s, number)`; the judging stand-in gives it
    quality `qualities[s][number - 1]`, so its base rank is that quality over 100.
    """
    by_title = {
        distinct_title(f"{source_id}-{number}"): quality
        for source_id, source_qualities in qualities.items()
        for number, quality in enumerate(source_qualities, start=1)
    }
    feeds = {source_id: blog_feed(source_id, [0] * len(values)) for source_id, values in qualities.items()}
    config = Config(
        window_hours=36,
        max_items=max_items,
        topics=TOPICS,
        sources=tuple(blog_source(source_id) for source_id in qualities),
        **settings,
    )
    state = State(
        items={},
        budget=Budget(date=NOW.date(), items_scored=0, input_tokens=0, output_tokens=0, est_usd=0),
        last_refresh=None,
    )
    judging = Judging(judge=StandInJudge(by_title), interests="I follow the Steelers.", state=state)
    return run_refresh(config, fake_fetcher(feeds), NOW, judging=judging)


class Item(NamedTuple):
    """An item as (source id, number from 1)."""

    source: str
    number: int


class Place(NamedTuple):
    """The refresh that puts a case's conditions at place `place`.

    `above` is the source of the item just above that place, `unplaced` the items not yet placed at it, best
    spread rank first, and `fills` the item that must fill it.
    """

    qualities: dict[str, list[int]]
    place: int
    above: str
    unplaced: list[Item]
    fills: Item


# Base ranks are the qualities over 100; the spread multiplier takes the second item of a source to 0.6 of its
# base rank, the third to 0.4 (FR-01).
PLACES: dict[str, Place] = {
    # Spread ranks: a1 100, b1 90, c1 80, a2 59.4. Place 1 is the best unplaced item, b1 (FR-01, FR-03).
    "R1-1": Place(
        {"a": [100, 99], "b": [90], "c": [80]},
        1,
        "a",
        [Item("b", 1), Item("c", 1), Item("a", 2)],
        Item("b", 1),
    ),
    # Spread ranks: a1 100, b1 95, b2 56.4, a2 54. Place 3 follows a2; only b2 is left (FR-01, FR-03).
    "R1-2": Place({"a": [100, 90], "b": [95, 94]}, 3, "a", [Item("b", 2)], Item("b", 2)),
    # Spread ranks: a1 100, a2 54, b1 50. Place 1 follows a1; a2 shares its source, b1 does not (INV-01).
    "R2-1": Place({"a": [100, 90], "b": [50]}, 1, "a", [Item("a", 2), Item("b", 1)], Item("b", 1)),
    # Spread ranks: a1 100, b1 60, a2 57, a3 36. Place 3 follows a2; only a3 is left (FR-04).
    "R3-1": Place({"a": [100, 95, 90], "b": [60]}, 3, "a", [Item("a", 3)], Item("a", 3)),
}


def conditions_of(case: Place) -> dict[str, str]:
    """The case's conditions as its place sets them up: what the best unplaced item and the rest are."""
    best = case.unplaced[0]
    another = any(item.source != best.source for item in case.unplaced)
    shares = best.source == case.above
    return {
        "Another source has an unplaced item": "Yes" if another else "No",
        "Best unplaced item shares the source above": "Yes" if shares else "No",
    }


def test_every_case_of_the_matrix_has_a_refresh_and_none_is_left_over() -> None:
    """FR-01, FR-03, FR-04, INV-01: the table covers each of the matrix's cases once, and each refresh
    sets up exactly the conditions its case names."""
    assert sorted(case["id"] for case in CASES) == sorted(PLACES)
    for case in CASES:
        assert conditions_of(PLACES[case["id"]]) == case["conditions"], case["id"]


@pytest.mark.parametrize("case", CASES, ids=[case["id"] for case in CASES])
def test_the_place_is_filled_as_the_matrix_says(
    case: dict[str, Any], fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """FR-01, FR-03, FR-04, INV-01: R1-1, R1-2, R2-1 and R3-1 — the place that meets the case's conditions
    is filled by the item the case's expected outcome names, and the feed file is written."""
    refresh = PLACES[case["id"]]

    feed = judged_refresh(fake_fetcher, refresh.qualities)

    # Side effect "Feed file written": the refresh publishes every item as a valid feed.
    assert_valid_feed(feed)
    assert len(feed["items"]) == sum(len(values) for values in refresh.qualities.values())
    items = feed["items"]
    assert items[refresh.place - 1]["source"]["id"] == refresh.above
    assert items[refresh.place]["url"] == blog_link(refresh.fills.source, refresh.fills.number), case[
        "expected_outcome"
    ]
    assert_spread(items)  # INV-01


def test_the_spread_multiplier_steps_down_by_half_and_never_below_the_floor() -> None:
    """FR-01: the multiplier is 1, 0.6, 0.4, 0.3 and 0.25 for places 0 to 4, and never below 0.2."""
    assert [spread_multiplier(place) for place in range(5)] == pytest.approx([1.0, 0.6, 0.4, 0.3, 0.25])
    assert spread_multiplier(60) >= 0.2
    assert all(spread_multiplier(place) >= 0.2 for place in range(61))
