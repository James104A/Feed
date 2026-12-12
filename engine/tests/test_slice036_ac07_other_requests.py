"""Scenario AC-07 of SLICE-036: requests that are not feed reads carry the identity and ask for no
feed formats.

One refresh looks up an article page through the real `HttpFetcher` and signs in to the Reddit stand-in
through the real `RedditReader`, each on a mock transport, so nothing reaches a network or Reddit
(ADR-0004, SLICE-012/INV-01).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

import httpx

from feed_engine.fetch import HttpFetcher
from feed_engine.refresh import Pictures, run_refresh
from feed_engine.sources.reddit import RedditCredentials, RedditReader
from reddit_stand_in import STEELERS, RedditStandIn
from shared_scaffolding import (
    BLOG,
    BLOG_CONFIG,
    BLOG_POST,
    EMPTY_PAGE,
    FOUND,
    NOW,
    TOPICS,
    article,
    blank_state,
)
from slice034_scaffolding import item_id, one_post
from slice035_scaffolding import failing
from slice036_scaffolding import RecordingHost, asks_for_feed_formats, carries_identity


def test_ac07_requests_that_are_not_feed_reads_carry_the_identity_and_ask_for_no_feed_formats(
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-07 (FR-03, INV-01, INV-04): with picture lookups and Reddit keys on, the article page read, the
    Reddit sign-in and the Reddit listing read each carried the reader identity and asked for no feed
    formats; the item shows its preview picture and the subreddit's posts are in the feed.
    """
    pages = RecordingHost(
        lambda request: httpx.Response(
            200, content=article(FOUND) if str(request.url) == BLOG_POST else EMPTY_PAGE
        )
    )
    page_reader = HttpFetcher(httpx.Client(transport=httpx.MockTransport(pages)), clock=lambda: 1000.0)
    stand_in = RedditStandIn()
    reader = RedditReader(RedditCredentials("test-id", "test-secret"), stand_in.client())
    config = BLOG_CONFIG.model_copy(
        update={"topics": (*BLOG_CONFIG.topics, *TOPICS), "sources": (BLOG, STEELERS)}
    )

    feed = run_refresh(
        config,
        fake_fetcher({"example-blog": rss("Example Blog", [one_post(BLOG_POST)])}),
        NOW,
        reddit=reader,
        pictures=Pictures(page_reader, blank_state(), lambda: 0.0),
    )

    assert_valid_feed(feed)
    assert failing(feed) == {}
    assert BLOG_POST in [str(request.url) for request in pages.requests]
    assert stand_in.seen() == [
        "POST https://www.reddit.com/api/v1/access_token",
        "GET https://oauth.reddit.com/r/steelers/top?t=day",
    ]
    for request in [*pages.requests, *stand_in.requests]:
        assert carries_identity(request), f"{request.method} {request.url}"
        assert not asks_for_feed_formats(request), f"{request.method} {request.url}"
    shown = {item["id"]: item for item in feed["items"]}
    assert shown[item_id(BLOG_POST)]["image"] == FOUND
    assert sorted(item["title"] for item in feed["items"] if item["source"]["id"] == STEELERS.id) == [
        "Film room: how the line held up in the fourth quarter",
        "Weekly thoughts: what did you notice on Sunday?",
    ]
