"""Decision matrix R1 to R4: one item through a refresh (SLICE-006).

Covers FR-01, FR-02, FR-03, FR-04, INV-01, INV-02 and INV-03. The cases are copied from
`decision_matrix.cases` in spec.json, keeping each case ID.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest

from feed_engine.config import Config, Source, Topic
from feed_engine.normalize import normalize_source
from feed_engine.refresh import Judging, run_refresh
from feed_engine.score import JudgeAnswer, ScoreItem
from feed_engine.state import Budget, State, StoredItem

NOW = datetime(2026, 5, 1, 12, 0, tzinfo=UTC)
BLOG = Source(id="example-blog", url="https://example.com/blog.xml", topic="ai", paywalled=False)
CONFIG = Config(window_hours=36, max_items=60, topics=(Topic(id="ai", label="AI"),), sources=(BLOG,))
TEASER = "Kicker teaser."
INTERESTS = "I follow the Steelers."
STORED_REASON = "Stored reason"
STAND_IN_REASON = "Stand-in reason"

# (case id, already judged, judging available, within limits, expected outcome), from decision_matrix.cases
CASES = [
    ("R1-1", "Yes", "Yes", "Yes", "Stored score and reason reused; No message shown"),
    ("R1-2", "Yes", "Yes", "No", "Stored score and reason reused; No message shown"),
    ("R1-3", "Yes", "No", "Yes", "Stored score and reason reused; No message shown"),
    ("R1-4", "Yes", "No", "No", "Stored score and reason reused; No message shown"),
    ("R2-1", "No", "No", "Yes", 'Teaser shown as summary; status says "AI off"'),
    ("R2-2", "No", "No", "No", 'Teaser shown as summary; status says "AI off"'),
    ("R3-1", "No", "Yes", "No", 'Teaser shown as summary; status says "AI off"'),
    ("R4-1", "No", "Yes", "Yes", "Reason shown on the card"),
]


class StandInJudge:
    """A judging service that never leaves the test; it answers every item and records the batches."""

    def __init__(self) -> None:
        self.batches: list[list[dict[str, str]]] = []

    def judge(self, batch: list[dict[str, str]], interests: str) -> JudgeAnswer:
        self.batches.append(batch)
        scores = [ScoreItem(id=entry["id"], quality=70, why=STAND_IN_REASON) for entry in batch]
        return JudgeAnswer(scores=scores, input_tokens=100, output_tokens=20)


def refresh_inputs(rss: Callable[..., bytes], fake_fetcher: Callable[..., Any]) -> tuple[Any, str]:
    entry = {
        "title": "Steelers sign a new kicker",
        "link": "https://example.com/kicker",
        "published": NOW - timedelta(hours=3),
        "description": TEASER,
    }
    data = rss("Example Blog", [entry])
    return fake_fetcher({BLOG.id: data}), normalize_source(BLOG, data)[0].id


@pytest.mark.parametrize(
    ("case_id", "judged", "available", "within", "expected"),
    CASES,
    ids=[case[0] for case in CASES],
)
def test_decision_matrix_r1_to_r4(
    case_id: str,
    judged: str,
    available: str,
    within: str,
    expected: str,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[..., Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """R1 to R4: FR-01, FR-02, FR-03, FR-04, INV-01, INV-02, INV-03."""
    fetcher, item_id = refresh_inputs(rss, fake_fetcher)
    scored_today = 0 if within == "Yes" else CONFIG.ai.max_items_per_day
    budget = Budget(date=NOW.date(), items_scored=scored_today, input_tokens=0, output_tokens=0, est_usd=0)
    stored = StoredItem(judged_at=NOW - timedelta(hours=1), score=70, why=STORED_REASON, scored_by="m")
    state = State(items={item_id: stored} if judged == "Yes" else {}, budget=budget, last_refresh=None)
    judge = StandInJudge() if available == "Yes" else None

    feed = run_refresh(CONFIG, fetcher, NOW, judging=Judging(judge=judge, interests=INTERESTS, state=state))

    assert_valid_feed(feed)
    [published] = feed["items"]
    assert "ai_note" not in feed["status"]
    if case_id.startswith("R1"):
        assert expected == "Stored score and reason reused; No message shown"
        assert published["why"] == STORED_REASON
        assert judge is None or judge.batches == []
        assert state.items == {item_id: stored}
        assert state.budget.items_scored == scored_today
        assert feed["status"]["ai"] == "on"
    elif case_id.startswith(("R2", "R3")):
        assert published["summary"] == TEASER
        assert "why" not in published
        assert feed["status"]["ai"] == "off"
        assert state.items == {}
        assert state.last_refresh is not None
        assert state.last_refresh.items_judged == 0
        assert judge is None or judge.batches == []
    else:
        assert published["why"] == STAND_IN_REASON
        assert len(published["why"]) <= 140
        assert (state.items[item_id].score, state.items[item_id].why) == (70, STAND_IN_REASON)
        assert state.budget.items_scored == scored_today + 1
        assert state.last_refresh is not None
        assert state.last_refresh.items_judged == 1
        assert feed["status"]["ai"] == "on"
