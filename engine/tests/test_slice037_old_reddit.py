"""A subreddit is read from its public feed, and once from old Reddit when the main site fails (SLICE-037).

Each scenario runs the real `run_refresh` with the real `RedditReader` and no Reddit keys, on the Reddit
stand-in, so nothing reaches Reddit (ADR-0004, SLICE-012/INV-01).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

import httpx
import pytest

from conftest import build_rss
from feed_engine.refresh import run_refresh
from feed_engine.sources.reddit import RedditReader
from reddit_stand_in import STEELERS, RedditStandIn, saved
from shared_scaffolding import BLOG_CONFIG, NOW, TOPICS
from slice034_scaffolding import Broken, Pages, item_id, one_post
from slice035_scaffolding import GOOD_BLOG, GOOD_POST, GOOD_TITLE, failing
from slice036_scaffolding import PERSON_CHECK_PAGE, READER_IDENTITY, asks_for_feed_formats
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


def test_ac11_when_the_main_site_refuses_old_reddit_is_tried_once_and_its_posts_appear(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-11 (FR-09, FR-10, FR-08, INV-04): the main site refuses the public feed as forbidden and old Reddit
    answers it with 3 posts; the posts are in the feed, "reddit-steelers" is not failing, exactly two requests
    were made (the second to old Reddit for the same feed), and the old Reddit request preferred RSS, Atom and
    XML feeds and carried the reader identity with the engine's version, as the main-site request did.
    """
    stand_in = RedditStandIn()
    stand_in.answer("feed", b"forbidden", 403)
    stand_in.answer("old-feed", reddit_feed("steelers", [10, 20, 30]))

    feed = refresh_steelers(stand_in, fake_fetcher)

    assert_valid_feed(feed)
    assert steelers_links(feed) == [reddit_thread("steelers", post) for post in range(1, 4)]
    assert failing(feed) == {}
    assert stand_in.seen() == [f"GET {PUBLIC_FEED}", f"GET {OLD_FEED}"]
    main, old = stand_in.requests
    assert (old.url.path, old.url.query) == (main.url.path, main.url.query)
    assert old.headers["user-agent"] == main.headers["user-agent"] == READER_IDENTITY
    assert old.headers["accept"] == main.headers["accept"]
    assert asks_for_feed_formats(old)


def good_blog_feed() -> bytes:
    """The feed of "good-blog": one eligible item, as SLICE-035's scenarios send it."""
    return build_rss("Good Blog", [{**one_post(GOOD_POST), "title": GOOD_TITLE}])


def test_ac12_a_subreddit_both_sites_refuse_is_listed_as_failing_and_the_refresh_completes(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-12 (FR-11, FR-09, INV-04, INV-06): the main site refuses as forbidden and old Reddit answers "too
    many requests"; "reddit-steelers" is failing with the old Reddit read's reason, "good-blog"'s item is in
    a valid feed, and exactly two requests were made for the subreddit.
    """
    stand_in = RedditStandIn()
    stand_in.answer("feed", b"forbidden", 403)
    stand_in.answer("old-feed", b"too many requests", 429)

    feed = refresh_steelers(stand_in, fake_fetcher, good_blog_feed())

    assert_valid_feed(feed)
    assert failing(feed) == {
        "reddit-steelers": "Reddit refused or could not be reached: The source answered with HTTP status 429"
    }
    assert [item["id"] for item in feed["items"]] == [item_id(GOOD_POST)]
    assert stand_in.seen() == [f"GET {PUBLIC_FEED}", f"GET {OLD_FEED}"]


def test_ac13_a_main_site_that_sends_something_unreadable_also_falls_back_to_old_reddit(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-13 (FR-09, FR-10): the main site answers with a page that is not a feed and old Reddit answers the
    feed with 2 posts; the 2 posts are in the feed and "reddit-steelers" is not failing.
    """
    stand_in = RedditStandIn()
    stand_in.answer("feed", PERSON_CHECK_PAGE)
    stand_in.answer("old-feed", reddit_feed("steelers", [10, 20]))

    feed = refresh_steelers(stand_in, fake_fetcher)

    assert_valid_feed(feed)
    assert steelers_links(feed) == [reddit_thread("steelers", post) for post in range(1, 3)]
    assert failing(feed) == {}


def test_ac14_every_read_breaking_still_gives_the_shipped_reason(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-14 (FR-11, INV-06): both public feed reads break with an already-used answer (SLICE-034's breaking
    answer, on a mock transport), and "good-blog" sends one item; "reddit-steelers" is failing with the
    shipped reason and "good-blog"'s item is in the feed.
    """
    reads = Pages(lambda request: httpx.Response(200, stream=Broken(httpx.StreamConsumed())))
    reader = RedditReader(None, client=httpx.Client(transport=httpx.MockTransport(reads)))
    config = BLOG_CONFIG.model_copy(
        update={"topics": (*BLOG_CONFIG.topics, *TOPICS), "sources": (STEELERS, GOOD_BLOG)}
    )

    feed = run_refresh(config, fake_fetcher({GOOD_BLOG.id: good_blog_feed()}), NOW, reddit=reader)

    assert_valid_feed(feed)
    reason = "Reddit refused or could not be reached: The source could not be fetched (StreamConsumed)"
    assert failing(feed) == {"reddit-steelers": reason}
    assert [item["id"] for item in feed["items"]] == [item_id(GOOD_POST)]
    assert reads.requested == [PUBLIC_FEED, OLD_FEED]
