"""Fetching one source's bytes, from sample files or over HTTP without a network (FR-04, FR-08)."""

from __future__ import annotations

from pathlib import Path

import httpx
import pytest

from feed_engine.config import Source
from feed_engine.fetch import FetchError, HttpFetcher, SampleFeedFetcher

SOURCE = Source(id="example-blog", url="https://example.com/feed.xml", topic="ai", paywalled=False)


def http_fetcher(handler: httpx.MockTransport) -> HttpFetcher:
    return HttpFetcher(httpx.Client(transport=handler))


def test_fr08_the_sample_fetcher_reads_the_file_named_after_the_source_id(tmp_path: Path) -> None:
    """FR-08: sample-feeds mode reads <dir>/<source-id>.xml."""
    (tmp_path / "example-blog.xml").write_bytes(b"<rss>sample</rss>")

    assert SampleFeedFetcher(tmp_path).fetch(SOURCE) == b"<rss>sample</rss>"


def test_fr04_a_missing_sample_is_a_failure_with_a_fixed_reason(tmp_path: Path) -> None:
    """FR-04, FR-08: a source with no saved sample is reported as failing."""
    with pytest.raises(FetchError) as error:
        SampleFeedFetcher(tmp_path).fetch(SOURCE)

    assert str(error.value) == "No sample feed saved for this source"


def test_fr08_the_http_fetcher_returns_the_body_on_200() -> None:
    """FR-08: outside sample mode the source's url is fetched and its body returned."""
    requested: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requested.append(request)
        return httpx.Response(200, content=b"<rss>live</rss>")

    body = http_fetcher(httpx.MockTransport(handler)).fetch(SOURCE)

    assert body == b"<rss>live</rss>"
    assert [str(request.url) for request in requested] == ["https://example.com/feed.xml"]


def test_fr08_the_http_fetcher_identifies_itself_and_waits_at_most_15_seconds() -> None:
    """FR-08: requests carry an identifying User-Agent and a 15-second timeout."""
    requested: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requested.append(request)
        return httpx.Response(200, content=b"ok")

    http_fetcher(httpx.MockTransport(handler)).fetch(SOURCE)

    (request,) = requested
    assert "feed-engine" in request.headers["user-agent"]
    assert request.extensions["timeout"] == {"connect": 15.0, "read": 15.0, "write": 15.0, "pool": 15.0}


def test_fr08_the_http_fetcher_follows_redirects() -> None:
    """FR-08: a redirect to the feed's new address is followed."""

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/feed.xml":
            return httpx.Response(301, headers={"location": "https://example.com/new.xml"})
        return httpx.Response(200, content=b"<rss>moved</rss>")

    assert http_fetcher(httpx.MockTransport(handler)).fetch(SOURCE) == b"<rss>moved</rss>"


@pytest.mark.parametrize(
    ("failure", "expected_word"),
    [
        (httpx.ReadTimeout("took too long"), "timed out"),
        (httpx.ConnectError("no route to host"), "connect"),
    ],
    ids=["timeout", "connection-error"],
)
def test_fr04_a_timeout_or_connection_error_is_a_one_line_failure(
    failure: Exception, expected_word: str
) -> None:
    """FR-04: network failures are reported as failures, not raised as raw errors."""

    def handler(request: httpx.Request) -> httpx.Response:
        raise failure

    with pytest.raises(FetchError) as error:
        http_fetcher(httpx.MockTransport(handler)).fetch(SOURCE)

    reason = str(error.value)
    assert expected_word in reason.lower()
    assert "\n" not in reason
    assert 0 < len(reason) <= 300


@pytest.mark.parametrize("status", [404, 500, 503])
def test_fr04_a_non_200_status_is_a_one_line_failure_naming_the_status(status: int) -> None:
    """FR-04: any status other than 200 is reported as a failure."""

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status, content=b"an error page\nwith many lines")

    with pytest.raises(FetchError) as error:
        http_fetcher(httpx.MockTransport(handler)).fetch(SOURCE)

    reason = str(error.value)
    assert str(status) in reason
    assert "error page" not in reason
    assert "\n" not in reason
    assert len(reason) <= 300
