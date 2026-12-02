"""The decision matrix of SLICE-012, every case run through `run_refresh` with the Reddit stand-in.

R1 (FR-01, FR-02) reads the official API when keys are set up and Reddit answers, R2 (FR-03) reads the
public feed without keys, and R3 (FR-04) lists the subreddit as failing when Reddit does not answer.
"""

from __future__ import annotations

import copy
from collections.abc import Callable, Mapping
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any

import pytest

from feed_engine.config import Config, Source, Topic
from feed_engine.refresh import run_refresh
from feed_engine.sources.reddit import RedditReader, credentials_from_env
from reddit_stand_in import RedditStandIn

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
YES, NO = "Yes", "No"
PREFIX = "Reddit refused or could not be reached: "
API_REQUEST = "GET https://oauth.reddit.com/r/steelers/top?t=day"
FEED_REQUEST = "GET https://www.reddit.com/r/steelers/top/.rss?t=day"

# One row per case of `decision_matrix.cases` in spec.json: (case id, rule, keys set up, Reddit answers)
CASES = [
    ("R1-1", "R1", YES, YES),
    ("R2-1", "R2", NO, YES),
    ("R3-1", "R3", YES, NO),
    ("R3-2", "R3", NO, NO),
]

BLOG = Source(id="example-blog", url="https://example.com/feed.xml", topic="ai")
REDDIT = Source(
    id="reddit-steelers",
    url="https://old.reddit.com/r/steelers/",
    topic="steelers",
    kind="reddit",
    subreddit="steelers",
)
TOPICS = (Topic(id="ai", label="AI"), Topic(id="steelers", label="Steelers"))
WITH_REDDIT = Config(window_hours=36, max_items=60, topics=TOPICS, sources=(BLOG, REDDIT))
WITHOUT_REDDIT = Config(window_hours=36, max_items=60, topics=TOPICS, sources=(BLOG,))

Builder = Callable[..., bytes]
Fetcher = Callable[[Mapping[str, bytes | Exception]], Any]


def blog_entries() -> list[dict[str, object]]:
    return [
        {
            "title": "Prompt caching cuts the cost of long conversations",
            "link": "https://example.com/prompt-caching",
            "published": NOW - timedelta(hours=3),
            "description": "A short teaser.",
        },
        {
            "title": "A new open model arrives for on-device assistants",
            "link": "https://example.com/open-model",
            "published": NOW - timedelta(hours=6),
            "description": "Another short teaser.",
        },
    ]


def without_failure_bookkeeping(feed: dict[str, Any]) -> dict[str, Any]:
    """The feed with the two status fields a refused source is allowed to change taken out."""
    trimmed = copy.deepcopy(feed)
    del trimmed["status"]["sources_failing"]
    del trimmed["status"]["source_count"]
    return trimmed


@pytest.mark.parametrize(("case_id", "rule", "keys", "answers"), CASES, ids=[case[0] for case in CASES])
def test_decision_matrix_cases(
    rss: Builder,
    fake_fetcher: Fetcher,
    assert_valid_feed: Callable[[object], None],
    judging_stand_in: SimpleNamespace,
    case_id: str,
    rule: str,
    keys: str,
    answers: str,
) -> None:
    """R1 to R3 (FR-01 to FR-04, INV-01): each case gives the matrix's outcome and side effects."""
    stand_in = RedditStandIn(refusing=answers == NO)
    credentials = (
        credentials_from_env({"REDDIT_CLIENT_ID": "test-id", "REDDIT_CLIENT_SECRET": "test-secret"})
        if keys == YES
        else None
    )
    reader = RedditReader(credentials, stand_in.client())
    fetcher = fake_fetcher({"example-blog": rss("Example Blog", blog_entries())})

    feed = run_refresh(WITH_REDDIT, fetcher, NOW, reddit=reader)

    assert_valid_feed(feed)
    assert judging_stand_in.http_attempts == [], case_id
    assert stand_in.requests, case_id
    posts = {item["title"]: item for item in feed["items"] if item["source"]["id"] == "reddit-steelers"}
    if rule in ("R1", "R2"):
        assert feed["status"]["sources_failing"] == [], case_id
        film = posts["Film room: how the line held up in the fourth quarter"]
        text = posts["Weekly thoughts: what did you notice on Sunday?"]
        assert (film["kind"], text["kind"]) == ("link", "text"), case_id
        if rule == "R1":
            assert film["engagement"] == {"score": 812, "comments": 140}, case_id
            assert text["engagement"] == {"score": 95, "comments": 30}, case_id
            assert API_REQUEST in stand_in.seen(), case_id
        else:
            assert film["engagement"] is None, case_id
            assert text["engagement"] is None, case_id
            assert stand_in.seen() == [FEED_REQUEST], case_id
            assert stand_in.hosts() == {"www.reddit.com"}, case_id
    else:
        (failing,) = feed["status"]["sources_failing"]
        assert failing["id"] == "reddit-steelers", case_id
        assert failing["error"].startswith(PREFIX), case_id
        assert posts == {}, case_id
        titles = [item["title"] for item in feed["items"]]
        assert sorted(titles) == sorted(entry["title"] for entry in blog_entries()), case_id
        baseline = run_refresh(WITHOUT_REDDIT, fetcher, NOW)
        assert without_failure_bookkeeping(feed) == without_failure_bookkeeping(baseline), case_id
