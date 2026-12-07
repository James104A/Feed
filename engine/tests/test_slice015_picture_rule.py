"""One picture-link rule for a feed's own picture and an article page's picture (SLICE-015, R1, FR-01, FR-03).

A link that has a network location but no host, such as `https://user@/a.jpg`, is no picture wherever it
comes from. Each case runs through `run_refresh` with fake pages (ADR-0004).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

import pytest

from feed_engine.refresh import Pictures, run_refresh
from shared_scaffolding import (
    BLOG_CONFIG,
    BLOG_POST,
    NOW,
    FakePages,
    article,
    blank_state,
    entries,
    picture_entry,
    thumbnail,
)

NO_HOST = [
    pytest.param("https://user@/a.jpg", id="user-name-and-no-host"),
    pytest.param("https://:80/a.jpg", id="port-and-no-host"),
]


@pytest.mark.parametrize("link", NO_HOST)
def test_fr01_a_feed_picture_with_no_host_is_not_shown_and_the_page_is_looked_up(
    link: str,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """R1, FR-01, FR-03: the feed's own picture is refused, so the item has no image and is looked up."""
    pages = FakePages(article(None))
    state = blank_state()

    feed = run_refresh(
        BLOG_CONFIG,
        fake_fetcher({"example-blog": rss("Example Blog", [picture_entry(thumbnail(link))])}),
        NOW,
        pictures=Pictures(pages, state, pages.clock),
    )

    assert_valid_feed(feed)
    (shown,) = feed["items"]
    assert "image" not in shown
    assert pages.calls == [BLOG_POST]


@pytest.mark.parametrize("link", NO_HOST)
def test_fr03_an_article_picture_with_no_host_is_not_shown(
    link: str,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """FR-03: the page's og:image is refused the same way, so the item has no image."""
    pages = FakePages(article(link))
    state = blank_state()

    feed = run_refresh(
        BLOG_CONFIG,
        fake_fetcher({"example-blog": rss("Example Blog", entries(1))}),
        NOW,
        pictures=Pictures(pages, state, pages.clock),
    )

    assert_valid_feed(feed)
    (shown,) = feed["items"]
    assert "image" not in shown
    assert [preview.image for preview in state.previews.values()] == [None]
