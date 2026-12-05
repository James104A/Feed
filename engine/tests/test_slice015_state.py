"""The state file keeps preview lookups (SLICE-015, FR-02, INV-02)."""

from __future__ import annotations

import copy
import json
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from feed_engine.state import Budget, LastRefresh, Preview, State, StoredItem, load_state, prune, save_state

CONTRACTS_DIR = Path(__file__).resolve().parents[2] / "contracts"
NOW = datetime(2026, 5, 1, 12, 0, tzinfo=UTC)
ID_A = "aaaaaaaaaaaaaaaa"
ID_B = "bbbbbbbbbbbbbbbb"
ID_C = "cccccccccccccccc"
LIMIT = 2048


def state_validator() -> Draft202012Validator:
    schema = json.loads((CONTRACTS_DIR / "data" / "engine-state.schema.json").read_text(encoding="utf-8"))
    return Draft202012Validator(schema, format_checker=FormatChecker())


def state_with(previews: dict[str, Preview]) -> State:
    return State(
        items={
            ID_A: StoredItem(
                judged_at=NOW - timedelta(hours=1), score=70, why="A reason", scored_by="claude-haiku-5-5"
            )
        },
        budget=Budget(
            date=date(2026, 5, 1), items_scored=1, input_tokens=900, output_tokens=120, est_usd=0.00015
        ),
        last_refresh=LastRefresh(
            at=NOW,
            model="claude-haiku-5-5",
            items_judged=1,
            input_tokens=900,
            output_tokens=120,
            est_usd=0.00015,
            ai="on",
        ),
        previews=previews,
    )


def two_previews() -> dict[str, Preview]:
    return {
        ID_A: Preview(looked_up_at=NOW - timedelta(hours=1), image="https://example.com/a.jpg"),
        ID_B: Preview(looked_up_at=NOW - timedelta(hours=2), image=None),
    }


def saved_document() -> dict[str, Any]:
    return {
        "version": 1,
        "items": {
            ID_A: {"judged_at": "2026-05-01T11:00:00+00:00", "score": 70, "why": "A reason", "scored_by": "m"}
        },
        "budget": {
            "date": "2026-05-01",
            "items_scored": 1,
            "input_tokens": 1,
            "output_tokens": 1,
            "est_usd": 0,
        },
        "last_refresh": {
            "at": "2026-05-01T12:00:00+00:00",
            "model": "m",
            "items_judged": 1,
            "input_tokens": 1,
            "output_tokens": 1,
            "est_usd": 0,
            "ai": "on",
        },
    }


def with_previews(previews: object) -> dict[str, Any]:
    document = copy.deepcopy(saved_document())
    document["previews"] = previews
    return document


def good_entry() -> dict[str, Any]:
    return {"looked_up_at": "2026-05-01T11:00:00+00:00", "image": "https://example.com/a.jpg"}


def malformed_previews() -> dict[str, object]:
    return {
        "a-list": [good_entry()],
        "a-string": "https://example.com/a.jpg",
        "a-bad-item-id": {"not-an-id": good_entry()},
        "an-entry-that-is-not-an-object": {ID_B: "https://example.com/a.jpg"},
        "an-image-that-is-not-a-string": {ID_B: {**good_entry(), "image": 7}},
        "a-bad-time": {ID_B: {**good_entry(), "looked_up_at": "yesterday"}},
        "a-missing-image": {ID_B: {"looked_up_at": "2026-05-01T11:00:00+00:00"}},
        "an-ftp-image": {ID_B: {**good_entry(), "image": "ftp://example.com/a.jpg"}},
        "a-javascript-image": {ID_B: {**good_entry(), "image": "javascript:alert(1)"}},
        "an-overlong-image": {ID_B: {**good_entry(), "image": "https://example.com/" + "a" * LIMIT}},
        "one-bad-entry-among-good-ones": {ID_A: good_entry(), ID_B: {**good_entry(), "image": "data:,x"}},
    }


def test_fr02_the_sample_document_with_previews_is_valid() -> None:
    """FR-02: the documents the next tests break one rule at a time are valid to begin with."""
    document = with_previews({ID_A: good_entry(), ID_B: {**good_entry(), "image": None}})

    assert not list(state_validator().iter_errors(document))


def test_fr02_a_saved_state_with_previews_loads_back_equal_and_matches_the_schema(tmp_path: Path) -> None:
    """FR-02: what is saved is what is loaded, and the file is valid against the state contract."""
    path = tmp_path / "state" / "items.json"
    original = state_with(two_previews())

    save_state(original, path)

    document = json.loads(path.read_text(encoding="utf-8"))
    assert not list(state_validator().iter_errors(document))
    assert sorted(document["previews"]) == [ID_A, ID_B]
    assert document["previews"][ID_B]["image"] is None
    assert load_state(path) == original


def test_inv02_a_state_with_no_previews_is_written_without_a_previews_key(tmp_path: Path) -> None:
    """INV-02: an empty `previews` is left out, so the file is exactly what it was before this slice."""
    path = tmp_path / "items.json"

    save_state(state_with({}), path)

    document = json.loads(path.read_text(encoding="utf-8"))
    assert "previews" not in document
    assert not list(state_validator().iter_errors(document))


def test_fr02_a_document_from_before_this_slice_loads_with_empty_previews(tmp_path: Path) -> None:
    """FR-02: a state file with no `previews` loads, with the judged items kept and no previews."""
    path = tmp_path / "items.json"
    path.write_text(json.dumps(saved_document()), encoding="utf-8")

    state = load_state(path)

    assert state.previews == {}
    assert list(state.items) == [ID_A]
    assert state.last_refresh is not None


@pytest.mark.parametrize("name", sorted(malformed_previews()))
def test_inv02_a_malformed_previews_value_loads_as_no_previews_and_keeps_the_rest(
    tmp_path: Path, name: str
) -> None:
    """INV-02: a bad `previews` reads as empty; the judged items, budget and last refresh are kept."""
    document = with_previews(malformed_previews()[name])
    if name != "a-bad-time":  # the schema's date-time format is not checked without an optional package
        assert list(state_validator().iter_errors(document))
    path = tmp_path / "items.json"
    path.write_text(json.dumps(document), encoding="utf-8")

    state = load_state(path)

    assert state.previews == {}
    assert list(state.items) == [ID_A]
    assert (state.items[ID_A].score, state.items[ID_A].why) == (70, "A reason")
    assert state.budget.date == date(2026, 5, 1)
    assert state.budget.items_scored == 1
    assert state.last_refresh is not None
    assert state.last_refresh.ai == "on"


def test_inv02_an_image_of_exactly_2048_characters_is_kept(tmp_path: Path) -> None:
    """INV-02: the limit is 2048 characters; a link of exactly that length is a valid preview."""
    image = "https://example.com/" + "a" * (LIMIT - len("https://example.com/"))
    assert len(image) == LIMIT
    path = tmp_path / "items.json"
    path.write_text(json.dumps(with_previews({ID_B: {**good_entry(), "image": image}})), encoding="utf-8")

    assert load_state(path).previews[ID_B].image == image


def test_inv02_prune_carries_previews_through_unchanged() -> None:
    """INV-02: pruning old judged items leaves the previews exactly as they were."""
    previews = {
        **two_previews(),
        ID_C: Preview(looked_up_at=NOW - timedelta(days=30), image="https://example.com/c.jpg"),
    }
    state = state_with(previews)

    pruned = prune(state, NOW)

    assert pruned.previews == previews
