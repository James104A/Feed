"""One refresh: read every source, keep the eligible items, judge new ones and build the feed dictionary."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from feed_engine.build import build_feed
from feed_engine.clean import clean_items
from feed_engine.config import Config, Source
from feed_engine.fetch import Fetcher, FetchError, PageFetcher
from feed_engine.games import game_cards
from feed_engine.normalize import Item, SourceUnreadable, normalize_source
from feed_engine.previews import look_up_previews, prune_previews
from feed_engine.rank import (
    Ranked,
    keep_within_limits,
    merge_cards,
    place_items,
    rank_items,
    reddit_limit,
    source_limit,
    spread_rank,
)
from feed_engine.score import Judge, judge_items
from feed_engine.selection import select_items
from feed_engine.sources.reddit import RedditReader, parse_feed
from feed_engine.sources.x import XReader, parse_answer, post_items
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


@dataclass(frozen=True)
class Pictures:
    """What a refresh needs to look up preview pictures.

    `pages` fetches an article page, `state` is what the engine remembers between refreshes (its
    `previews` the refresh updates) and `clock` returns seconds, to hold the time spent on lookups.
    """

    pages: PageFetcher
    state: State
    clock: Callable[[], float]


def _read_source(source: Source, fetcher: Fetcher, reddit: RedditReader | None) -> list[Item]:
    """Read one source: a Reddit source through `reddit` when there is one, else from its fetched feed."""
    if source.kind != "reddit":
        return normalize_source(source, fetcher.fetch(source))
    if reddit is not None:
        return reddit.posts(source)
    return parse_feed(source, fetcher.fetch(source))


def _read_x(
    source: Source, fetcher: Fetcher, x: XReader | None, now: datetime
) -> tuple[list[Item], str | None]:
    """The posts of an X source and why it is failing, if it is: posts kept from earlier refreshes are still
    shown when X refuses. Without a reader the source is read from the `fetcher`'s saved answer."""
    if x is not None:
        return x.posts(source)
    return post_items(source, parse_answer(source.account or "", fetcher.fetch(source), now).posts), None


def run_refresh(
    config: Config,
    fetcher: Fetcher,
    now: datetime,
    judging: Judging | None = None,
    reddit: RedditReader | None = None,
    pictures: Pictures | None = None,
    x: XReader | None = None,
) -> dict[str, Any]:
    """Read each source once and return the feed dictionary.

    A source that cannot be fetched or read is listed as failing and never stops the run. With no
    `judging`, every new item is left unjudged and the feed reports AI off. Reddit sources are read
    through `reddit`; without one they are read from the `fetcher`'s feed bytes. With `pictures`, each
    published item that has no picture and was not looked up before gets its article's preview picture;
    without it nothing is looked up. X sources are read through
    `x`, which keeps their posts and the day's count in the state; without one they are read from the
    `fetcher`'s saved answers.
    """
    items: list[Item] = []
    failing: list[tuple[str, str]] = []
    for source in config.sources:
        try:
            if source.kind == "x":
                posts, problem = _read_x(source, fetcher, x, now)
                items.extend(posts)
                if problem is not None:
                    failing.append((source.id, problem))
            else:
                items.extend(_read_source(source, fetcher, reddit))
        except (FetchError, SourceUnreadable) as error:
            failing.append((source.id, str(error)))
    cleaned = clean_items(
        items,
        min_scores={source.id: source.min_score for source in config.sources},
        now=now,
        window_hours=config.window_hours,
    )
    # Every eligible item is judged and ranked before the cut. They come newest first, so the judging
    # limits favour new items.
    eligible = select_items(cleaned, now=now, window_hours=config.window_hours, max_items=None)
    reasons: dict[str, str] | None = None
    ai_on = False
    scores: dict[str, int] | None = None
    if judging is not None:
        outcome = judge_items(
            eligible,
            paywalled={source.id: source.paywalled for source in config.sources},
            state=judging.state,
            judge=judging.judge,
            interests=judging.interests,
            ai=config.ai,
            now=now,
        )
        reasons, ai_on = outcome.reasons, outcome.ai_on
        if judging.judge is not None:
            scores = _usable_scores(eligible, judging.state)
    every_ranked = rank_items(
        eligible,
        now=now,
        scores=scores,
        priors={source.id: source.prior for source in config.sources},
        kinds={source.id: source.kind for source in config.sources},
        quality_floor=config.quality_floor,
        max_items=len(eligible),
    )
    # SLICE-045 FR-01 to FR-04: keep the items of best spread rank within every source's limit and the Reddit
    # limit, then the cut at max_items, and place them so neighbours do not share a source.
    reddit_sources = [source for source in config.sources if source.kind == "reddit"]
    feed_source_limit = source_limit(config.source_share, config.max_items)
    kept = keep_within_limits(
        spread_rank(every_ranked),
        max_items=config.max_items,
        reddit_sources=frozenset(source.id for source in reddit_sources),
        reddit_limit=reddit_limit(config.reddit_share, config.max_items),
        source_limits={
            source.id: min(feed_source_limit, source.max_items or feed_source_limit)
            for source in config.sources
        },
    )
    ranked = place_items(kept)
    base_ranks = {entry.item.id: entry.hot for entry in every_ranked}
    published = [entry.item for entry in ranked]
    if pictures is not None:
        published = look_up_previews(published, pictures.state, pictures.pages, now, pictures.clock)
        pictures.state.previews = prune_previews(pictures.state.previews, eligible, now, config.window_hours)
    # SLICE-044 FR-05, INV-02, INV-04: the daily game cards come on top of the cut. They are made after the
    # SLICE-045 steps, so they take no place, no limit and no spreading, and are never judged or looked up.
    cards = game_cards(
        config.games, now=now, timezone=config.timezone, first_active_hour=config.first_active_hour
    )
    card_ranks = rank_items(
        cards,
        now=now,
        scores=None,
        priors={},
        kinds={},
        quality_floor=0,
        max_items=len(cards),
    )
    merged = merge_cards([Ranked(item, base_ranks[item.id]) for item in published], card_ranks)
    return build_feed(
        config,
        now,
        [entry.item for entry in merged],
        failing,
        reasons=reasons,
        ai_on=ai_on,
        rank_scores={entry.item.id: entry.hot for entry in merged},
    )


def _usable_scores(items: list[Item], state: State) -> dict[str, int]:
    """Return the quality score kept in `state` for each item that has one."""
    stored = ((item.id, state.items.get(item.id)) for item in items)
    return {
        item_id: found.score for item_id, found in stored if found is not None and found.score is not None
    }
