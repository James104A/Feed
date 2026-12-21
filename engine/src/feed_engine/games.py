"""The daily game cards (SLICE-044): one feed item per listed game for the reader's day."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime
from typing import Final

from feed_engine.config import Game
from feed_engine.normalize import Item

GAMES_TOPIC_ID: Final[str] = "games"
GAMES_TOPIC_LABEL: Final[str] = "Games"
GAME_TEASER: Final[str] = "Today's puzzle"


def game_cards(games: Sequence[Game], *, now: datetime, timezone: str, first_active_hour: int) -> list[Item]:
    """FR-01 to FR-04, INV-01: one card per listed game (the first of games with the same name) for the
    day of `now` in `timezone`: title "NAME · WKD, MON D" in English short names (as
    "Krillion · Thu, Dec 17"), summary GAME_TEASER, url the game's link, topic GAMES_TOPIC_ID, source_name
    the game's name, kind "link", no image, published_at `first_active_hour`:00 that day in `timezone`,
    id the first 16 hex characters of the SHA-256 of "game", the name and the ISO day, so the same game on
    the same day has the same id. [] when `games` is empty."""
    return []
