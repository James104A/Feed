"""One refresh: read every source, keep the eligible items, judge new ones and build the feed dictionary."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

from feed_engine.build import build_feed
from feed_engine.clean import clean_items
from feed_engine.config import Config
from feed_engine.fetch import Fetcher, FetchError
from feed_engine.normalize import Item, SourceUnreadable, normalize_source
from feed_engine.score import Judge, judge_items
from feed_engine.selection import select_items
from feed_engine.state import State


@dataclass(frozen=True)
class Judging:
    """What a refresh needs to judge new items.

    `judge` is None without one, `interests` is the reader's interests text, and `state` is what the
    engine remembers between refreshes, which the refresh updates.
    """

    judge: Judge | None
    interests: str
    state: State


def run_refresh(
    config: Config, fetcher: Fetcher, now: datetime, judging: Judging | None = None
) -> dict[str, Any]:
    """Read each source once and return the feed dictionary.

    A source that cannot be fetched or read is listed as failing and never stops the run. With no
    `judging`, every new item is left unjudged and the feed reports AI off.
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
    if judging is None:
        return build_feed(config, now, selected, failing)
    outcome = judge_items(
        selected,
        paywalled={source.id: source.paywalled for source in config.sources},
        state=judging.state,
        judge=judging.judge,
        interests=judging.interests,
        ai=config.ai,
        now=now,
    )
    return build_feed(config, now, selected, failing, reasons=outcome.reasons, ai_on=outcome.ai_on)
