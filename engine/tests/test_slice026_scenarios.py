"""Acceptance scenarios for SLICE-026, run through the `feed-engine refresh` command in sample-feeds mode."""

from __future__ import annotations

import json
import subprocess
import sys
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


def write_two_source_list(folder: Path, first_id: str, second_id: str) -> Path:
    """Write `feeds.yaml` with two sources (window_hours 36, max_items 60), in the given order."""
    path = folder / "feeds.yaml"
    path.write_text(
        "\n".join(
            [
                "settings: { window_hours: 36, max_items: 60 }",
                "topics:",
                "  - id: ai",
                "    label: AI",
                "    sources:",
                f'      - {{ id: {first_id}, url: "https://example.com/{first_id}.xml" }}',
                f'      - {{ id: {second_id}, url: "https://example.com/{second_id}.xml" }}',
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def test_ac06_a_source_over_5_mb_is_left_out_and_the_others_are_kept(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
) -> None:
    """AC-06 (FR-04, INV-03): "Big Feed" of 5,000,001 bytes fails; "Example Blog" still gives its items."""
    monkeypatch.chdir(tmp_path)
    write_two_source_list(tmp_path, "example-blog", "big-feed")
    now = datetime.fromisoformat(NOW)
    recent = [
        {
            "title": f"Blog post {n}",
            "link": f"https://example.com/blog/post-{n}",
            "published": now - timedelta(hours=n),
            "description": "Teaser.",
        }
        for n in (1, 2, 3)
    ]
    big = rss("Big Feed", recent[:1])
    big = big + b" " * (5_000_001 - len(big))
    assert len(big) == 5_000_001
    samples = tmp_path / "samples"
    samples.mkdir()
    (samples / "example-blog.xml").write_bytes(rss("Example Blog", recent))
    (samples / "big-feed.xml").write_bytes(big)
    out = tmp_path / "feed.json"

    exit_code = main(
        ["refresh", "--config", "feeds.yaml", "--sample-feeds", str(samples), "--out", str(out), "--now", NOW]
    )

    summary = json.loads(capsys.readouterr().out)
    feed = json.loads(out.read_text(encoding="utf-8"))
    assert exit_code == 0
    assert [item["title"] for item in feed["items"]] == ["Blog post 1", "Blog post 2", "Blog post 3"]
    assert feed["status"]["sources_failing"] == [
        {"id": "big-feed", "error": "The source sent more than 5 MB"}
    ]
    assert summary["sources_failing"] == ["big-feed"]


def test_ac07_a_source_of_exactly_5_mb_is_read_in_full(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
) -> None:
    """AC-07 (INV-03): a valid feed of exactly 5,000,000 bytes is read and none of its sources fail."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path, "36", "60")
    now = datetime.fromisoformat(NOW)
    entry = {
        "title": "One hour old",
        "link": "https://example.com/one-hour",
        "published": now - timedelta(hours=1),
        "description": "Teaser.",
    }
    data = rss("Example Blog", [entry])
    data = data + b" " * (5_000_000 - len(data))
    assert len(data) == 5_000_000
    samples = tmp_path / "samples"
    samples.mkdir()
    (samples / "example-blog.xml").write_bytes(data)
    out = tmp_path / "feed.json"

    exit_code = main(
        ["refresh", "--config", "feeds.yaml", "--sample-feeds", str(samples), "--out", str(out), "--now", NOW]
    )

    capsys.readouterr()
    feed = json.loads(out.read_text(encoding="utf-8"))
    assert exit_code == 0
    assert [item["title"] for item in feed["items"]] == ["One hour old"]
    assert feed["status"]["sources_failing"] == []


def test_ac10_an_output_folder_that_is_a_file_is_refused_in_one_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-10 (FR-06, INV-05, INV-06): `out/feed.json` with `out` a file is refused; `out` is unchanged."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path, "36", "60")
    samples = tmp_path / "samples"
    samples.mkdir()
    blocker = tmp_path / "out"
    blocker.write_bytes(b"not a folder\n")

    exit_code = main(
        [
            "refresh",
            "--config",
            "feeds.yaml",
            "--sample-feeds",
            str(samples),
            "--out",
            "out/feed.json",
            "--now",
            NOW,
        ]
    )

    captured = capsys.readouterr()
    assert exit_code == 2
    assert captured.err.startswith("Cannot write the feed file out/feed.json: ")
    assert len(captured.err.splitlines()) == 1
    assert captured.out == ""
    assert blocker.read_bytes() == b"not a folder\n"


def test_ac11_the_documented_module_start_gives_the_same_summary_and_feed_file(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
) -> None:
    """AC-11 (FR-07): `python -m feed_engine refresh` prints the same summary and writes the same bytes."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path, "36", "60")
    now = datetime.fromisoformat(NOW)
    entry = {
        "title": "One hour old",
        "link": "https://example.com/one-hour",
        "published": now - timedelta(hours=1),
        "description": "Teaser.",
    }
    samples = tmp_path / "samples"
    samples.mkdir()
    (samples / "example-blog.xml").write_bytes(rss("Example Blog", [entry]))
    arguments = ["refresh", "--config", "feeds.yaml", "--sample-feeds", "samples", "--out", "feed.json"]
    arguments += ["--now", NOW]
    out = tmp_path / "feed.json"

    assert main(arguments) == 0
    expected_summary = capsys.readouterr().out
    expected_bytes = out.read_bytes()
    out.unlink()

    result = subprocess.run(  # noqa: S603
        [sys.executable, "-m", "feed_engine", *arguments],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout == expected_summary
    assert out.read_bytes() == expected_bytes


def test_ac08_upper_and_mixed_case_schemes_are_written_in_lower_case(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-08 (FR-05, INV-04): "HTTP://" and "Https://" links are kept with a lower-case scheme."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path, "36", "60")
    now = datetime.fromisoformat(NOW)
    entries = [
        {
            "title": title,
            "link": link,
            "published": now - timedelta(hours=hours),
            "description": "Teaser.",
        }
        for title, link, hours in [
            ("Upper case", "HTTP://example.com/a", 1),
            ("Mixed case", "Https://example.com/b", 2),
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
    assert [item["url"] for item in feed["items"]] == ["http://example.com/a", "https://example.com/b"]
    assert_valid_feed(feed)


def test_ac09_the_same_link_in_two_letter_cases_from_one_source_gives_one_item(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
) -> None:
    """AC-09 (FR-05): "HTTP://example.com/story" and "http://example.com/story" give a single item."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path, "36", "60")
    now = datetime.fromisoformat(NOW)
    entries = [
        {
            "title": title,
            "link": link,
            "published": now - timedelta(hours=hours),
            "description": "Teaser.",
        }
        for title, link, hours in [
            ("Story, upper case", "HTTP://example.com/story", 2),
            ("Story, lower case", "http://example.com/story", 1),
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
    assert [item["url"] for item in feed["items"]] == ["http://example.com/story"]


def test_ac13_a_mailto_link_in_capitals_is_not_in_the_feed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
) -> None:
    """AC-13 (INV-04): an entry linked "MAILTO:reader@example.com" is left out of the feed file."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path, "36", "60")
    now = datetime.fromisoformat(NOW)
    entry = {
        "title": "Write to the reader",
        "link": "MAILTO:reader@example.com",
        "published": now - timedelta(hours=1),
        "description": "Not a web link.",
    }
    samples = tmp_path / "samples"
    samples.mkdir()
    (samples / "example-blog.xml").write_bytes(rss("Example Blog", [entry]))
    out = tmp_path / "feed.json"

    exit_code = main(
        ["refresh", "--config", "feeds.yaml", "--sample-feeds", str(samples), "--out", str(out), "--now", NOW]
    )

    capsys.readouterr()
    feed = json.loads(out.read_text(encoding="utf-8"))
    assert exit_code == 0
    assert feed["items"] == []
