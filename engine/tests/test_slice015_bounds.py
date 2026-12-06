"""Values from outside are bounded, checked through `run_refresh` (SLICE-015, INV-01, FR-02, FR-03).

Pages come from a mock transport behind the real `HttpFetcher`, or from a fake page fetcher; nothing here
reaches a network (ADR-0004). Each case asserts the refresh completes, the feed is valid and the item has
no `image`, so the page shows the topic placeholder.
"""

from __future__ import annotations

import hashlib
from collections.abc import Callable, Mapping
from datetime import timedelta
from typing import Any

import httpx
import pytest

from feed_engine.config import Config, Source, Topic
from feed_engine.fetch import FetchError, HttpFetcher
from feed_engine.refresh import Pictures, run_refresh
from test_slice015_decision_matrix import NOW, FakePages, article, blank_state

BLOG = Source(id="example-blog", url="https://example.com/feed.xml", topic="ai")
CONFIG = Config(window_hours=36, max_items=60, topics=(Topic(id="ai", label="AI"),), sources=(BLOG,))
PAGE_LIMIT = 512 * 1024
LINK_LIMIT = 2048
PADDING = b"<!-- " + b"x" * (PAGE_LIMIT + 1024) + b" -->"


def entries(count: int) -> list[dict[str, object]]:
    """Feed entries whose titles share no words, so no two are read as one story."""

    def title(number: int) -> str:
        digest = hashlib.sha256(str(number).encode()).hexdigest()
        return " ".join(digest[start : start + 8] for start in range(0, 40, 8))

    return [
        {
            "title": title(number),
            "link": f"https://example.com/post/{number}",
            "published": NOW - timedelta(minutes=number),
            "description": "A short teaser.",
        }
        for number in range(1, count + 1)
    ]


class SlowPages(FakePages):
    """A page fetcher whose every page takes `seconds` on the fake clock."""

    def __init__(self, page: bytes, seconds: float) -> None:
        super().__init__(page)
        self._seconds = seconds
        self._elapsed = 0.0

    def fetch_page(self, url: str) -> bytes:
        self._elapsed += self._seconds
        return super().fetch_page(url)

    def clock(self) -> float:
        return self._elapsed


class FailingPages:
    """A page fetcher whose every page fails."""

    def __init__(self) -> None:
        self.calls: list[str] = []

    def fetch_page(self, url: str) -> bytes:
        self.calls.append(url)
        raise FetchError("The source timed out after 5 seconds")


def over_the_link_limit() -> bytes:
    return article("https://example.com/" + "a" * (LINK_LIMIT + 1 - len("https://example.com/")))


PAGES = [
    pytest.param(PADDING + article("https://example.com/late.jpg"), id="og-image-after-the-first-512-kb"),
    pytest.param(over_the_link_limit(), id="og-image-of-2049-characters"),
    pytest.param(article("javascript:alert(1)"), id="javascript-og-image"),
    pytest.param(article("data:image/png;base64,AAAA"), id="data-og-image"),
]


@pytest.mark.parametrize("page", PAGES)
def test_inv01_a_page_value_over_its_limit_leaves_the_item_without_an_image(
    page: bytes,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """INV-01, FR-03: a late, overlong or non-http(s) og:image is not used, and the refresh completes."""
    served: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        served.append(str(request.url))
        return httpx.Response(200, content=page)

    pages = HttpFetcher(httpx.Client(transport=httpx.MockTransport(handler)))
    state = blank_state()

    feed = run_refresh(
        CONFIG,
        fake_fetcher({"example-blog": rss("Example Blog", entries(1))}),
        NOW,
        pictures=Pictures(pages, state, lambda: 0.0),
    )

    assert_valid_feed(feed)
    (shown,) = feed["items"]
    assert "image" not in shown
    assert served == ["https://example.com/post/1"]
    assert [preview.image for preview in state.previews.values()] == [None]


def test_fr02_a_page_that_cannot_be_fetched_leaves_the_item_without_an_image(
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """FR-02, FR-03: a FetchError from the page fetcher never stops the refresh."""
    pages = FailingPages()
    state = blank_state()

    feed = run_refresh(
        CONFIG,
        fake_fetcher({"example-blog": rss("Example Blog", entries(1))}),
        NOW,
        pictures=Pictures(pages, state, lambda: 0.0),
    )

    assert_valid_feed(feed)
    (shown,) = feed["items"]
    assert "image" not in shown
    assert pages.calls == ["https://example.com/post/1"]
    assert [preview.image for preview in state.previews.values()] == [None]


def test_inv01_no_new_lookup_starts_after_60_seconds_and_the_refresh_completes(
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """INV-01: a clock that passes 60 seconds during the first lookups stops the rest."""
    pages = SlowPages(article(None), seconds=40)
    state = blank_state()

    feed = run_refresh(
        CONFIG,
        fake_fetcher({"example-blog": rss("Example Blog", entries(5))}),
        NOW,
        pictures=Pictures(pages, state, pages.clock),
    )

    assert_valid_feed(feed)
    assert len(feed["items"]) == 5
    assert all("image" not in item for item in feed["items"])
    assert len(pages.calls) == 2
    assert len(state.previews) == 2
