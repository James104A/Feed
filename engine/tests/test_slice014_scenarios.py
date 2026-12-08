"""The scenarios of SLICE-014, run through `feed-engine refresh` in sample-feeds mode."""

from __future__ import annotations

from pathlib import Path

from shared_scaffolding import state_validator
from test_slice014_decision_matrix import (
    NEW_FEEDS,
    NEW_INTERESTS,
    NEW_TITLES,
    NINE,
    RssBuilder,
    read_state,
    refresh,
    write_samples,
    write_settings,
)


def test_ac03_good_settings_become_the_fallback(tmp_path: Path, rss: RssBuilder) -> None:
    """AC-03 (FR-03): a 9:00 refresh with a valid pair and no state keeps both files word for word."""
    write_settings(tmp_path, NEW_FEEDS, NEW_INTERESTS)
    write_samples(tmp_path, rss, "new-blog", NEW_TITLES)
    assert not (tmp_path / "state").exists()

    assert refresh(tmp_path, NINE) == 0

    state = read_state(tmp_path)
    assert not list(state_validator().iter_errors(state))
    assert state["last_good_config"] == {
        "saved_at": "2026-11-24T14:00:00+00:00",
        "feeds": (tmp_path / "feeds.yaml").read_text(encoding="utf-8"),
        "interests": (tmp_path / "interests.md").read_text(encoding="utf-8"),
    }
