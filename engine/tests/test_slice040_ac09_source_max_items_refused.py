"""AC-09 for SLICE-040, run through the `feed-engine refresh` command in sample-feeds mode."""

from __future__ import annotations

from pathlib import Path

import pytest

from shared_scaffolding import write_source_list
from test_slice037_settings import EARLIER_FEED, refresh_command, write_earlier_feed


def test_ac09_source_share_200_and_a_blog_source_at_max_items_0_are_refused_in_one_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-09 (FR-05, FR-07, INV-03): both settings are named in file order in one line; nothing changes."""
    monkeypatch.chdir(tmp_path)
    write_source_list(tmp_path, "36", "60", "200", source_max_items="0")
    samples = tmp_path / "samples"
    samples.mkdir()
    write_earlier_feed(tmp_path)

    exit_code = refresh_command()

    captured = capsys.readouterr()
    assert exit_code == 2
    assert captured.err == (
        "The source list feeds.yaml is not usable: "
        "source_share must be a whole number from 1 to 100, not 200; "
        "source example-blog max_items must be a whole number from 1 to 60, not 0\n"
    )
    assert captured.out == ""
    assert (tmp_path / "site" / "data" / "feed.json").read_bytes() == EARLIER_FEED
    assert sorted(path.name for path in tmp_path.iterdir()) == ["feeds.yaml", "samples", "site"]
    assert list(samples.iterdir()) == []
