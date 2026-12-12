"""Reddit posts as feed items: the official API listing and the public Atom feed (ADR-0008).

Every field is untrusted text (ADR-0006): titles and bodies become plain text with a cap, only http(s)
links are kept, and every reddit.com link is rewritten to old.reddit.com so no link opens the Reddit app.
"""

from __future__ import annotations

import base64
import hashlib
import html
import io
import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from html.parser import HTMLParser
from typing import Any
from urllib.parse import quote, urlsplit, urlunsplit

import feedparser
import httpx

from feed_engine.config import Source
from feed_engine.fetch import FetchError, read_feed, read_url
from feed_engine.normalize import (
    _REMOVED_MARKS,
    MAX_TITLE_CHARS,
    Item,
    SourceUnreadable,
    _is_picture,
    _is_web_link,
    _lower_case_scheme,
    _published_at,
    clean_picture_link,
)
from feed_engine.text import MAX_TEASER_CHARS, one_line, to_plain_text

MAX_REASON_CHARS = 300
FAILURE_PREFIX = "Reddit refused or could not be reached: "
AUTH_URL = "https://www.reddit.com/api/v1/access_token"

MAX_BODY_CHARS = 4000
MAX_COUNT = 999_999_999
OLD_REDDIT = "old.reddit.com"
# The same top-of-day public feed on old Reddit, read once when the main site's read fails (FR-09).
OLD_REDDIT_FEED = "https://old.reddit.com/r/{subreddit}/top/.rss?t=day"
_REDDIT_HOSTS = frozenset({"reddit.com", "www.reddit.com", "new.reddit.com", "m.reddit.com", "np.reddit.com"})
_LINK_ANCHOR_TEXT = "[link]"
_MARKDOWN_CLASS = ("class", "md")


def _clean_link(link: str) -> str | None:
    """Return `link` when it is an http(s) link, with any reddit.com host rewritten to old.reddit.com."""
    link = _lower_case_scheme(link.strip())
    try:
        if not _is_web_link(link):
            return None
        parts = urlsplit(link)
    except ValueError:
        return None
    if (parts.hostname or "").lower() in _REDDIT_HOSTS:
        return urlunsplit(("https", OLD_REDDIT, parts.path, parts.query, parts.fragment))
    return link


def _count(value: object) -> int | None:
    """Return `value` when it is a whole number of a sensible size, else None (unknown)."""
    if isinstance(value, int) and not isinstance(value, bool) and abs(value) <= MAX_COUNT:
        return value
    return None


def _item_id(url: str) -> str:
    return hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]


def _make_item(
    source: Source,
    *,
    title: str,
    url: str,
    published_at: datetime,
    body: str | None,
    thread_url: str | None,
    image: str | None,
    score: int | None,
    comments: int | None,
    removed: bool,
) -> Item:
    return Item(
        id=_item_id(url),
        title=title,
        url=url,
        source_id=source.id,
        source_name=f"r/{source.subreddit}" if source.subreddit else source.id,
        topic=source.topic,
        published_at=published_at,
        summary=body[:MAX_TEASER_CHARS].rstrip() if body else "",
        score=score,
        comments=comments,
        removed=removed or title.lower() in _REMOVED_MARKS or (body or "").lower() in _REMOVED_MARKS,
        picture_only=_is_picture(url),
        kind="text" if thread_url else "link",
        body=body,
        image=image,
        thread_url=thread_url,
    )


def _preview_image(data: dict[str, Any]) -> str | None:
    try:
        found = data["preview"]["images"][0]["source"]["url"]
    except (KeyError, IndexError, TypeError):
        return None
    return _clean_image(found) if isinstance(found, str) else None


def _clean_image(link: str) -> str | None:
    return clean_picture_link(html.unescape(link))


def _listing_body(data: dict[str, Any]) -> str | None:
    markup = data.get("selftext_html")
    if isinstance(markup, str) and markup:
        text = to_plain_text(html.unescape(markup), MAX_BODY_CHARS)
    else:
        selftext = data.get("selftext")
        text = to_plain_text(html.escape(selftext), MAX_BODY_CHARS) if isinstance(selftext, str) else ""
    return text or None


def _listing_item(source: Source, data: dict[str, Any]) -> Item | None:
    title = to_plain_text(str(data.get("title") or ""), MAX_TITLE_CHARS)
    permalink = data.get("permalink")
    created = data.get("created_utc")
    if not title or not isinstance(permalink, str) or not permalink.startswith("/"):
        return None
    if not isinstance(created, int | float) or isinstance(created, bool):
        return None
    try:
        published_at = datetime.fromtimestamp(created, UTC)
    except (OverflowError, OSError, ValueError):
        return None
    thread = _clean_link(f"https://{OLD_REDDIT}{permalink}")
    is_text = data.get("is_self") is True
    destination = data.get("url_overridden_by_dest") or data.get("url")
    url = thread if is_text else _clean_link(destination) if isinstance(destination, str) else None
    if url is None:
        return None
    return _make_item(
        source,
        title=title,
        url=url,
        published_at=published_at,
        body=_listing_body(data) if is_text else None,
        thread_url=thread if is_text else None,
        image=_preview_image(data),
        score=_count(data.get("score")),
        comments=_count(data.get("num_comments")),
        removed=bool(data.get("removed_by_category")),
    )


def parse_listing(source: Source, data: bytes) -> list[Item]:
    """Return the posts of a top-of-day API listing, in listing order.

    Children that are not posts, and posts with no title, thread, time or http(s) link, are left out.
    Raises `SourceUnreadable` when `data` is not a Listing.
    """
    try:
        document = json.loads(data)
        children = document["data"]["children"]
        if document["kind"] != "Listing" or not isinstance(children, list):
            raise TypeError
    except (ValueError, KeyError, TypeError) as error:
        raise SourceUnreadable("Reddit did not return a readable listing") from error
    posts = (
        child["data"]
        for child in children
        if isinstance(child, dict) and child.get("kind") == "t3" and isinstance(child.get("data"), dict)
    )
    items = (_listing_item(source, post) for post in posts)
    return [item for item in items if item is not None]


class _EntryContent(HTMLParser):
    """Reads an Atom entry's HTML: the post text inside `<div class="md">` and the `[link]` anchor."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.link: str | None = None
        self.text: list[str] = []
        self._text_depth = 0
        self._href: str | None = None
        self._anchor: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self._text_depth:
            self._text_depth += tag == "div"
            self.text.append(f"<{tag}>")
        elif tag == "div" and _MARKDOWN_CLASS in attrs:
            self._text_depth = 1
        elif tag == "a":
            self._href = dict(attrs).get("href")
            self._anchor = []

    def handle_endtag(self, tag: str) -> None:
        if self._text_depth:
            self._text_depth -= tag == "div"
            if self._text_depth:
                self.text.append(f"</{tag}>")
        elif tag == "a" and self._href is not None:
            if self.link is None and "".join(self._anchor).strip() == _LINK_ANCHOR_TEXT:
                self.link = self._href
            self._href = None

    def handle_data(self, data: str) -> None:
        if self._text_depth:
            self.text.append(html.escape(data))
        elif self._href is not None:
            self._anchor.append(data)


def _entry_content(entry: Any) -> _EntryContent:
    contents = entry.get("content")
    markup = contents[0].get("value", "") if contents else entry.get("summary", "")
    reader = _EntryContent()
    reader.feed(markup or "")
    reader.close()
    return reader


def _thumbnail(entry: Any) -> str | None:
    thumbnails = entry.get("media_thumbnail")
    link = thumbnails[0].get("url") if thumbnails else None
    return _clean_image(link) if isinstance(link, str) else None


def _entry_item(source: Source, entry: Any) -> Item | None:
    title = to_plain_text(entry.get("title") or "", MAX_TITLE_CHARS)
    thread = _clean_link(entry.get("link") or "")
    published_at = _published_at(entry)
    if not title or thread is None or published_at is None:
        return None
    content = _entry_content(entry)
    url = thread if content.link is None else _clean_link(content.link)
    if url is None:
        return None
    is_text = url == thread
    body = to_plain_text("".join(content.text), MAX_BODY_CHARS) if is_text else ""
    return _make_item(
        source,
        title=title,
        url=url,
        published_at=published_at,
        body=body or None,
        thread_url=thread if is_text else None,
        image=_thumbnail(entry),
        score=None,
        comments=None,
        removed=False,
    )


def parse_feed(source: Source, data: bytes) -> list[Item]:
    """Return the posts of a subreddit's public Atom feed, in feed order.

    Entries with no title, thread link or publish time, or whose `[link]` is not an http(s) link, are
    left out. Raises `SourceUnreadable` when `data` is not a readable feed.
    """
    # A stream, never the bytes themselves: feedparser opens a bytes argument as a local file path first.
    parsed = feedparser.parse(io.BytesIO(data))
    if not parsed.get("version"):
        raise SourceUnreadable("Reddit did not return a readable feed")
    items = (_entry_item(source, entry) for entry in parsed.entries)
    return [item for item in items if item is not None]


@dataclass(frozen=True)
class RedditCredentials:
    """The reader's own Reddit app keys; the secret never shows in `repr`."""

    client_id: str
    client_secret: str = field(repr=False)


def credentials_from_env(env: Mapping[str, str]) -> RedditCredentials | None:
    """Return the keys when `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET` are both present and not blank."""
    client_id = env.get("REDDIT_CLIENT_ID", "").strip()
    client_secret = env.get("REDDIT_CLIENT_SECRET", "").strip()
    return RedditCredentials(client_id, client_secret) if client_id and client_secret else None


class RedditReader:
    """Reads a subreddit's top posts of the day: the official API with keys, else the public feed.

    The token, or its refusal, is remembered for the reader's life, so a refresh asks for it at most once.
    When the API refuses or cannot be reached, the public feed is read before giving up.
    """

    def __init__(self, credentials: RedditCredentials | None, client: httpx.Client | None = None) -> None:
        self._credentials = credentials
        self._client = client if client is not None else httpx.Client()
        self._token: str | None = None
        self._token_asked = False

    def _access_token(self) -> str | None:
        if self._credentials is None or self._token_asked:
            return self._token
        self._token_asked = True
        keys = f"{self._credentials.client_id}:{self._credentials.client_secret}".encode()
        try:
            answer = json.loads(
                read_url(
                    self._client,
                    "POST",
                    AUTH_URL,
                    headers={"Authorization": f"Basic {base64.b64encode(keys).decode()}"},
                    data={"grant_type": "client_credentials"},
                )
            )
            token = answer["access_token"]
        except (FetchError, ValueError, KeyError, TypeError):
            return None
        if isinstance(token, str) and token:
            self._token = token
        return self._token

    def posts(self, source: Source) -> list[Item]:
        """Return the subreddit's posts, or raise `FetchError` when every way in is refused."""
        subreddit = quote(source.subreddit or "", safe="")
        token = self._access_token()
        if token is not None:
            listing = f"https://oauth.reddit.com/r/{subreddit}/top?t=day"
            try:
                return parse_listing(
                    source,
                    read_url(self._client, "GET", listing, headers={"Authorization": f"bearer {token}"}),
                )
            except (FetchError, SourceUnreadable):
                pass
        try:
            return parse_feed(
                source, read_feed(self._client, f"https://www.reddit.com/r/{subreddit}/top/.rss?t=day")
            )
        except (FetchError, SourceUnreadable):
            pass
        # FR-09, INV-04: once more from old Reddit, asked the same way; its reason is the one shown (FR-11).
        try:
            return parse_feed(source, read_feed(self._client, OLD_REDDIT_FEED.format(subreddit=subreddit)))
        except (FetchError, SourceUnreadable) as error:
            raise FetchError(one_line(f"{FAILURE_PREFIX}{error}")[:MAX_REASON_CHARS]) from error
