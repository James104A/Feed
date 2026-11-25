"""A link's scheme is lower-cased when it is http or https, and nothing else about the link changes (SLICE-026)."""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import pytest

from feed_engine.config import Source
from feed_engine.normalize import normalize_source

SOURCE = Source(id="example-blog", url="https://example.com/feed.xml", topic="ai", paywalled=False)
PUBLISHED = datetime(2026, 11, 24, 11, 0, tzinfo=UTC)

Builder = Callable[[str, list[dict[str, object]]], bytes]


def entry(link: str, minutes: int = 0) -> dict[str, object]:
    return {
        "title": f"Story at {link.strip()}",
        "link": link,
        "published": PUBLISHED - timedelta(minutes=minutes),
        "description": "Teaser.",
    }


@pytest.mark.parametrize(
    ("written", "expected"),
    [
        ("HTTP://example.com/A", "http://example.com/A"),
        ("Https://example.com/b", "https://example.com/b"),
        (" HTTPS://example.com/c ", "https://example.com/c"),
    ],
)
def test_fr05_inv04_the_scheme_is_lower_cased_and_the_rest_of_the_link_is_kept(
    rss: Builder, written: str, expected: str
) -> None:
    """FR-05, INV-04: an http or https scheme in any letter case becomes lower case; host and path stay."""
    (item,) = normalize_source(SOURCE, rss("Example Blog", [entry(written)]))

    assert item.url == expected


def test_fr05_inv04_the_item_id_is_computed_from_the_lower_cased_link(rss: Builder) -> None:
    """FR-05, INV-04: the id is the first 16 hex characters of the sha256 of the lower-cased-scheme link."""
    (item,) = normalize_source(SOURCE, rss("Example Blog", [entry("HTTP://example.com/A")]))

    assert item.id == hashlib.sha256(b"http://example.com/A").hexdigest()[:16]


@pytest.mark.parametrize("link", ["MAILTO:reader@example.com", "FTP://example.com/x"])
def test_fr05_inv04_other_schemes_are_still_left_out(rss: Builder, link: str) -> None:
    """FR-05, INV-04: a mailto or ftp link, in any letter case, is not a web link and is left out."""
    assert normalize_source(SOURCE, rss("Example Blog", [entry(link)])) == []
