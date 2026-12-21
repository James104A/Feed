"""SLICE-044 AC-02: a new day brings a new card (FR-01, FR-02, INV-01)."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from feed_engine.config import Config, Game, Source, Topic
from feed_engine.refresh import run_refresh
from slice044_scaffolding import KRILLION

NEW_YORK = ZoneInfo("America/New_York")
THURSDAY = datetime(2026, 12, 17, 10, 0, tzinfo=NEW_YORK)
FRIDAY = datetime(2026, 12, 18, 7, 0, tzinfo=NEW_YORK)
BLOG = Source(id="example-blog", url="https://example.com/blog.xml", topic="ai", paywalled=False)
CONFIG = Config(
    window_hours=36,
    max_items=60,
    topics=(Topic(id="ai", label="AI"),),
    sources=(BLOG,),
    games=(Game(name=KRILLION[0], link=KRILLION[1]),),
    timezone="America/New_York",
    first_active_hour=6,
)


def refresh_at(now: datetime, rss: Callable[..., bytes], fake_fetcher: Callable[..., Any]) -> dict[str, Any]:
    entry = {
        "title": "Blog one",
        "link": "https://example.com/blog-one",
        "published": now - timedelta(hours=2),
        "description": "A teaser.",
    }
    fetcher = fake_fetcher({BLOG.id: rss("Example Blog", [entry])})
    return run_refresh(CONFIG, fetcher, now)


def krillion_cards(feed: dict[str, Any]) -> list[dict[str, Any]]:
    return [item for item in feed["items"] if item["source"]["name"] == "Krillion"]


def test_ac02_a_new_day_brings_a_new_card_fr01_fr02_inv01(
    rss: Callable[..., bytes],
    fake_fetcher: Callable[..., Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-02 (FR-01, FR-02, INV-01): the next day's feed holds one Krillion card, titled for that day,
    with an id different from the first day's card."""
    first = refresh_at(THURSDAY, rss, fake_fetcher)
    assert_valid_feed(first)
    # FR-02: the first card is titled "Krillion · Thu, Dec 17".
    first_cards = krillion_cards(first)
    assert [card["title"] for card in first_cards] == ["Krillion · Thu, Dec 17"]

    second = refresh_at(FRIDAY, rss, fake_fetcher)
    assert_valid_feed(second)
    second_cards = krillion_cards(second)

    # INV-01: no more than one card for the game on the day; FR-01: the day's card is added.
    assert len(second_cards) == 1
    # FR-02: the title carries the new weekday, month and day.
    assert second_cards[0]["title"] == "Krillion · Fri, Dec 18"
    assert second_cards[0]["id"] != first_cards[0]["id"]
    assert not any(item["title"] == "Krillion · Thu, Dec 17" for item in second["items"])
