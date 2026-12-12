"""The cleaning stage: leave out junk and merge the same story told by several sources.

All functions are pure. Feed text is only compared here, never interpreted (ADR-0006).
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime, timedelta
from urllib.parse import urlsplit

from feed_engine.normalize import Item

SAME_STORY_WINDOW = timedelta(hours=24)
_TRACKING_PARAMETERS = frozenset({"fbclid", "gclid", "mc_cid", "mc_eid", "igshid", "ref", "ref_src"})
_WORD = re.compile(r"[^\W_]+")


def _is_tracking(parameter: str) -> bool:
    name = parameter.partition("=")[0].lower()
    return name.startswith("utm_") or name in _TRACKING_PARAMETERS


def canonical_link(link: str) -> str:
    """Return the key under which two links to the same page are equal.

    The host is lower-cased and loses a leading "www.", the trailing slash of the path is removed and the
    tracking parameters are dropped; other query parameters stay in order.
    """
    parts = urlsplit(link)
    host = parts.netloc.lower().removeprefix("www.")
    parameters = [part for part in parts.query.split("&") if part and not _is_tracking(part)]
    query = "&".join(parameters)
    key = f"{parts.scheme}://{host}{parts.path.rstrip('/')}"
    if query:
        key += f"?{query}"
    if parts.fragment:
        key += f"#{parts.fragment}"
    return key


def _words(title: str) -> frozenset[str]:
    return frozenset(_WORD.findall(title.lower()))


def _same_story(
    first_words: frozenset[str], first_time: datetime, second_words: frozenset[str], second_time: datetime
) -> bool:
    if abs(first_time - second_time) > SAME_STORY_WINDOW:
        return False
    union = len(first_words | second_words)
    return union > 0 and 5 * len(first_words & second_words) >= 3 * union


def headlines_match(first: Item, second: Item) -> bool:
    """Return whether two items tell one story: published within 24 hours, headlines sharing 60% of words."""
    return _same_story(_words(first.title), first.published_at, _words(second.title), second.published_at)


def _find(parents: list[int], index: int) -> int:
    while parents[index] != index:
        parents[index] = parents[parents[index]]
        index = parents[index]
    return index


def _kept(members: Sequence[Item]) -> Item:
    """Pick the member with the most engagement; the earliest member when scores are equal or unknown."""
    best = members[0]
    for member in members[1:]:
        if member.score is not None and best.score is not None and member.score > best.score:
            best = member
    return best


def _merge(members: list[Item]) -> Item:
    members.sort(key=lambda item: (item.published_at, item.source_id, item.url))
    kept = _kept(members)
    names: list[str] = []
    for member in members:
        if member.source_id == kept.source_id or member.source_name == kept.source_name:
            continue
        if member.source_name not in names:
            names.append(member.source_name)
    return replace(kept, also_covered_by=tuple(names)) if names else kept


def clean_items(
    items: Sequence[Item], *, min_scores: Mapping[str, int | None], now: datetime, window_hours: int
) -> list[Item]:
    """Return `items` without junk and with each story told by several sources merged into one item.

    Left out: removed and picture-only posts, posts scored below their source's minimum, posts older
    than the window, and a source's repeat of a link it listed before. The rest are grouped when their
    canonical links are equal or their headlines match, and one item per group is kept, naming the
    other sources in `also_covered_by`. The items come back in the order of the first-listed member of
    each group, so items that are not merged keep the order they were given.
    """
    oldest_allowed = now - timedelta(hours=window_hours)
    listed: set[tuple[str, str]] = set()
    eligible: list[Item] = []
    for item in items:
        minimum = min_scores.get(item.source_id)
        if (
            item.removed
            or item.picture_only
            or item.published_at < oldest_allowed
            or (minimum is not None and item.score is not None and item.score < minimum)
        ):
            continue
        key = (item.source_id, canonical_link(item.url))
        if key in listed:
            continue
        listed.add(key)
        eligible.append(item)

    parents = list(range(len(eligible)))
    first_with_link: dict[str, int] = {}
    for index, item in enumerate(eligible):
        link_owner = first_with_link.setdefault(canonical_link(item.url), index)
        parents[_find(parents, index)] = _find(parents, link_owner)
    words = [_words(item.title) for item in eligible]
    for later in range(len(eligible)):
        for earlier in range(later):
            if _same_story(
                words[earlier], eligible[earlier].published_at, words[later], eligible[later].published_at
            ):
                parents[_find(parents, later)] = _find(parents, earlier)

    groups: dict[int, list[Item]] = {}
    for index, item in enumerate(eligible):
        groups.setdefault(_find(parents, index), []).append(item)
    return [_merge(members) for members in groups.values()]
