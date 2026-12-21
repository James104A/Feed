"""AC-09 of SLICE-044, run through the `feed-engine refresh` command in sample-feeds mode.

The journey runs the refresh command (`feed_engine.cli.main`) twice from inside a temporary folder, so the
source list is named "feeds.yaml" exactly as the reader's command names it: first on a good source list that
lists Krillion, which becomes the last good settings, then on one that also lists a game whose name is 61
characters. The refresh reads saved sample feeds, so nothing reaches a network (ADR-0004).
"""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import timedelta
from pathlib import Path

import pytest

from shared_scaffolding import NOW
from slice044_scaffolding import KRILLION, with_games
from test_slice037_settings import prepare, refresh_command, source_list

LONG_NAME = "N" * 61


def test_ac09_a_bad_games_list_with_last_good_settings_still_completes_the_refresh(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-09 (FR-08, INV-03): last good settings exist; the source list then lists a game whose name is 61
    characters long; the command ends successfully (exit 0, stderr empty), writes a valid feed built from the
    last good settings, and the status line ends with " · Using last good config". FR-08: the games list is
    treated as broken, so the last good settings are used. INV-03: no feed is built from the game with the
    61-character name, and the last good source list is kept as it was.
    """
    # 1. A refresh on a good source list that lists Krillion keeps it as the last good settings.
    good = with_games(source_list(), [KRILLION])
    prepare(tmp_path, monkeypatch, good)
    assert refresh_command() == 0
    state = json.loads((tmp_path / "state" / "items.json").read_text(encoding="utf-8"))
    assert state["last_good_config"]["feeds"] == good

    # 2. The source list now also lists a game whose name is 61 characters long.
    (tmp_path / "feeds.yaml").write_text(
        with_games(source_list(), [KRILLION, (LONG_NAME, "https://long.example/")]), encoding="utf-8"
    )
    capsys.readouterr()

    code = refresh_command((NOW + timedelta(hours=1)).isoformat())

    captured = capsys.readouterr()
    assert code == 0
    assert captured.err == ""
    feed = json.loads((tmp_path / "site" / "data" / "feed.json").read_text(encoding="utf-8"))
    assert_valid_feed(feed)
    assert f" · {feed['status']['config_note']}".endswith(" · Using last good config")
    # INV-03: no item carries the 61-character name.
    for item in feed["items"]:
        assert LONG_NAME not in json.dumps(item)
    state = json.loads((tmp_path / "state" / "items.json").read_text(encoding="utf-8"))
    assert state["last_good_config"]["feeds"] == good
