"""The settings check names each games problem with its line (SLICE-044, AC-10, FR-09, FR-10)."""

from __future__ import annotations

from pathlib import Path

import pytest

from feed_engine.cli import main
from slice044_scaffolding import DAILY_ORBS, KRILLION, with_games

HEAD = (
    "settings: { window_hours: 36, max_items: 60 }\n"  # 1
    "topics:\n"  # 2
    "  - id: ai\n"  # 3
    "    label: AI\n"  # 4
    "    sources:\n"  # 5
    '      - { id: example-blog, url: "https://example.com/feed.xml" }\n'  # 6
)
GAMES_LINE = 29  # the line of `games:`; the first game is on line 30, the second on line 31
FEEDS = HEAD + "# a comment line\n" * (GAMES_LINE - 1 - HEAD.count("\n"))
INTERESTS = "I follow the Steelers and new AI tools.\n"


def write_list(folder: Path, games: list[tuple[str, str]]) -> None:
    """Write `feeds.yaml` (with `games:` on line 29) and its interests file into `folder`."""
    text = with_games(FEEDS, games)
    assert text.splitlines()[GAMES_LINE - 1] == "games:"
    (folder / "feeds.yaml").write_text(text, encoding="utf-8")
    (folder / "interests.md").write_text(INTERESTS, encoding="utf-8")


def test_ac10_fr09_fr10_each_games_problem_is_named_with_its_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-10, FR-09, FR-10: the first game (link "krillion.io") on line 30 and the second (a 61-character
    name) on line 31 each get one problem line in the spec's words, on stderr, with exit code 1."""
    write_list(tmp_path, [("Krillion", "krillion.io"), ("x" * 61, DAILY_ORBS[1])])
    before = {p.name: p.read_bytes() for p in tmp_path.iterdir()}
    monkeypatch.chdir(tmp_path)

    code = main(["check-config", "--config", "feeds.yaml"])

    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    assert captured.err == (
        "feeds.yaml line 30: game 1 link must start with https://\n"
        "feeds.yaml line 31: game 2 name must be text of 1 to 60 characters\n"
    )
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir()} == before  # the check changes nothing


def test_ac10_fr09_fr10_eleven_games_are_named_at_the_line_of_games(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-10, FR-09, FR-10: a list of 11 games gives one line, naming the count, at the line of `games:`."""
    write_list(tmp_path, [KRILLION] * 11)
    monkeypatch.chdir(tmp_path)

    code = main(["check-config", "--config", "feeds.yaml"])

    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    assert captured.err == f"feeds.yaml line {GAMES_LINE}: games must list at most 10 games, not 11\n"
