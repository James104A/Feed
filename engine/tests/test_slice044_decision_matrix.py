"""The decision matrix of SLICE-044, rules R1 to R5: one row per case, read from the matrix's own cases.

The cases are `fixtures/slice044_matrix_cases.json`, a copy of the cell's `matrix-cases.json`. Each is run
through the refresh command (`feed_engine.cli.main`, sample-feeds mode) on a written feeds.yaml, with and
without last good settings in the state, at 10:00 New York on 17 December 2026. Nothing reaches a network
(ADR-0004).

Requirements covered: FR-01, FR-02, FR-03, FR-04, FR-05, FR-07 (R5), FR-08, FR-09 (R2, R3), FR-11 (R4),
INV-01, INV-02, INV-04 (R5), INV-03 (R2, R3) and INV-05 (R1). The second test sends values over every limit
the reader's day depends on (CLAUDE.md "Bound what comes from outside").

A condition "Games listed" is read as: the games list holds games (Yes) or holds none (No: no `games` key, an
empty list, or, when the list is out of range, a value that is not a list).
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import pytest

from conftest import build_rss
from slice044_scaffolding import DAILY_ORBS, KRILLION, with_games
from test_slice014_decision_matrix import MARK, read_feed, read_state, snapshot
from test_slice037_decision_matrix import distinct_title
from test_slice037_settings import prepare, refresh_command, source_list, write_earlier_feed

CASES: list[dict[str, Any]] = json.loads(
    (Path(__file__).parent / "fixtures" / "slice044_matrix_cases.json").read_text(encoding="utf-8")
)
PLAN_CASE_IDS = [
    *(f"R1-{number}" for number in range(1, 9)),
    *(f"R2-{number}" for number in range(1, 3)),
    *(f"R3-{number}" for number in range(1, 3)),
    *(f"R4-{number}" for number in range(1, 3)),
    *(f"R5-{number}" for number in range(1, 3)),
]

NEW_YORK = ZoneInfo("America/New_York")
NOW_NY = datetime(2026, 12, 17, 10, 0, tzinfo=NEW_YORK)
NINE_NY = datetime(2026, 12, 17, 9, 0, tzinfo=NEW_YORK)
SIX_NY = datetime(2026, 12, 17, 6, 0, tzinfo=NEW_YORK)
MAX_ITEMS = 4
# Six articles, newest first; the game cards (06:00) rank between the third and the fourth.
ARTICLE_TIMES = [(8, 30), (7, 30), (6, 45), (5, 30), (4, 30), (3, 30)]
ARTICLE_TITLES = [distinct_title(f"article-{number}") for number in range(1, len(ARTICLE_TIMES) + 1)]
KEPT_TITLES = ARTICLE_TITLES[:MAX_ITEMS]
GAME_TITLES = {"Krillion · Thu, Dec 17", "Daily Orbs · Thu, Dec 17"}

SHIPPED_REASONS = {
    "max-items-61": "max_items must be a whole number from 1 to 60, not 61",
    "window-hours-0": "window_hours must be a whole number from 1 to 168, not 0",
}
ELEVEN = [(f"Game {number}", f"https://game{number}.example/") for number in range(1, 12)]
GAMES_VARIANTS: dict[str, tuple[str, str]] = {
    # variant: (the games lines written after the source list, the problems the refusal names)
    "eleven-games": (
        with_games("", ELEVEN),
        "games must list at most 10 games, not 11",
    ),
    "empty-name-and-http-link": (
        with_games("", [KRILLION, ("", "https://empty.example/"), ("Bad link", "http://example.com/")]),
        "game 2 name must be text of 1 to 60 characters; game 3 link must start with https://",
    ),
    "name-of-61-characters": (
        with_games("", [("N" * 61, "https://long.example/"), DAILY_ORBS]),
        "game 1 name must be text of 1 to 60 characters",
    ),
    "not-a-list": (
        "games: Krillion\n",
        "games must be a list of games, each with a name and a link",
    ),
}
IN_RANGE_NONE = {"no-games-key": "", "empty-list": "games: []\n"}


def write_articles(folder: Path) -> None:
    """Save the one source's sample feed: the six articles of ARTICLE_TIMES on 17 December 2026."""
    entries: list[Mapping[str, Any]] = [
        {
            "title": title,
            "link": f"https://good-blog.example/post/{number}",
            "published": datetime(2026, 12, 17, hour, minute, tzinfo=NEW_YORK),
            "description": "A short teaser.",
        }
        for number, (title, (hour, minute)) in enumerate(zip(ARTICLE_TITLES, ARTICLE_TIMES, strict=True), 1)
    ]
    (folder / "samples" / "good-blog.xml").write_bytes(build_rss("good-blog", entries))


def start(folder: Path, monkeypatch: pytest.MonkeyPatch, feeds: str) -> None:
    """Work in `folder` with `feeds` as the source list and the six articles as the sample feed."""
    prepare(folder, monkeypatch, feeds)
    write_articles(folder)


def listing(games: str, *, window_hours: str = "36", max_items: str = str(MAX_ITEMS)) -> str:
    """The source list with source_share 100 (so max_items alone cuts the articles), then `games` (lines of
    a `games:` key, or "")."""
    feeds = source_list(window_hours=window_hours, max_items=max_items)
    return feeds.replace("settings:\n", "settings:\n  source_share: 100\n", 1) + games


def games_for(case: dict[str, Any], variant: str) -> tuple[str, str]:
    """One case's current games lines and the problems they carry ("" when none): the function that turns a
    case's conditions into the settings the command reads."""
    in_range = case["conditions"]["Games list in range"] == "Yes"
    listed = case["conditions"]["Games listed"] == "Yes"
    if in_range and listed:
        return with_games("", [KRILLION, DAILY_ORBS]), ""
    if in_range:
        return IN_RANGE_NONE[variant], ""
    return GAMES_VARIANTS[variant]


def rows() -> list[tuple[dict[str, Any], str, str]]:
    """Each case with its (limit variant, games variant) rows: R2 and R3 name each games problem; R4 both
    ways of listing none; R1 each shipped limit reason once (with the first games variant); R5 one."""
    result: list[tuple[dict[str, Any], str, str]] = []
    for case in CASES:
        in_range = case["conditions"]["Games list in range"] == "Yes"
        listed = case["conditions"]["Games listed"] == "Yes"
        if in_range and listed:
            games_variants = ["two-games"]
        elif in_range:
            games_variants = list(IN_RANGE_NONE) if case["rule"] == "R4" else ["no-games-key"]
        elif listed:
            games_variants = list(GAMES_VARIANTS)[:3] if case["rule"] != "R1" else ["eleven-games"]
        else:
            games_variants = ["not-a-list"]
        limit_variants = list(SHIPPED_REASONS) if case["rule"] == "R1" else [""]
        result += [(case, limit, games) for limit in limit_variants for games in games_variants]
    return result


ROWS = rows()


def cards(feed: dict[str, Any]) -> list[dict[str, Any]]:
    return [item for item in feed["items"] if item["topic"] == "games"]


def articles(feed: dict[str, Any]) -> list[str]:
    return [item["title"] for item in feed["items"] if item["topic"] != "games"]


def assert_game_cards(feed: dict[str, Any]) -> None:
    """FR-01 to FR-05, FR-07, INV-01: one card per game for Thu, Dec 17, under "games", ranked among the
    articles by freshness; the articles still cut at max_items (INV-02)."""
    found = cards(feed)
    assert [item["title"] for item in found].count("Krillion · Thu, Dec 17") == 1  # INV-01
    assert [item["title"] for item in found].count("Daily Orbs · Thu, Dec 17") == 1  # INV-01
    assert {item["title"] for item in found} == GAME_TITLES  # FR-01, FR-02
    by_name = {item["source"]["name"]: item for item in found}
    assert by_name["Krillion"]["url"] == KRILLION[1]  # FR-03
    assert by_name["Daily Orbs"]["url"] == DAILY_ORBS[1]  # FR-03
    for item in found:
        assert item["summary"] == "Today's puzzle"  # FR-03
        assert "image" not in item  # FR-03
        assert item["topic"] == "games"  # FR-03
        assert datetime.fromisoformat(item["published_at"]) == SIX_NY  # FR-04
    assert {"id": "games", "label": "Games"} in feed["topics"]  # FR-07
    assert len(articles(feed)) == MAX_ITEMS  # INV-02: no game card takes an article's place
    titles = [item["title"] for item in feed["items"]]
    # FR-05: ranked by freshness with the articles, middle quality, no boosts (INV-04).
    assert titles[:3] == KEPT_TITLES[:3]
    assert set(titles[3:5]) == GAME_TITLES
    assert titles[5:] == KEPT_TITLES[3:]


def assert_no_games(feed: dict[str, Any]) -> None:
    """FR-11: no game card and no "Games" chip."""
    assert cards(feed) == []
    assert all(topic["id"] != "games" and topic["label"] != "Games" for topic in feed["topics"])
    assert articles(feed) == KEPT_TITLES


def test_the_copy_holds_every_case_the_plan_names() -> None:
    """R1 to R5: the cases read are the matrix's 16, each once, with the rule its id names."""
    assert [case["id"] for case in CASES] == PLAN_CASE_IDS
    assert all(case["id"].startswith(case["rule"] + "-") for case in CASES)
    assert {case["id"] for case, _, _ in ROWS} == set(PLAN_CASE_IDS)


@pytest.mark.parametrize(
    ("case", "limit_variant", "games_variant"),
    ROWS,
    ids=[f"{case['id']}-{limit}-{games}" for case, limit, games in ROWS],
)
def test_decision_matrix_cases(
    case: dict[str, Any],
    limit_variant: str,
    games_variant: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """R1 to R5 (FR-01, FR-02, FR-03, FR-04, FR-05, FR-07, FR-08, FR-09, FR-11, INV-01, INV-02, INV-03,
    INV-04, INV-05): each case gives the matrix's outcome, its exact message and its side effects; a refusal
    changes nothing."""
    conditions = case["conditions"]
    rule = case["rule"]
    last_good = conditions["Last good settings exist"] == "Yes"
    listed = conditions["Games listed"] == "Yes"
    games, problems = games_for(case, games_variant)
    current = listing(games)
    if (
        conditions["Feed limits in range"] == "No"
    ):  # R1: the limit's shipped reason, whatever games hold (INV-05)
        current = (
            listing(games, max_items="61")
            if limit_variant == "max-items-61"
            else listing(games, window_hours="0")
        )
    good = listing(with_games("", [KRILLION, DAILY_ORBS]) if listed else "")
    start(tmp_path, monkeypatch, good if last_good else current)
    if last_good:
        assert refresh_command(NINE_NY.isoformat()) == 0
        assert read_state(tmp_path)["last_good_config"]["feeds"] == good
        (tmp_path / "feeds.yaml").write_text(current, encoding="utf-8")
    else:
        write_earlier_feed(tmp_path)
    before = snapshot(tmp_path)
    capsys.readouterr()

    code = refresh_command(NOW_NY.isoformat())

    captured = capsys.readouterr()
    if not last_good and (rule in {"R1", "R2"}):  # Refused with one line; nothing changes (INV-03, INV-05).
        reason = SHIPPED_REASONS[limit_variant] if rule == "R1" else problems
        if rule == "R2":  # FR-08, FR-09: the one line names each games problem, in file order.
            assert case["message"] == "The source list <path> is not usable: <problems>"
            expected = case["message"].replace("<path>", "feeds.yaml").replace("<problems>", problems)
        else:  # INV-05: exactly as shipped, no games problem named.
            expected = f"The source list feeds.yaml is not usable: {reason}"
        assert code == 2
        assert captured.out == ""
        assert captured.err == expected + "\n"
        assert snapshot(tmp_path) == before
        assert (tmp_path / "site" / "data" / "feed.json").read_bytes() == b'{"earlier": "feed file"}\n'
        assert not (tmp_path / "state").exists()
        return
    assert code == 0
    assert captured.err == ""
    feed = read_feed(tmp_path)
    assert_valid_feed(feed)
    if rule in {"R1", "R3"}:  # The 9:00 settings are used and stay the last good ones; the status says so.
        assert feed["status"]["config_note"] == MARK
        assert read_state(tmp_path)["last_good_config"]["feeds"] == good
        assert articles(feed) == KEPT_TITLES
    if rule == "R3":  # FR-08, INV-03: the status line ends " · Using last good config"; only last good games.
        assert f" · {feed['status']['config_note']}" == case["message"]
        if listed:
            assert {item["title"] for item in cards(feed)} == GAME_TITLES
        else:
            assert_no_games(feed)
    elif rule == "R4":  # FR-11
        assert feed["status"].get("config_note") is None
        assert case["message"] == "Games"
        assert_no_games(feed)
    elif rule == "R5":  # FR-01 to FR-05, FR-07, INV-01, INV-02, INV-04
        assert feed["status"].get("config_note") is None
        assert case["message"] == "Games"
        assert_game_cards(feed)


@pytest.mark.parametrize(
    "settings",
    [
        pytest.param(
            f"  timezone: {json.dumps('A' * 1000)}\n  active_hours: [6, 24]\n",
            id="timezone-of-1000-characters",
        ),
        pytest.param('  timezone: "Mars/Olympus"\n  active_hours: [6, 24]\n', id="timezone-naming-no-zone"),
        pytest.param("  timezone: America/New_York\n  active_hours: [99, 24]\n", id="active-hours-99-24"),
    ],
)
def test_values_over_the_reader_day_limits_still_complete_the_refresh(
    settings: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """FR-01, FR-04 (CLAUDE.md "Bound what comes from outside"): a timezone of 1,000 characters, one naming no
    zone, and active_hours [99, 24], each with Krillion listed, are sent through the refresh command; it
    completes and the Krillion card is dated 06:00 New York."""
    feeds = listing(with_games("", [KRILLION])).replace("settings:\n", "settings:\n" + settings, 1)
    start(tmp_path, monkeypatch, feeds)
    capsys.readouterr()

    code = refresh_command(NOW_NY.isoformat())

    captured = capsys.readouterr()
    assert code == 0
    assert captured.err == ""
    feed = read_feed(tmp_path)
    assert_valid_feed(feed)
    found = cards(feed)
    assert [item["title"] for item in found] == ["Krillion · Thu, Dec 17"]
    assert datetime.fromisoformat(found[0]["published_at"]) == SIX_NY
