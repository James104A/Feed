"""AC-08 of SLICE-040: an out-of-range source_share is refused when there are no last good settings.

Runs the refresh command (`feed_engine.cli.main`) from inside a temporary folder with saved sample feeds and
`--now`, so nothing reaches a network (ADR-0004). The folder, source list and command come from the SLICE-037
settings tests; only the source_share line is added.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from test_slice014_decision_matrix import snapshot
from test_slice037_settings import EARLIER_FEED, prepare, refresh_command, source_list, write_earlier_feed


def with_source_share(value: str) -> str:
    """The shared source list with `source_share: <value>` written, as given, in its settings."""
    return source_list().replace("topics:\n", f"  source_share: {value}\ntopics:\n", 1)


@pytest.mark.parametrize(
    ("value", "written"),
    [
        pytest.param("0", "0", id="zero"),
        pytest.param("101", "101", id="101"),
        pytest.param("-1", "-1", id="minus-1"),
        pytest.param("15.5", "15.5", id="fraction"),
        pytest.param("true", "true", id="true"),
        pytest.param('"lots"', "lots", id="text"),
        pytest.param("", "None", id="empty"),
        # Over any limit, sent through the refresh command (CLAUDE.md "Bound what comes from outside").
        pytest.param("100000000000000000000", "100000000000000000000", id="over-the-limit"),
    ],
)
def test_ac08_an_out_of_range_source_share_is_refused_when_there_are_no_last_good_settings(
    value: str,
    written: str,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """AC-08 (FR-05, FR-06, INV-03): with no last good settings, window_hours 36, max_items 60 and a
    source_share of 0, 101, -1, 15.5, true, "lots", empty or 100000000000000000000 is refused with the one
    line "The source list feeds.yaml is not usable: source_share must be a whole number from 1 to 100, not
    <value>", the value as written, and the last published feed is unchanged (INV-03: no feed is built).
    """
    prepare(tmp_path, monkeypatch, with_source_share(value))
    write_earlier_feed(tmp_path)
    before = snapshot(tmp_path)
    capsys.readouterr()

    code = refresh_command()

    captured = capsys.readouterr()
    assert code != 0
    assert captured.out == ""
    assert captured.err == (
        "The source list feeds.yaml is not usable: "
        f"source_share must be a whole number from 1 to 100, not {written}\n"
    )
    assert snapshot(tmp_path) == before
    assert (tmp_path / "site" / "data" / "feed.json").read_bytes() == EARLIER_FEED
