"""An RSS or Atom entry's own picture is the item's image (SLICE-015, R1, FR-01, INV-01).

The picture is read from the standard tags, an enclosure of an image type, `media:content` or
`media:thumbnail`, and bounded like every value from outside: an http(s) link with a host and at most
2048 characters (ADR-0006).
"""

from __future__ import annotations

import pytest

from feed_engine.config import Source
from feed_engine.normalize import normalize_source

BLOG = Source(id="example-blog", url="https://example.com/feed.xml", topic="ai")
PICTURE = "https://example.com/a.jpg"
OTHER = "https://example.com/b.jpg"
LONGEST = "https://example.com/" + "a" * (2048 - len("https://example.com/"))


def rss_entry(tags: str) -> bytes:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel>'
        "<title>Example Blog</title><link>https://example.com/</link><description>Sample</description>"
        "<item><title>A post</title><link>https://example.com/post/1</link>"
        f"<pubDate>Tue, 24 Nov 2026 09:00:00 GMT</pubDate>{tags}</item></channel></rss>"
    ).encode()


def atom_entry(tags: str) -> bytes:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<feed xmlns="http://www.w3.org/2005/Atom" xmlns:media="http://search.yahoo.com/mrss/">'
        "<title>Example Blog</title><id>urn:test:feed</id><updated>2026-11-24T10:00:00Z</updated>"
        "<entry><id>urn:test:1</id><title>A post</title>"
        '<link href="https://example.com/post/1"/>'
        f"<updated>2026-11-24T09:00:00Z</updated>{tags}</entry></feed>"
    ).encode()


def enclosure(url: str, kind: str = "image/jpeg") -> str:
    return f'<enclosure url="{url}" type="{kind}" length="1000"/>'


def content(url: str, **attributes: str) -> str:
    extra = "".join(f' {name}="{value}"' for name, value in attributes.items())
    return f'<media:content url="{url}"{extra}/>'


def thumbnail(url: str) -> str:
    return f'<media:thumbnail url="{url}"/>'


USED = [
    pytest.param(enclosure(PICTURE), PICTURE, id="enclosure-of-an-image-type"),
    pytest.param(content(PICTURE, type="image/png"), PICTURE, id="media-content-of-an-image-type"),
    pytest.param(content(PICTURE, medium="image"), PICTURE, id="media-content-of-the-image-medium"),
    pytest.param(thumbnail(PICTURE), PICTURE, id="media-thumbnail"),
    pytest.param(
        enclosure(PICTURE) + content(OTHER, medium="image") + thumbnail(OTHER), PICTURE, id="enclosure-first"
    ),
    pytest.param(
        content(PICTURE, medium="image") + thumbnail(OTHER), PICTURE, id="media-content-before-thumbnail"
    ),
    pytest.param(
        enclosure(OTHER, "audio/mpeg") + thumbnail(PICTURE), PICTURE, id="skips-a-non-image-enclosure"
    ),
    pytest.param(enclosure("javascript:alert(1)") + thumbnail(PICTURE), PICTURE, id="skips-an-unusable-link"),
    pytest.param(thumbnail(LONGEST), LONGEST, id="exactly-2048-characters"),
]

UNUSED = [
    pytest.param("", id="no-picture-tag"),
    pytest.param(enclosure(PICTURE, "audio/mpeg"), id="enclosure-of-audio"),
    pytest.param(content(PICTURE, type="video/mp4"), id="media-content-of-video"),
    pytest.param(content(PICTURE, medium="video"), id="media-content-of-the-video-medium"),
    pytest.param(thumbnail("javascript:alert(1)"), id="javascript-scheme"),
    pytest.param(thumbnail("data:image/png;base64,AAAA"), id="data-scheme"),
    pytest.param(thumbnail("ftp://example.com/a.jpg"), id="ftp-scheme"),
    pytest.param(thumbnail("https:///a.jpg"), id="no-host"),
    pytest.param(thumbnail(LONGEST + "b"), id="over-2048-characters"),
    pytest.param(thumbnail("https://example.com/" + "a" * 5000), id="far-over-2048-characters"),
    pytest.param(thumbnail(""), id="empty-link"),
]


@pytest.mark.parametrize(("tags", "expected"), USED)
def test_r1_an_rss_entry_with_a_picture_tag_gets_it_as_its_image(tags: str, expected: str) -> None:
    """R1, FR-01: the entry's enclosure, media:content or media:thumbnail is the item's image."""
    (item,) = normalize_source(BLOG, rss_entry(tags))

    assert item.image == expected


@pytest.mark.parametrize(("tags", "expected"), USED)
def test_r1_an_atom_entry_with_a_picture_tag_gets_it_as_its_image(tags: str, expected: str) -> None:
    """R1, FR-01: the same tags are read from an Atom entry, where an enclosure is a rel=enclosure link."""
    atom_tags = tags.replace("<enclosure url=", '<link rel="enclosure" href=')
    (item,) = normalize_source(BLOG, atom_entry(atom_tags))

    assert item.image == expected


@pytest.mark.parametrize("tags", UNUSED)
def test_inv01_a_picture_that_is_not_usable_leaves_the_item_without_an_image(tags: str) -> None:
    """INV-01: a non-image tag, another scheme, no host or a link over 2048 characters is no picture."""
    (item,) = normalize_source(BLOG, rss_entry(tags))

    assert item.image is None
