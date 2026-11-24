"""Normalizing one source's bytes into feed items (FR-03, FR-04, FR-05, INV-03, INV-04)."""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from feed_engine.config import Source
from feed_engine.normalize import SourceUnreadable, normalize_source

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


def without(entry_spec: dict[str, object], key: str) -> dict[str, object]:
    return {name: value for name, value in entry_spec.items() if name != key}


@pytest.mark.parametrize("builder_name", ["rss", "atom"])
def test_fr03_each_format_gives_items_with_every_field(
    builder_name: str, request: pytest.FixtureRequest
) -> None:
    """FR-03: an RSS 2.0 feed and an Atom feed each give title, link, source, topic, time and teaser."""
    build: Builder = request.getfixturevalue(builder_name)
    data = build("Example Blog", [entry()])

    (item,) = normalize_source(SOURCE, data)

    assert item.title == "A story"
    assert item.url == "https://example.com/story"
    assert item.source_id == "example-blog"
    assert item.source_name == "Example Blog"
    assert item.topic == "ai"
    assert item.published_at == NOW - timedelta(hours=2)
    assert item.published_at.utcoffset() == timedelta(0)
    assert item.summary == "A short teaser."


def test_fr03_item_id_is_the_first_16_hex_characters_of_the_sha256_of_the_link(rss: Builder) -> None:
    """FR-03: the item id is a stable hash of the link."""
    (item,) = normalize_source(SOURCE, rss("Example Blog", [entry()]))

    assert item.id == hashlib.sha256(b"https://example.com/story").hexdigest()[:16]


def test_fr03_source_name_falls_back_to_the_source_id_without_a_feed_title(rss: Builder) -> None:
    """FR-03: with no feed title the source name is the source id."""
    (item,) = normalize_source(SOURCE, rss("", [entry()]))

    assert item.source_name == "example-blog"


def test_fr03_long_titles_and_source_names_are_cut_to_the_schema_bounds(rss: Builder) -> None:
    """FR-03: titles are cut to 300 characters and source names to 80."""
    data = rss("N" * 200, [entry(title="T" * 500)])

    (item,) = normalize_source(SOURCE, data)

    assert item.title == "T" * 300
    assert item.source_name == "N" * 80


def test_inv03_teaser_is_plain_text_of_at_most_600_characters(rss: Builder) -> None:
    """INV-03: markup and script are removed from a 2,000 character teaser and it is cut to 600."""
    teaser = (
        "<p>Hello <b>world</b> &amp; friends</p><script>alert('stolen')</script>"
        "<style>p { color: red }</style>" + "word " * 400
    )

    (item,) = normalize_source(SOURCE, rss("Example Blog", [entry(description=teaser)]))

    assert item.summary.startswith("Hello world & friends word word")
    assert "<" not in item.summary
    assert ">" not in item.summary
    assert "alert" not in item.summary
    assert "color" not in item.summary
    assert len(item.summary) <= 600


@pytest.mark.parametrize("builder_name", ["rss", "atom"])
def test_fr05_an_entry_with_no_title_is_left_out(builder_name: str, request: pytest.FixtureRequest) -> None:
    """FR-05: an entry with no title is left out; the others stay."""
    build: Builder = request.getfixturevalue(builder_name)
    data = build(
        "Example Blog",
        [without(entry(), "title"), entry(link="https://example.com/kept")],
    )

    items = normalize_source(SOURCE, data)

    assert [item.url for item in items] == ["https://example.com/kept"]


@pytest.mark.parametrize("builder_name", ["rss", "atom"])
@pytest.mark.parametrize(
    "link",
    ["mailto:editor@example.com", "ftp://example.com/story", "/relative/story", "javascript:alert(1)"],
)
def test_inv04_an_entry_whose_link_is_not_http_or_https_is_left_out(
    builder_name: str, link: str, request: pytest.FixtureRequest
) -> None:
    """INV-04: only http:// and https:// links make an item."""
    build: Builder = request.getfixturevalue(builder_name)
    data = build("Example Blog", [entry(link=link), entry(link="http://example.com/plain")])

    items = normalize_source(SOURCE, data)

    assert [item.url for item in items] == ["http://example.com/plain"]


def test_fr05_an_entry_with_no_link_is_left_out(rss: Builder) -> None:
    """FR-05: an entry with no web link is left out."""
    data = rss("Example Blog", [without(entry(), "link")])

    assert normalize_source(SOURCE, data) == []


@pytest.mark.parametrize("builder_name", ["rss", "atom"])
def test_fr03_an_entry_with_no_publish_time_is_left_out(
    builder_name: str, request: pytest.FixtureRequest
) -> None:
    """FR-03: an entry that cannot be placed in time is left out."""
    build: Builder = request.getfixturevalue(builder_name)
    data = build("Example Blog", [without(entry(), "published")])

    assert normalize_source(SOURCE, data) == []


def test_fr04_a_body_that_is_the_path_of_a_local_file_is_not_read_as_that_file(
    rss: Builder, tmp_path: Path
) -> None:
    """FR-04: feed bytes never select a local file to open; such a body is an unreadable source.

    (The revision task for this test cites INV-05; the spec defines no such ID, so FR-04 is the
    requirement this test proves.)
    """
    local_feed = tmp_path / "local-feed.xml"
    local_feed.write_bytes(rss("Local File", [entry()]))

    with pytest.raises(SourceUnreadable):
        normalize_source(SOURCE, str(local_feed).encode("utf-8"))


@pytest.mark.parametrize(
    "data",
    [b"this is not a feed at all", b"<html><body><p>Not a feed</p></body></html>", b""],
    ids=["plain-text", "html-page", "empty"],
)
def test_fr04_bytes_that_are_not_a_feed_raise_source_unreadable(data: bytes) -> None:
    """FR-04: unreadable bytes raise SourceUnreadable with a one-line reason."""
    with pytest.raises(SourceUnreadable) as error:
        normalize_source(SOURCE, data)

    assert str(error.value)
    assert "\n" not in str(error.value)
    assert len(str(error.value)) <= 300
