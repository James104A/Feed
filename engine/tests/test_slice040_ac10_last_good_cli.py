"""AC-10 of SLICE-040, run through the `feed-engine refresh` command in sample-feeds mode.

The journey runs the refresh command (`feed_engine.cli.main`) twice from inside a temporary folder, so the
source list is named "feeds.yaml" exactly as the reader's command names it: first on a good source list,
which becomes the last good settings, then on one whose source_share is over any limit. The refresh reads
saved sample feeds, so nothing reaches a network (ADR-0004), and its clock is the command's own `--now`.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import timedelta
from pathlib import Path

import pytest

from feed_engine.cli import main
from shared_scaffolding import NOW
from test_slice037_decision_matrix import blog_feed, blog_link, by_minutes

INTERESTS = "I follow the Steelers.\n"
GOOD_SOURCE_SHARE = "20"
GOOD_OWN_LIMIT = 4
DONT_USE_SHARE = "100000000000000000000"
STEELERS_MINUTES = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
BLOG_MINUTES = [15, 35, 55]


def source_list(*, source_share: str, depot_max_items: int) -> str:
    """A source list with a source_share and the blog source "steelers-depot" at the given max_items."""
    return (
        "settings:\n"
        "  window_hours: 36\n"
        "  max_items: 60\n"
        f"  source_share: {source_share}\n"
        "topics:\n"
        "  - id: steelers\n"
        "    label: Steelers\n"
        "    sources:\n"
        "      - id: steelers-depot\n"
        "        url: https://steelers-depot.example/feed.xml\n"
        f"        max_items: {depot_max_items}\n"
        "      - id: good-blog\n"
        "        url: https://good.example/feed.xml\n"
    )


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


def test_ac10_an_out_of_range_source_setting_with_last_good_settings_still_completes_the_refresh(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-10 (FR-05, INV-03): last good settings exist; the source list then sets source_share to
    100000000000000000000 (over any limit, through the refresh command) and "steelers-depot" max_items to 61;
    the command ends successfully, writes a valid feed built from the last good settings, and the status
    line ends with " · Using last good config". INV-03: no feed is built with either out-of-range setting.
    """
    monkeypatch.chdir(tmp_path)
    (tmp_path / "interests.md").write_text(INTERESTS, encoding="utf-8")
    samples = tmp_path / "samples"
    samples.mkdir()
    (samples / "steelers-depot.xml").write_bytes(blog_feed("steelers-depot", STEELERS_MINUTES))
    (samples / "good-blog.xml").write_bytes(blog_feed("good-blog", BLOG_MINUTES))

    # 1. A refresh on a good source list keeps it as the last good settings.
    good = source_list(source_share=GOOD_SOURCE_SHARE, depot_max_items=GOOD_OWN_LIMIT)
    (tmp_path / "feeds.yaml").write_text(good, encoding="utf-8")
    assert refresh_command() == 0
    state = json.loads((tmp_path / "state" / "items.json").read_text(encoding="utf-8"))
    assert state["last_good_config"]["feeds"] == good

    # 2. The source list now has a source_share of 100000000000000000000 and a max_items of 61.
    (tmp_path / "feeds.yaml").write_text(
        source_list(source_share=DONT_USE_SHARE, depot_max_items=61), encoding="utf-8"
    )
    capsys.readouterr()

    code = refresh_command((NOW + timedelta(hours=1)).isoformat())

    captured = capsys.readouterr()
    assert code == 0
    assert captured.err == ""
    feed = json.loads((tmp_path / "site" / "data" / "feed.json").read_text(encoding="utf-8"))
    assert_valid_feed(feed)
    assert f" · {feed['status']['config_note']}".endswith(" · Using last good config")
    # Built from the last good settings: "steelers-depot" keeps its own limit of 4 there, its 4 best items
    # (INV-03: not the 10 that a source_share of 100000000000000000000 or a max_items of 61 would allow).
    depot = [item["url"] for item in feed["items"] if item["source"]["id"] == "steelers-depot"]
    assert (
        depot
        == by_minutes({blog_link("steelers-depot", n): m for n, m in enumerate(STEELERS_MINUTES, 1)})[:4]
    )
    blog = [item["url"] for item in feed["items"] if item["source"]["id"] == "good-blog"]
    assert sorted(blog) == sorted(blog_link("good-blog", n) for n in range(1, len(BLOG_MINUTES) + 1))
    assert feed["status"]["sources_failing"] == []
    state = json.loads((tmp_path / "state" / "items.json").read_text(encoding="utf-8"))
    assert state["last_good_config"]["feeds"] == good
