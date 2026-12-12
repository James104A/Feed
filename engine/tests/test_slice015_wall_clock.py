"""A page is cut off at a wall-clock deadline whatever the server sends (SLICE-015, INV-01, FR-02, FR-03).

A hostile article page can keep the read open without ever giving the reader a piece of text to check a
deadline against: pieces that decode to nothing, a body of empty gzip blocks, headers that never end, or a
chain of redirects. Each case here is a mock transport behind the real `HttpFetcher`. A step of the
hostile server moves the fake clock by 4 seconds and takes a short real pause, so the case is fast, and a
fetcher with no deadline of its own keeps going on and fails the assertions. Nothing reaches a network
(ADR-0004).
"""

from __future__ import annotations

import threading
from collections.abc import Callable, Iterator, Mapping
from typing import Any

import httpx
import pytest

from feed_engine.fetch import HttpFetcher
from feed_engine.refresh import Pictures, run_refresh
from feed_engine.state import State
from shared_scaffolding import BLOG_CONFIG, NOW, HostileServer, blank_state, entries

STEPS = 100
LOOKUP_BUDGET = 60.0
GZIP_HEADER = bytes.fromhex("1f8b08000000000000ff")
EMPTY_STORED_BLOCK = bytes.fromhex("000000ffff")


class Pieces(httpx.SyncByteStream):
    """An answer that sends `first`, then one `piece` per step."""

    def __init__(self, server: HostileServer, first: bytes, piece: bytes) -> None:
        self._server = server
        self._first = first
        self._piece = piece

    def __iter__(self) -> Iterator[bytes]:
        if self._first:
            yield self._first
        for _ in range(STEPS):
            if self._server.step():
                return
            yield self._piece


def empty_chunks(server: HostileServer, request: httpx.Request) -> httpx.Response:
    return httpx.Response(200, stream=Pieces(server, b"", b""))


def gzip_of_empty_stored_blocks(server: HostileServer, request: httpx.Request) -> httpx.Response:
    stream = Pieces(server, GZIP_HEADER, EMPTY_STORED_BLOCK)
    return httpx.Response(200, headers={"content-encoding": "gzip"}, stream=stream)


def slow_headers(server: HostileServer, request: httpx.Request) -> httpx.Response:
    for _ in range(STEPS):
        if server.step():
            break
    return httpx.Response(200, content=b"<html></html>")


def redirect_chain(server: HostileServer, request: httpx.Request) -> httpx.Response:
    server.step()
    server.hops += 1
    return httpx.Response(302, headers={"location": f"https://example.com/hop/{server.hops}"})


HOSTILE = [
    pytest.param(empty_chunks, id="a-stream-of-empty-chunks"),
    pytest.param(gzip_of_empty_stored_blocks, id="a-gzip-body-of-empty-stored-blocks"),
    pytest.param(slow_headers, id="slow-response-headers"),
    pytest.param(redirect_chain, id="a-chain-of-redirects"),
]


@pytest.fixture
def server() -> Iterator[HostileServer]:
    hostile = HostileServer()
    yield hostile
    hostile.released.set()


@pytest.mark.parametrize("answer", HOSTILE)
def test_inv01_a_page_that_never_gives_text_to_check_is_cut_off_and_the_refresh_completes(
    answer: Callable[[HostileServer, httpx.Request], httpx.Response],
    server: HostileServer,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """INV-01, FR-02, FR-03: the page deadline holds for any server; the refresh ends, with no image."""
    transport = httpx.MockTransport(lambda request: answer(server, request))
    pages = HttpFetcher(httpx.Client(transport=transport), clock=server)
    state = blank_state()
    started = server.seen

    feed = run_refresh(
        BLOG_CONFIG,
        fake_fetcher({"example-blog": rss("Example Blog", entries(1))}),
        NOW,
        pictures=Pictures(pages, state, server),
    )
    elapsed = server.seen - started

    assert_valid_feed(feed)
    (shown,) = feed["items"]
    assert "image" not in shown
    assert [preview.image for preview in state.previews.values()] == [None]
    assert elapsed < LOOKUP_BUDGET


@pytest.mark.parametrize("answer", HOSTILE)
def test_fr04_ac09_a_given_up_page_read_cannot_move_the_measured_time(
    answer: Callable[[HostileServer, httpx.Request], httpx.Response],
    server: HostileServer,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """FR-04, AC-09, INV-02, AC-11, FR-06: a given-up read cannot move the measured time, which equals the
    time measured when the given-up read stops at once.
    """

    def lookup(hostile: HostileServer) -> tuple[dict[str, Any], State]:
        transport = httpx.MockTransport(lambda request: answer(hostile, request))
        pages = HttpFetcher(httpx.Client(transport=transport), clock=hostile)
        kept = blank_state()
        feed = run_refresh(
            BLOG_CONFIG,
            fake_fetcher({"example-blog": rss("Example Blog", entries(1))}),
            NOW,
            pictures=Pictures(pages, kept, hostile),
        )
        return feed, kept

    started = server.seen

    feed, state = lookup(server)
    at_return = server.seen
    steps_at_return = server.steps
    server.hurry.set()
    for thread in threading.enumerate():
        if thread.name == "page-fetch":
            thread.join(timeout=10)

    assert_valid_feed(feed)
    assert server.seen == at_return
    assert at_return - started < LOOKUP_BUDGET
    assert steps_at_return < STEPS
    (shown,) = feed["items"]
    assert "image" not in shown
    assert [preview.image for preview in state.previews.values()] == [None]

    stopping = HostileServer()
    stopping_started = stopping.seen
    again, kept_again = lookup(stopping)
    stopping.released.set()
    for thread in threading.enumerate():
        if thread.name == "page-fetch":
            thread.join(timeout=10)

    assert_valid_feed(again)
    assert stopping.seen - stopping_started == at_return - started
    assert "image" not in again["items"][0]
    assert [preview.image for preview in kept_again.previews.values()] == [None]
