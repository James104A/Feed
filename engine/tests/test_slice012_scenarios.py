"""The acceptance scenarios of SLICE-012, each run through `run_refresh` against the Reddit stand-in."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import UTC, datetime, timedelta
from typing import Any

from feed_engine.config import Config, Source, Topic
from feed_engine.refresh import run_refresh
from feed_engine.sources.reddit import RedditReader, credentials_from_env
from reddit_stand_in import NFL, STEELERS, RedditStandIn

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


def test_ac02_no_keys_falls_back_to_the_public_feed(
    fake_fetcher: Fetcher, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-02 (FR-03): with no keys the 5 posts of r/nfl's public feed appear, and only it is asked for."""
    stand_in = RedditStandIn()
    reader = RedditReader(credentials_from_env({}), stand_in.client())

    feed = run_refresh(config_of(NFL), fake_fetcher({}), NOW, reddit=reader)

    assert_valid_feed(feed)
    assert feed["status"]["sources_failing"] == []
    assert sorted(item["title"] for item in feed["items"] if item["source"]["id"] == "reddit-nfl") == sorted(
        [
            "Ravens clinch the division with a late field goal",
            "League announces new kickoff rule trial for next season",
            "Injury report: three starters questionable for Thursday night",
            "Discussion: is the two point conversion chart too aggressive?",
            "A long look at replay review and the spot of the ball",
        ]
    )
    assert len(feed["items"]) == 5
    assert stand_in.seen() == ["GET https://www.reddit.com/r/nfl/top/.rss?t=day"]


def test_ac03_a_refusal_does_not_stop_the_refresh(
    rss: Callable[..., bytes], fake_fetcher: Fetcher, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-03 (FR-04): Reddit refuses everything; the subreddit is listed failing, the blog's items stay."""
    blog = Source(id="example-blog", url="https://example.com/feed.xml", topic="ai")
    entries = [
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
    stand_in = RedditStandIn(refusing=True)
    reader = RedditReader(credentials_from_env(KEYS), stand_in.client())

    feed = run_refresh(
        config_of(blog, STEELERS),
        fake_fetcher({"example-blog": rss("Example Blog", entries)}),
        NOW,
        reddit=reader,
    )

    assert_valid_feed(feed)
    (failing,) = feed["status"]["sources_failing"]
    assert failing["id"] == "reddit-steelers"
    assert failing["error"].startswith("Reddit refused or could not be reached: ")
    assert "\n" not in failing["error"]
    assert sorted(item["title"] for item in feed["items"]) == sorted(entry["title"] for entry in entries)
