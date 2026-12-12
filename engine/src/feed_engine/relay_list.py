"""The relay's list of allowed feed links, read from the file the relay is built with (SLICE-039)."""

from __future__ import annotations

from pathlib import Path
from typing import Final

RELAY_FEEDS_FILE: Final[Path] = Path("web/src/relay/relay-feeds.json")  # relative to the project root


def allowed_feeds(relay_feeds: Path) -> tuple[str, ...]:
    """The relay's list of allowed feed links, in file order, from `relay_feeds`' "allowedFeeds"."""
    raise NotImplementedError


def relay_list_problems(config_path: Path, relay_feeds: Path) -> list[str]:
    """FR-17, FR-18: f"{config_path.name}: source {source.id} has relay: true but its link is not on the
    relay's list of allowed feeds" for each relayed source missing from the list, then f"The relay's list of
    allowed feeds holds a link no source with relay: true uses: {link}" for each unused listed link; [] when
    they match."""
    raise NotImplementedError
