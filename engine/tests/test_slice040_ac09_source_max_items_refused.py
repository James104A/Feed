"""AC-09 for SLICE-040, run through the `feed-engine refresh` command in sample-feeds mode."""

from __future__ import annotations

from pathlib import Path

import pytest

from feed_engine.cli import main

NOW = "2026-11-24T12:00:00+00:00"
EARLIER_FEED = b'{"earlier": "feed file"}\n'


def write_source_list(folder: Path) -> Path:
    """Write `feeds.yaml`: source_share 200 and the blog source "steelers-depot" with max_items 0."""
    path = folder / "feeds.yaml"
    path.write_text(
        "\n".join(
            [
                "settings: { window_hours: 36, max_items: 60, source_share: 200 }",
                "topics:",
                "  - id: steelers",
                "    label: Steelers",
                "    sources:",
                '      - { id: steelers-depot, url: "https://example.com/steelers-depot.xml", max_items: 0 }',
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def test_ac09_source_share_200_and_a_blog_source_at_max_items_0_are_refused_in_one_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-09 (FR-05, FR-07, INV-03): both settings are named in file order in one line; nothing changes."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path)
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
        "The source list feeds.yaml is not usable: "
        "source_share must be a whole number from 1 to 100, not 200; "
        "source steelers-depot max_items must be a whole number from 1 to 60, not 0\n"
    )
    assert captured.out == ""
    assert out.read_bytes() == EARLIER_FEED
    assert sorted(path.name for path in tmp_path.iterdir()) == ["feed.json", "feeds.yaml", "samples"]
    assert list(samples.iterdir()) == []
