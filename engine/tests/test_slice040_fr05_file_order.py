"""FR-05 for SLICE-040: each out-of-range setting is named in file order, through the refresh command."""

from __future__ import annotations

from pathlib import Path

import pytest

from shared_scaffolding import write_source_list
from test_slice037_settings import EARLIER_FEED, refresh_command, write_earlier_feed


def test_fr05_reddit_share_written_before_source_share_is_named_first(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """FR-05 (INV-03): reddit_share 150 written above source_share 150 is named first, joined by "; "."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path, "36", "60", "150", reddit_share="150")
    (tmp_path / "samples").mkdir()
    write_earlier_feed(tmp_path)

    exit_code = refresh_command()

    captured = capsys.readouterr()
    assert exit_code == 2
    assert captured.err == (
        "The source list feeds.yaml is not usable: "
        "reddit_share must be a whole number from 0 to 100, not 150; "
        "source_share must be a whole number from 1 to 100, not 150\n"
    )
    assert captured.out == ""
    assert (tmp_path / "site" / "data" / "feed.json").read_bytes() == EARLIER_FEED
