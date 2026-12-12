"""Scenario AC-06 of SLICE-036: a subreddit Reddit turns away stays failing and the refresh completes.

The refresh runs the real `run_refresh` with the real `RedditReader` on the Reddit stand-in, which turns
every request away, so nothing reaches Reddit (ADR-0004, SLICE-012/INV-01).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from feed_engine.refresh import run_refresh
from feed_engine.sources.reddit import RedditReader, credentials_from_env
from reddit_stand_in import STEELERS, RedditStandIn
from shared_scaffolding import BLOG_CONFIG, NOW, TOPICS
from slice034_scaffolding import item_id, one_post
from slice035_scaffolding import GOOD_BLOG, GOOD_POST, GOOD_TITLE, failing
from slice036_scaffolding import asked_as_feed_reader


def test_ac06_a_subreddit_reddit_turns_away_stays_failing_and_the_refresh_completes(
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-06 (FR-06, FR-07, INV-03): with no keys, Reddit turns the "steelers" public feed away; the
    subreddit is listed with "Reddit refused or could not be reached: The source answered with HTTP status
    403", the item from "good-blog" is in the feed, and the public feed was asked for once.
    """
    stand_in = RedditStandIn(refusing=True)
    reader = RedditReader(credentials_from_env({}), stand_in.client())
    good_feed = rss("Good Blog", [{**one_post(GOOD_POST), "title": GOOD_TITLE}])
    config = BLOG_CONFIG.model_copy(
        update={"topics": (*BLOG_CONFIG.topics, *TOPICS), "sources": (STEELERS, GOOD_BLOG)}
    )

    feed = run_refresh(config, fake_fetcher({"good-blog": good_feed}), NOW, reddit=reader)

    assert_valid_feed(feed)
    assert failing(feed) == {
        "reddit-steelers": "Reddit refused or could not be reached: The source answered with HTTP status 403"
    }
    assert item_id(GOOD_POST) in {item["id"] for item in feed["items"]}
    assert not any(item["source"]["id"] == "reddit-steelers" for item in feed["items"])
    # SLICE-037/FR-09, INV-04: the main site once, then old Reddit once, both as a feed reader.
    assert stand_in.seen() == [
        "GET https://www.reddit.com/r/steelers/top/.rss?t=day",
        "GET https://old.reddit.com/r/steelers/top/.rss?t=day",
    ]
    assert all(asked_as_feed_reader(request) for request in stand_in.requests)
