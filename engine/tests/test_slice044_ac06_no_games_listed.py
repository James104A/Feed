"""SLICE-044 AC-06 (FR-11): with no games listed, nothing changes.

A source list with no `games` key, with `games: []` and with `games:` and no value each gives, through the
refresh command, a valid feed with no item whose topic is "games", no "games" topic, and exactly the items the
same list gives without the line.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path

import pytest

from slice044_scaffolding import games_yaml
from test_slice037_settings import prepare, refresh_command, source_list


def _refresh(folder: Path, monkeypatch: pytest.MonkeyPatch, feeds: str) -> dict[str, object]:
    """Run the refresh command on `feeds` in `folder`; return the feed it wrote."""
    prepare(folder, monkeypatch, feeds)
    assert refresh_command() == 0
    feed = json.loads((folder / "site" / "data" / "feed.json").read_text(encoding="utf-8"))
    assert isinstance(feed, dict)
    return feed


@pytest.mark.parametrize(
    "games_line",
    [
        pytest.param("games: []\n", id="empty-list"),
        pytest.param("games:\n", id="no-value"),
        pytest.param(games_yaml([]), id="games-block-with-no-games"),
    ],
)
def test_ac06_fr11_with_no_games_listed_nothing_changes(
    games_line: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-06 (FR-11): no games key, then `games: []`, then `games:` with no value: each writes a valid feed
    with no item whose topic is "games", no "games" topic, and exactly the items the list gives without the
    line."""
    (tmp_path / "without").mkdir()
    (tmp_path / "with").mkdir()
    without = _refresh(tmp_path / "without", monkeypatch, source_list())
    with_line = _refresh(tmp_path / "with", monkeypatch, source_list() + games_line)

    for feed in (without, with_line):
        assert_valid_feed(feed)
        items = feed["items"]
        assert isinstance(items, list)
        assert items, "the sample sources give articles"
        assert [item for item in items if item["topic"] == "games"] == []
        topics = feed["topics"]
        assert isinstance(topics, list)
        assert "games" not in [topic["id"] for topic in topics]
    assert with_line["items"] == without["items"]
    assert with_line["topics"] == without["topics"]
