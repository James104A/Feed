"""The relay's list of allowed feed links, read from the file the relay is built with (SLICE-039)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Final

from feed_engine.config import ConfigError, load_config

RELAY_FEEDS_FILE: Final[Path] = Path("web/src/relay/relay-feeds.json")  # relative to the project root


def allowed_feeds(relay_feeds: Path) -> tuple[str, ...]:
    """The relay's list of allowed feed links, in file order, from `relay_feeds`' "allowedFeeds"."""
    listed = json.loads(relay_feeds.read_text(encoding="utf-8"))["allowedFeeds"]
    return tuple(str(link) for link in listed)


def relay_list_problems(config_path: Path, relay_feeds: Path) -> list[str]:
    """FR-17, FR-18: f"{config_path.name}: source {source.id} has relay: true but its link is not on the
    relay's list of allowed feeds" for each relayed source missing from the list, then f"The relay's list of
    allowed feeds holds a link no source with relay: true uses: {link}" for each unused listed link; [] when
    they match."""
    try:
        relayed = [source for source in load_config(config_path).sources if source.relay_url is not None]
    except ConfigError as error:
        return [f"{config_path.name}: {error}"]
    listed = allowed_feeds(relay_feeds)
    problems = [
        f"{config_path.name}: source {source.id} has relay: true but its link is not on the relay's list "
        "of allowed feeds"
        for source in relayed
        if source.url not in listed
    ]
    used = {source.url for source in relayed}
    problems.extend(
        f"The relay's list of allowed feeds holds a link no source with relay: true uses: {link}"
        for link in listed
        if link not in used
    )
    return problems
