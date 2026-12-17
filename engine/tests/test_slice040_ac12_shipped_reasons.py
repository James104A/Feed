"""AC-12 (INV-04): the reasons for window_hours and max_items stay as shipped, through the refresh command."""

from __future__ import annotations

from pathlib import Path

import pytest

from feed_engine.cli import main
from shared_scaffolding import write_source_list

NOW = "2026-11-24T12:00:00+00:00"
EARLIER_FEED = b'{"earlier": "feed file"}\n'


def test_ac12_inv04_max_items_61_with_source_share_150_gets_the_shipped_reason(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-12 (INV-04): window_hours 36, max_items 61 and source_share 150 give the max_items reason."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path, "36", "61", "150")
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
    assert sorted(path.name for path in tmp_path.iterdir()) == ["feed.json", "feeds.yaml", "samples"]
