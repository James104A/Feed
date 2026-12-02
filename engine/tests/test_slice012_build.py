"""The feed file carries a post's kind, text, picture and thread (FR-02, INV-02)."""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

from feed_engine.build import build_feed
from feed_engine.config import Config, Source, Topic
from feed_engine.normalize import Item

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
THREAD = "https://old.reddit.com/r/steelers/comments/abc/x/"
SOURCE = Source(
    id="reddit-steelers",
    url="https://old.reddit.com/r/steelers/",
    topic="steelers",
    kind="reddit",
    subreddit="steelers",
)
CONFIG = Config(
    window_hours=36,
    max_items=60,
    topics=(Topic(id="steelers", label="Steelers"),),
    sources=(SOURCE,),
)


def make_item(**more: Any) -> Item:
    return Item(
        id="0123456789abcdef",
        title="Weekly thoughts",
        url=THREAD,
        source_id="reddit-steelers",
        source_name="r/steelers",
        topic="steelers",
        published_at=datetime(2026, 11, 24, 9, 0, tzinfo=UTC),
        summary="Thoughts",
        **more,
    )


def test_fr02_a_text_post_writes_kind_body_image_and_thread(
    assert_valid_feed: Callable[[object], None],
) -> None:
    """FR-02, INV-02: kind, body (4,000 characters), image and thread_url reach the feed file."""
    body = "w" * 4000
    item = make_item(
        kind="text",
        body=body,
        image="https://preview.example/p.jpg",
        thread_url=THREAD,
    )

    feed = build_feed(CONFIG, NOW, [item], [])

    written = feed["items"][0]
    assert written["kind"] == "text"
    assert written["body"] == body
    assert written["image"] == "https://preview.example/p.jpg"
    assert written["thread_url"] == THREAD
    assert_valid_feed(feed)


def test_fr02_an_item_without_them_writes_a_link_and_none_of_the_new_keys(
    assert_valid_feed: Callable[[object], None],
) -> None:
    """INV-02: shipped feeds are unchanged: kind link, and no body, image or thread_url key."""
    feed = build_feed(CONFIG, NOW, [make_item()], [])

    written = feed["items"][0]
    assert written["kind"] == "link"
    assert "body" not in written
    assert "image" not in written
    assert "thread_url" not in written
    assert_valid_feed(feed)
