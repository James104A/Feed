"""AC-12 (INV-04): the reasons for window_hours and max_items stay as shipped, through the refresh command."""

from __future__ import annotations

from pathlib import Path

import pytest

from shared_scaffolding import write_source_list
from test_slice037_settings import EARLIER_FEED, refresh_command, write_earlier_feed


def test_ac12_inv04_max_items_61_with_source_share_150_gets_the_shipped_reason(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-12 (INV-04): window_hours 36, max_items 61 and source_share 150 give the max_items reason."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path, "36", "61", "150")
    samples = tmp_path / "samples"
    samples.mkdir()
    write_earlier_feed(tmp_path)

    exit_code = refresh_command()

    captured = capsys.readouterr()
    assert exit_code == 2
    assert captured.err == (
        "The source list feeds.yaml is not usable: max_items must be a whole number from 1 to 60, not 61\n"
    )
    assert captured.out == ""
    assert (tmp_path / "site" / "data" / "feed.json").read_bytes() == EARLIER_FEED
    assert sorted(path.name for path in tmp_path.iterdir()) == ["feeds.yaml", "samples", "site"]
