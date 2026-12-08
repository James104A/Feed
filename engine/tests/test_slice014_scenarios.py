"""The scenarios of SLICE-014, run through `feed-engine refresh` in sample-feeds mode."""

from __future__ import annotations

import json
import shutil
from collections.abc import Callable
from pathlib import Path
from types import SimpleNamespace

import pytest

from feed_engine.cli import main
from git_sandbox import make_sandbox
from shared_scaffolding import state_validator
from test_slice004_scenarios import FEED_SCHEMA
from test_slice014_config_check import BOUND
from test_slice014_decision_matrix import (
    KEY,
    MARK,
    NEW_FEEDS,
    NEW_INTERESTS,
    NEW_TITLES,
    NINE,
    OLD_FEEDS,
    OLD_INTERESTS,
    OLD_LATER_TITLES,
    OLD_NINE_TITLES,
    TEN_THIRTY,
    RssBuilder,
    feeds_yaml,
    good_pair_at,
    judged_with,
    read_feed,
    read_state,
    refresh,
    write_samples,
    write_settings,
)
from test_slice032_check_state import STATE_SCHEMA

MORNING_TITLES = ("Pocket telescopes reach hobbyists", "Marathon pacers swap shoe brands")


def test_ac03_good_settings_become_the_fallback(tmp_path: Path, rss: RssBuilder) -> None:
    """AC-03 (FR-03): a 9:00 refresh with a valid pair and no state keeps both files word for word."""
    write_settings(tmp_path, NEW_FEEDS, NEW_INTERESTS)
    write_samples(tmp_path, rss, "new-blog", NEW_TITLES)
    assert not (tmp_path / "state").exists()

    assert refresh(tmp_path, NINE) == 0

    state = read_state(tmp_path)
    assert not list(state_validator().iter_errors(state))
    assert state["last_good_config"] == {
        "saved_at": "2026-11-24T14:00:00+00:00",
        "feeds": (tmp_path / "feeds.yaml").read_text(encoding="utf-8"),
        "interests": (tmp_path / "interests.md").read_text(encoding="utf-8"),
    }


def test_ac02_broken_settings_fall_back_across_workflow_runs(tmp_path: Path, rss: RssBuilder) -> None:
    """AC-02 (FR-02, INV-01): the 9:00 pair crosses the hand-over of SLICE-032's AC-04; 10:30 uses it."""
    sandbox = make_sandbox(tmp_path)
    morning_feeds = feeds_yaml("morning-blog", "ai", "AI")

    # 1. A first run: load the memory (none yet) and refresh at 9:00 with a valid pair.
    work = sandbox.work
    assert sandbox.run_script("load-state").returncode == 0
    write_settings(work, morning_feeds, OLD_INTERESTS)
    write_samples(work, rss, "morning-blog", MORNING_TITLES)
    assert refresh(work, NINE) == 0
    nine_pair = good_pair_at(NINE, morning_feeds, OLD_INTERESTS)
    assert read_state(work)["last_good_config"] == nine_pair

    # 2 to 4. Pass the file on, check it in a fresh checkout with the changed contract, and save it.
    artifact = tmp_path / "working-memory"
    artifact.mkdir()
    shutil.copy(work / "state" / "items.json", artifact / "items.json")
    save_checkout = sandbox.clone("save-checkout")
    check = ["check-state", "--artifact", str(artifact), "--schema", str(STATE_SCHEMA)]
    assert main([*check, "--out", str(save_checkout / "state" / "items.json")]) == 0
    assert sandbox.run_script("save-state", cwd=save_checkout).returncode == 0

    # 5. The next run, in a second fresh clone, loads what was saved.
    second = sandbox.clone("second-run")
    assert sandbox.run_script("load-state", cwd=second).returncode == 0
    assert read_state(second)["last_good_config"] == nine_pair

    # 6. At 10:00 the source list is saved with its only source lacking a link.
    broken = morning_feeds.replace(
        "        url: https://example.com/morning-blog.xml\n", "        prior: 0.1\n"
    )
    assert broken != morning_feeds
    write_settings(second, broken, NEW_INTERESTS)
    write_samples(second, rss, "morning-blog", MORNING_TITLES)

    # 7 and 8. The 10:30 refresh falls back to the 9:00 settings and marks the feed.
    assert refresh(second, TEN_THIRTY) == 0
    feed = read_feed(second)
    assert {item["source"]["id"] for item in feed["items"]} == {"morning-blog"}
    assert len(feed["items"]) == len(MORNING_TITLES)
    assert feed["status"]["config_note"] == MARK
    feed_file = second / "site" / "data" / "feed.json"
    assert main(["check-feed", "--feed", str(feed_file), "--schema", str(FEED_SCHEMA)]) == 0
    assert read_state(second)["last_good_config"] == nine_pair


def test_ac05_a_missing_interests_file_falls_back_with_its_source_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, rss: RssBuilder, judging_stand_in: SimpleNamespace
) -> None:
    """AC-05 (FR-02, INV-01): with interests.md deleted, the 9:00 source list and interests come together."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", KEY)
    write_settings(tmp_path, OLD_FEEDS, OLD_INTERESTS)
    write_samples(tmp_path, rss, "old-blog", OLD_NINE_TITLES)
    assert refresh(tmp_path, NINE) == 0
    nine_feed = read_feed(tmp_path)
    nine_pair = good_pair_at(NINE, OLD_FEEDS, OLD_INTERESTS)
    assert read_state(tmp_path)["last_good_config"] == nine_pair

    # At 10:00 interests.md is deleted and the source list gets a valid edit that adds source new-blog.
    edited = OLD_FEEDS + "      - id: new-blog\n        url: https://example.com/new-blog.xml\n"
    write_settings(tmp_path, edited, None)
    write_samples(tmp_path, rss, "old-blog", OLD_LATER_TITLES)
    write_samples(tmp_path, rss, "new-blog", NEW_TITLES)
    judging_stand_in.instances.clear()

    assert refresh(tmp_path, TEN_THIRTY) == 0

    feed = read_feed(tmp_path)
    assert {item["source"]["id"] for item in feed["items"]} == {"old-blog"}
    assert feed["status"]["source_count"] == nine_feed["status"]["source_count"] == 1
    assert feed["status"]["config_note"] == MARK
    judged = judged_with(judging_stand_in)
    assert judged
    assert all("I follow AI tools." in text for text in judged)
    assert read_state(tmp_path)["last_good_config"] == nine_pair


@pytest.mark.parametrize("interests", [None, " \n\n  \n"], ids=["absent", "blank"])
def test_ac06_a_missing_or_blank_interests_file_with_no_last_good_settings_still_publishes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: RssBuilder,
    assert_valid_feed: Callable[[object], None],
    judging_stand_in: SimpleNamespace,
    interests: str | None,
) -> None:
    """AC-06 (FR-02): no usable interests and no last good settings: published with AI off, nothing kept."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", KEY)
    write_settings(tmp_path, NEW_FEEDS, interests)
    write_samples(tmp_path, rss, "new-blog", NEW_TITLES)

    code = refresh(tmp_path, NINE)

    captured = capsys.readouterr()
    assert code == 0
    assert captured.err == ""
    feed = read_feed(tmp_path)
    assert_valid_feed(feed)
    assert feed["items"]
    assert feed["status"]["ai"] == "off"
    assert judged_with(judging_stand_in) == []
    assert "last_good_config" not in read_state(tmp_path)


def put_state_with_pair(folder: Path, engine_state: bytes, pair: dict[str, str]) -> None:
    """Write state/items.json: the shared valid working memory plus the given `last_good_config`."""
    document = json.loads(engine_state)
    document["last_good_config"] = pair
    path = folder / "state" / "items.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(document), encoding="utf-8")


@pytest.mark.parametrize("current", ["valid", "broken"])
def test_inv01_an_oversized_stored_pair_is_not_used(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    rss: RssBuilder,
    engine_state: bytes,
    current: str,
) -> None:
    """INV-01 (FR-03): a stored pair of 100,001 characters counts as none: replaced, or no fallback."""
    oversized = {"saved_at": NINE, "feeds": "a" * (BOUND + 1), "interests": OLD_INTERESTS}
    put_state_with_pair(tmp_path, engine_state, oversized)
    feeds = NEW_FEEDS if current == "valid" else NEW_FEEDS.replace("max_items: 60", "max_items: 61")
    write_settings(tmp_path, feeds, NEW_INTERESTS)
    write_samples(tmp_path, rss, "new-blog", NEW_TITLES)

    code = refresh(tmp_path, TEN_THIRTY)

    captured = capsys.readouterr()
    if current == "valid":
        assert code == 0
        assert read_state(tmp_path)["last_good_config"] == good_pair_at(TEN_THIRTY, NEW_FEEDS, NEW_INTERESTS)
    else:
        assert code == 2
        assert captured.out == ""
        assert captured.err == (
            f"The source list {tmp_path / 'feeds.yaml'} is not usable: "
            "max_items must be a whole number from 1 to 60, not 61\n"
        )
        assert not (tmp_path / "site").exists()


def test_fr03_an_oversized_current_source_list_is_used_but_not_kept(tmp_path: Path, rss: RssBuilder) -> None:
    """FR-03 (INV-01): a valid source list of 100,001 bytes builds the feed and the 9:00 pair stays."""
    write_settings(tmp_path, OLD_FEEDS, OLD_INTERESTS)
    write_samples(tmp_path, rss, "old-blog", OLD_NINE_TITLES)
    assert refresh(tmp_path, NINE) == 0
    nine_pair = good_pair_at(NINE, OLD_FEEDS, OLD_INTERESTS)
    padded = NEW_FEEDS + "#" * (BOUND + 1 - len(NEW_FEEDS.encode()))
    write_settings(tmp_path, padded, NEW_INTERESTS)
    assert (tmp_path / "feeds.yaml").stat().st_size == BOUND + 1
    write_samples(tmp_path, rss, "new-blog", NEW_TITLES)

    assert refresh(tmp_path, TEN_THIRTY) == 0

    feed = read_feed(tmp_path)
    assert {item["source"]["id"] for item in feed["items"]} == {"new-blog"}
    assert feed["status"].get("config_note") is None
    assert read_state(tmp_path)["last_good_config"] == nine_pair


@pytest.mark.parametrize("last_good", [True, False], ids=["with-last-good", "without-last-good"])
def test_inv01_an_oversized_interests_file_is_broken(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    rss: RssBuilder,
    judging_stand_in: SimpleNamespace,
    last_good: bool,
) -> None:
    """INV-01 (FR-02, FR-03): an interests file of 100,001 bytes falls back, or publishes with AI off."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", KEY)
    nine_pair = good_pair_at(NINE, OLD_FEEDS, OLD_INTERESTS)
    if last_good:
        write_settings(tmp_path, OLD_FEEDS, OLD_INTERESTS)
        write_samples(tmp_path, rss, "old-blog", OLD_NINE_TITLES)
        assert refresh(tmp_path, NINE) == 0
        write_samples(tmp_path, rss, "old-blog", OLD_LATER_TITLES)
    write_settings(tmp_path, NEW_FEEDS, NEW_INTERESTS)
    write_samples(tmp_path, rss, "new-blog", NEW_TITLES)
    (tmp_path / "interests.md").write_bytes(b"a" * (BOUND + 1))
    judging_stand_in.instances.clear()

    assert refresh(tmp_path, TEN_THIRTY) == 0

    feed = read_feed(tmp_path)
    state = read_state(tmp_path)
    if last_good:
        assert feed["status"]["config_note"] == MARK
        assert {item["source"]["id"] for item in feed["items"]} == {"old-blog"}
        assert all("I follow AI tools." in text for text in judged_with(judging_stand_in))
        assert state["last_good_config"] == nine_pair
    else:
        assert feed["status"]["ai"] == "off"
        assert feed["status"].get("config_note") is None
        assert judged_with(judging_stand_in) == []
        assert "last_good_config" not in state
