"""Feeds are asked for as a feed reader: decision matrix R1 to R6 (SLICE-036).

The cases are copied from `decision_matrix.cases` in the slice's spec.json, one row per case, with each
case's conditions and exact message. Every case runs the real `HttpFetcher` or `RedditReader` on a mock
transport, so nothing reaches a network or Reddit (ADR-0004, SLICE-012/INV-01).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any, NamedTuple

import httpx
import pytest

from feed_engine.config import Source
from feed_engine.fetch import FetchError, HttpFetcher
from feed_engine.refresh import run_refresh
from feed_engine.sources.reddit import RedditCredentials, RedditReader
from reddit_stand_in import STEELERS, RedditStandIn
from shared_scaffolding import BLOG_CONFIG, NOW, TOPICS
from slice034_scaffolding import item_id, one_post
from slice035_scaffolding import GOOD_BLOG, GOOD_POST, GOOD_TITLE, failing, refresh_sources
from slice036_scaffolding import (
    PERSON_CHECK_PAGE,
    RecordingHost,
    asked_as_feed_reader,
    asks_for_feed_formats,
    carries_identity,
    feed_reader_only,
    feed_readers_only,
    turned_away,
)

STATUS = 403
OWN_BLOG = Source(id="own-blog", url="https://own.example/feed.xml", topic="ai")
OWN_POST = "https://own.example/post/1"
OWN_TITLE = "Local library extends opening hours"
PUBLIC_FEED = "https://www.reddit.com/r/steelers/top/.rss?t=day"
# SLICE-037/FR-09: the same public feed on old Reddit, read once when the main site's read fails.
OLD_PUBLIC_FEED = "https://old.reddit.com/r/steelers/top/.rss?t=day"
ARTICLE_PAGE = "https://example.com/post/1"
REDDIT_REASONS = {
    "Refused": f"The source answered with HTTP status {STATUS}",
    "Not a feed": "Reddit did not return a readable feed",
}


class Case(NamedTuple):
    """One decision matrix case: its two conditions and the exact message of its outcome."""

    request: str
    host_answer: str
    message: str


CASES = [
    pytest.param(Case("Source feed", "Feed", ""), id="R1-1"),
    pytest.param(Case("Source feed", "Refused", "The source answered with HTTP status <status>"), id="R2-1"),
    pytest.param(
        Case("Source feed", "Not a feed", "The source did not return a readable RSS or Atom feed"), id="R3-1"
    ),
    pytest.param(Case("Subreddit public feed", "Feed", ""), id="R4-1"),
    pytest.param(
        Case("Subreddit public feed", "Refused", "Reddit refused or could not be reached: <reason>"),
        id="R5-1",
    ),
    pytest.param(
        Case("Subreddit public feed", "Not a feed", "Reddit refused or could not be reached: <reason>"),
        id="R5-2",
    ),
    pytest.param(Case("Other web request", "Feed", ""), id="R6-1"),
    pytest.param(Case("Other web request", "Refused", ""), id="R6-2"),
    pytest.param(Case("Other web request", "Not a feed", ""), id="R6-3"),
]


def not_a_feed(request: httpx.Request) -> httpx.Response:
    """A host that answers as if it succeeded, with a page asking the visitor to prove they are a person."""
    return httpx.Response(200, content=PERSON_CHECK_PAGE)


def source_feed(case: Case, rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]) -> None:
    """R1 to R3: "own-blog" is read beside "good-blog" by a refresh; its host answers as the case says."""
    own_feed = rss("Own Blog", [{**one_post(OWN_POST), "title": OWN_TITLE}])
    answers = {"Feed": feed_reader_only(own_feed), "Refused": turned_away(STATUS), "Not a feed": not_a_feed}
    host = RecordingHost(answers[case.host_answer])

    feed = refresh_sources(rss, OWN_BLOG, host)

    assert_valid_feed(feed)
    shown = {item["id"] for item in feed["items"]}
    assert item_id(GOOD_POST) in shown
    assert [str(request.url) for request in host.requests] == [OWN_BLOG.url]
    assert all(asked_as_feed_reader(request) for request in host.requests)
    if case.message:
        assert failing(feed) == {"own-blog": case.message.replace("<status>", str(STATUS))}
        assert item_id(OWN_POST) not in shown
    else:
        assert failing(feed) == {}
        assert item_id(OWN_POST) in shown


def subreddit_public_feed(
    case: Case,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """R4 and R5: no Reddit keys, so "steelers" is read from its public feed beside "good-blog"."""
    stand_in = RedditStandIn(refusing=case.host_answer == "Refused")
    if case.host_answer == "Not a feed":
        stand_in.answer("feed", PERSON_CHECK_PAGE)
        stand_in.answer("old-feed", PERSON_CHECK_PAGE)
    host = RecordingHost(feed_readers_only(stand_in.transport().handle_request))
    reader = RedditReader(None, httpx.Client(transport=httpx.MockTransport(host)))
    good_feed = rss("Good Blog", [{**one_post(GOOD_POST), "title": GOOD_TITLE}])
    config = BLOG_CONFIG.model_copy(
        update={"topics": (*BLOG_CONFIG.topics, *TOPICS), "sources": (STEELERS, GOOD_BLOG)}
    )

    feed = run_refresh(config, fake_fetcher({"good-blog": good_feed}), NOW, reddit=reader)

    assert_valid_feed(feed)
    assert item_id(GOOD_POST) in {item["id"] for item in feed["items"]}
    public_feeds = [PUBLIC_FEED, OLD_PUBLIC_FEED] if case.message else [PUBLIC_FEED]
    assert [str(request.url) for request in host.requests] == public_feeds
    assert all(asked_as_feed_reader(request) for request in host.requests)
    posts = [item for item in feed["items"] if item["source"]["id"] == STEELERS.id]
    if case.message:
        reason = case.message.replace("<reason>", REDDIT_REASONS[case.host_answer])
        assert failing(feed) == {STEELERS.id: reason}
        assert posts == []
    else:
        assert failing(feed) == {}
        assert sorted(post["title"] for post in posts) == [
            "Film room: how the line held up in the fourth quarter",
            "Weekly thoughts: what did you notice on Sunday?",
        ]


def other_web_request(case: Case) -> None:
    """R6: an article page read, and the Reddit sign-in and listing read, each answered as the case says."""
    page = {"Feed": b"<rss version='2.0'><channel></channel></rss>", "Not a feed": PERSON_CHECK_PAGE}
    answers = {
        "Feed": lambda request: httpx.Response(200, content=page["Feed"]),
        "Refused": turned_away(STATUS),
        "Not a feed": not_a_feed,
    }
    page_host = RecordingHost(answers[case.host_answer])
    fetcher = HttpFetcher(httpx.Client(transport=httpx.MockTransport(page_host)), clock=lambda: 1000.0)

    if case.host_answer == "Refused":
        with pytest.raises(FetchError, match=f"^The source answered with HTTP status {STATUS}$"):
            fetcher.fetch_page(ARTICLE_PAGE)
    else:
        assert fetcher.fetch_page(ARTICLE_PAGE) == page[case.host_answer]
    assert [str(request.url) for request in page_host.requests] == [ARTICLE_PAGE]

    stand_in = RedditStandIn(refusing=case.host_answer == "Refused")
    if case.host_answer == "Not a feed":
        stand_in.answer("listing", PERSON_CHECK_PAGE)
    reader = RedditReader(RedditCredentials("test-id", "test-secret"), stand_in.client())

    if case.host_answer == "Refused":
        refused = f"^Reddit refused or could not be reached: {REDDIT_REASONS['Refused']}$"
        with pytest.raises(FetchError, match=refused):
            reader.posts(STEELERS)
        expected = ["POST https://www.reddit.com/api/v1/access_token"]
    else:
        posts = reader.posts(STEELERS)
        scores = {"Feed": [812, 95], "Not a feed": [None, None]}[case.host_answer]
        assert [post.score for post in posts] == scores
        expected = [
            "POST https://www.reddit.com/api/v1/access_token",
            "GET https://oauth.reddit.com/r/steelers/top?t=day",
        ]
    public_feeds = {PUBLIC_FEED, OLD_PUBLIC_FEED}
    not_feed_reads = [request for request in stand_in.requests if str(request.url) not in public_feeds]
    assert [f"{request.method} {request.url}" for request in not_feed_reads] == expected
    for request in [*page_host.requests, *not_feed_reads]:
        assert carries_identity(request)
        assert not asks_for_feed_formats(request)


@pytest.mark.parametrize("case", CASES)
def test_decision_matrix_r1_to_r6(
    case: Case,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, FR-07, INV-01, INV-02, INV-03, INV-04: each case asks as
    the spec says, carries the reader identity on every request, and ends with its outcome and message.
    """
    if case.request == "Source feed":
        source_feed(case, rss, assert_valid_feed)
    elif case.request == "Subreddit public feed":
        subreddit_public_feed(case, rss, fake_fetcher, assert_valid_feed)
    else:
        other_web_request(case)
