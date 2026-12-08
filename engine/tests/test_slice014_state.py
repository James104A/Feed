"""The working memory keeps the last good settings (SLICE-014, FR-03, INV-01)."""

from __future__ import annotations

import copy
import json
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import pytest

from feed_engine.state import LastGoodConfig, State, load_state, prune, save_state
from shared_scaffolding import state_validator
from test_slice015_state import ID_A, NOW, saved_document, state_with, two_previews

SAVED_AT = datetime(2026, 11, 24, 14, 0, tzinfo=UTC)
FEEDS = "window_hours: 36\nmax_items: 60\n"
INTERESTS = "I follow the Steelers.\n"
BOUND = 100_000


def good_pair() -> dict[str, str]:
    return {"saved_at": "2026-11-24T14:00:00+00:00", "feeds": FEEDS, "interests": INTERESTS}


def with_last_good(value: object) -> dict[str, Any]:
    document = copy.deepcopy(saved_document())
    document["last_good_config"] = value
    return document


def kept_state() -> State:
    state = state_with(two_previews())
    state.last_good_config = LastGoodConfig(saved_at=SAVED_AT, feeds=FEEDS, interests=INTERESTS)
    return state


def malformed_pairs() -> dict[str, object]:
    return {
        "feeds-over-the-bound": {**good_pair(), "feeds": "a" * (BOUND + 1)},
        "interests-blank": {**good_pair(), "interests": "  \n \n"},
        "a-key-the-contract-does-not-allow": {**good_pair(), "extra": "x"},
        "not-an-object": "feeds.yaml",
    }


def test_fr03_the_last_good_settings_survive_a_round_trip_and_match_the_schema(tmp_path: Path) -> None:
    """FR-03: what is saved is what is loaded, and the file is valid against the state contract."""
    path = tmp_path / "state" / "items.json"
    original = kept_state()

    save_state(original, path)

    document = json.loads(path.read_text(encoding="utf-8"))
    assert not list(state_validator().iter_errors(document))
    assert document["last_good_config"] == good_pair()
    assert load_state(path) == original


def test_fr03_a_state_with_no_last_good_settings_is_written_without_the_key(tmp_path: Path) -> None:
    """FR-03: an unset `last_good_config` is left out, so the file is exactly what it was before."""
    path = tmp_path / "items.json"
    state = state_with({})
    assert state.last_good_config is None

    save_state(state, path)

    document = json.loads(path.read_text(encoding="utf-8"))
    assert "last_good_config" not in document
    assert not list(state_validator().iter_errors(document))


@pytest.mark.parametrize("name", sorted(malformed_pairs()))
def test_inv01_a_bad_last_good_value_reads_as_none_and_keeps_the_rest(tmp_path: Path, name: str) -> None:
    """INV-01: a bad `last_good_config` reads as absent; items, budget, last refresh and previews stay."""
    document = with_last_good(malformed_pairs()[name])
    document["previews"] = {
        ID_A: {"looked_up_at": "2026-05-01T11:00:00+00:00", "image": "https://example.com/a.jpg"}
    }
    assert list(state_validator().iter_errors(document))
    path = tmp_path / "items.json"
    path.write_text(json.dumps(document), encoding="utf-8")

    state = load_state(path)

    assert state.last_good_config is None
    assert list(state.items) == [ID_A]
    assert state.budget.date == date(2026, 5, 1)
    assert state.last_refresh is not None
    assert list(state.previews) == [ID_A]


def test_fr03_a_stored_pair_of_exactly_the_bound_is_kept(tmp_path: Path) -> None:
    """FR-03: the bound is 100,000 characters; a text of exactly that length is a valid pair."""
    pair = {**good_pair(), "feeds": "a" * BOUND, "interests": "b" * BOUND}
    path = tmp_path / "items.json"
    path.write_text(json.dumps(with_last_good(pair)), encoding="utf-8")

    kept = load_state(path).last_good_config

    assert kept is not None
    assert (len(kept.feeds), len(kept.interests)) == (BOUND, BOUND)


def test_fr03_prune_keeps_the_last_good_settings_and_the_previews() -> None:
    """FR-03: pruning old judged items leaves the last good settings and the previews as they were."""
    state = kept_state()

    pruned = prune(state, NOW)

    assert pruned.last_good_config == state.last_good_config
    assert pruned.previews == state.previews
