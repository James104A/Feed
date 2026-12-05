"""An article page is read within limits, without a network (SLICE-015, FR-02, FR-03, INV-01)."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from pathlib import Path

import httpx
import pytest

from feed_engine.config import Source
from feed_engine.fetch import FetchError, HttpFetcher, PageFetcher, SampleFeedFetcher, read_url

PAGE_URL = "https://example.com/post/1"
SOURCE = Source(id="example-blog", url="https://example.com/feed.xml", topic="ai", paywalled=False)
PAGE_CAP = 512 * 1024
SOURCE_CAP = 5_000_000


def http_fetcher(handler: Callable[[httpx.Request], httpx.Response]) -> HttpFetcher:
    return HttpFetcher(httpx.Client(transport=httpx.MockTransport(handler)))


def test_fr02_fetch_page_returns_the_body_of_the_article() -> None:
    """FR-02: the article page is fetched and its body returned."""
    requested: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requested.append(request)
        return httpx.Response(200, content=b"<html>article</html>")

    assert http_fetcher(handler).fetch_page(PAGE_URL) == b"<html>article</html>"
    assert [str(request.url) for request in requested] == [PAGE_URL]


def test_inv01_fetch_page_returns_at_most_the_first_512_kb_of_a_longer_page() -> None:
    """INV-01: a page over the cap is cut at the cap, not refused."""
    page = b"<html>" + b"a" * (3 * PAGE_CAP)

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=page)

    body = http_fetcher(handler).fetch_page(PAGE_URL)

    assert 512_000 <= len(body) <= PAGE_CAP
    assert page.startswith(body)


def test_inv01_fetch_page_cuts_a_page_that_has_no_declared_length() -> None:
    """INV-01: a streamed page with no content-length is also cut at the cap."""

    def chunks() -> Iterator[bytes]:
        for _ in range(200):
            yield b"a" * 10_000

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=chunks())

    body = http_fetcher(handler).fetch_page(PAGE_URL)

    assert 512_000 <= len(body) <= PAGE_CAP


@pytest.mark.parametrize("status", [404, 500, 503])
def test_fr03_fetch_page_answers_a_status_other_than_200_with_a_fetch_error(status: int) -> None:
    """FR-03: an article that cannot be read is a FetchError, never another exception."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status, content=b"an error page")

    with pytest.raises(FetchError) as error:
        http_fetcher(handler).fetch_page(PAGE_URL)

    assert "\n" not in str(error.value)


@pytest.mark.parametrize(
    "failure",
    [httpx.ReadTimeout("took too long"), httpx.ConnectError("no route to host")],
    ids=["timeout", "connection-error"],
)
def test_fr03_fetch_page_answers_a_time_out_or_failed_connection_with_a_fetch_error(
    failure: Exception,
) -> None:
    """FR-03: a time-out or a failed connection is a FetchError."""

    def handler(request: httpx.Request) -> httpx.Response:
        raise failure

    with pytest.raises(FetchError):
        http_fetcher(handler).fetch_page(PAGE_URL)


def test_inv01_fetch_page_identifies_itself_and_waits_at_most_5_seconds() -> None:
    """INV-01: the page request carries the engine's User-Agent and a 5-second timeout."""
    requested: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requested.append(request)
        return httpx.Response(200, content=b"ok")

    http_fetcher(handler).fetch_page(PAGE_URL)

    (request,) = requested
    assert "feed-engine" in request.headers["user-agent"]
    assert request.extensions["timeout"] == {"connect": 5.0, "read": 5.0, "write": 5.0, "pool": 5.0}


def test_fr02_fetch_page_follows_redirects() -> None:
    """FR-02: an article that has moved is read from its new address."""

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/post/1":
            return httpx.Response(301, headers={"location": "https://example.com/post/one"})
        return httpx.Response(200, content=b"<html>moved</html>")

    assert http_fetcher(handler).fetch_page(PAGE_URL) == b"<html>moved</html>"


def test_inv01_the_shipped_fetch_keeps_its_5_mb_refusal() -> None:
    """INV-01: `fetch` still refuses a source over 5 MB; only `fetch_page` cuts."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=b"a" * (SOURCE_CAP + 1))

    with pytest.raises(FetchError) as error:
        http_fetcher(handler).fetch(SOURCE)

    assert str(error.value) == "The source sent more than 5 MB"


def test_inv01_the_shipped_fetch_and_read_url_keep_the_15_second_timeout() -> None:
    """INV-01: `fetch` and `read_url` with no limits given still wait 15 seconds."""
    requested: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requested.append(request)
        return httpx.Response(200, content=b"ok")

    http_fetcher(handler).fetch(SOURCE)
    read_url(httpx.Client(transport=httpx.MockTransport(handler)), "GET", PAGE_URL)

    assert len(requested) == 2
    for request in requested:
        assert request.extensions["timeout"] == {"connect": 15.0, "read": 15.0, "write": 15.0, "pool": 15.0}


def test_fr02_only_the_http_fetcher_is_a_page_fetcher(
    tmp_path: Path,
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], object],
) -> None:
    """FR-02: the sample fetcher and a feed-only fetcher cannot fetch pages, so they look nothing up."""
    assert isinstance(HttpFetcher(httpx.Client()), PageFetcher)
    assert not isinstance(SampleFeedFetcher(tmp_path), PageFetcher)
    assert not isinstance(fake_fetcher({}), PageFetcher)
