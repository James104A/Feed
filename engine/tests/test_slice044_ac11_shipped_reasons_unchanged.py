"""The shipped reasons for window_hours and max_items do not change: SLICE-044 AC-11 (INV-05).

Each runs the refresh command (`feed_engine.cli.main`) from inside a temporary folder, so the source list is
named "feeds.yaml" exactly as the reader's command names it. The refresh reads saved sample feeds, so nothing
reaches a network (ADR-0004).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from slice044_scaffolding import KRILLION, with_games
from test_slice014_decision_matrix import snapshot
from test_slice037_settings import prepare, refresh_command, source_list, write_earlier_feed

EARLIER_FEED = b'{"earlier": "feed file"}\n'


def _refused(
    feeds: str,
    reason: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Refuse `feeds` with no last good settings: the one `reason` line, nothing written or changed."""
    prepare(tmp_path, monkeypatch, feeds)
    write_earlier_feed(tmp_path)
    before = snapshot(tmp_path)
    capsys.readouterr()

    code = refresh_command()

    captured = capsys.readouterr()
    assert code != 0
    assert captured.out == ""
    assert captured.err == f"The source list feeds.yaml is not usable: {reason}\n"
    assert snapshot(tmp_path) == before
    assert (tmp_path / "site" / "data" / "feed.json").read_bytes() == EARLIER_FEED


def test_ac11_max_items_61_with_11_games_is_refused_with_the_shipped_max_items_reason(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """AC-11 (INV-05): no last good settings; window_hours 36, max_items 61 and 11 games is refused with
    exactly
    "The source list feeds.yaml is not usable: max_items must be a whole number from 1 to 60, not 61" (not the
    too-many-games reason), and nothing changes."""
    games = [(f"Game {number}", f"https://game{number}.example/") for number in range(1, 12)]
    feeds = with_games(source_list(window_hours="36", max_items="61"), games)

    _refused(
        feeds,
        "max_items must be a whole number from 1 to 60, not 61",
        tmp_path,
        monkeypatch,
        capsys,
    )


def test_ac11_window_hours_0_with_a_bad_game_is_refused_with_the_shipped_window_hours_reason(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """AC-11 (INV-05): no last good settings; window_hours 0 and a game with an empty name is refused with
    exactly the shipped window_hours reason, and nothing about the game, and nothing changes."""
    feeds = with_games(
        source_list(window_hours="0", max_items="60"), [KRILLION, ("", "https://bad.example/")]
    )

    _refused(
        feeds,
        "window_hours must be a whole number from 1 to 168, not 0",
        tmp_path,
        monkeypatch,
        capsys,
    )
