"""The decision matrix of SLICE-014, every case run through `feed-engine refresh` in sample-feeds mode.

R1 (FR-03) keeps valid settings as the last good settings. R2 (FR-02, INV-01) falls back to them when a
file is broken. R3 (FR-02) refuses a broken source list when there are none. R4 (FR-02) publishes with AI
off when only the interests file is broken and there are none.

The helpers at the top are shared with `test_slice014_scenarios.py`.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from feed_engine.cli import main
from shared_scaffolding import state_validator
from test_slice014_config_check import BROKEN_INTERESTS

NINE = "2026-11-24T14:00:00+00:00"
TEN_THIRTY = "2026-11-24T15:30:00+00:00"
MARK = "Using last good config"
KEY = "stand-in-key"

OLD_INTERESTS = "I follow AI tools.\n"
NEW_INTERESTS = "I follow the Steelers.\n"
OLD_NINE_TITLES = ("Quantum widgets reach consumers", "Library cats win municipal awards")
OLD_LATER_TITLES = ("Violin makers adopt carbon fibre", "Glacier surveys reveal shifting rivers")
NEW_TITLES = ("Steelers trade for veteran tackle", "Training camp notebook draws crowds")

RssBuilder = Callable[..., bytes]


def feeds_yaml(source: str, topic: str, label: str) -> str:
    """A valid source list with one source."""
    return (
        "settings:\n  window_hours: 36\n  max_items: 60\n"
        f"topics:\n  - id: {topic}\n    label: {label}\n    sources:\n"
        f"      - id: {source}\n        url: https://example.com/{source}.xml\n"
    )


OLD_FEEDS = feeds_yaml("old-blog", "ai", "AI")
NEW_FEEDS = feeds_yaml("new-blog", "steelers", "Steelers")


def write_samples(folder: Path, rss: RssBuilder, source: str, titles: Sequence[str]) -> None:
    """Save the sample feed for `source`: one recent entry per title."""
    entries = [
        {
            "title": title,
            "link": f"https://example.com/{source}/{title.lower().replace(' ', '-')}",
            "published": datetime(2026, 11, 24, 12, 30, tzinfo=UTC),
            "description": "A short teaser.",
        }
        for title in titles
    ]
    samples = folder / "samples"
    samples.mkdir(exist_ok=True)
    (samples / f"{source}.xml").write_bytes(rss(source, entries))


def write_settings(folder: Path, feeds: str, interests: str | None) -> None:
    """Write the source list, and the interests file unless `interests` is None (then it is removed)."""
    (folder / "feeds.yaml").write_text(feeds, encoding="utf-8")
    if interests is None:
        (folder / "interests.md").unlink(missing_ok=True)
    else:
        (folder / "interests.md").write_text(interests, encoding="utf-8")


def refresh(folder: Path, now: str) -> int:
    """Run `feed-engine refresh` on the folder's settings and sample feeds at `now`."""
    return main(
        [
            "refresh",
            "--config",
            str(folder / "feeds.yaml"),
            "--sample-feeds",
            str(folder / "samples"),
            "--out",
            str(folder / "site" / "data" / "feed.json"),
            "--now",
            now,
        ]
    )


def read_feed(folder: Path) -> dict[str, Any]:
    feed: dict[str, Any] = json.loads((folder / "site" / "data" / "feed.json").read_text(encoding="utf-8"))
    return feed


def read_state(folder: Path) -> dict[str, Any]:
    state: dict[str, Any] = json.loads((folder / "state" / "items.json").read_text(encoding="utf-8"))
    return state


def judged_with(judging_stand_in: SimpleNamespace) -> list[str]:
    """The system text of every judging request made so far: the rubric and the interests it carried."""
    return [call["system"][0]["text"] for made in judging_stand_in.instances for call in made.calls]


def snapshot(folder: Path) -> dict[str, bytes | None]:
    """Every path under `folder` with its bytes (None for a folder), to show nothing changed."""
    return {
        str(path.relative_to(folder)): path.read_bytes() if path.is_file() else None
        for path in sorted(folder.rglob("*"))
    }


def good_pair_at(now: str, feeds: str, interests: str) -> dict[str, str]:
    return {"saved_at": now, "feeds": feeds, "interests": interests}


# One row per case of `decision_matrix.cases` in spec.json: (case id, rule, settings valid, last good exists).
CASES = [
    ("R1-1", "R1", "Yes", "Yes"),
    ("R1-2", "R1", "Yes", "No"),
    ("R2-1", "R2", "Source list broken", "Yes"),
    ("R2-2", "R2", "Only interests file broken", "Yes"),
    ("R3-1", "R3", "Source list broken", "No"),
    ("R4-1", "R4", "Only interests file broken", "No"),
]

# Each broken source list: how the valid current list is broken, and the shipped refusal that names it.
SOURCE_VARIANTS: dict[str, tuple[Callable[[str], str], str]] = {
    "max-items-61": (
        lambda text: text.replace("max_items: 60", "max_items: 61"),
        "The source list {feeds} is not usable: max_items must be a whole number from 1 to 60, not 61",
    ),
    "window-hours-0": (
        lambda text: text.replace("window_hours: 36", "window_hours: 0"),
        "The source list {feeds} is not usable: window_hours must be a whole number from 1 to 168, not 0",
    ),
    "a-source-with-no-url": (
        lambda text: text.replace("        url: https://example.com/new-blog.xml\n", "        prior: 0.1\n"),
        "Source new-blog in the source list {feeds} has no url",
    ),
    "yaml-that-does-not-parse": (
        lambda text: text.replace("  max_items: 60\n", "\tmax_items: 60\n"),
        "The source list {feeds} is not valid YAML: ",
    ),
}
INTERESTS_VARIANTS = sorted(BROKEN_INTERESTS)

ROWS = [
    (case_id, rule, valid, last_good, variant)
    for case_id, rule, valid, last_good in CASES
    for variant in (
        ["valid"]
        if valid == "Yes"
        else sorted(SOURCE_VARIANTS)
        if valid == "Source list broken"
        else INTERESTS_VARIANTS
    )
]


@pytest.mark.parametrize(
    ("case_id", "rule", "valid", "last_good", "variant"),
    ROWS,
    ids=[f"{row[0]}-{row[4]}" for row in ROWS],
)
def test_decision_matrix_cases(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: RssBuilder,
    assert_valid_feed: Callable[[object], None],
    judging_stand_in: SimpleNamespace,
    case_id: str,
    rule: str,
    valid: str,
    last_good: str,
    variant: str,
) -> None:
    """R1 to R4 (FR-02, FR-03, INV-01): each case gives the matrix's outcome and side effects."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", KEY)
    write_samples(tmp_path, rss, "old-blog", OLD_NINE_TITLES)
    write_samples(tmp_path, rss, "new-blog", NEW_TITLES)
    nine_pair = good_pair_at(NINE, OLD_FEEDS, OLD_INTERESTS)
    nine_source_count = 1
    if last_good == "Yes":
        write_settings(tmp_path, OLD_FEEDS, OLD_INTERESTS)
        assert refresh(tmp_path, NINE) == 0
        assert read_state(tmp_path)["last_good_config"] == nine_pair
        write_samples(tmp_path, rss, "old-blog", OLD_LATER_TITLES)
    # The current settings: valid, or with one file broken.
    feeds, interests = NEW_FEEDS, NEW_INTERESTS
    if valid == "Source list broken":
        feeds = SOURCE_VARIANTS[variant][0](NEW_FEEDS)
        assert feeds != NEW_FEEDS
    write_settings(tmp_path, feeds, interests)
    if valid == "Only interests file broken":
        BROKEN_INTERESTS[variant][0](tmp_path)
    earlier = b'{"earlier": "feed file"}\n'
    if rule == "R3":
        (tmp_path / "site" / "data").mkdir(parents=True)
        (tmp_path / "site" / "data" / "feed.json").write_bytes(earlier)
    before = snapshot(tmp_path)
    judging_stand_in.instances.clear()
    capsys.readouterr()

    code = refresh(tmp_path, TEN_THIRTY)

    captured = capsys.readouterr()
    judged = judged_with(judging_stand_in)
    if rule == "R3":  # FR-02: refused as shipped, nothing written.
        assert code == 2
        assert captured.out == ""
        template = SOURCE_VARIANTS[variant][1].format(feeds=tmp_path / "feeds.yaml")
        assert captured.err.startswith(template)
        assert captured.err.endswith("\n")
        assert captured.err.count("\n") == 1
        if variant != "yaml-that-does-not-parse":
            assert captured.err == template + "\n"
        assert snapshot(tmp_path) == before
        assert (tmp_path / "site" / "data" / "feed.json").read_bytes() == earlier
        assert not (tmp_path / "state").exists()
        return
    assert code == 0
    feed = read_feed(tmp_path)
    assert_valid_feed(feed)
    assert not list(state_validator().iter_errors(read_state(tmp_path)))
    sources = {item["source"]["id"] for item in feed["items"]}
    if rule == "R1":  # FR-03: built from the current settings, which are kept as the last good ones.
        assert sources == {"new-blog"}
        assert len(feed["items"]) == 2
        assert feed["topics"] == [{"id": "steelers", "label": "Steelers"}]
        assert feed["status"].get("config_note") is None
        assert read_state(tmp_path)["last_good_config"] == good_pair_at(TEN_THIRTY, NEW_FEEDS, NEW_INTERESTS)
        assert any("I follow the Steelers." in text for text in judged)
    elif rule == "R2":  # FR-02, INV-01: built from the 9:00 settings, which stay as they were.
        assert captured.err == ""
        assert feed["items"]
        assert sources == {"old-blog"}
        assert feed["topics"] == [{"id": "ai", "label": "AI"}]
        assert feed["status"]["source_count"] == nine_source_count
        assert feed["status"]["config_note"] == MARK
        assert judged
        assert all("I follow AI tools." in text and "Steelers" not in text for text in judged)
        assert read_state(tmp_path)["last_good_config"] == nine_pair
    else:  # R4, FR-02: published from the current source list with AI off, and nothing kept.
        assert captured.err == ""
        assert sources == {"new-blog"}
        assert feed["status"]["ai"] == "off"
        assert feed["status"].get("config_note") is None
        assert judged == []
        assert "last_good_config" not in read_state(tmp_path)
