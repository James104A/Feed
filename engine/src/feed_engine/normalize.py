"""Turn one source's feed bytes (RSS or Atom) into feed items."""

from __future__ import annotations

import hashlib
import io
import re
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import UTC, datetime
from time import struct_time
from typing import Any
from urllib.parse import urlsplit

import feedparser

from feed_engine.config import Source
from feed_engine.text import to_plain_text

MAX_TITLE_CHARS = 300
MAX_SOURCE_NAME_CHARS = 80
MAX_PICTURE_CHARS = 2048
_WEB_SCHEME = re.compile(r"(https?)://", re.IGNORECASE)
# At most 9 digits, and none after them: a longer number is unknown, never a crash or a clipped value.
_POINTS = re.compile(r"\bPoints:\s*(\d{1,9})(?!\d)")
_COMMENTS = re.compile(r"#\s*Comments:\s*(\d{1,9})(?!\d)")
_REMOVED_MARKS = frozenset({"[removed]", "[deleted]"})
_PICTURE_SUFFIXES = (".jpg", ".jpeg", ".png", ".gif", ".gifv", ".webp")
_PICTURE_HOSTS = frozenset({"i.redd.it", "i.imgur.com"})


class SourceUnreadable(Exception):
    """The bytes are not a readable RSS or Atom feed; the message is a one-line reason."""


@dataclass(frozen=True)
class Item:
    id: str
    title: str
    url: str
    source_id: str
    source_name: str
    topic: str
    published_at: datetime
    summary: str
    score: int | None = None
    comments: int | None = None
    removed: bool = False
    picture_only: bool = False
    also_covered_by: tuple[str, ...] = ()
    kind: str = "link"
    body: str | None = None
    image: str | None = None
    thread_url: str | None = None


def _number_after(pattern: re.Pattern[str], text: str) -> int | None:
    found = pattern.search(text)
    return int(found.group(1)) if found else None


def _is_picture(link: str) -> bool:
    parts = urlsplit(link)
    return parts.path.lower().endswith(_PICTURE_SUFFIXES) or (parts.hostname or "").lower() in _PICTURE_HOSTS


def _lower_case_scheme(link: str) -> str:
    """Write an "http://" or "https://" start in lower case; the rest of the link stays as written."""
    scheme = _WEB_SCHEME.match(link)
    if scheme is None:
        return link
    return scheme.group(1).lower() + link[scheme.end(1) :]


def _is_web_link(link: str) -> bool:
    parts = urlsplit(link)
    return parts.scheme in ("http", "https") and bool(parts.netloc)


def clean_picture_link(link: str) -> str | None:
    """Return `link` stripped when it is a picture link the engine may publish, else None.

    The one rule for every picture link, from a feed or from an article page: an absolute http(s) link
    with a host and at most 2048 characters (ADR-0006).
    """
    link = link.strip()
    try:
        parts = urlsplit(link)
        usable = len(link) <= MAX_PICTURE_CHARS and parts.scheme in ("http", "https") and bool(parts.hostname)
    except ValueError:
        return None
    return link if usable else None


def _picture_links(entry: Any) -> Iterator[Any]:
    """The picture links an entry names, in order: image enclosures, image media:content, media:thumbnail."""
    for enclosure in entry.get("enclosures") or []:
        if str(enclosure.get("type") or "").lower().startswith("image/"):
            yield enclosure.get("href")
    for media in entry.get("media_content") or []:
        if str(media.get("type") or "").lower().startswith("image/") or media.get("medium") == "image":
            yield media.get("url")
    for thumbnail in entry.get("media_thumbnail") or []:
        yield thumbnail.get("url")


def _entry_picture(entry: Any) -> str | None:
    """The entry's own picture: the first usable link of its enclosure, media:content or media:thumbnail."""
    for link in _picture_links(entry):
        cleaned = clean_picture_link(link) if isinstance(link, str) else None
        if cleaned is not None:
            return cleaned
    return None


def _published_at(entry: Any) -> datetime | None:
    stamp: struct_time | None = entry.get("published_parsed") or entry.get("updated_parsed")
    if stamp is None:
        return None
    return datetime(*stamp[:6], tzinfo=UTC)


def item_id(link: str) -> str:
    """The feed item id of the item whose link is `link`."""
    return hashlib.sha256(link.encode("utf-8")).hexdigest()[:16]


def _item(source: Source, source_name: str, entry: Any) -> Item | None:
    title = to_plain_text(entry.get("title") or "", MAX_TITLE_CHARS)
    link = _lower_case_scheme((entry.get("link") or "").strip())
    published_at = _published_at(entry)
    if not title or not _is_web_link(link) or published_at is None:
        return None
    raw_summary = entry.get("summary") or ""
    whole_text = to_plain_text(raw_summary, len(raw_summary))
    return Item(
        id=item_id(link),
        title=title,
        url=link,
        source_id=source.id,
        source_name=source_name,
        topic=source.topic,
        published_at=published_at,
        summary=to_plain_text(raw_summary),
        score=_number_after(_POINTS, whole_text),
        comments=_number_after(_COMMENTS, whole_text),
        removed=title.lower() in _REMOVED_MARKS or whole_text.lower() in _REMOVED_MARKS,
        picture_only=_is_picture(link),
        image=_entry_picture(entry),
    )


def normalize_source(source: Source, data: bytes) -> list[Item]:
    """Return the items of `source`'s feed `data`, in feed order.

    Entries with no title, no http(s) link or no publish time are left out. Raises `SourceUnreadable`
    when `data` is not a readable RSS or Atom feed.
    """
    # A stream, never the bytes themselves: feedparser opens a bytes argument as a local file path first.
    parsed = feedparser.parse(io.BytesIO(data))
    if not parsed.get("version"):
        raise SourceUnreadable("The source did not return a readable RSS or Atom feed")
    source_name = to_plain_text(parsed.feed.get("title") or "", MAX_SOURCE_NAME_CHARS) or source.id
    items = (_item(source, source_name, entry) for entry in parsed.entries)
    return [item for item in items if item is not None]
