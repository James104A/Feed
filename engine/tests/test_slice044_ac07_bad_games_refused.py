"""A bad games list is refused when there are no last good settings: SLICE-044 AC-07 (FR-08, FR-09, INV-03).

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

PREFIX = "The source list feeds.yaml is not usable: "
EARLIER_FEED = b'{"earlier": "feed file"}\n'


def _refuse(
    feeds: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> str:
    """Run the refresh command on `feeds` with no last good settings; return stderr after checking every
    side effect: exit code not 0, stdout empty, the folder (and the earlier feed file) unchanged."""
    prepare(tmp_path, monkeypatch, feeds)
    write_earlier_feed(tmp_path)
    before = snapshot(tmp_path)
    capsys.readouterr()

    code = refresh_command()

    captured = capsys.readouterr()
    assert code != 0
    assert captured.out == ""
    assert snapshot(tmp_path) == before
    assert (tmp_path / "site" / "data" / "feed.json").read_bytes() == EARLIER_FEED
    return captured.err


def test_ac07_a_bad_games_list_is_refused_when_there_are_no_last_good_settings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-07 (FR-08, FR-09, INV-03): window_hours 36, max_items 60 and three games, the second with an empty
    name and the third with link "http://example.com/": refused with the one line naming each games problem in
    file order, and the last published feed is unchanged."""
    feeds = with_games(
        source_list(), [KRILLION, ("", "https://dailyorbs.com/"), ("Third", "http://example.com/")]
    )

    err = _refuse(feeds, tmp_path, monkeypatch, capsys)

    assert err == (
        PREFIX + "game 2 name must be text of 1 to 60 characters; game 3 link must start with https://\n"
    )


def test_ac07_a_name_that_is_a_number_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-07 (FR-09, INV-03): a game whose name is a number (not text) is a bad name."""
    feeds = source_list() + 'games:\n  - { name: 42, link: "https://krillion.io/" }\n'

    err = _refuse(feeds, tmp_path, monkeypatch, capsys)

    assert err == PREFIX + "game 1 name must be text of 1 to 60 characters\n"


def test_ac07_a_game_that_is_not_a_mapping_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-07 (FR-08, FR-09, INV-03): a game that is not a mapping has no name and no link, so both
    are named."""
    feeds = source_list() + 'games:\n  - { name: "Krillion", link: "https://krillion.io/" }\n  - just text\n'

    err = _refuse(feeds, tmp_path, monkeypatch, capsys)

    assert err == (
        PREFIX + "game 2 name must be text of 1 to 60 characters; game 2 link must start with https://\n"
    )


def test_ac07_a_games_value_that_is_not_a_list_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-07 (FR-08, INV-03): a games value that is not a list is refused with its own reason."""
    feeds = source_list() + "games: Krillion\n"

    err = _refuse(feeds, tmp_path, monkeypatch, capsys)

    assert err == PREFIX + "games must be a list of games, each with a name and a link\n"
