"""FR-05 for SLICE-040: each out-of-range setting is named in file order, through the refresh command."""

from __future__ import annotations

from pathlib import Path

import pytest

from feed_engine.cli import main
from shared_scaffolding import NOW, write_source_list
from test_slice037_settings import EARLIER_FEED


def test_fr05_reddit_share_written_before_source_share_is_named_first(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """FR-05 (INV-03): reddit_share 150 written above source_share 150 is named first, joined by "; "."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path, "36", "60", "150", reddit_share="150")
    samples = tmp_path / "samples"
    samples.mkdir()
    out = tmp_path / "feed.json"
    out.write_bytes(EARLIER_FEED)

    exit_code = main(
        [
            "refresh",
            "--config",
            "feeds.yaml",
            "--sample-feeds",
            str(samples),
            "--out",
            str(out),
            "--now",
            NOW.isoformat(),
        ]
    )

    captured = capsys.readouterr()
    assert exit_code == 2
    assert captured.err == (
        "The source list feeds.yaml is not usable: "
        "reddit_share must be a whole number from 0 to 100, not 150; "
        "source_share must be a whole number from 1 to 100, not 150\n"
    )
    assert captured.out == ""
    assert out.read_bytes() == EARLIER_FEED
