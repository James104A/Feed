"""Fetching one source's bytes: over HTTP, or from saved sample feeds (sample-feeds mode)."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable, Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final, Protocol, runtime_checkable
from urllib.parse import quote, urlencode

import httpx

from feed_engine import __version__
from feed_engine.config import Source

TIMEOUT_SECONDS = 15.0
USER_AGENT: Final[str] = (
    f"Mozilla/5.0 (compatible; feed-engine/{__version__}; +https://github.com/James104A/Feed)"
)
FEED_ACCEPT: Final[str] = (
    "application/rss+xml, application/atom+xml, application/xml;q=0.9, text/xml;q=0.9, */*;q=0.8"
)
FEED_HEADERS: Final[Mapping[str, str]] = MappingProxyType({"Accept": FEED_ACCEPT})
MAX_SOURCE_BYTES = 5_000_000
PAGE_TIMEOUT_SECONDS = 5.0
MAX_PAGE_BYTES = 512 * 1024
TOO_LARGE = "The source sent more than 5 MB"
RELAY_FAILURE_HEADER: Final[str] = "X-Feed-Relay-Failure"
RELAY_NOT_ALLOWED: Final[str] = "The relay does not allow this source's link"
RELAY_FAILED: Final[str] = "The source could not be fetched (relay)"
# The relay's own failure kinds and the one-line reason each becomes (FR-06 to FR-10); any other kind is
# judged as the feed host's answer (FR-11, INV-12).
RELAY_REASONS: Final[Mapping[str, str]] = MappingProxyType(
    {
        "not-allowed": RELAY_NOT_ALLOWED,
        "too-large": TOO_LARGE,
        "too-slow": f"The source timed out after {TIMEOUT_SECONDS:.0f} seconds",
        "unreachable": "Could not connect to the source",
        "failed": RELAY_FAILED,
    }
)
_POLL_SECONDS = 0.05


class FetchError(Exception):
    """A source could not be fetched; the message is a one-line reason of at most 300 characters."""


class StatusError(FetchError):
    """The source answered with an HTTP status other than 200, kept in `status`."""

    def __init__(self, status: int) -> None:
        super().__init__(f"The source answered with HTTP status {status}")
        self.status = status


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


class _Reading:
    """One read of a URL, shared by the caller and the worker thread that does it."""

    def __init__(self) -> None:
        self.done = threading.Event()
        self.abandoned = threading.Event()
        self.result = b""
        self.error: BaseException | None = None
        self._lock = threading.Lock()
        self._response: httpx.Response | None = None

    def attach(self, response: httpx.Response) -> None:
        """Remember the answer so that `abandon` can close it; close it at once if it is already too late."""
        with self._lock:
            self._response = response
            late = self.abandoned.is_set()
        if late:
            response.close()

    def abandon(self) -> None:
        """Tell the worker to stop and close the answer, so its connection is released."""
        with self._lock:
            self.abandoned.set()
            response = self._response
        if response is not None:
            response.close()


def _read(
    client: httpx.Client,
    method: str,
    url: str,
    *,
    headers: Mapping[str, str] | None,
    data: Mapping[str, str] | None,
    max_bytes: int,
    timeout: float,
    cut_at_cap: bool,
    total_seconds: float | None,
    clock: Callable[[], float],
    failure_reasons: Mapping[str, str] | None,
    reading: _Reading,
) -> bytes:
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
            reading.attach(response)
            if response.status_code != 200:
                # INV-12: only a listed kind picks a reason, and the reason is ours, never the answer's text.
                kind = response.headers.get(RELAY_FAILURE_HEADER, "") if failure_reasons else ""
                if failure_reasons and kind in failure_reasons:
                    raise FetchError(failure_reasons[kind])
                raise StatusError(response.status_code)
            declared = response.headers.get("content-length", "")
            if not cut_at_cap and declared.isdigit() and int(declared) > max_bytes:
                raise FetchError(TOO_LARGE)
            body = bytearray()
            # No re-chunking: each piece is seen as it arrives, so a trickle stops at the deadline early.
            for chunk in response.iter_bytes():
                body.extend(chunk)
                if len(body) > max_bytes:
                    if not cut_at_cap:
                        raise FetchError(TOO_LARGE)
                    break
                too_slow = total_seconds is not None and clock() - started >= total_seconds
                if too_slow or reading.abandoned.is_set():
                    raise FetchError(f"The source timed out after {total_seconds or timeout:.0f} seconds")
            return bytes(body[:max_bytes])
    except httpx.TimeoutException as error:
        raise FetchError(f"The source timed out after {timeout:.0f} seconds") from error
    except httpx.ConnectError as error:
        raise FetchError("Could not connect to the source") from error
    except httpx.HTTPError as error:
        raise FetchError(f"The source could not be fetched ({type(error).__name__})") from error
    except Exception as error:
        if not _from_httpx(error):
            raise
        raise FetchError(f"The source could not be fetched ({type(error).__name__})") from error


def _from_httpx(error: Exception) -> bool:
    """True for an error of the web reader's own kinds: its class, or a class it derives from, comes from the
    `httpx` package.

    A kind a later `httpx` adds, or one defined elsewhere on top of an `httpx` kind, is covered without a
    change here; an error from anywhere else is not.
    """
    return any(
        kind.__module__ == "httpx" or kind.__module__.startswith("httpx.") for kind in type(error).__mro__
    )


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
    failure_reasons: Mapping[str, str] | None = None,
) -> bytes:
    """Return the body of `url`, following redirects; by default a 15-second timeout and a 5 MB cap.

    An answer over `max_bytes` is refused, or with `cut_at_cap` cut to its first `max_bytes`. With
    `total_seconds`, the whole answer, redirects and headers included, must arrive within that time on
    `clock`, whatever the server sends: the read runs in a daemon worker thread and the caller gives up on
    it at the deadline, closing the answer, so a server that sends nothing, nothing readable or a byte every
    few seconds cannot hold the caller. Every failure is a `FetchError` with a one-line reason: a status
    other than 200, a time-out, a failed connection, an answer over the cap, any other HTTP error, or an
    `httpx` error outside `httpx.HTTPError` (a link httpx refuses to send, a body that cannot be read), which
    names only the kind of error. With `failure_reasons`, an answer other than 200 that carries a
    `RELAY_FAILURE_HEADER` value found there is refused with that reason instead (FR-06 to FR-10).
    """
    reading = _Reading()

    def read() -> bytes:
        return _read(
            client,
            method,
            url,
            headers=headers,
            data=data,
            max_bytes=max_bytes,
            timeout=timeout,
            cut_at_cap=cut_at_cap,
            total_seconds=total_seconds,
            clock=clock,
            failure_reasons=failure_reasons,
            reading=reading,
        )

    if total_seconds is None:
        return read()

    def work() -> None:
        try:
            reading.result = read()
        except BaseException as error:  # handed to the caller, which re-raises it
            reading.error = error
        finally:
            reading.done.set()

    started = clock()
    threading.Thread(target=work, name="page-fetch", daemon=True).start()
    while not reading.done.wait(_POLL_SECONDS):
        if clock() - started >= total_seconds:
            reading.abandon()
            raise FetchError(f"The source timed out after {total_seconds:.0f} seconds")
    if reading.error is not None:
        raise reading.error
    return reading.result


def read_feed(
    client: httpx.Client,
    url: str,
    *,
    total_seconds: float | None = None,
    clock: Callable[[], float] = time.monotonic,
) -> bytes:
    """GET `url` as a feed reader: `read_url` with `FEED_HEADERS`, the 5 MB cap and the 15-second timeout."""
    return read_url(client, "GET", url, headers=FEED_HEADERS, total_seconds=total_seconds, clock=clock)


def relay_address(relay_url: str, link: str) -> str:
    """`relay_url` with the one query parameter `url` set to `link`, percent-encoded (FR-01)."""
    return f"{relay_url}?{urlencode({'url': link}, quote_via=quote)}"


def read_relayed_feed(
    client: httpx.Client,
    relay_url: str,
    link: str,
    *,
    total_seconds: float | None = None,
    clock: Callable[[], float] = time.monotonic,
) -> bytes:
    """GET `relay_address(relay_url, link)` as a feed reader (FEED_HEADERS, 5 MB cap, 15 s timeout), with
    `failure_reasons=RELAY_REASONS` (FR-01, FR-03, FR-06 to FR-11, INV-07, INV-12)."""
    return read_url(
        client,
        "GET",
        relay_address(relay_url, link),
        headers=FEED_HEADERS,
        total_seconds=total_seconds,
        clock=clock,
        failure_reasons=RELAY_REASONS,
    )


def read_source_feed(
    client: httpx.Client,
    source: Source,
    *,
    total_seconds: float | None = None,
    clock: Callable[[], float] = time.monotonic,
) -> bytes:
    """`read_relayed_feed` when `source.relay_url` is set, else `read_feed(client, source.url)` (FR-01,
    FR-02). Asks exactly one address, once (INV-07)."""
    if source.relay_url is not None:
        return read_relayed_feed(
            client, source.relay_url, source.url, total_seconds=total_seconds, clock=clock
        )
    return read_feed(client, source.url, total_seconds=total_seconds, clock=clock)


class HttpFetcher:
    """Fetches a source's url with a 15-second timeout, following redirects."""

    def __init__(
        self, client: httpx.Client | None = None, clock: Callable[[], float] = time.monotonic
    ) -> None:
        self._client = client if client is not None else httpx.Client()
        self._clock = clock

    def fetch(self, source: Source) -> bytes:
        return read_source_feed(self._client, source)

    def fetch_page(self, url: str) -> bytes:
        """Return the first 512 KB of the article at `url`, waiting at most 5 seconds in all.

        Every failure is a `FetchError` (see `read_url`), so a picture lookup can never stop a refresh.
        """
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
