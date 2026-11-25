"""Signals read from each entry: score, comments, removed and picture-only (FR-03, FR-04, FR-05)."""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import pytest

from feed_engine.config import Source
from feed_engine.normalize import normalize_source

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
SOURCE = Source(id="example-blog", url="https://example.com/feed.xml", topic="ai", paywalled=False)

Builder = Callable[..., bytes]


def entry(**fields: object) -> dict[str, object]:
    base: dict[str, object] = {
        "title": "A story",
        "link": "https://example.com/story",
        "published": NOW - timedelta(hours=2),
        "description": "A short teaser.",
    }
    return {**base, **fields}


@pytest.mark.parametrize(
    "description",
    [
        "Points: 51 # Comments: 7",
        "<p>Article URL: https://example.com/story</p><p>Points: 51</p><p># Comments: 7</p>",
    ],
    ids=["plain", "markup"],
)
def test_fr03_hacker_news_points_and_comments_are_read(rss: Builder, description: str) -> None:
    """FR-03, FR-04: "Points: 51" and "# Comments: 7" give score 51 and comments 7.

    FR-04 compares the score.
    """
    (item,) = normalize_source(SOURCE, rss("Example Blog", [entry(description=description)]))

    assert item.score == 51
    assert item.comments == 7


def test_fr03_an_entry_without_points_or_comments_has_none_for_both(rss: Builder) -> None:
    """FR-03: an entry that carries no score or comment count gets None for both."""
    (item,) = normalize_source(SOURCE, rss("Example Blog", [entry()]))

    assert item.score is None
    assert item.comments is None


@pytest.mark.parametrize(
    "fields",
    [
        {"title": "[removed]"},
        {"title": "[deleted]"},
        {"title": "[REMOVED]"},
        {"title": "[Deleted]"},
        {"description": "[removed]"},
        {"description": "<p>[deleted]</p>"},
        {"description": "[REMOVED]"},
    ],
    ids=[
        "title-removed",
        "title-deleted",
        "title-removed-upper",
        "title-deleted-mixed",
        "description-removed",
        "description-deleted-markup",
        "description-removed-upper",
    ],
)
def test_fr05_a_removed_or_deleted_post_is_marked_removed(rss: Builder, fields: dict[str, object]) -> None:
    """FR-05: a title or plain-text description that is exactly "[removed]" or "[deleted]" marks the post."""
    (item,) = normalize_source(SOURCE, rss("Example Blog", [entry(**fields)]))

    assert item.removed is True


@pytest.mark.parametrize(
    "link",
    [
        "https://example.com/pics/cat.jpg",
        "https://example.com/pics/cat.JPEG",
        "https://example.com/pics/cat.png",
        "https://example.com/pics/cat.Gif",
        "https://example.com/pics/cat.gifv",
        "https://example.com/pics/cat.webp",
        "https://i.redd.it/cat",
        "https://i.imgur.com/cat",
    ],
    ids=["jpg", "jpeg-upper", "png", "gif-mixed", "gifv", "webp", "i-redd-it", "i-imgur-com"],
)
def test_fr05_a_post_linking_a_picture_is_marked_picture_only(rss: Builder, link: str) -> None:
    """FR-05: a link to a picture file, or a page on i.redd.it or i.imgur.com, marks the post picture-only."""
    (item,) = normalize_source(SOURCE, rss("Example Blog", [entry(link=link)]))

    assert item.picture_only is True


def test_fr05_an_ordinary_entry_has_no_marks(rss: Builder) -> None:
    """FR-05: an ordinary entry is neither removed nor picture-only and has no other sources."""
    (item,) = normalize_source(SOURCE, rss("Example Blog", [entry()]))

    assert item.removed is False
    assert item.picture_only is False
    assert item.also_covered_by == ()


def test_fr05_a_title_that_only_mentions_removed_is_not_marked_removed(rss: Builder) -> None:
    """FR-05: only an exact "[removed]" or "[deleted]" marks a post; a longer title does not."""
    (item,) = normalize_source(SOURCE, rss("Example Blog", [entry(title="Why [removed] posts matter")]))

    assert item.removed is False
