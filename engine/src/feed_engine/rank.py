"""Rank items by quality x freshness with engagement and coverage boosts (ADR-0009).

Everything here is pure: the same items, the same `now` and the same settings always give the same
order, whatever order the items arrive in.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime

from feed_engine.normalize import Item

MIDDLE_QUALITY = 0.5
_HALF_LIFE_HOURS = 8.0
_DECAY_POWER = 1.4
_MAX_ENGAGEMENT_BOOST = 0.5
_MAX_COVERAGE_BOOST = 0.3
_DEFAULT_KIND = "feed"
# FR-01: fixed spreading values, the step of 0.5 and the floor of 0.2 (settings are SLICE-046).
_SPREAD_STEP = 0.5
_SPREAD_FLOOR = 0.2
_SPREAD_RANGE = 1 - _SPREAD_FLOOR


@dataclass(frozen=True)
class Ranked:
    """An item and its rank (`hot`): the larger, the nearer the top."""

    item: Item
    hot: float


def freshness(published_at: datetime, *, now: datetime) -> float:
    """Return 1 / (1 + age_h / 8) ^ 1.4; a time in the future counts as age 0."""
    age_hours = max(0.0, (now - published_at).total_seconds() / 3600)
    return float(1 / (1 + age_hours / _HALF_LIFE_HOURS) ** _DECAY_POWER)


def coverage_boost(covered_by: int) -> float:
    """Return 0.1 for each other source that carried the story, at most 0.3."""
    return min(_MAX_COVERAGE_BOOST, 0.1 * covered_by)


def _engagement(item: Item) -> int:
    """Return an item's points when known, else its comment count, else 0 (none)."""
    if item.score is not None:
        return item.score
    return item.comments or 0


def engagement_boosts(items: Iterable[Item], kinds: Mapping[str, str]) -> dict[str, float]:
    """Return each item's engagement boost, from 0 to 0.5, by item id.

    An item's engagement is compared only with the median of the items of the same kind that have any.
    """
    items = list(items)
    by_kind: dict[str, list[int]] = {}
    for item in items:
        engagement = _engagement(item)
        if engagement > 0:
            by_kind.setdefault(kinds.get(item.source_id, _DEFAULT_KIND), []).append(engagement)
    medians = {kind: statistics.median(values) for kind, values in by_kind.items()}

    boosts: dict[str, float] = {}
    for item in items:
        engagement = _engagement(item)
        if engagement <= 0:
            boosts[item.id] = 0.0
            continue
        median = medians[kinds.get(item.source_id, _DEFAULT_KIND)]
        normalized = 100 * engagement / median
        boosts[item.id] = min(_MAX_ENGAGEMENT_BOOST, 0.1 * math.log10(1 + normalized))
    return boosts


def rank_items(
    items: Iterable[Item],
    *,
    now: datetime,
    scores: Mapping[str, int] | None,
    priors: Mapping[str, float],
    kinds: Mapping[str, str],
    quality_floor: int,
    max_items: int,
) -> list[Ranked]:
    """Return the best `max_items` items with their ranks, best first.

    `scores` is None when judging is off: every item then ranks at a middle quality plus its source's
    prior and no floor applies. Otherwise it maps an item id to its usable score; an item missing from
    it is ranked the same way, and an item scored below `quality_floor` is left out. Equal ranks are
    ordered newest first, then by source id, then by link.
    """
    items = list(items)
    engagement = engagement_boosts(items, kinds)
    ranked: list[Ranked] = []
    for item in items:
        score = None if scores is None else scores.get(item.id)
        if score is None:
            quality = MIDDLE_QUALITY + priors.get(item.source_id, 0.0)
        elif score < quality_floor:
            continue
        else:
            quality = score / 100
        boost = engagement[item.id] + coverage_boost(len(item.also_covered_by))
        ranked.append(Ranked(item, quality * freshness(item.published_at, now=now) * (1 + boost)))
    ranked.sort(key=_order_key)
    return ranked[:max_items]


def spread_multiplier(place: int) -> float:
    """FR-01: 0.8 x 0.5 ^ place + 0.2 for an item at `place` among its source's items (0 is the first):
    1, 0.6, 0.4, 0.3, 0.25 and so on, never below 0.2."""
    return _SPREAD_RANGE * _SPREAD_STEP ** max(0, place) + _SPREAD_FLOOR


def _order_key(entry: Ranked) -> tuple[float, float, str, str]:
    """The shipped order of equal ranks: newest first, then by source id, then by link."""
    return (-entry.hot, -entry.item.published_at.timestamp(), entry.item.source_id, entry.item.url)


def spread_rank(ranked: Sequence[Ranked]) -> list[Ranked]:
    """FR-01, INV-02, INV-04: give each entry of `ranked` (every eligible item in rank order) its spread rank,
    its rank times the multiplier for its place among its source's items counted in that order, and return
    the entries best spread rank first, ties ordered as `rank_items` orders them."""
    places: dict[str, int] = {}
    spread: list[Ranked] = []
    for entry in ranked:
        place = places.get(entry.item.source_id, 0)
        places[entry.item.source_id] = place + 1
        spread.append(Ranked(entry.item, entry.hot * spread_multiplier(place)))
    spread.sort(key=_order_key)
    return spread


def place_items(kept: Sequence[Ranked]) -> list[Ranked]:
    """FR-03, FR-04, INV-01: fill each place from the top with the first of the still unplaced entries of
    `kept` (best spread rank first) whose source differs from the entry just above; when every one left
    shares that source, with the first of them."""
    unplaced = list(kept)
    placed: list[Ranked] = []
    while unplaced:
        above = placed[-1].item.source_id if placed else None
        index = next((at for at, entry in enumerate(unplaced) if entry.item.source_id != above), 0)
        placed.append(unplaced.pop(index))
    return placed


def merge_cards(placed: Sequence[Ranked], cards: Iterable[Ranked]) -> list[Ranked]:
    """SLICE-044 FR-05, INV-02: return `placed` (the placed articles, in their placed order, each with its
    base rank) with each of `cards` (each with its rank) put directly above the first article that the
    shipped order of equal ranks (`_order_key`) puts after it; cards that order after every article go at
    the end. The articles keep their order; the cards are taken best first by `_order_key`."""
    article_keys = [_order_key(entry) for entry in placed]
    above: dict[int, list[Ranked]] = {}
    for card in sorted(cards, key=_order_key):
        key = _order_key(card)
        at = next((index for index, other in enumerate(article_keys) if other > key), len(placed))
        above.setdefault(at, []).append(card)
    merged: list[Ranked] = []
    for index, article in enumerate(placed):
        merged.extend(above.get(index, []))
        merged.append(article)
    merged.extend(above.get(len(placed), []))
    return merged


def reddit_limit(reddit_share: int, max_items: int) -> int:
    """FR-02: reddit_share percent of max_items, rounded down."""
    return reddit_share * max_items // 100


def source_limit(source_share: int, max_items: int) -> int:
    """FR-02: source_share percent of max_items, rounded down; 1 when that is less than 1."""
    return max(1, source_share * max_items // 100)


def keep_within_limits(
    ranked: Sequence[Ranked],
    *,
    max_items: int,
    reddit_sources: frozenset[str],
    reddit_limit: int,
    source_limits: Mapping[str, int],
) -> list[Ranked]:
    """FR-01, INV-01, INV-02, INV-05: walk `ranked` best first, pass over each item whose source has
    reached `source_limits[source]` (any source), or whose source is in `reddit_sources` when the Reddit
    count has reached `reddit_limit`, and stop at `max_items` kept items. Order is kept."""
    kept: list[Ranked] = []
    reddit_kept = 0
    kept_by_source: dict[str, int] = {}
    for entry in ranked:
        if len(kept) >= max_items:
            break
        source = entry.item.source_id
        own_limit = source_limits.get(source)
        from_source = kept_by_source.get(source, 0)
        if own_limit is not None and from_source >= own_limit:
            continue
        if source in reddit_sources:
            if reddit_kept >= reddit_limit:
                continue
            reddit_kept += 1
        kept_by_source[source] = from_source + 1
        kept.append(entry)
    return kept
