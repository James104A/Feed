"""Test scaffolding the SLICE-044 (daily game cards) tests share: the two games and the `games:` block."""

from __future__ import annotations

import json
from collections.abc import Sequence
from typing import Final

KRILLION: Final[tuple[str, str]] = ("Krillion", "https://krillion.io/")
DAILY_ORBS: Final[tuple[str, str]] = ("Daily Orbs", "https://dailyorbs.com/")


def games_yaml(games: Sequence[tuple[str, str]]) -> str:
    """A top-level `games:` block, one `  - { name: NAME, link: LINK }` line per (NAME, LINK), each value
    written with json.dumps so any text is valid YAML; ends with a newline."""
    lines = [f"  - {{ name: {json.dumps(name)}, link: {json.dumps(link)} }}" for name, link in games]
    return "games:\n" + "".join(f"{line}\n" for line in lines)


def with_games(feeds: str, games: Sequence[tuple[str, str]]) -> str:
    """`feeds` (a source list's text ending in a newline) with games_yaml(games) appended."""
    return feeds + games_yaml(games)
