"""A broken source link cannot stop the refresh: the scenarios of SLICE-035.

Each runs the real `run_refresh` with the real `HttpFetcher` on a mock transport, so nothing reaches a
network (ADR-0004).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

import httpx
import pytest

from feed_engine.config import Source
from feed_engine.fetch import HttpFetcher
from feed_engine.refresh import run_refresh
from feed_engine.sources.reddit import RedditCredentials, RedditReader
from reddit_stand_in import STEELERS
from shared_scaffolding import BLOG_CONFIG, NOW, TOPICS, blank_state
from slice034_scaffolding import (
    GOOD_LINK,
    Broken,
    Pages,
    assert_state_matches_contract,
    item_id,
    one_post,
    refresh,
)
from slice035_scaffolding import (
    GOOD_BLOG,
    GOOD_POST,
    GOOD_TITLE,
    FutureError,
    an_error,
    failing,
    later_kinds,
    refresh_sources,
    web_reader_error_kinds,
)

INVALID_REASON = "The source could not be fetched (InvalidURL)"


def refuse_link(
    rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None], link: str
) -> dict[str, Any]:
    """Refresh "broken-blog" at `link` next to "good-blog"; check the feed is valid and has its item.

    The transport answers 404 to anything but "good-blog", and the refresh must never send it a request.
    """
    pages = Pages(lambda request: httpx.Response(404))

    feed = refresh_sources(rss, Source(id="broken-blog", url=link, topic="ai"), pages)

    assert_valid_feed(feed)
    assert item_id(GOOD_POST) in {item["id"] for item in feed["items"]}
    assert pages.requested == []
    return feed


def test_ac01_a_source_link_with_an_invalid_address_does_not_stop_the_refresh(
    rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-01 (FR-01, FR-03, INV-01, INV-02): an invalid address is listed as failing; "good-blog" is read."""
    feed = refuse_link(rss, assert_valid_feed, "https://999.1.1.1/feed.xml")

    assert failing(feed) == {"broken-blog": INVALID_REASON}


def test_ac02_a_source_link_with_a_port_that_is_not_a_number_does_not_stop_the_refresh(
    rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-02 (FR-01, FR-03, INV-01, INV-02): a port that is not a number is listed as failing."""
    feed = refuse_link(rss, assert_valid_feed, "https://example.com:abc/feed.xml")

    assert failing(feed) == {"broken-blog": INVALID_REASON}


def test_ac03_a_source_link_with_an_emoji_host_name_does_not_stop_the_refresh(
    rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-03 (FR-01, FR-03, INV-01, INV-02): a host name httpx cannot encode is listed as failing."""
    feed = refuse_link(rss, assert_valid_feed, "https://\N{GRINNING FACE}.example/feed.xml")

    assert failing(feed) == {"broken-blog": INVALID_REASON}


def test_ac04_a_source_link_with_a_5000_digit_port_does_not_stop_the_refresh(
    rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-04 (FR-01, FR-03, INV-01, INV-02): the reason names the kind only, never the port's digits."""
    feed = refuse_link(rss, assert_valid_feed, "https://example.com:" + "9" * 5000 + "/feed.xml")

    reasons = failing(feed)
    assert reasons == {"broken-blog": INVALID_REASON}
    assert "\n" not in reasons["broken-blog"]
    assert len(reasons["broken-blog"]) <= 300
    assert not any(character.isdigit() for character in reasons["broken-blog"])


def test_ac05_a_source_read_that_breaks_in_an_unreported_way_does_not_stop_the_refresh(
    rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-05 (FR-02, FR-03, INV-01, INV-02): an answer whose body breaks is listed as failing."""
    broken = Source(id="broken-blog", url="https://example.com/feed.xml", topic="ai")

    def answer(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, stream=Broken(httpx.StreamConsumed()))

    feed = refresh_sources(rss, broken, answer)

    assert_valid_feed(feed)
    assert failing(feed) == {"broken-blog": "The source could not be fetched (StreamConsumed)"}
    assert item_id(GOOD_POST) in {item["id"] for item in feed["items"]}


@pytest.mark.parametrize(
    "kind", [*web_reader_error_kinds(outside_failed_fetch=True), FutureError], ids=lambda kind: kind.__name__
)
def test_ac06_any_error_kind_of_the_web_reader_does_not_stop_the_refresh(
    kind: type[Exception], rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-06 (FR-01, FR-02, FR-03, INV-01, INV-02): each kind httpx has, or a later one adds, is listed."""
    broken = Source(id="broken-blog", url="https://example.com/feed.xml", topic="ai")

    def answer(request: httpx.Request) -> httpx.Response:
        raise an_error(kind)

    feed = refresh_sources(rss, broken, answer)

    assert_valid_feed(feed)
    reasons = failing(feed)
    assert reasons == {"broken-blog": f"The source could not be fetched ({kind.__name__})"}
    assert "\n" not in reasons["broken-blog"]
    assert len(reasons["broken-blog"]) <= 300
    assert item_id(GOOD_POST) in {item["id"] for item in feed["items"]}


@pytest.mark.parametrize("kind", later_kinds(outside_failed_fetch=True), ids=lambda kind: kind.__name__)
def test_ac06_a_later_kind_derived_from_a_web_reader_kind_does_not_stop_the_refresh(
    kind: type[Exception], rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-06 (FR-01, FR-02, FR-03, INV-01, INV-02): a kind a later version adds, defined outside the `httpx`
    package on top of one of its kinds (a `httpx.StreamError` or `httpx.InvalidURL` subclass), is listed.
    """
    test_ac06_any_error_kind_of_the_web_reader_does_not_stop_the_refresh(kind, rss, assert_valid_feed)


def test_ac08_a_reddit_read_that_breaks_in_an_unreported_way_does_not_stop_the_refresh(
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-08 (FR-04, FR-03, INV-01): every Reddit answer breaks; the Reddit source is listed as failing."""

    def answer(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, stream=Broken(httpx.StreamConsumed()))

    reader = RedditReader(
        RedditCredentials("test-id", "test-secret"), httpx.Client(transport=httpx.MockTransport(answer))
    )
    good_feed = rss("Good Blog", [{**one_post(GOOD_POST), "title": GOOD_TITLE}])
    config = BLOG_CONFIG.model_copy(
        update={"topics": (*BLOG_CONFIG.topics, *TOPICS), "sources": (STEELERS, GOOD_BLOG)}
    )

    feed = run_refresh(config, fake_fetcher({"good-blog": good_feed}), NOW, reddit=reader)

    assert_valid_feed(feed)
    reason = "Reddit refused or could not be reached: The source could not be fetched (StreamConsumed)"
    assert failing(feed) == {"reddit-steelers": reason}
    assert item_id(GOOD_POST) in {item["id"] for item in feed["items"]}


@pytest.mark.parametrize(
    "kind", [*web_reader_error_kinds(outside_failed_fetch=False), FutureError], ids=lambda kind: kind.__name__
)
def test_ac09_any_error_kind_of_the_web_reader_in_a_page_read_does_not_stop_the_refresh(
    kind: type[Exception],
    tmp_path: Path,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-09 (FR-05, INV-01): a page read that raises any kind is a failed lookup, not a stopped refresh."""

    def answer(request: httpx.Request) -> httpx.Response:
        raise an_error(kind)

    state = blank_state()

    feed = refresh(rss, fake_fetcher, [one_post(GOOD_LINK)], Pages(answer), state)

    assert_valid_feed(feed)
    (shown,) = feed["items"]
    assert "image" not in shown
    assert state.previews[item_id(GOOD_LINK)].image is None
    assert_state_matches_contract(state, tmp_path)


@pytest.mark.parametrize("kind", later_kinds(outside_failed_fetch=False), ids=lambda kind: kind.__name__)
def test_ac09_a_later_kind_derived_from_a_web_reader_kind_in_a_page_read_does_not_stop_the_refresh(
    kind: type[Exception],
    tmp_path: Path,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-09 (FR-05, INV-01): a page read that raises a kind a later version adds, defined outside the
    `httpx` package on top of one of its kinds (a `httpx.StreamError` subclass), is a failed lookup.
    """
    test_ac09_any_error_kind_of_the_web_reader_in_a_page_read_does_not_stop_the_refresh(
        kind, tmp_path, rss, fake_fetcher, assert_valid_feed
    )


def test_ac10_sources_that_fail_for_a_reported_reason_keep_the_reason_they_get_today(
    rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-10 (INV-04, FR-03): a 404 and a refused connection keep today's reason."""
    good_feed = rss("Good Blog", [{**one_post(GOOD_POST), "title": GOOD_TITLE}])

    def serve(request: httpx.Request) -> httpx.Response:
        if str(request.url) == GOOD_BLOG.url:
            return httpx.Response(200, content=good_feed)
        if request.url.host == "other.example":
            raise httpx.ConnectError("connection refused", request=request)
        return httpx.Response(404)

    sources = (
        Source(id="broken-blog", url="https://999.1.1.1/feed.xml", topic="ai"),
        Source(id="example-blog", url="https://example.com/feed.xml", topic="ai"),
        Source(id="other-blog", url="https://other.example/feed.xml", topic="ai"),
        GOOD_BLOG,
    )
    fetcher = HttpFetcher(httpx.Client(transport=httpx.MockTransport(serve)))

    feed = run_refresh(BLOG_CONFIG.model_copy(update={"sources": sources}), fetcher, NOW)

    assert_valid_feed(feed)
    assert failing(feed) == {
        "broken-blog": "The source could not be fetched (InvalidURL)",
        "example-blog": "The source answered with HTTP status 404",
        "other-blog": "Could not connect to the source",
    }
    assert item_id(GOOD_POST) in {item["id"] for item in feed["items"]}
