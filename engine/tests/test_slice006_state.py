"""The engine's state store: load, save, prune and the day's budget (SLICE-006, INV-01, INV-02)."""

from __future__ import annotations

import json
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from feed_engine.state import (
    Budget,
    LastRefresh,
    State,
    StoredItem,
    budget_for,
    load_state,
    prune,
    save_state,
)

CONTRACTS_DIR = Path(__file__).resolve().parents[2] / "contracts"
NOW = datetime(2026, 5, 1, 12, 0, tzinfo=UTC)
ID_A = "aaaaaaaaaaaaaaaa"
ID_B = "bbbbbbbbbbbbbbbb"
ID_C = "cccccccccccccccc"
ID_D = "dddddddddddddddd"


def state_validator() -> Draft202012Validator:
    schema = json.loads((CONTRACTS_DIR / "data" / "engine-state.schema.json").read_text(encoding="utf-8"))
    return Draft202012Validator(schema, format_checker=FormatChecker())


def stored(judged_at: datetime, score: int | None = 70, why: str | None = "A reason") -> StoredItem:
    return StoredItem(judged_at=judged_at, score=score, why=why, scored_by="claude-haiku-5-5")


def full_state() -> State:
    return State(
        items={ID_A: stored(NOW - timedelta(hours=1)), ID_B: stored(NOW - timedelta(hours=2), None, None)},
        budget=Budget(
            date=date(2026, 5, 1), items_scored=2, input_tokens=900, output_tokens=120, est_usd=0.00015
        ),
        last_refresh=LastRefresh(
            at=NOW,
            model="claude-haiku-5-5",
            items_judged=2,
            input_tokens=900,
            output_tokens=120,
            est_usd=0.00015,
            ai="on",
        ),
    )


def assert_empty(state: State) -> None:
    assert state.items == {}
    assert state.last_refresh is None
    assert (
        state.budget.items_scored,
        state.budget.input_tokens,
        state.budget.output_tokens,
        state.budget.est_usd,
    ) == (0, 0, 0, 0)


def test_inv01_a_missing_file_loads_as_an_empty_state(tmp_path: Path) -> None:
    """INV-01: with no state file nothing has been judged yet."""
    assert_empty(load_state(tmp_path / "state" / "items.json"))


def test_inv01_a_file_that_is_not_json_loads_as_an_empty_state(tmp_path: Path) -> None:
    """INV-01: an unreadable state file is read as empty, never an error."""
    path = tmp_path / "items.json"
    path.write_text("{not json", encoding="utf-8")

    assert_empty(load_state(path))


def _invalid_documents() -> dict[str, object]:
    valid = json.loads(json.dumps(_saved_document()))
    wrong_version = {**valid, "version": 2}
    score_too_high = json.loads(json.dumps(valid))
    score_too_high["items"][ID_A]["score"] = 101
    why_too_long = json.loads(json.dumps(valid))
    why_too_long["items"][ID_A]["why"] = "x" * 141
    no_budget = {key: value for key, value in valid.items() if key != "budget"}
    return {
        "wrong-version": wrong_version,
        "score-too-high": score_too_high,
        "why-too-long": why_too_long,
        "no-budget": no_budget,
        "not-an-object": ["items"],
    }


def _saved_document() -> object:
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


def test_inv01_the_sample_document_is_itself_valid() -> None:
    """INV-01: the documents the next test breaks one rule at a time are valid to begin with."""
    assert not list(state_validator().iter_errors(_saved_document()))


@pytest.mark.parametrize("name", sorted(_invalid_documents()))
def test_inv01_a_file_that_does_not_match_the_schema_loads_as_an_empty_state(
    tmp_path: Path, name: str
) -> None:
    """INV-01: JSON that breaks the state schema is read as empty."""
    document = _invalid_documents()[name]
    assert list(state_validator().iter_errors(document))
    path = tmp_path / "items.json"
    path.write_text(json.dumps(document), encoding="utf-8")

    assert_empty(load_state(path))


def test_inv01_a_valid_document_loads_with_its_items_and_budget(tmp_path: Path) -> None:
    """INV-01: a file that matches the schema is read as written."""
    path = tmp_path / "items.json"
    path.write_text(json.dumps(_saved_document()), encoding="utf-8")

    state = load_state(path)

    assert list(state.items) == [ID_A]
    assert (state.items[ID_A].score, state.items[ID_A].why) == (70, "A reason")
    assert state.budget.date == date(2026, 5, 1)
    assert state.last_refresh is not None
    assert state.last_refresh.ai == "on"


def test_inv01_save_creates_parent_folders_and_the_file_matches_the_schema(tmp_path: Path) -> None:
    """INV-01: the saved file is valid against contracts/data/engine-state.schema.json."""
    path = tmp_path / "state" / "items.json"

    save_state(full_state(), path)

    document = json.loads(path.read_text(encoding="utf-8"))
    assert not list(state_validator().iter_errors(document))
    assert sorted(document["items"]) == [ID_A, ID_B]
    assert document["items"][ID_B]["score"] is None
    assert document["items"][ID_B]["why"] is None


def test_inv01_save_leaves_no_temporary_file_beside_the_state(tmp_path: Path) -> None:
    """INV-01: the state is written atomically, so only the state file remains."""
    path = tmp_path / "state" / "items.json"

    save_state(full_state(), path)

    assert [entry.name for entry in path.parent.iterdir()] == ["items.json"]


def test_inv01_a_saved_state_loads_back_equal(tmp_path: Path) -> None:
    """INV-01: what is saved is what is loaded."""
    path = tmp_path / "items.json"
    original = full_state()

    save_state(original, path)

    assert load_state(path) == original


def test_inv02_prune_drops_items_judged_more_than_72_hours_before_now() -> None:
    """INV-02: items judged over 72 hours ago are dropped; 72 hours and fresher are kept."""
    state = State(
        items={
            ID_A: stored(NOW - timedelta(hours=1)),
            ID_B: stored(NOW - timedelta(hours=72)),
            ID_C: stored(NOW - timedelta(hours=72, seconds=1)),
            ID_D: stored(NOW - timedelta(days=30)),
        },
        budget=full_state().budget,
        last_refresh=None,
    )

    pruned = prune(state, NOW)

    assert sorted(pruned.items) == [ID_A, ID_B]
    assert pruned.budget == state.budget


def test_inv02_the_budget_of_the_same_day_is_returned_as_stored() -> None:
    """INV-02: on the stored date the day's totals carry on."""
    state = full_state()

    assert budget_for(state, date(2026, 5, 1)) == state.budget


def test_inv02_a_new_date_starts_a_zero_budget() -> None:
    """INV-02: when the date changes the day's totals start again from zero."""
    budget = budget_for(full_state(), date(2026, 5, 2))

    assert budget == Budget(date=date(2026, 5, 2), items_scored=0, input_tokens=0, output_tokens=0, est_usd=0)
