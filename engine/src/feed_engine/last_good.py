"""Choose the settings a refresh runs with: the current pair, or the last good pair (SLICE-014).

The settings are the source list (`feeds.yaml`) and the interests file (`interests.md` beside it). They are
valid when the refresh's own loader accepts the source list and the interests file is usable. A refresh
that finds either one broken uses the last good pair, both files together; with none stored, a broken
source list is refused as before, and broken interests leave judging off.
"""

from __future__ import annotations

import tempfile
from dataclasses import dataclass
from pathlib import Path

from feed_engine.config import Config, ConfigError, load_config
from feed_engine.config_check import INTERESTS_FILE, read_interests, read_settings_text
from feed_engine.state import LastGoodConfig


@dataclass(frozen=True)
class Chosen:
    """The settings to run with.

    `interests` is None when judging must be off. `fallback` is True when the last good pair is in use.
    `keep` is the (source list text, interests text) pair to keep as the last good settings, or None.
    """

    config: Config
    interests: str | None
    fallback: bool
    keep: tuple[str, str] | None


def _fallback(stored: LastGoodConfig | None) -> Chosen | None:
    """The stored pair as the settings to run with; None when there is none or it no longer loads."""
    if stored is None:
        return None
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "feeds.yaml"
        path.write_text(stored.feeds, encoding="utf-8")
        try:
            config = load_config(path)
        except (ConfigError, ValueError):
            return None
    return Chosen(config, stored.interests, True, None)


def choose_settings(config_path: Path, stored: LastGoodConfig | None) -> Chosen:
    """Pick the settings for a refresh; a broken source list with no fallback raises the loader's error."""
    try:
        config = load_config(config_path)
    except (ConfigError, ValueError):
        fallback = _fallback(stored)
        if fallback is None:
            raise
        return fallback
    interests = read_interests(config_path.parent / INTERESTS_FILE)
    if isinstance(interests, str):
        feeds = read_settings_text(config_path)
        return Chosen(config, interests, False, (feeds, interests) if isinstance(feeds, str) else None)
    return _fallback(stored) or Chosen(config, None, False, None)
