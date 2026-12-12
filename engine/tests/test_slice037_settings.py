"""The Reddit settings are bounded: the settings scenarios of SLICE-037 (AC-06 to AC-09, AC-15).

Each runs the refresh or check-config command (`feed_engine.cli.main`) from inside a temporary folder, so the
source list is named "feeds.yaml" exactly as the reader's command names it. The refresh reads saved sample
feeds, so nothing reaches Reddit or a network (ADR-0004).
"""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import timedelta
from pathlib import Path

import pytest

from feed_engine.cli import main
from shared_scaffolding import NOW
from test_slice014_decision_matrix import snapshot
from test_slice037_decision_matrix import blog_feed, reddit_feed, reddit_thread

EARLIER_FEED = b'{"earlier": "feed file"}\n'
INTERESTS = "I follow the NFL.\n"


def source_list(
    *,
    window_hours: str = "36",
    max_items: str = "60",
    reddit_share: str | None = None,
    nfl_max_items: str | None = None,
) -> str:
    """A source list whose reddit_share (when given) is on line 4 and whose "reddit-nfl" is on line 12."""
    share = "" if reddit_share is None else f"  reddit_share: {reddit_share}\n"
    own_limit = "" if nfl_max_items is None else f", max_items: {nfl_max_items}"
    return (
        "settings:\n"
        f"  window_hours: {window_hours}\n"
        f"  max_items: {max_items}\n"
        f"{share}"
        "topics:\n"
        "  - id: nfl\n"
        "    label: NFL\n"
        "    sources:\n"
        "      - id: good-blog\n"
        "        url: https://good.example/feed.xml\n"
        "        paywalled: false\n"
        f"      - {{ id: reddit-nfl, kind: reddit, subreddit: nfl{own_limit} }}\n"
    )


def prepare(folder: Path, monkeypatch: pytest.MonkeyPatch, feeds: str) -> None:
    """Work in `folder`: write the source list, the interests file and the sample feeds of both sources."""
    monkeypatch.chdir(folder)
    (folder / "feeds.yaml").write_text(feeds, encoding="utf-8")
    (folder / "interests.md").write_text(INTERESTS, encoding="utf-8")
    samples = folder / "samples"
    samples.mkdir(exist_ok=True)
    (samples / "good-blog.xml").write_bytes(blog_feed("good-blog", [20, 40, 60]))
    (samples / "reddit-nfl.xml").write_bytes(reddit_feed("nfl", list(range(1, 21))))


def refresh_command(now: str = NOW.isoformat()) -> int:
    """Run `feed-engine refresh` on ./feeds.yaml with the sample feeds, writing ./site/data/feed.json."""
    return main(
        [
            "refresh",
            "--config",
            "feeds.yaml",
            "--sample-feeds",
            "samples",
            "--out",
            str(Path("site") / "data" / "feed.json"),
            "--now",
            now,
        ]
    )


def write_earlier_feed(folder: Path) -> None:
    """The feed file a refresh published before."""
    (folder / "site" / "data").mkdir(parents=True)
    (folder / "site" / "data" / "feed.json").write_bytes(EARLIER_FEED)


@pytest.mark.parametrize(
    ("value", "written"),
    [
        pytest.param("101", "101", id="101"),
        pytest.param("-1", "-1", id="minus-1"),
        pytest.param("25.5", "25.5", id="fraction"),
        pytest.param("true", "true", id="true"),
        pytest.param('"lots"', "lots", id="text"),
        pytest.param("", "None", id="empty"),
        # Over any limit, sent through the refresh command (CLAUDE.md "Bound what comes from outside").
        pytest.param("100000000000000000000", "100000000000000000000", id="over-the-limit"),
    ],
)
def test_ac06_an_out_of_range_reddit_share_is_refused_when_there_are_no_last_good_settings(
    value: str,
    written: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """AC-06 (FR-04, FR-05, INV-03): with no last good settings, a reddit_share of 101, -1, 25.5, true,
    "lots", empty or 100000000000000000000 is refused with the one line "The source list feeds.yaml is not
    usable: reddit_share must be a whole number from 0 to 100, not <value>", and the last published feed is
    unchanged.
    """
    prepare(tmp_path, monkeypatch, source_list(reddit_share=value))
    write_earlier_feed(tmp_path)
    before = snapshot(tmp_path)
    capsys.readouterr()

    code = refresh_command()

    captured = capsys.readouterr()
    assert code != 0
    assert captured.out == ""
    assert captured.err == (
        "The source list feeds.yaml is not usable: "
        f"reddit_share must be a whole number from 0 to 100, not {written}\n"
    )
    assert snapshot(tmp_path) == before
    assert (tmp_path / "site" / "data" / "feed.json").read_bytes() == EARLIER_FEED


def test_ac07_an_out_of_range_reddit_setting_with_last_good_settings_still_completes_the_refresh(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-07 (FR-04, INV-03, INV-06): last good settings exist; the source list then sets reddit_share to
    100000000000000000000 (over any limit, through the refresh command) and "reddit-nfl" max_items to 61; the
    command ends successfully, writes a valid feed built from the last good settings, and the status line
    ends with " · Using last good config".
    """
    good = source_list(reddit_share="25", nfl_max_items="4")
    prepare(tmp_path, monkeypatch, good)
    assert refresh_command() == 0
    state = json.loads((tmp_path / "state" / "items.json").read_text(encoding="utf-8"))
    assert state["last_good_config"]["feeds"] == good
    (tmp_path / "feeds.yaml").write_text(
        source_list(reddit_share="100000000000000000000", nfl_max_items="61"), encoding="utf-8"
    )

    code = refresh_command((NOW + timedelta(hours=1)).isoformat())

    assert code == 0
    feed = json.loads((tmp_path / "site" / "data" / "feed.json").read_text(encoding="utf-8"))
    assert_valid_feed(feed)
    assert f" · {feed['status']['config_note']}".endswith(" · Using last good config")
    # Built from the last good settings: "reddit-nfl" keeps its own limit of 4 there.
    nfl = [item["url"] for item in feed["items"] if item["source"]["id"] == "reddit-nfl"]
    assert nfl == [reddit_thread("nfl", post) for post in range(1, 5)]
    assert feed["status"]["sources_failing"] == []
    state = json.loads((tmp_path / "state" / "items.json").read_text(encoding="utf-8"))
    assert state["last_good_config"]["feeds"] == good


def test_ac08_an_out_of_range_reddit_source_max_items_is_refused_with_its_source_named(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """AC-08 (FR-04, FR-06, INV-03): with no last good settings, reddit_share 200 and "reddit-nfl" max_items
    0 are refused with the one line naming both, in file order, joined by "; "; nothing is changed.
    """
    prepare(tmp_path, monkeypatch, source_list(reddit_share="200", nfl_max_items="0"))
    write_earlier_feed(tmp_path)
    before = snapshot(tmp_path)
    capsys.readouterr()

    code = refresh_command()

    captured = capsys.readouterr()
    assert code != 0
    assert captured.out == ""
    assert captured.err == (
        "The source list feeds.yaml is not usable: "
        "reddit_share must be a whole number from 0 to 100, not 200; "
        "source reddit-nfl max_items must be a whole number from 1 to 60, not 0\n"
    )
    assert snapshot(tmp_path) == before


def test_ac09_the_settings_check_names_each_out_of_range_reddit_setting_with_its_line(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """AC-09 (FR-07, FR-05, FR-06): reddit_share 150 on line 4 and "reddit-nfl" max_items 61 on line 12;
    checking the settings lists each as one problem line naming its line, in the wording of FR-05 and FR-06.
    """
    feeds = source_list(reddit_share="150", nfl_max_items="61")
    assert feeds.splitlines()[3] == "  reddit_share: 150"
    assert "reddit-nfl" in feeds.splitlines()[11]
    assert "max_items: 61" in feeds.splitlines()[11]
    prepare(tmp_path, monkeypatch, feeds)
    capsys.readouterr()

    code = main(["check-config", "--config", "feeds.yaml"])

    captured = capsys.readouterr()
    assert code != 0
    assert captured.err.splitlines() == [
        "feeds.yaml line 4: reddit_share must be a whole number from 0 to 100, not 150",
        "feeds.yaml line 12: source reddit-nfl max_items must be a whole number from 1 to 60, not 61",
    ]


def test_ac15_the_shipped_reasons_for_window_hours_and_max_items_do_not_change(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """AC-15 (INV-05): with no last good settings, window_hours 36, max_items 61 and reddit_share 150, the
    refresh is refused with exactly the shipped max_items reason, naming no Reddit setting.
    """
    prepare(tmp_path, monkeypatch, source_list(max_items="61", reddit_share="150"))
    write_earlier_feed(tmp_path)
    before = snapshot(tmp_path)
    capsys.readouterr()

    code = refresh_command()

    captured = capsys.readouterr()
    assert code != 0
    assert captured.out == ""
    assert captured.err == (
        "The source list feeds.yaml is not usable: max_items must be a whole number from 1 to 60, not 61\n"
    )
    assert snapshot(tmp_path) == before
