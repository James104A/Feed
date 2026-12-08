"""A broken article link cannot stop the refresh: the scenarios of SLICE-034.

Each scenario runs the real `run_refresh` with the real `HttpFetcher` on a mock transport, so the fault is
reproduced where it happens and nothing reaches a network (ADR-0004).

AC-10 (INV-02), every earlier engine check still passes, is proved by the full `make test` and `make lint`
run with these scenarios in place; the verify station records that run as its evidence.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import timedelta
from pathlib import Path
from typing import Any

import httpx
import pytest

from feed_engine.config import Config, Source, Topic
from feed_engine.fetch import FetchError, HttpFetcher
from feed_engine.refresh import Pictures, run_refresh
from shared_scaffolding import FOUND, NOW, article, blank_state, entries
from slice034_scaffolding import (
    GOOD_LINK,
    Broken,
    Pages,
    assert_state_matches_contract,
    item_id,
    one_post,
    refresh,
)


def check_refused_link_does_not_stop_the_refresh(
    link: str,
    tmp_path: Path,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """Refresh a feed with one never-looked-up item at `link`, which is refused before it is sent."""
    pages = Pages(lambda request: httpx.Response(200, content=article(FOUND)))
    state = blank_state()

    feed = refresh(rss, fake_fetcher, [one_post(link)], pages, state)

    assert_valid_feed(feed)
    (shown,) = feed["items"]
    assert "image" not in shown
    assert state.previews[item_id(link)].image is None
    assert pages.requested == []
    assert_state_matches_contract(state, tmp_path)


def test_ac01_an_article_link_with_an_invalid_address_does_not_stop_the_refresh(
    tmp_path: Path,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-01, FR-01, FR-03, INV-01: "https://999.1.1.1/post" is a failed lookup, not a stopped refresh."""
    check_refused_link_does_not_stop_the_refresh(
        "https://999.1.1.1/post", tmp_path, rss, fake_fetcher, assert_valid_feed
    )


def test_ac02_a_port_that_is_not_a_number_does_not_stop_the_refresh(
    tmp_path: Path,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-02, FR-01, FR-03, INV-01: a port that is not a number is a failed lookup, not a stopped refresh."""
    check_refused_link_does_not_stop_the_refresh(
        "https://example.com:abc/post", tmp_path, rss, fake_fetcher, assert_valid_feed
    )


def test_ac03_an_emoji_host_name_does_not_stop_the_refresh(
    tmp_path: Path,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-03, FR-01, FR-03, INV-01: an emoji host name is a failed lookup, not a stopped refresh."""
    check_refused_link_does_not_stop_the_refresh(
        "https://\N{GRINNING FACE}.example/post", tmp_path, rss, fake_fetcher, assert_valid_feed
    )


def test_ac04_a_port_of_5000_digits_does_not_stop_the_refresh(
    tmp_path: Path,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-04, FR-01, FR-03, INV-01: a 5,000-digit port, over any limit, still ends as a failed lookup."""
    check_refused_link_does_not_stop_the_refresh(
        "https://example.com:" + "9" * 5000 + "/post", tmp_path, rss, fake_fetcher, assert_valid_feed
    )


@pytest.mark.parametrize(
    "error",
    [
        pytest.param(httpx.StreamConsumed(), id="stream-consumed"),
        pytest.param(httpx.StreamClosed(), id="stream-closed"),
        pytest.param(httpx.CookieConflict("conflict"), id="cookie-conflict"),
    ],
)
def test_ac05_a_page_read_that_breaks_in_an_unreported_way_does_not_stop_the_refresh(
    error: Exception,
    tmp_path: Path,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-05, FR-02, FR-03, INV-01: a page read that breaks is a failed lookup, not a stopped refresh."""
    pages = Pages(lambda request: httpx.Response(200, stream=Broken(error)))
    state = blank_state()

    feed = refresh(rss, fake_fetcher, [one_post(GOOD_LINK)], pages, state)

    assert_valid_feed(feed)
    (shown,) = feed["items"]
    assert "image" not in shown
    assert state.previews[item_id(GOOD_LINK)].image is None
    assert pages.requested == [GOOD_LINK]
    assert_state_matches_contract(state, tmp_path)


def test_ac06_a_failed_lookup_is_not_tried_again(
    tmp_path: Path,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-06, FR-01, INV-01: the next refresh shows the kept no-picture result and asks for no page."""
    link = "https://999.1.1.1/post"
    pages = Pages(lambda request: httpx.Response(200, content=article(FOUND)))
    state = blank_state()
    refresh(rss, fake_fetcher, [one_post(link)], pages, state)

    feed = refresh(rss, fake_fetcher, [one_post(link)], pages, state, now=NOW + timedelta(minutes=30))

    assert_valid_feed(feed)
    (shown,) = feed["items"]
    assert "image" not in shown
    assert pages.requested == []
    kept = state.previews[item_id(link)]
    assert kept.image is None
    assert kept.looked_up_at == NOW
    assert_state_matches_contract(state, tmp_path)


def test_ac07_other_items_still_get_their_pictures(
    tmp_path: Path,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-07, FR-03, INV-01: an item whose link is refused does not take the next item's picture away."""
    broken, good = "https://999.1.1.1/post", "https://example.com/post/2"
    first, second = entries(2)
    posts = [
        {**first, "link": broken, "published": NOW - timedelta(minutes=180)},
        {**second, "link": good, "published": NOW - timedelta(minutes=190)},
    ]
    pages = Pages(lambda request: httpx.Response(200, content=article(FOUND)))
    state = blank_state()

    feed = refresh(rss, fake_fetcher, posts, pages, state)

    assert_valid_feed(feed)
    shown = {item["id"]: item for item in feed["items"]}
    assert set(shown) == {item_id(broken), item_id(good)}
    assert "image" not in shown[item_id(broken)]
    assert shown[item_id(good)]["image"] == FOUND
    assert state.previews[item_id(broken)].image is None
    assert state.previews[item_id(good)].image == FOUND
    assert pages.requested == [good]
    assert_state_matches_contract(state, tmp_path)


def test_ac08_source_reads_keep_their_results(
    tmp_path: Path,
    rss: Callable[..., bytes],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-08, INV-03: a failed source is listed with its reason, and a good source's item is still built."""
    sources = (
        Source(id="example-blog", url="https://example.com/feed.xml", topic="ai"),
        Source(id="other-blog", url="https://other.example/feed.xml", topic="ai"),
        Source(id="good-blog", url="https://good.example/feed.xml", topic="ai"),
    )
    config = Config(window_hours=36, max_items=60, topics=(Topic(id="ai", label="AI"),), sources=sources)
    link = "https://999.1.1.1/post"

    def answer(request: httpx.Request) -> httpx.Response:
        if request.url.host == "example.com":
            return httpx.Response(404)
        if request.url.host == "other.example":
            raise httpx.ConnectError("refused", request=request)
        return httpx.Response(200, content=rss("Good Blog", [one_post(link)]))

    fetcher = HttpFetcher(httpx.Client(transport=httpx.MockTransport(answer)))
    state = blank_state()

    feed = run_refresh(config, fetcher, NOW, pictures=Pictures(fetcher, state, lambda: 1000.0))

    assert_valid_feed(feed)
    failing = {failure["id"]: failure["error"] for failure in feed["status"]["sources_failing"]}
    assert failing == {
        "example-blog": "The source answered with HTTP status 404",
        "other-blog": "Could not connect to the source",
    }
    (shown,) = feed["items"]
    assert shown["id"] == item_id(link)
    assert "image" not in shown
    assert_state_matches_contract(state, tmp_path)


def test_slice035_ac13_a_source_with_an_invalid_address_is_refused_as_a_failed_fetch() -> None:
    """AC-13, FR-01: SLICE-034 INV-03 (the source read still raises) is replaced by SLICE-035 FR-01."""
    transport = Pages(lambda request: httpx.Response(200))

    with pytest.raises(FetchError) as refused:
        transport.fetcher().fetch(Source(id="bad", url="https://999.1.1.1/feed.xml", topic="ai"))

    assert str(refused.value) == "The source could not be fetched (InvalidURL)"
    assert transport.requested == []
