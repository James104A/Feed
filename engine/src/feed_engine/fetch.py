"""Fetching one source's bytes: over HTTP, or from saved sample feeds (sample-feeds mode)."""

from __future__ import annotations

import time
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Protocol, runtime_checkable

import httpx

from feed_engine import __version__
from feed_engine.config import Source

TIMEOUT_SECONDS = 15.0
USER_AGENT = f"feed-engine/{__version__} (personal feed reader)"
MAX_SOURCE_BYTES = 5_000_000
PAGE_TIMEOUT_SECONDS = 5.0
MAX_PAGE_BYTES = 512 * 1024
TOO_LARGE = "The source sent more than 5 MB"


class FetchError(Exception):
    """A source could not be fetched; the message is a one-line reason of at most 300 characters."""


class Fetcher(Protocol):
    def fetch(self, source: Source) -> bytes:
        """Return the source's feed bytes, or raise `FetchError`."""
        ...


@runtime_checkable
class PageFetcher(Protocol):
    """A fetcher that can also read an article page, for its preview picture."""

    def fetch_page(self, url: str) -> bytes:
        """Return the start of the page at `url`, or raise `FetchError`."""
        ...


class SampleFeedFetcher:
    """Reads `<directory>/<source-id>.xml` instead of the internet."""

    def __init__(self, directory: Path) -> None:
        self._directory = directory

    def fetch(self, source: Source) -> bytes:
        try:
            with (self._directory / f"{source.id}.xml").open("rb") as sample:
                data = sample.read(MAX_SOURCE_BYTES + 1)
        except OSError as error:
            raise FetchError("No sample feed saved for this source") from error
        if len(data) > MAX_SOURCE_BYTES:
            raise FetchError(TOO_LARGE)
        return data


def read_url(
    client: httpx.Client,
    method: str,
    url: str,
    *,
    headers: Mapping[str, str] | None = None,
    data: Mapping[str, str] | None = None,
    max_bytes: int = MAX_SOURCE_BYTES,
    timeout: float = TIMEOUT_SECONDS,
    cut_at_cap: bool = False,
    total_seconds: float | None = None,
    clock: Callable[[], float] = time.monotonic,
) -> bytes:
    """Return the body of `url`, following redirects; by default a 15-second timeout and a 5 MB cap.

    An answer over `max_bytes` is refused, or with `cut_at_cap` cut to its first `max_bytes`. With
    `total_seconds`, the whole answer must arrive within that time on `clock`, checked as each piece
    arrives, so a server that sends a byte every few seconds cannot hold the read open. Every failure is a
    `FetchError` with a one-line reason: a status other than 200, a time-out, a failed connection, an
    answer over the cap or any other HTTP error.
    """
    started = clock()
    try:
        with client.stream(
            method,
            url,
            headers={"User-Agent": USER_AGENT, **(headers or {})},
            data=data,
            timeout=timeout,
            follow_redirects=True,
        ) as response:
            if response.status_code != 200:
                raise FetchError(f"The source answered with HTTP status {response.status_code}")
            declared = response.headers.get("content-length", "")
            if not cut_at_cap and declared.isdigit() and int(declared) > max_bytes:
                raise FetchError(TOO_LARGE)
            body = bytearray()
            # No re-chunking: each piece is seen as it arrives, so the deadline is checked on a trickle.
            for chunk in response.iter_bytes():
                body.extend(chunk)
                if len(body) > max_bytes:
                    if not cut_at_cap:
                        raise FetchError(TOO_LARGE)
                    break
                if total_seconds is not None and clock() - started >= total_seconds:
                    raise FetchError(f"The source timed out after {total_seconds:.0f} seconds")
            return bytes(body[:max_bytes])
    except httpx.TimeoutException as error:
        raise FetchError(f"The source timed out after {timeout:.0f} seconds") from error
    except httpx.ConnectError as error:
        raise FetchError("Could not connect to the source") from error
    except httpx.HTTPError as error:
        raise FetchError(f"The source could not be fetched ({type(error).__name__})") from error


class HttpFetcher:
    """Fetches a source's url with a 15-second timeout, following redirects."""

    def __init__(
        self, client: httpx.Client | None = None, clock: Callable[[], float] = time.monotonic
    ) -> None:
        self._client = client if client is not None else httpx.Client()
        self._clock = clock

    def fetch(self, source: Source) -> bytes:
        return read_url(self._client, "GET", source.url)

    def fetch_page(self, url: str) -> bytes:
        """Return the first 512 KB of the article at `url`, waiting at most 5 seconds in all."""
        return read_url(
            self._client,
            "GET",
            url,
            max_bytes=MAX_PAGE_BYTES,
            timeout=PAGE_TIMEOUT_SECONDS,
            cut_at_cap=True,
            total_seconds=PAGE_TIMEOUT_SECONDS,
            clock=self._clock,
        )
