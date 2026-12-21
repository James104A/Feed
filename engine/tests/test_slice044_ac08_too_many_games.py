"""Too many games is refused: the games-count scenario of SLICE-044 (AC-08, FR-09, INV-03).

Each test runs the refresh command (`feed_engine.cli.main`) from inside a temporary folder, so the source list
is named "feeds.yaml" exactly as the reader's command names it. The refresh reads saved sample feeds, so
nothing reaches a network (ADR-0004).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from slice044_scaffolding import with_games
from test_slice014_decision_matrix import snapshot
from test_slice037_settings import prepare, refresh_command, source_list, write_earlier_feed


def listed(count: int) -> list[tuple[str, str]]:
    """`count` valid games: a short name and an https link each."""
    return [(f"Game {number}", f"https://game{number}.example/") for number in range(1, count + 1)]


@pytest.mark.parametrize("count", [11, 100_000], ids=["11", "100000"])
def test_ac08_too_many_games_is_refused_when_there_are_no_last_good_settings(
    count: int,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """AC-08 (FR-09, INV-03): no last good settings, "feeds.yaml" with window_hours 36, max_items 60 and 11
    games is refused with the one line "The source list feeds.yaml is not usable: games must list at most 10
    games, not 11", and nothing is written. The same for 100,000 games ("not 100000"), sent through the
    refresh command to show the count is bounded (CLAUDE.md "Bound what comes from outside").
    """
    prepare(tmp_path, monkeypatch, with_games(source_list(window_hours="36", max_items="60"), listed(count)))
    write_earlier_feed(tmp_path)
    before = snapshot(tmp_path)
    capsys.readouterr()

    code = refresh_command()

    captured = capsys.readouterr()
    assert code != 0
    assert captured.out == ""
    assert captured.err == (
        f"The source list feeds.yaml is not usable: games must list at most 10 games, not {count}\n"
    )
    assert snapshot(tmp_path) == before


def test_ac08_ten_games_is_not_refused(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """AC-08 (FR-09, INV-03): the limit is 10, so a list of exactly 10 valid games is not refused: the refresh
    exits 0, says nothing on stderr and writes the feed.
    """
    prepare(tmp_path, monkeypatch, with_games(source_list(window_hours="36", max_items="60"), listed(10)))
    capsys.readouterr()

    code = refresh_command()

    captured = capsys.readouterr()
    assert code == 0
    assert "not usable" not in captured.err
    assert captured.err == ""
    assert (tmp_path / "site" / "data" / "feed.json").is_file()
