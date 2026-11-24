"""Decision matrix rules R1 to R4: one table-driven test over every case in spec.json.

Covers FR-01, FR-02, FR-03, FR-04, FR-05, FR-07, INV-02 and INV-04.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest

from feed_engine.config import Config, Source, Topic
from feed_engine.refresh import run_refresh

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
UNDER_TEST = Source(id="under-test", url="https://example.com/under-test.xml", topic="ai", paywalled=False)
CONTROL = Source(id="control", url="https://example.com/control.xml", topic="nfl", paywalled=False)
CONFIG = Config(
    window_hours=36,
    max_items=60,
    topics=(Topic(id="ai", label="AI"), Topic(id="nfl", label="NFL")),
    sources=(UNDER_TEST, CONTROL),
)

# The cases of decision_matrix.cases in spec.json: (case id, rule, readable, title and link, age).
CASES = [
    ("R1-1", "R1", "No", "Yes", "Within 36 hours"),
    ("R1-2", "R1", "No", "Yes", "Older than 36 hours"),
    ("R1-3", "R1", "No", "No", "Within 36 hours"),
    ("R1-4", "R1", "No", "No", "Older than 36 hours"),
    ("R2-1", "R2", "Yes", "No", "Within 36 hours"),
    ("R2-2", "R2", "Yes", "No", "Older than 36 hours"),
    ("R3-1", "R3", "Yes", "Yes", "Older than 36 hours"),
    ("R4-1", "R4", "Yes", "Yes", "Within 36 hours"),
]


def under_test_bytes(
    rss: Callable[..., bytes], readable: str, has_title_and_link: str, age: str
) -> bytes:
    if readable == "No":
        return b"This is unreadable text, not a feed."
    published = NOW - (timedelta(hours=2) if age == "Within 36 hours" else timedelta(hours=40))
    entry: dict[str, Any] = {"published": published, "description": "The teaser."}
    if has_title_and_link == "Yes":
        entry.update(title="The story", link="https://example.com/the-story")
    else:
        entry.update(description="An entry with neither title nor link.")
    return rss("Under Test", [entry])


@pytest.mark.parametrize(
    ("case_id", "rule", "readable", "has_title_and_link", "age"), CASES, ids=[case[0] for case in CASES]
)
def test_decision_matrix(
    case_id: str,
    rule: str,
    readable: str,
    has_title_and_link: str,
    age: str,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[..., Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """R1-1 to R4-1: each case's outcome and side effects, with a control source that always has an item."""
    control_item = {
        "title": "Control story",
        "link": "https://example.com/control-story",
        "published": NOW - timedelta(hours=1),
        "description": "Control teaser.",
    }
    fetcher = fake_fetcher(
        {
            UNDER_TEST.id: under_test_bytes(rss, readable, has_title_and_link, age),
            CONTROL.id: rss("Control", [control_item]),
        }
    )

    feed = run_refresh(CONFIG, fetcher, NOW)

    assert_valid_feed(feed)
    items_from_under_test = [item for item in feed["items"] if item["source"]["id"] == UNDER_TEST.id]
    assert [item["title"] for item in feed["items"] if item["source"]["id"] == CONTROL.id] == [
        "Control story"
    ], case_id

    if rule == "R1":
        (failing,) = feed["status"]["sources_failing"]
        assert failing["id"] == UNDER_TEST.id
        assert failing["error"].strip()
        assert items_from_under_test == []
        assert feed["status"]["source_count"] == 2
    elif rule in ("R2", "R3"):
        assert items_from_under_test == []
        assert feed["status"]["sources_failing"] == []
        assert not feed["status"].get("ai_note")
        assert not feed["status"].get("config_note")
    else:
        assert feed["status"]["sources_failing"] == []
        (item,) = items_from_under_test
        assert item["title"] == "The story"
        assert item["url"] == "https://example.com/the-story"
        assert item["source"] == {"id": "under-test", "name": "Under Test"}
        assert item["topic"] == "ai"
        assert datetime.fromisoformat(item["published_at"]) == NOW - timedelta(hours=2)
        assert item["summary"] == "The teaser."
