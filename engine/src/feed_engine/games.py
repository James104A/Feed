"""The daily game cards (SLICE-044): one feed item per listed game for the reader's day."""

from __future__ import annotations

import hashlib
from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Final
from zoneinfo import ZoneInfo

from feed_engine.config import Game
from feed_engine.normalize import Item

GAMES_TOPIC_ID: Final[str] = "games"
GAMES_TOPIC_LABEL: Final[str] = "Games"
GAME_TEASER: Final[str] = "Today's puzzle"

# English short names, written out so the title never depends on the machine's locale.
_WEEKDAYS: Final[tuple[str, ...]] = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
_MONTHS: Final[tuple[str, ...]] = (
    "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
)  # fmt: skip


def game_cards(games: Sequence[Game], *, now: datetime, timezone: str, first_active_hour: int) -> list[Item]:
    """FR-01 to FR-04, INV-01: one card per listed game (the first of games with the same name) for the
    day of `now` in `timezone`: title "NAME · WKD, MON D" in English short names (as
    "Krillion · Thu, Dec 17"), summary GAME_TEASER, url the game's link, topic GAMES_TOPIC_ID, source_name
    the game's name, kind "link", no image, published_at `first_active_hour`:00 that day in `timezone`,
    id the first 16 hex characters of the SHA-256 of "game", the name and the ISO day, so the same game on
    the same day has the same id. [] when `games` is empty."""
    zone = ZoneInfo(timezone)
    day = now.astimezone(zone).date()
    published_at = datetime(day.year, day.month, day.day, first_active_hour, tzinfo=zone).astimezone(UTC)
    when = f"{_WEEKDAYS[day.weekday()]}, {_MONTHS[day.month - 1]} {day.day}"
    cards: list[Item] = []
    seen: set[str] = set()
    for game in games:
        if game.name in seen:
            continue
        seen.add(game.name)
        cards.append(
            Item(
                id=_digest("game", game.name, day.isoformat())[:16],
                title=f"{game.name} · {when}",
                url=game.link,
                source_id="game-" + _digest(game.name)[:16],
                source_name=game.name,
                topic=GAMES_TOPIC_ID,
                published_at=published_at,
                summary=GAME_TEASER,
                kind="link",
            )
        )
    return cards


def _digest(*parts: str) -> str:
    """The SHA-256 of the parts, joined by a character no name or date holds, as hex."""
    return hashlib.sha256("\x1f".join(parts).encode("utf-8")).hexdigest()
