"""A page that trickles in is cut off at a deadline for the whole page (SLICE-015, INV-01, FR-02, FR-03).

The per-read timeout never trips on a server that sends one byte every few seconds, so each page also
has a total deadline. The pages come from a mock transport behind the real `HttpFetcher`, on a fake
clock that the stream moves forward, so nothing sleeps and nothing reaches a network (ADR-0004).
"""

from __future__ import annotations

from collections.abc import Callable, Iterator, Mapping
from typing import Any

import httpx

from feed_engine.config import Config, Source, Topic
from feed_engine.fetch import HttpFetcher
from feed_engine.refresh import Pictures, run_refresh
from shared_scaffolding import NOW, blank_state, entries

BLOG = Source(id="example-blog", url="https://example.com/feed.xml", topic="ai")
CONFIG = Config(window_hours=36, max_items=60, topics=(Topic(id="ai", label="AI"),), sources=(BLOG,))
SECONDS_PER_CHUNK = 4.0
PAGE_DEADLINE = 5.0
LOOKUP_BUDGET = 60.0


class FakeClock:
    """A monotonic clock that only moves when a trickling page sends a chunk."""

    def __init__(self) -> None:
        self.now = 1000.0
        self.chunks_sent = 0

    def __call__(self) -> float:
        return self.now


class Trickle(httpx.SyncByteStream):
    """An answer that sends one byte every 4 seconds of the fake clock, far more often than a page needs."""

    def __init__(self, clock: FakeClock) -> None:
        self._clock = clock

    def __iter__(self) -> Iterator[bytes]:
        for _ in range(10_000):
            self._clock.now += SECONDS_PER_CHUNK
            self._clock.chunks_sent += 1
            yield b"x"


def trickling_pages(clock: FakeClock) -> HttpFetcher:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, stream=Trickle(clock))

    return HttpFetcher(httpx.Client(transport=httpx.MockTransport(handler)), clock=clock)


def test_inv01_a_page_that_trickles_in_is_cut_off_at_5_seconds_and_the_refresh_completes(
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """INV-01, FR-03: one byte every 4 seconds never trips a read timeout, but the page deadline stops it."""
    clock = FakeClock()
    state = blank_state()
    started = clock()

    feed = run_refresh(
        CONFIG,
        fake_fetcher({"example-blog": rss("Example Blog", entries(1))}),
        NOW,
        pictures=Pictures(trickling_pages(clock), state, clock),
    )

    assert_valid_feed(feed)
    (shown,) = feed["items"]
    assert "image" not in shown
    assert [preview.image for preview in state.previews.values()] == [None]
    assert clock.chunks_sent == 2
    assert clock() - started < 2 * PAGE_DEADLINE


def test_inv01_many_trickling_pages_end_the_refresh_within_the_budget_plus_one_slow_page(
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """INV-01, FR-02: 20 items whose pages all trickle; no lookup starts after 60 seconds, the rest wait."""
    clock = FakeClock()
    state = blank_state()
    started = clock()

    feed = run_refresh(
        CONFIG,
        fake_fetcher({"example-blog": rss("Example Blog", entries(20))}),
        NOW,
        pictures=Pictures(trickling_pages(clock), state, clock),
    )

    assert_valid_feed(feed)
    assert len(feed["items"]) == 20
    assert all("image" not in item for item in feed["items"])
    assert 0 < len(state.previews) < 20
    assert clock() - started < LOOKUP_BUDGET + 2 * PAGE_DEADLINE
