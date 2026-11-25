"""No source is read past 5 MB, over HTTP or from a sample feed (SLICE-026)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import httpx
import pytest

from feed_engine.config import Source
from feed_engine.fetch import FetchError, HttpFetcher, SampleFeedFetcher

SOURCE = Source(id="example-blog", url="https://example.com/feed.xml", topic="ai", paywalled=False)
CAP = 5_000_000
CHUNK = 64 * 1024


class CountingBody:
    """A response body of `total` bytes served in 64 KB chunks; `served` counts the bytes handed out."""

    def __init__(self, total: int) -> None:
        self._total = total
        self.served = 0

    def __iter__(self) -> Iterator[bytes]:
        while self.served < self._total:
            size = min(CHUNK, self._total - self.served)
            self.served += size
            yield b"x" * size


def http_fetcher(body: CountingBody, headers: dict[str, str] | None = None) -> HttpFetcher:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, headers=headers, content=body)

    return HttpFetcher(httpx.Client(transport=httpx.MockTransport(handler)))


def test_fr04_inv03_a_body_of_exactly_5_000_000_bytes_is_returned_whole() -> None:
    """FR-04, INV-03: a response of exactly 5,000,000 bytes is read in full."""
    result = http_fetcher(CountingBody(CAP)).fetch(SOURCE)

    assert len(result) == CAP


def test_fr04_inv03_a_body_of_5_000_001_bytes_is_refused() -> None:
    """FR-04, INV-03: one byte over the cap is refused with the fixed reason."""
    with pytest.raises(FetchError) as error:
        http_fetcher(CountingBody(CAP + 1)).fetch(SOURCE)

    assert str(error.value) == "The source sent more than 5 MB"


def test_fr04_inv03_a_huge_body_is_read_no_further_than_one_chunk_past_the_cap() -> None:
    """FR-04, INV-03: a 50 MB body is abandoned after 5,000,001 bytes plus at most one chunk."""
    body = CountingBody(50_000_000)

    with pytest.raises(FetchError) as error:
        http_fetcher(body).fetch(SOURCE)

    assert str(error.value) == "The source sent more than 5 MB"
    assert body.served <= CAP + 1 + CHUNK


def test_fr04_inv03_a_declared_length_above_the_cap_is_refused_before_the_body_is_read() -> None:
    """FR-04, INV-03: a Content-Length above 5,000,000 is refused without reading any of the body."""
    body = CountingBody(50_000_000)

    with pytest.raises(FetchError) as error:
        http_fetcher(body, headers={"content-length": "50000000"}).fetch(SOURCE)

    assert str(error.value) == "The source sent more than 5 MB"
    assert body.served == 0


def test_fr04_inv03_a_sample_of_exactly_5_000_000_bytes_is_returned_whole(tmp_path: Path) -> None:
    """FR-04, INV-03: a sample feed of exactly 5,000,000 bytes is read in full."""
    (tmp_path / "example-blog.xml").write_bytes(b"x" * CAP)

    assert len(SampleFeedFetcher(tmp_path).fetch(SOURCE)) == CAP


def test_fr04_inv03_a_sample_of_5_000_001_bytes_is_refused(tmp_path: Path) -> None:
    """FR-04, INV-03: a sample feed one byte over the cap is refused with the fixed reason."""
    (tmp_path / "example-blog.xml").write_bytes(b"x" * (CAP + 1))

    with pytest.raises(FetchError) as error:
        SampleFeedFetcher(tmp_path).fetch(SOURCE)

    assert str(error.value) == "The source sent more than 5 MB"
