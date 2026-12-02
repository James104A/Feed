"""The acceptance scenarios of SLICE-012, each run through `run_refresh` against the Reddit stand-in."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from typing import Any

from feed_engine.config import Config, Source, Topic
from feed_engine.refresh import run_refresh
from feed_engine.sources.reddit import RedditReader, credentials_from_env
from reddit_stand_in import STEELERS, RedditStandIn

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
KEYS = {"REDDIT_CLIENT_ID": "test-id", "REDDIT_CLIENT_SECRET": "test-secret"}

Fetcher = Callable[[Mapping[str, bytes | Exception]], Any]


def config_of(*sources: Source) -> Config:
    topics = {source.topic: Topic(id=source.topic, label=source.topic.title()) for source in sources}
    return Config(window_hours=36, max_items=60, topics=tuple(topics.values()), sources=sources)


def test_ac01_posts_come_in_with_their_details(
    fake_fetcher: Fetcher, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-01 (FR-01, FR-02, INV-02): both r/steelers posts arrive with their details."""
    stand_in = RedditStandIn()
    reader = RedditReader(credentials_from_env(KEYS), stand_in.client())

    feed = run_refresh(config_of(STEELERS), fake_fetcher({}), NOW, reddit=reader)

    assert_valid_feed(feed)
    assert feed["status"]["sources_failing"] == []
    posts = {item["title"]: item for item in feed["items"]}
    link = posts["Film room: how the line held up in the fourth quarter"]
    assert link["engagement"] == {"score": 812, "comments": 140}
    assert link["kind"] == "link"
    assert link["url"] == "https://steelersdepot.com/2026/11/film-room-line/"
    text = posts["Weekly thoughts: what did you notice on Sunday?"]
    assert text["engagement"] == {"score": 95, "comments": 30}
    assert text["kind"] == "text"
    assert 0 < len(text["body"]) <= 4000
    assert "<" not in text["body"]
    assert text["thread_url"].startswith("https://old.reddit.com/r/steelers/comments/")
