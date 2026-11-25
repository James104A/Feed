"""Acceptance scenarios for SLICE-005: no duplicates and no junk, through a refresh."""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from feed_engine.cli import main

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)

Builder = Callable[..., bytes]


def write_workspace(
    tmp_path: Path, samples: Mapping[str, bytes], min_scores: Mapping[str, int] | None = None
) -> tuple[Path, Path]:
    """Write a source list naming each sample's source id (topic `nfl`) and the saved samples.

    A source named in `min_scores` gets that `min_score`. Returns the source list path and the
    sample-feeds folder.
    """
    minimums = min_scores or {}
    lines = [
        "settings: { window_hours: 36, max_items: 60 }",
        "topics:",
        "  - id: nfl",
        "    label: NFL",
        "    sources:",
        *(
            f'      - {{ id: {sid}, url: "https://example.com/{sid}.xml"'
            + (f", min_score: {minimums[sid]}" if sid in minimums else "")
            + " }"
            for sid in samples
        ),
    ]
    config = tmp_path / "feeds.yaml"
    config.write_text("\n".join(lines) + "\n", encoding="utf-8")
    sample_dir = tmp_path / "samples"
    sample_dir.mkdir()
    for source_id, data in samples.items():
        (sample_dir / f"{source_id}.xml").write_bytes(data)
    return config, sample_dir


def run_refresh_command(
    config: Path, samples: Path, out: Path, capsys: pytest.CaptureFixture[str]
) -> dict[str, Any]:
    """Run the command, expect exit 0, and return the written feed."""
    exit_code = main(
        [
            "refresh",
            "--config",
            str(config),
            "--sample-feeds",
            str(samples),
            "--out",
            str(out),
            "--now",
            NOW.isoformat(),
        ]
    )
    assert exit_code == 0
    capsys.readouterr()
    feed: dict[str, Any] = json.loads(out.read_text(encoding="utf-8"))
    return feed


def test_ac01_the_same_link_from_two_sources_appears_once(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    rss: Builder,
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-01 (FR-01, INV-01, INV-02): a link shared by two sources gives one item naming the other source."""
    sports = rss(
        "Example Sports",
        [
            {
                "title": "Steelers make a trade",
                "link": "https://www.example.com/trade?utm_source=x",
                "published": NOW - timedelta(hours=4),
                "description": "The sports teaser.",
            }
        ],
    )
    daily = rss(
        "Example Daily",
        [
            {
                "title": "A deal is struck",
                "link": "https://example.com/trade/",
                "published": NOW - timedelta(hours=2),
                "description": "The daily teaser.",
            }
        ],
    )
    config, samples = write_workspace(tmp_path, {"example-sports": sports, "example-daily": daily})

    feed = run_refresh_command(config, samples, tmp_path / "feed.json", capsys)

    assert_valid_feed(feed)
    (item,) = feed["items"]
    assert item["source"]["name"] == "Example Sports"
    assert item["also_covered_by"] == ["Example Daily"]
