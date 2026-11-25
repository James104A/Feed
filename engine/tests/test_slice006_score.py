"""Judging new items with a stand-in judge (SLICE-006: FR-01, FR-03, FR-04, FR-05, INV-01 to INV-04)."""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator

from feed_engine.config import AiSettings
from feed_engine.normalize import Item
from feed_engine.score import JudgeAnswer, JudgeDeclined, JudgeUnavailable, ScoreItem, judge_items
from feed_engine.state import Budget, State, StoredItem

CONTRACTS_DIR = Path(__file__).resolve().parents[2] / "contracts"
NOW = datetime(2026, 5, 1, 12, 0, tzinfo=UTC)
INTERESTS = "I follow AI tools and the Steelers."
PAYWALLED = {"blog": False, "sports": True}
STRANGER = "f0f0f0f0f0f0f0f0"

Respond = Callable[[list[dict[str, str]]], JudgeAnswer | Exception]


def request_validator() -> Draft202012Validator:
    schema = json.loads((CONTRACTS_DIR / "ai" / "judging.schema.json").read_text(encoding="utf-8"))
    request = {"$schema": schema["$schema"], "$defs": schema["$defs"], "$ref": "#/$defs/request"}
    return Draft202012Validator(request)


def answer_all(batch: list[dict[str, str]]) -> JudgeAnswer:
    scores = [ScoreItem(id=entry["id"], quality=60, why=f"Reason for {entry['id']}") for entry in batch]
    return JudgeAnswer(scores=scores, input_tokens=100, output_tokens=20)


class StandInJudge:
    """A judging service that never leaves the test: it checks and records each batch it is sent."""

    def __init__(self, respond: Respond = answer_all) -> None:
        self._respond = respond
        self.batches: list[list[dict[str, str]]] = []
        self.interests: list[str] = []

    def judge(self, batch: list[dict[str, str]], interests: str) -> JudgeAnswer:
        request_validator().validate(batch)
        self.batches.append(batch)
        self.interests.append(interests)
        result = self._respond(batch)
        if isinstance(result, Exception):
            raise result
        return result

    @property
    def sent_ids(self) -> list[str]:
        return [entry["id"] for batch in self.batches for entry in batch]


def item(number: int, source_id: str = "blog", teaser: str = "A teaser.") -> Item:
    return Item(
        id=f"{number:016x}",
        title=f"Title {number}",
        url=f"https://example.com/{number}",
        source_id=source_id,
        source_name="Example Blog" if source_id == "blog" else "Example Sports",
        topic="ai" if source_id == "blog" else "nfl",
        published_at=NOW,
        summary=teaser,
    )


def items(count: int, first: int = 1) -> list[Item]:
    return [item(number) for number in range(first, first + count)]


def new_state(items_scored: int = 0, day: date = date(2026, 5, 1)) -> State:
    budget = Budget(date=day, items_scored=items_scored, input_tokens=0, output_tokens=0, est_usd=0)
    return State(items={}, budget=budget, last_refresh=None)


def stored(reason: str = "Stored reason") -> StoredItem:
    return StoredItem(judged_at=NOW, score=70, why=reason, scored_by="claude-haiku-5-5")


def run(
    batch_items: Sequence[Item],
    judge: StandInJudge | None,
    state: State | None = None,
    ai: AiSettings | None = None,
) -> tuple[Any, State]:
    state = new_state() if state is None else state
    outcome = judge_items(
        batch_items,
        paywalled=PAYWALLED,
        state=state,
        judge=judge,
        interests=INTERESTS,
        ai=AiSettings() if ai is None else ai,
        now=NOW,
    )
    return outcome, state


def test_fr01_sixty_new_items_are_sent_in_batches_of_25_25_and_10_with_the_interests() -> None:
    """FR-01: new items go to the judging service in batches, each with the reader's interests."""
    judge = StandInJudge()

    outcome, _ = run(items(60), judge)

    assert [len(batch) for batch in judge.batches] == [25, 25, 10]
    assert judge.interests == [INTERESTS, INTERESTS, INTERESTS]
    assert judge.sent_ids == [item.id for item in items(60)]
    assert outcome.ai_on is True
    assert len(outcome.reasons) == 60


def test_inv01_items_already_in_state_are_never_sent_and_keep_their_stored_reason() -> None:
    """INV-01: a judged item is not sent again; its stored reason is the one published."""
    judge = StandInJudge()
    state = new_state()
    state.items[item(1).id] = stored()

    outcome, state = run(items(3), judge, state)

    assert judge.sent_ids == [item(2).id, item(3).id]
    assert outcome.reasons[item(1).id] == "Stored reason"
    assert state.items[item(1).id] == stored()
    assert state.budget.items_scored == 2


def test_inv04_a_paywalled_items_payload_is_only_id_title_and_teaser() -> None:
    """INV-04: a paywalled item sends {id, title, teaser}; an open item adds its source and topic."""
    judge = StandInJudge()
    open_item = item(1, "blog", "Open teaser.")
    paywalled_item = item(2, "sports", "Paywalled teaser.")

    run([open_item, paywalled_item], judge)

    assert judge.batches == [
        [
            {
                "id": open_item.id,
                "title": "Title 1",
                "source": "Example Blog",
                "topic": "ai",
                "teaser": "Open teaser.",
            },
            {"id": paywalled_item.id, "title": "Title 2", "teaser": "Paywalled teaser."},
        ]
    ]


def test_inv02_a_per_refresh_limit_of_2_sends_2_of_5_new_items_and_reports_a_limit() -> None:
    """INV-02: no more than max_items_per_run items are sent, in feed order; the rest stay unjudged."""
    judge = StandInJudge()

    outcome, state = run(items(5), judge, ai=AiSettings(max_items_per_run=2))

    assert judge.sent_ids == [item(1).id, item(2).id]
    assert outcome.items_judged == 2
    assert outcome.ai_on is False
    assert sorted(state.items) == [item(1).id, item(2).id]


def test_inv02_598_of_600_scored_today_leaves_room_for_2_items() -> None:
    """INV-02: the per-day limit counts what was already scored today."""
    judge = StandInJudge()

    outcome, state = run(items(5), judge, new_state(items_scored=598))

    assert judge.sent_ids == [item(1).id, item(2).id]
    assert state.budget.items_scored == 600
    assert outcome.ai_on is False


def test_inv02_a_new_day_starts_the_day_limit_again() -> None:
    """INV-02: yesterday's 600 scored items do not count against today."""
    judge = StandInJudge()

    outcome, state = run(items(3), judge, new_state(items_scored=600, day=date(2026, 4, 30)))

    assert len(judge.sent_ids) == 3
    assert state.budget.date == date(2026, 5, 1)
    assert state.budget.items_scored == 3
    assert outcome.ai_on is True


def test_fr05_a_result_with_an_unknown_id_is_ignored() -> None:
    """FR-05: a result for an id that was not in the batch is dropped."""

    def respond(batch: list[dict[str, str]]) -> JudgeAnswer:
        scores = [ScoreItem(id=STRANGER, quality=90, why="Not asked about")]
        scores.append(ScoreItem(id=batch[0]["id"], quality=80, why="Asked about"))
        return JudgeAnswer(scores=scores, input_tokens=10, output_tokens=5)

    outcome, state = run(items(1), StandInJudge(respond))

    assert outcome.reasons == {item(1).id: "Asked about"}
    assert STRANGER not in state.items


def test_fr05_the_first_result_for_an_id_wins() -> None:
    """FR-05: when the service answers twice for one id, the first answer is kept."""

    def respond(batch: list[dict[str, str]]) -> JudgeAnswer:
        item_id = batch[0]["id"]
        scores = [
            ScoreItem(id=item_id, quality=80, why="First"),
            ScoreItem(id=item_id, quality=10, why="Second"),
        ]
        return JudgeAnswer(scores=scores, input_tokens=10, output_tokens=5)

    outcome, state = run(items(1), StandInJudge(respond))

    assert outcome.reasons == {item(1).id: "First"}
    assert state.items[item(1).id].score == 80


@pytest.mark.parametrize(
    "bad",
    [
        None,
        ScoreItem(id="{id}", quality=101, why="Too good"),
        ScoreItem(id="{id}", quality=-1, why="Too poor"),
        ScoreItem(id="{id}", quality=50, why=""),
        ScoreItem(id="{id}", quality=50, why="  \n "),
        ScoreItem(id="{id}", quality=50, why="x" * 141),
    ],
    ids=["missing", "quality-101", "quality-minus-1", "empty-reason", "blank-reason", "reason-141-chars"],
)
def test_fr05_an_item_without_a_usable_result_is_recorded_with_no_score_and_no_reason(
    bad: ScoreItem | None,
) -> None:
    """FR-05, INV-03: no usable result means no reason is published; the item is still never sent again."""
    target = item(2).id

    def respond(batch: list[dict[str, str]]) -> JudgeAnswer:
        scores = [ScoreItem(id=item(1).id, quality=70, why="Fine")]
        if bad is not None:
            scores.append(bad.model_copy(update={"id": target}))
        return JudgeAnswer(scores=scores, input_tokens=10, output_tokens=5)

    outcome, state = run(items(2), StandInJudge(respond))

    assert outcome.reasons == {item(1).id: "Fine"}
    assert (state.items[target].score, state.items[target].why) == (None, None)
    assert outcome.ai_on is True


def test_inv03_a_reason_of_140_characters_is_kept_and_whitespace_is_collapsed() -> None:
    """INV-03: a 140 character reason is usable; whitespace runs count as one space."""

    def respond(batch: list[dict[str, str]]) -> JudgeAnswer:
        long_reason = "y" * 140
        scores = [
            ScoreItem(id=batch[0]["id"], quality=70, why=long_reason),
            ScoreItem(id=batch[1]["id"], quality=70, why="  spaced \n  out  "),
        ]
        return JudgeAnswer(scores=scores, input_tokens=10, output_tokens=5)

    outcome, _ = run(items(2), StandInJudge(respond))

    assert outcome.reasons == {item(1).id: "y" * 140, item(2).id: "spaced out"}


def test_fr03_a_batch_whose_call_fails_leaves_its_items_unjudged_and_later_batches_are_sent() -> None:
    """FR-03, INV-01: a failed call records nothing for its items and does not stop later batches."""
    calls: list[int] = []

    def respond(batch: list[dict[str, str]]) -> JudgeAnswer | Exception:
        calls.append(len(batch))
        if len(calls) == 1:
            return JudgeUnavailable("The judging service returned an error")
        return answer_all(batch)

    judge = StandInJudge(respond)

    outcome, state = run(items(30), judge)

    assert calls == [25, 5]
    assert outcome.ai_on is False
    assert sorted(state.items) == [item.id for item in items(5, first=26)]
    assert sorted(outcome.reasons) == [item.id for item in items(5, first=26)]
    assert state.budget.items_scored == 5
    assert outcome.items_judged == 5


def test_fr03_a_batch_that_is_declined_is_recorded_without_a_reason_and_later_batches_are_sent() -> None:
    """FR-03, INV-01: a refusal still counts as answered, so its items are never sent again."""

    def respond(batch: list[dict[str, str]]) -> JudgeAnswer | Exception:
        if len(batch) == 25:
            return JudgeDeclined("The judging service declined")
        return answer_all(batch)

    judge = StandInJudge(respond)

    outcome, state = run(items(30), judge)

    assert [len(batch) for batch in judge.batches] == [25, 5]
    assert outcome.ai_on is False
    assert sorted(state.items) == [item.id for item in items(30)]
    assert all(state.items[item.id].why is None for item in items(25))
    assert sorted(outcome.reasons) == [item.id for item in items(5, first=26)]
    assert state.budget.items_scored == 30


def test_fr03_with_no_judge_nothing_is_sent_or_stored_and_ai_is_off() -> None:
    """FR-03: without a judge each new item stays unjudged and the refresh reports AI off."""
    outcome, state = run(items(3), None)

    assert outcome.ai_on is False
    assert outcome.reasons == {}
    assert outcome.items_judged == 0
    assert state.items == {}


def test_fr03_with_no_judge_but_every_item_already_judged_ai_stays_on() -> None:
    """FR-03: nothing needed judging, so there is no AI off message even without a judge."""
    state = new_state()
    state.items[item(1).id] = stored()

    outcome, _ = run(items(1), None, state)

    assert outcome.ai_on is True
    assert outcome.reasons == {item(1).id: "Stored reason"}


def test_fr03_no_new_items_means_no_call_and_ai_on() -> None:
    """FR-03: an empty refresh sends nothing and is not AI off."""
    judge = StandInJudge()

    outcome, _ = run([], judge)

    assert judge.batches == []
    assert outcome.ai_on is True


def test_fr04_the_outcome_sums_tokens_over_the_calls_and_estimates_the_cost() -> None:
    """FR-04: tokens add up across the batches and the cost follows the model's price per million tokens."""
    usage = iter([(1000, 200), (2000, 300), (3000, 400)])

    def respond(batch: list[dict[str, str]]) -> JudgeAnswer:
        input_tokens, output_tokens = next(usage)
        answered = answer_all(batch)
        return JudgeAnswer(scores=answered.scores, input_tokens=input_tokens, output_tokens=output_tokens)

    outcome, state = run(items(60), StandInJudge(respond))

    assert (outcome.input_tokens, outcome.output_tokens) == (6000, 900)
    assert outcome.est_usd == pytest.approx(6000 * 0.10 / 1e6 + 900 * 0.50 / 1e6)
    assert (state.budget.input_tokens, state.budget.output_tokens) == (6000, 900)
    assert state.budget.est_usd == pytest.approx(outcome.est_usd)


@pytest.mark.parametrize(
    ("model", "input_price", "output_price"),
    [
        ("claude-haiku-5-5", 0.10, 0.50),
        ("claude-sonnet-5-5", 2.0, 10.0),
        ("claude-opus-5-5", 4.0, 20.0),
        ("a-model-nobody-priced", 4.0, 20.0),
    ],
)
def test_fr04_the_price_table_prices_each_model_and_an_unknown_model_as_opus(
    model: str, input_price: float, output_price: float
) -> None:
    """FR-04: the estimate uses the model's price; an unknown model is priced high, as Opus 5.5."""

    def respond(batch: list[dict[str, str]]) -> JudgeAnswer:
        return JudgeAnswer(scores=answer_all(batch).scores, input_tokens=1_000_000, output_tokens=100_000)

    outcome, state = run(items(1), StandInJudge(respond), ai=AiSettings(model=model))

    expected = input_price + 0.1 * output_price
    assert outcome.est_usd == pytest.approx(expected)
    assert state.items[item(1).id].scored_by == model


def test_fr04_the_last_refresh_is_recorded_even_when_nothing_was_judged() -> None:
    """FR-04: usage is recorded on every refresh, with AI off when no judge was available."""
    _, state = run(items(2), None)

    assert state.last_refresh is not None
    assert state.last_refresh.at == NOW
    assert state.last_refresh.model == "claude-haiku-5-5"
    assert (state.last_refresh.items_judged, state.last_refresh.input_tokens) == (0, 0)
    assert state.last_refresh.est_usd == 0
    assert state.last_refresh.ai == "off"
