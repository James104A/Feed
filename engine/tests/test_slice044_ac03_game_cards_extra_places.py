"""AC-03 (FR-01, INV-02): game cards are extra places, not taken from the articles' places.

Runs the real `run_refresh` on a fake fetcher, so nothing reaches a network. Judging is off, so items rank by
freshness alone. The feeds and sources are built with the helpers of the SLICE-037 tests.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Mapping
from typing import Any

from feed_engine.config import Config, Game, Source, Topic
from feed_engine.refresh import run_refresh
from shared_scaffolding import NOW
from slice044_scaffolding import DAILY_ORBS, KRILLION
from test_slice037_decision_matrix import blog_feed, reddit_feed
from test_slice037_reddit_limits import blog_source, subreddit_source

FakeFetcherMaker = Callable[[Mapping[str, bytes | Exception]], Any]
TOPICS = (Topic(id="reddit", label="Reddit"), Topic(id="ai", label="AI"))


def refresh(fake_fetcher: FakeFetcherMaker, games: tuple[tuple[str, str], ...]) -> dict[str, Any]:
    """Run `run_refresh` with max_items 60 and source_share 15 (9 per source) over 12 article sources that
    send 100 eligible items, none of them more than 9 (eight of 9 items, four of 7), and a Reddit source
    of 4 posts under its own limit of 5, with `games` listed."""
    feeds: dict[str, bytes] = {}
    sources: list[Source] = []
    minute = 10
    for index in range(12):
        source = blog_source(f"blog-{index}")
        count = 9 if index < 8 else 7
        feeds[source.id] = blog_feed(source.id, [minute + 3 * number for number in range(count)])
        sources.append(source)
        minute += 1
    reddit = subreddit_source("sub0", max_items=5)
    feeds[reddit.id] = reddit_feed("sub0", [15, 45, 75, 105])
    sources.append(reddit)
    config = Config(
        window_hours=36,
        max_items=60,
        source_share=15,
        topics=TOPICS,
        sources=tuple(sources),
        games=tuple(Game(name=name, link=link) for name, link in games),
    )
    return run_refresh(config, fake_fetcher(feeds), NOW)


def per_source(items: list[dict[str, Any]]) -> Counter[str]:
    return Counter(item["source"]["id"] for item in items)


def test_ac03_game_cards_are_extra_places(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-03 (FR-01, INV-02): max_items 60, the two games listed, and 100 eligible items from 12 sources,
    none of them with more than 9, and a Reddit source under its own limit. The feed holds 62 items: 60
    articles and the 2 game cards. Every source keeps the items it had with no games listed, and
    status.item_count is 62.
    """
    without = refresh(fake_fetcher, ())
    feed = refresh(fake_fetcher, (KRILLION, DAILY_ORBS))

    assert_valid_feed(feed)
    assert feed["status"]["sources_failing"] == []
    cards = [item for item in feed["items"] if item["topic"] == "games"]
    articles = [item for item in feed["items"] if item["topic"] != "games"]
    # FR-01: one card for each listed game.
    assert sorted(card["source"]["name"] for card in cards) == [DAILY_ORBS[0], KRILLION[0]]
    # INV-02: the cards take none of the 60 places.
    assert len(articles) == 60
    assert len(feed["items"]) == 62
    assert feed["status"]["item_count"] == 62
    # INV-02: the cards count toward no source limit or the Reddit limit; every source keeps its items.
    assert [item for item in without["items"] if item["topic"] == "games"] == []
    assert len(without["items"]) == 60
    assert per_source(articles) == per_source(without["items"])
    assert [item["id"] for item in articles] == [item["id"] for item in without["items"]]
    assert max(per_source(articles).values()) <= 9
    # The Reddit source stays within its own limit of 5 (SLICE-045 spreading may cut its 4th post at
    # max_items, with or without games: the equality above is what INV-02 asks for).
    assert 0 < per_source(articles)["reddit-sub0"] <= 5
