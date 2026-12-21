"""AC-01: each listed game gets one card for the day (FR-01, FR-02, FR-03, FR-04, FR-07, INV-01)."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from feed_engine.config import Config, Game, Source, Topic
from feed_engine.refresh import run_refresh
from slice044_scaffolding import DAILY_ORBS, KRILLION

NEW_YORK = ZoneInfo("America/New_York")
MORNING = datetime(2026, 12, 17, 10, 0, tzinfo=NEW_YORK)
AFTERNOON = datetime(2026, 12, 17, 14, 0, tzinfo=NEW_YORK)
SIX_AM = datetime(2026, 12, 17, 6, 0, tzinfo=NEW_YORK)
BLOG = Source(id="example-blog", url="https://example.com/blog.xml", topic="ai", paywalled=False)


def config(games: tuple[tuple[str, str], ...]) -> Config:
    return Config(
        window_hours=36,
        max_items=60,
        topics=(Topic(id="ai", label="AI"),),
        sources=(BLOG,),
        games=tuple(Game(name=name, link=link) for name, link in games),
        timezone="America/New_York",
        first_active_hour=6,
    )


def refresh(
    games: tuple[tuple[str, str], ...],
    now: datetime,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[..., Any],
    assert_valid_feed: Callable[[object], None],
) -> dict[str, Any]:
    article = {
        "title": "An article",
        "link": "https://example.com/an-article",
        "published": now - timedelta(hours=2),
        "description": "A teaser.",
    }
    fetcher = fake_fetcher({BLOG.id: rss("Example Blog", [article])})
    feed = run_refresh(config(games), fetcher, now)
    assert_valid_feed(feed)
    return feed


def cards(feed: dict[str, Any], name: str) -> list[dict[str, Any]]:
    return [item for item in feed["items"] if item["source"]["name"] == name and item["topic"] == "games"]


def test_ac01_each_listed_game_gets_one_card_for_the_day_on_every_refresh(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-01, FR-01, FR-02, FR-03, FR-04, FR-07: one card per game, same id at 10:00 and 14:00."""
    games = (KRILLION, DAILY_ORBS)
    ids: dict[str, list[str]] = {name: [] for name, _ in games}
    for now in (MORNING, AFTERNOON):
        feed = refresh(games, now, rss, fake_fetcher, assert_valid_feed)
        titled = [item for item in feed["items"] if item["topic"] == "games"]
        assert len(titled) == 2
        for name, link in games:
            found = cards(feed, name)
            assert len(found) == 1
            card = found[0]
            assert card["title"] == f"{name} · Thu, Dec 17"  # FR-02
            assert card["summary"] == "Today's puzzle"  # FR-03
            assert "image" not in card  # FR-03
            assert card["topic"] == "games"  # FR-03
            assert card["source"]["name"] == name  # FR-03
            assert card["url"] == link  # FR-03
            assert datetime.fromisoformat(card["published_at"]) == SIX_AM  # FR-04
            ids[name].append(card["id"])
        assert feed["topics"][-1] == {"id": "games", "label": "Games"}  # FR-07
    for name, _ in games:
        assert ids[name][0] == ids[name][1]  # same id on both refreshes
    assert ids["Krillion"][0] != ids["Daily Orbs"][0]


def test_inv01_a_game_listed_twice_still_gives_one_card(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any], assert_valid_feed: Callable[[object], None]
) -> None:
    """INV-01: a published feed holds at most one card for a game on a day, FR-01 per listed game."""
    feed = refresh((KRILLION, DAILY_ORBS, KRILLION), MORNING, rss, fake_fetcher, assert_valid_feed)

    assert len(cards(feed, "Krillion")) == 1
    assert len(cards(feed, "Daily Orbs")) == 1
    assert len([item for item in feed["items"] if item["topic"] == "games"]) == 2
