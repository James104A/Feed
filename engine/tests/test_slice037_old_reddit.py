"""A subreddit is read from its public feed, and once from old Reddit when the main site fails (SLICE-037).

Each scenario runs the real `run_refresh` with the real `RedditReader` and no Reddit keys, on the Reddit
stand-in, so nothing reaches Reddit (ADR-0004, SLICE-012/INV-01).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

import httpx
import pytest

from feed_engine.refresh import run_refresh
from feed_engine.sources.reddit import RedditReader
from reddit_stand_in import STEELERS, RedditStandIn, saved
from shared_scaffolding import BLOG_CONFIG, NOW, TOPICS
from slice035_scaffolding import GOOD_BLOG, failing
from test_slice037_decision_matrix import reddit_feed, reddit_thread

FakeFetcherMaker = Callable[[Mapping[str, bytes | Exception]], Any]
PUBLIC_FEED = "https://www.reddit.com/r/steelers/top/.rss?t=day"
OLD_FEED = "https://old.reddit.com/r/steelers/top/.rss?t=day"


def refresh_steelers(
    stand_in: RedditStandIn, fake_fetcher: FakeFetcherMaker, good_blog: bytes | None = None
) -> dict[str, Any]:
    """Run `run_refresh` over "reddit-steelers" read with no keys through `stand_in`, and "good-blog" with
    `good_blog` as its feed when given."""
    sources = (STEELERS,) if good_blog is None else (STEELERS, GOOD_BLOG)
    config = BLOG_CONFIG.model_copy(update={"topics": (*BLOG_CONFIG.topics, *TOPICS), "sources": sources})
    blogs = {} if good_blog is None else {GOOD_BLOG.id: good_blog}
    reader = RedditReader(None, client=stand_in.client())
    return run_refresh(config, fake_fetcher(blogs), NOW, reddit=reader)


def steelers_links(feed: Mapping[str, Any]) -> list[str]:
    return [item["url"] for item in feed["items"] if item["source"]["id"] == "reddit-steelers"]


def test_the_stand_in_answers_old_reddits_public_feed() -> None:
    """The stand-in's "old-feed" route (AC-10 to AC-14): old Reddit's top-of-day feed answers the saved
    example by default, and `answer` and `disconnect` work on it as on the other routes."""
    stand_in = RedditStandIn()
    with stand_in.client() as client:
        assert client.get(OLD_FEED).content == saved("steelers-top-day.rss")
        stand_in.answer("old-feed", b"too many requests", 429)
        assert client.get(OLD_FEED).status_code == 429
        stand_in.disconnect("old-feed")
        with pytest.raises(httpx.ConnectError):
            client.get(OLD_FEED)
    assert stand_in.seen() == [f"GET {OLD_FEED}"] * 3


def test_ac10_when_the_main_site_answers_old_reddit_is_not_asked(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-10 (INV-04, FR-01): "reddit-steelers", no keys, the main site answers a recorded feed of 3 posts;
    exactly one request is made for the subreddit, to the main site's steelers top-of-day feed, the 3 posts
    are in the feed and old Reddit is not asked.
    """
    stand_in = RedditStandIn()
    stand_in.answer("feed", reddit_feed("steelers", [10, 20, 30]))

    feed = refresh_steelers(stand_in, fake_fetcher)

    assert_valid_feed(feed)
    assert stand_in.seen() == [f"GET {PUBLIC_FEED}"]
    assert "old.reddit.com" not in stand_in.hosts()
    assert steelers_links(feed) == [reddit_thread("steelers", post) for post in range(1, 4)]
    assert failing(feed) == {}
