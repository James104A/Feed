"""Preview pictures: find an article's `og:image` and look it up once for each item that has no picture.

The page text is untrusted (ADR-0006). Every lookup is bounded: a page is read only to its first 512 KB
(by the fetcher), at most 60 pages are looked up in a refresh, no lookup starts once 60 seconds have
passed, and a picture link is used only as an absolute http(s) link of at most 2048 characters.
"""

from __future__ import annotations

import contextlib
import datetime as dt
from collections.abc import Callable, Iterable
from dataclasses import replace
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

from feed_engine.fetch import MAX_PAGE_BYTES, FetchError, PageFetcher
from feed_engine.normalize import MAX_PICTURE_CHARS, Item, clean_picture_link
from feed_engine.sources.x import X_LINK_START
from feed_engine.state import KEEP_HOURS, ItemId, Preview, State

MAX_PREVIEW_LOOKUPS = 60
MAX_LOOKUP_SECONDS = 60
MAX_PREVIEW_URL_CHARS = MAX_PICTURE_CHARS
_OG_IMAGE = "og:image"


class _Found(Exception):
    """Raised inside the parser to stop reading once the first `og:image` tag has been seen."""


class _OgImageParser(HTMLParser):
    """Remembers the `content` of the first `<meta>` whose `property` or `name` is `og:image`."""

    def __init__(self) -> None:
        super().__init__()
        self.content: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "meta":
            return
        values = {name: (value or "") for name, value in attrs}
        if _OG_IMAGE in (values.get("property", "").strip().lower(), values.get("name", "").strip().lower()):
            self.content = values.get("content")
            raise _Found


def find_preview(page: bytes, page_url: str) -> str | None:
    """Return the page's first `og:image` as an absolute http(s) link, or None when it has no usable one.

    Only the first 512 KB of `page` is read. The link is stripped, resolved against `page_url` and kept
    only when it has an http or https scheme, a host and at most 2048 characters.
    """
    parser = _OgImageParser()
    with contextlib.suppress(_Found):
        parser.feed(page[:MAX_PAGE_BYTES].decode("utf-8", errors="replace"))
    content = (parser.content or "").strip()
    if not content or len(content) > MAX_PREVIEW_URL_CHARS:
        return None
    try:
        own = urlsplit(content)
        if own.scheme and not own.hostname:
            return None  # "https:///a.jpg" must not borrow the page's host
        link = urljoin(page_url, content)
        return clean_picture_link(link)
    except ValueError:
        return None


def _look_up(item: Item, pages: PageFetcher, now: dt.datetime) -> Preview:
    """Ask for the item's article once; a page that cannot be fetched is kept as no picture."""
    try:
        return Preview(looked_up_at=now, image=find_preview(pages.fetch_page(item.url), item.url))
    except FetchError:
        return Preview(looked_up_at=now, image=None)


def look_up_previews(
    items: Iterable[Item],
    state: State,
    pages: PageFetcher,
    now: dt.datetime,
    clock: Callable[[], float],
) -> list[Item]:
    """Return `items` with each preview picture set as its `image`, looking up the ones not yet looked up.

    An item that has an image, or is already in `state.previews`, is never looked up; a kept picture is
    shown again. Every other item is looked up once, in order, and the result (a picture or None) is
    recorded in `state.previews`. At most 60 are looked up, and none starts once 60 seconds have passed
    on `clock`; the items not tried are left unrecorded for the next refresh.
    """
    started = clock()
    looked_up = 0
    shown: list[Item] = []
    for item in items:
        # An X post's page is never asked for: X turns such reads away.
        if item.image is None and not item.url.startswith(X_LINK_START):
            kept = state.previews.get(item.id)
            if kept is None and looked_up < MAX_PREVIEW_LOOKUPS and clock() - started < MAX_LOOKUP_SECONDS:
                kept = _look_up(item, pages, now)
                state.previews[item.id] = kept
                looked_up += 1
            if kept is not None and kept.image is not None:
                item = replace(item, image=kept.image)
        shown.append(item)
    return shown


def prune_previews(
    previews: dict[ItemId, Preview],
    eligible: Iterable[Item],
    now: dt.datetime,
    window_hours: float = KEEP_HOURS,
) -> dict[ItemId, Preview]:
    """Return `previews` without the entries whose item can no longer be in the feed.

    An item was published before its lookup, so once a lookup is older than the feed's window the item
    is out of the window too. An entry is therefore kept while it is less than 72 hours old or less than
    `window_hours` old, whichever is longer, even in a refresh where its source failed and its item is
    not eligible; an older entry is kept only while its item is still eligible.
    """
    oldest = now - dt.timedelta(hours=max(KEEP_HOURS, window_hours))
    still_eligible = {item.id for item in eligible}
    return {
        item_id: preview
        for item_id, preview in previews.items()
        if preview.looked_up_at >= oldest or item_id in still_eligible
    }
