"""The decision matrix of SLICE-005, every case run through `run_refresh` with sample RSS.

R1 (FR-05) leaves out a removed or picture-only post, R2 (FR-04) a post below its source's minimum
score, R3 (FR-01, FR-02, FR-03, INV-01, INV-02) merges a duplicate into the kept item and R4 (INV-01)
shows an item that is none of those on its own.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest

from feed_engine.config import Config, Source, Topic
from feed_engine.refresh import run_refresh

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
YES, NO = "Yes", "No"

# One row per case of `decision_matrix.cases` in spec.json:
# (case id, rule, post removed or picture-only, below source minimum score, duplicate of a kept item)
CASES = [
    ("R1-1", "R1", YES, YES, YES),
    ("R1-2", "R1", YES, YES, NO),
    ("R1-3", "R1", YES, NO, YES),
    ("R1-4", "R1", YES, NO, NO),
    ("R2-1", "R2", NO, YES, YES),
    ("R2-2", "R2", NO, YES, NO),
    ("R3-1", "R3", NO, NO, YES),
    ("R4-1", "R4", NO, NO, NO),
]

KEPT_LINK = "https://example.com/trade/"
DUPLICATE_LINK = "https://www.example.com/trade?utm_source=x"
KEPT_SCORE = 80
KEPT_COMMENTS = 3
MINIMUM = 50

Builder = Callable[..., bytes]
Fetcher = Callable[[Mapping[str, bytes | Exception]], Any]


def points(score: int) -> str:
    return f"Points: {score} # Comments: 1"


def config() -> Config:
    return Config(
        window_hours=36,
        max_items=60,
        topics=(Topic(id="nfl", label="NFL"),),
        sources=(
            Source(
                id="under-test", url="https://example.com/under-test.xml", topic="nfl", min_score=MINIMUM
            ),
            Source(id="kept-source", url="https://example.com/kept-source.xml", topic="nfl"),
        ),
    )


def kept_entries() -> list[dict[str, object]]:
    return [
        {
            "title": "Steelers trade for star receiver",
            "link": KEPT_LINK,
            "published": NOW - timedelta(hours=5),
            "description": f"Points: {KEPT_SCORE} # Comments: {KEPT_COMMENTS}",
        },
        {
            "title": "Kickers on the move this offseason",
            "link": "https://example.com/kickers",
            "published": NOW - timedelta(hours=9),
            "description": "A short teaser.",
        },
    ]


def post(removed_or_picture: bool, below: bool, duplicate: bool) -> dict[str, object]:
    score = MINIMUM - 1 if below else MINIMUM + 1
    entry: dict[str, object] = {
        "title": "Waiver pickups for week twelve",
        "link": DUPLICATE_LINK if duplicate else "https://example.com/waiver",
        "published": NOW - timedelta(hours=2),
        "description": points(score),
    }
    if removed_or_picture and duplicate:
        entry["title"] = "[removed]"
    elif removed_or_picture:
        entry["link"] = "https://i.redd.it/cat.jpg"
    return entry


def refresh(rss: Builder, fake_fetcher: Fetcher, under_test: list[dict[str, object]]) -> dict[str, Any]:
    fetcher = fake_fetcher(
        {
            "under-test": rss("Under Test", under_test),
            "kept-source": rss("Kept Source", kept_entries()),
        }
    )
    return run_refresh(config(), fetcher, NOW)


@pytest.mark.parametrize(
    ("case_id", "rule", "removed_or_picture", "below", "duplicate"),
    CASES,
    ids=[case[0] for case in CASES],
)
def test_decision_matrix_cases(
    rss: Builder,
    fake_fetcher: Fetcher,
    assert_valid_feed: Callable[[object], None],
    case_id: str,
    rule: str,
    removed_or_picture: str,
    below: str,
    duplicate: str,
) -> None:
    """R1 to R4 (FR-01 to FR-05, INV-01, INV-02): each case gives the matrix's outcome and side effects."""
    entry = post(removed_or_picture == YES, below == YES, duplicate == YES)

    feed = refresh(rss, fake_fetcher, [entry])

    assert_valid_feed(feed)
    assert feed["status"]["sources_failing"] == [], case_id
    by_title = {item["title"]: item for item in feed["items"]}
    if rule in ("R1", "R2"):
        baseline = refresh(rss, fake_fetcher, [])
        assert feed == baseline, case_id
    elif rule == "R3":
        assert [item["url"] for item in feed["items"]].count(KEPT_LINK) == 1, case_id
        assert DUPLICATE_LINK not in [item["url"] for item in feed["items"]], case_id
        kept = by_title["Steelers trade for star receiver"]
        assert kept["also_covered_by"] == ["Under Test"], case_id
        assert kept["engagement"] == {"score": KEPT_SCORE, "comments": KEPT_COMMENTS}, case_id
        assert "Waiver pickups for week twelve" not in by_title, case_id
    else:
        alone = by_title["Waiver pickups for week twelve"]
        assert alone["also_covered_by"] == [], case_id
        assert alone["engagement"] == {"score": MINIMUM + 1, "comments": 1}, case_id
        assert by_title["Steelers trade for star receiver"]["also_covered_by"] == [], case_id
        assert len(feed["items"]) == 3, case_id
