"""Decision matrix R1 to R4: one item through a refresh, ranked or left out (SLICE-007).

Covers FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, FR-07 and INV-01. The cases are copied from
`decision_matrix.cases` in spec.json, keeping each case ID.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest

from feed_engine.config import Config, Source, Topic
from feed_engine.normalize import normalize_source
from feed_engine.rank import freshness
from feed_engine.refresh import Judging, run_refresh
from feed_engine.score import JudgeAnswer, ScoreItem
from feed_engine.state import Budget, State, StoredItem

NOW = datetime(2026, 5, 1, 12, 0, tzinfo=UTC)
BLOG = Source(id="example-blog", url="https://example.com/blog.xml", topic="ai", paywalled=False)
CONFIG = Config(window_hours=36, max_items=60, topics=(Topic(id="ai", label="AI"),), sources=(BLOG,))
UNDER_TEST = "Item under test"
REFERENCE = "Reference item"
REFERENCE_SCORE = 60
SCORE_BELOW_FLOOR = 20
SCORE_ABOVE_FLOOR = 80
STAND_IN_REASON = "Stand-in reason"
STORED_REASON = "Stored reason"
FRESH_1H = freshness(NOW - timedelta(hours=1), now=NOW)

# (case id, judging on, item has a score, score below floor, expected outcome), from decision_matrix.cases
CASES = [
    ("R1-1", "Yes", "Yes", "Yes", "Item not shown; No message shown"),
    ("R2-1", "Yes", "Yes", "No", "Item ranked by quality, freshness and boosts"),
    ("R3-1", "No", "Yes", "Yes", "Item ranked at a middle quality, freshness and boosts"),
    ("R3-2", "No", "Yes", "No", "Item ranked at a middle quality, freshness and boosts"),
    ("R3-3", "No", "No", "Yes", "Item ranked at a middle quality, freshness and boosts"),
    ("R3-4", "No", "No", "No", "Item ranked at a middle quality, freshness and boosts"),
    ("R4-1", "Yes", "No", "Yes", "Item ranked at a middle quality, freshness and boosts, with no floor"),
    ("R4-2", "Yes", "No", "No", "Item ranked at a middle quality, freshness and boosts, with no floor"),
]


class StandInJudge:
    """A judging service that never leaves the test; it answers only the titles it has a quality for."""

    def __init__(self, qualities: dict[str, int]) -> None:
        self._qualities = qualities

    def judge(self, batch: list[dict[str, str]], interests: str) -> JudgeAnswer:
        scores = [
            ScoreItem(id=entry["id"], quality=self._qualities[entry["title"]], why=STAND_IN_REASON)
            for entry in batch
            if entry["title"] in self._qualities
        ]
        return JudgeAnswer(scores=scores, input_tokens=100, output_tokens=20)


def entries(*, with_item_under_test: bool) -> list[dict[str, Any]]:
    reference = {
        "title": REFERENCE,
        "link": "https://example.com/reference",
        "published": NOW - timedelta(hours=2),
        "description": "Reference teaser.",
    }
    under_test = {
        "title": UNDER_TEST,
        "link": "https://example.com/under-test",
        "published": NOW - timedelta(hours=1),
        "description": "Teaser under test.",
    }
    return [under_test, reference] if with_item_under_test else [reference]


def empty_state() -> State:
    budget = Budget(date=NOW.date(), items_scored=0, input_tokens=0, output_tokens=0, est_usd=0)
    return State(items={}, budget=budget, last_refresh=None)


def stored_item(score: int) -> StoredItem:
    return StoredItem(judged_at=NOW - timedelta(hours=1), score=score, why=STORED_REASON, scored_by="m")


@pytest.mark.parametrize(
    ("case_id", "judging_on", "has_score", "below_floor", "expected"),
    CASES,
    ids=[case[0] for case in CASES],
)
def test_decision_matrix_r1_to_r4(
    case_id: str,
    judging_on: str,
    has_score: str,
    below_floor: str,
    expected: str,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[..., Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """R1 to R4: FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, FR-07, INV-01."""
    score = SCORE_BELOW_FLOOR if below_floor == "Yes" else SCORE_ABOVE_FLOOR
    data = rss("Example Blog", entries(with_item_under_test=True))
    item_id = next(item.id for item in normalize_source(BLOG, data) if item.title == UNDER_TEST)
    reference_id = next(item.id for item in normalize_source(BLOG, data) if item.title == REFERENCE)
    state = empty_state()
    if judging_on == "Yes":
        qualities = {REFERENCE: REFERENCE_SCORE, **({UNDER_TEST: score} if has_score == "Yes" else {})}
        judge: StandInJudge | None = StandInJudge(qualities)
    else:
        judge = None
        state.items[reference_id] = stored_item(REFERENCE_SCORE)
        if has_score == "Yes":
            state.items[item_id] = stored_item(score)

    feed = run_refresh(
        CONFIG,
        fake_fetcher({BLOG.id: data}),
        NOW,
        judging=Judging(judge=judge, interests="I follow the Steelers.", state=state),
    )

    assert_valid_feed(feed)
    by_title = {published["title"]: published for published in feed["items"]}
    ranks = [published["rank_score"] for published in feed["items"]]
    assert ranks == sorted(ranks, reverse=True)
    assert len(feed["items"]) <= CONFIG.max_items
    if case_id.startswith("R1"):
        assert expected == "Item not shown; No message shown"
        assert UNDER_TEST not in by_title
        assert feed["status"]["sources_failing"] == []
        assert "ai_note" not in feed["status"]
        reference_only = rss("Example Blog", entries(with_item_under_test=False))
        baseline = run_refresh(
            CONFIG,
            fake_fetcher({BLOG.id: reference_only}),
            NOW,
            judging=Judging(judge=judge, interests="I follow the Steelers.", state=empty_state()),
        )
        assert feed == baseline
    elif case_id.startswith("R2"):
        assert by_title[UNDER_TEST]["rank_score"] == pytest.approx(0.8 * FRESH_1H)
    else:
        assert by_title[UNDER_TEST]["rank_score"] == pytest.approx(0.5 * FRESH_1H)
