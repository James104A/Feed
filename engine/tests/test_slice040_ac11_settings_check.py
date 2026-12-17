"""The settings check names each out-of-range source setting with its line: AC-11 of SLICE-040.

Runs the check-config command (`feed_engine.cli.main`) from inside a temporary folder, so the source list is
named "feeds.yaml" exactly as the reader's command names it. Reuses the folder snapshot of SLICE-014.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from feed_engine.cli import main
from test_slice014_decision_matrix import snapshot

INTERESTS = "I follow the NFL.\n"

FEEDS = (
    "settings:\n"
    "  window_hours: 36\n"
    "  max_items: 60\n"
    "  reddit_share: 25\n"
    "  source_share: 150\n"
    "topics:\n"
    "  - id: nfl\n"
    "    label: NFL\n"
    "    sources:\n"
    "      - id: good-blog\n"
    "        url: https://good.example/feed.xml\n"
    "        paywalled: false\n"
    "      # a busy blog with its own limit\n"
    "      - { id: steelers-depot, url: https://steelers.example/f.xml, paywalled: false, max_items: 61 }\n"
)


def test_ac11_the_settings_check_names_each_out_of_range_source_setting_with_its_line(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """AC-11 (FR-06, FR-07, FR-08): source_share 150 on line 5 and "steelers-depot" max_items 61 on line 14;
    checking the settings lists each as one problem line naming its line, in the wording of FR-06 and FR-07,
    in file order, and changes nothing.
    """
    lines = FEEDS.splitlines()
    assert lines[4] == "  source_share: 150"
    assert "steelers-depot" in lines[13]
    assert "max_items: 61" in lines[13]
    monkeypatch.chdir(tmp_path)
    (tmp_path / "feeds.yaml").write_text(FEEDS, encoding="utf-8")
    (tmp_path / "interests.md").write_text(INTERESTS, encoding="utf-8")
    before = snapshot(tmp_path)
    capsys.readouterr()

    code = main(["check-config", "--config", "feeds.yaml"])

    captured = capsys.readouterr()
    assert code != 0
    assert captured.err.splitlines() == [
        # FR-06 and FR-08: the source_share line
        "feeds.yaml line 5: source_share must be a whole number from 1 to 100, not 150",
        # FR-07 and FR-08: the source max_items line
        "feeds.yaml line 14: source steelers-depot max_items must be a whole number from 1 to 60, not 61",
    ]
    assert snapshot(tmp_path) == before
