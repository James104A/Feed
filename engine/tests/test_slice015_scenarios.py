"""The scenarios of SLICE-015 that run through `run_refresh` with fake pages (no network, ADR-0004)."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import timedelta
from typing import Any

from feed_engine.config import Config, Source, Topic
from feed_engine.refresh import Pictures, run_refresh
from feed_engine.state import Preview
from shared_scaffolding import ARTICLE, CONFIG, FOUND, NOW, FakePages, article, blank_state, entries, post


def test_ac02_a_preview_picture_is_looked_up_once_and_shown_on_two_refreshes(
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-02 (FR-02, INV-02): an item with no picture whose article has a preview, refreshed twice."""
    state = blank_state()
    pages = FakePages(article(FOUND))
    fetcher = fake_fetcher({"reddit-steelers": post(False)})

    first = run_refresh(CONFIG, fetcher, NOW, pictures=Pictures(pages, state, lambda: 0.0))
    second = run_refresh(
        CONFIG, fetcher, NOW + timedelta(hours=1), pictures=Pictures(pages, state, lambda: 0.0)
    )

    assert_valid_feed(first)
    assert_valid_feed(second)
    assert pages.calls == [ARTICLE]
    assert [item["image"] for item in first["items"]] == [FOUND]
    assert [item["image"] for item in second["items"]] == [FOUND]
    assert list(state.previews.values()) == [Preview(looked_up_at=NOW, image=FOUND)]


def test_ac04_at_most_60_previews_are_looked_up_for_90_items_with_no_pictures(
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-04 (INV-01): 90 eligible items, the most items the setting allows, and the refresh completes."""
    blog = Source(id="example-blog", url="https://example.com/feed.xml", topic="ai")
    config = Config(
        window_hours=168,
        max_items=60,
        source_share=100,
        topics=(Topic(id="ai", label="AI"),),
        sources=(blog,),
    )
    state = blank_state()
    pages = FakePages(article(FOUND))

    feed = run_refresh(
        config,
        fake_fetcher({"example-blog": rss("Example Blog", entries(90))}),
        NOW,
        pictures=Pictures(pages, state, lambda: 0.0),
    )

    assert_valid_feed(feed)
    assert 0 < len(pages.calls) <= 60
    assert len(feed["items"]) == 60
    assert len(state.previews) <= 60
