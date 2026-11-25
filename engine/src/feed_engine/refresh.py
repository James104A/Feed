"""One refresh: read every source, keep the eligible items, and build the feed dictionary."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from feed_engine.build import build_feed
from feed_engine.clean import clean_items
from feed_engine.config import Config
from feed_engine.fetch import Fetcher, FetchError
from feed_engine.normalize import Item, SourceUnreadable, normalize_source
from feed_engine.selection import select_items


def run_refresh(config: Config, fetcher: Fetcher, now: datetime) -> dict[str, Any]:
    """Read each source once and return the feed dictionary.

    A source that cannot be fetched or read is listed as failing and never stops the run.
    """
    items: list[Item] = []
    failing: list[tuple[str, str]] = []
    for source in config.sources:
        try:
            items.extend(normalize_source(source, fetcher.fetch(source)))
        except (FetchError, SourceUnreadable) as error:
            failing.append((source.id, str(error)))
    cleaned = clean_items(
        items,
        min_scores={source.id: source.min_score for source in config.sources},
        now=now,
        window_hours=config.window_hours,
    )
    selected = select_items(cleaned, now=now, window_hours=config.window_hours, max_items=config.max_items)
    return build_feed(config, now, selected, failing)
