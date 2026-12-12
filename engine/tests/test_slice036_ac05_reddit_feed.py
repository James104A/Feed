"""Scenario AC-05 of SLICE-036: a subreddit's public feed is asked for as a feed reader.

The refresh runs the real `run_refresh` with the real `RedditReader` on a mock transport that lets only a
feed reader through to the Reddit stand-in, so nothing reaches Reddit (ADR-0004, SLICE-012/INV-01).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

import httpx

from feed_engine.refresh import run_refresh
from feed_engine.sources.reddit import RedditReader, credentials_from_env
from reddit_stand_in import RedditStandIn
from shared_scaffolding import CONFIG, NOW
from slice035_scaffolding import failing
from slice036_scaffolding import (
    FEED_FORMATS,
    RecordingHost,
    asked_as_feed_reader,
    carries_identity,
    feed_readers_only,
)

PUBLIC_FEED = "https://www.reddit.com/r/steelers/top/.rss?t=day"


def test_ac05_a_subreddits_public_feed_is_asked_for_as_a_feed_reader(
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-05 (FR-02, INV-01, INV-02): with no keys, the stand-in serves the saved "steelers" public feed only
    to a feed reader; its post is in the feed, the subreddit is not failing, and the feed request carried
    the reader identity and asked for RSS, Atom and XML feeds.
    """
    host = RecordingHost(feed_readers_only(RedditStandIn().transport().handle_request))
    reader = RedditReader(credentials_from_env({}), httpx.Client(transport=httpx.MockTransport(host)))

    feed = run_refresh(CONFIG, fake_fetcher({}), NOW, reddit=reader)

    assert_valid_feed(feed)
    assert failing(feed) == {}
    titles = {item["title"] for item in feed["items"] if item["source"]["id"] == "reddit-steelers"}
    assert "Film room: how the line held up in the fourth quarter" in titles
    (request,) = host.requests
    assert str(request.url) == PUBLIC_FEED
    assert carries_identity(request)
    assert all(kind in request.headers["accept"] for kind in FEED_FORMATS)
    assert asked_as_feed_reader(request)
