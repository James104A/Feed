"""Acceptance scenarios for SLICE-026, run through the `feed-engine refresh` command in sample-feeds mode."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from feed_engine.cli import main

NOW = "2026-11-24T12:00:00+00:00"
EARLIER_FEED = b'{"earlier": "feed file"}\n'


def write_source_list(folder: Path, window_hours: str, max_items: str) -> Path:
    """Write `feeds.yaml` with one source and the given settings, exactly as written."""
    path = folder / "feeds.yaml"
    path.write_text(
        "\n".join(
            [
                f"settings: {{ window_hours: {window_hours}, max_items: {max_items} }}",
                "topics:",
                "  - id: ai",
                "    label: AI",
                "    sources:",
                '      - { id: example-blog, url: "https://example.com/example-blog.xml" }',
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def test_ac01_too_many_items_in_the_settings_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-01 (FR-02, INV-01, INV-05, INV-06): max_items 61 is refused in one line; the earlier feed stays."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path, "36", "61")
    samples = tmp_path / "samples"
    samples.mkdir()
    out = tmp_path / "feed.json"
    out.write_bytes(EARLIER_FEED)

    exit_code = main(
        ["refresh", "--config", "feeds.yaml", "--sample-feeds", str(samples), "--out", str(out), "--now", NOW]
    )

    captured = capsys.readouterr()
    assert exit_code == 2
    assert captured.err == (
        "The source list feeds.yaml is not usable: max_items must be a whole number from 1 to 60, not 61\n"
    )
    assert captured.out == ""
    assert out.read_bytes() == EARLIER_FEED


def test_ac02_zero_hours_in_the_settings_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-02 (FR-01, INV-02, INV-05, INV-06): window_hours 0 is refused in one line; no feed file is made."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path, "0", "60")
    samples = tmp_path / "samples"
    samples.mkdir()
    out = tmp_path / "feed.json"

    exit_code = main(
        ["refresh", "--config", "feeds.yaml", "--sample-feeds", str(samples), "--out", str(out), "--now", NOW]
    )

    captured = capsys.readouterr()
    assert exit_code == 2
    assert captured.err == (
        "The source list feeds.yaml is not usable: window_hours must be a whole number from 1 to 168, not 0\n"
    )
    assert captured.out == ""
    assert not out.exists()


def test_ac03_two_bad_settings_are_named_in_one_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-03 (FR-03, INV-01, INV-02, INV-05): window_hours 200 and max_items -5 give one line naming both."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path, "200", "-5")
    samples = tmp_path / "samples"
    samples.mkdir()
    out = tmp_path / "feed.json"

    exit_code = main(
        ["refresh", "--config", "feeds.yaml", "--sample-feeds", str(samples), "--out", str(out), "--now", NOW]
    )

    captured = capsys.readouterr()
    assert exit_code == 2
    assert captured.err == (
        "The source list feeds.yaml is not usable: "
        "window_hours must be a whole number from 1 to 168, not 200; "
        "max_items must be a whole number from 1 to 60, not -5\n"
    )
    assert captured.out == ""
    assert not out.exists()


def test_ac04_the_largest_settings_give_the_60_newest_items_in_a_valid_feed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-04 (INV-01, INV-02): window_hours 168, max_items 60 and 75 recent entries give the 60 newest."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path, "168", "60")
    now = datetime.fromisoformat(NOW)
    entries = [
        {
            "title": f"Story {n:02d}",
            "link": f"https://example.com/story-{n:02d}",
            "published": now - timedelta(minutes=79 * n + 5),
            "description": "Teaser.",
        }
        for n in range(75)
    ]
    samples = tmp_path / "samples"
    samples.mkdir()
    (samples / "example-blog.xml").write_bytes(rss("Example Blog", entries))
    out = tmp_path / "feed.json"

    exit_code = main(
        ["refresh", "--config", "feeds.yaml", "--sample-feeds", str(samples), "--out", str(out), "--now", NOW]
    )

    capsys.readouterr()
    feed = json.loads(out.read_text(encoding="utf-8"))
    assert exit_code == 0
    assert [item["title"] for item in feed["items"]] == [f"Story {n:02d}" for n in range(60)]
    assert_valid_feed(feed)


def test_ac05_the_smallest_settings_give_only_the_newest_item_inside_the_hour(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
) -> None:
    """AC-05 (INV-01, INV-02): window_hours 1 and max_items 1 keep only the 10-minute-old entry."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path, "1", "1")
    now = datetime.fromisoformat(NOW)
    entries = [
        {
            "title": title,
            "link": f"https://example.com/{slug}",
            "published": now - age,
            "description": "Teaser.",
        }
        for title, slug, age in [
            ("Ten minutes old", "ten", timedelta(minutes=10)),
            ("Twenty minutes old", "twenty", timedelta(minutes=20)),
            ("Thirty minutes old", "thirty", timedelta(minutes=30)),
            ("Two hours old", "two-hours", timedelta(hours=2)),
        ]
    ]
    samples = tmp_path / "samples"
    samples.mkdir()
    (samples / "example-blog.xml").write_bytes(rss("Example Blog", entries))
    out = tmp_path / "feed.json"

    exit_code = main(
        ["refresh", "--config", "feeds.yaml", "--sample-feeds", str(samples), "--out", str(out), "--now", NOW]
    )

    capsys.readouterr()
    feed = json.loads(out.read_text(encoding="utf-8"))
    assert exit_code == 0
    assert [item["title"] for item in feed["items"]] == ["Ten minutes old"]


def test_ac12_an_entry_older_than_the_window_is_left_out(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
) -> None:
    """AC-12 (INV-02): with window_hours 36, only the entry 2 hours old is kept, not the one 40 hours old."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path, "36", "60")
    now = datetime.fromisoformat(NOW)
    entries = [
        {
            "title": "Two hours old",
            "link": "https://example.com/recent",
            "published": now - timedelta(hours=2),
            "description": "Recent.",
        },
        {
            "title": "Forty hours old",
            "link": "https://example.com/old",
            "published": now - timedelta(hours=40),
            "description": "Old.",
        },
    ]
    samples = tmp_path / "samples"
    samples.mkdir()
    (samples / "example-blog.xml").write_bytes(rss("Example Blog", entries))
    out = tmp_path / "feed.json"

    exit_code = main(
        ["refresh", "--config", "feeds.yaml", "--sample-feeds", str(samples), "--out", str(out), "--now", NOW]
    )

    capsys.readouterr()
    feed = json.loads(out.read_text(encoding="utf-8"))
    assert exit_code == 0
    assert [item["title"] for item in feed["items"]] == ["Two hours old"]
