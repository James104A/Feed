"""Choose the items that go into the feed file: inside the window, one per link per source, newest first."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime, timedelta

from feed_engine.normalize import Item


def select_items(items: Iterable[Item], *, now: datetime, window_hours: int, max_items: int) -> list[Item]:
    """Return at most `max_items` items, newest first.

    An item published more than `window_hours` before `now` is left out. A source's repeated link keeps
    the first item listed. Equal times are ordered by source id, then link.
    """
    oldest_allowed = now - timedelta(hours=window_hours)
    seen: set[tuple[str, str]] = set()
    eligible: list[Item] = []
    for item in items:
        key = (item.source_id, item.url)
        if item.published_at < oldest_allowed or key in seen:
            continue
        seen.add(key)
        eligible.append(item)
    eligible.sort(key=lambda item: (-item.published_at.timestamp(), item.source_id, item.url))
    return eligible[:max_items]
