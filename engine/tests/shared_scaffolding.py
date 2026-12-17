"""Test scaffolding shared by SLICE-015's tests and the state tests: one copy of each helper.

Everything here is offline (ADR-0004): pages come from a fake page fetcher and the contract is read from
the repository's `contracts/` folder.
"""

from __future__ import annotations

import hashlib
import json
import threading
from collections.abc import Mapping
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

from feed_engine.config import Config, Source, Topic
from feed_engine.state import Budget, Preview, State

CONTRACTS_DIR = Path(__file__).resolve().parents[2] / "contracts"
NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
ARTICLE = "https://example.com/article"
OWN = "https://i.redd.it/own.jpg"
FOUND = "https://example.com/preview.jpg"
EMPTY_PAGE = b"<html></html>"

SOURCE = Source(
    id="reddit-steelers",
    url="https://old.reddit.com/r/steelers/",
    topic="steelers",
    kind="reddit",
    subreddit="steelers",
)
TOPICS = (Topic(id="steelers", label="Steelers"),)
CONFIG = Config(window_hours=36, max_items=60, topics=TOPICS, sources=(SOURCE,))

BLOG = Source(id="example-blog", url="https://example.com/feed.xml", topic="ai")
BLOG_CONFIG = Config(window_hours=36, max_items=60, topics=(Topic(id="ai", label="AI"),), sources=(BLOG,))
BLOG_POST = "https://example.com/post/1"


def picture_entry(tags: str) -> dict[str, object]:
    """One feed entry for the `rss` and `atom` builders: a post with `tags` (picture markup) added."""
    return {
        "title": "A post",
        "link": BLOG_POST,
        "published": datetime(2026, 11, 24, 9, 0, tzinfo=UTC),
        "extra": tags,
    }


def enclosure(url: str, kind: str = "image/jpeg") -> str:
    return f'<enclosure url="{url}" type="{kind}" length="1000"/>'


def media_content(url: str, **attributes: str) -> str:
    extra = "".join(f' {name}="{value}"' for name, value in attributes.items())
    return f'<media:content url="{url}"{extra}/>'


def thumbnail(url: str) -> str:
    return f'<media:thumbnail url="{url}"/>'


def write_source_list(
    folder: Path,
    window_hours: str,
    max_items: str,
    source_share: str | None = None,
    *,
    reddit_share: str | None = None,
    source_max_items: str | None = None,
) -> Path:
    """Write `feeds.yaml` with one source and the given settings, exactly as written.

    `reddit_share` then `source_share`, when given, are written after `max_items` as those settings, in that
    order; `source_max_items`, when given, is the source's own max_items. When None the setting has none.
    """
    reddit = "" if reddit_share is None else f", reddit_share: {reddit_share}"
    share = "" if source_share is None else f", source_share: {source_share}"
    own_limit = "" if source_max_items is None else f", max_items: {source_max_items}"
    path = folder / "feeds.yaml"
    path.write_text(
        "\n".join(
            [
                f"settings: {{ window_hours: {window_hours}, max_items: {max_items}{reddit}{share} }}",
                "topics:",
                "  - id: ai",
                "    label: AI",
                "    sources:",
                f'      - {{ id: example-blog, url: "https://example.com/example-blog.xml"{own_limit} }}',
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def state_validator() -> Draft202012Validator:
    """A validator for the state file's contract, contracts/data/engine-state.schema.json."""
    schema = json.loads((CONTRACTS_DIR / "data" / "engine-state.schema.json").read_text(encoding="utf-8"))
    return Draft202012Validator(schema, format_checker=FormatChecker())


def blank_state(previews: dict[str, Preview] | None = None) -> State:
    """A state that has judged nothing, with the given kept previews."""
    return State(
        items={},
        budget=Budget(date=date(2026, 11, 24), items_scored=0, input_tokens=0, output_tokens=0, est_usd=0),
        last_refresh=None,
        previews=previews or {},
    )


def live_args(workspace: Path, now: datetime = NOW) -> list[str]:
    """A refresh with no `--sample-feeds`, so the command reaches its sources the live way."""
    return [
        "refresh",
        "--config",
        str(workspace / "feeds.yaml"),
        "--out",
        str(workspace / "out" / "feed.json"),
        "--now",
        now.isoformat(),
    ]


def written_feed(workspace: Path) -> dict[str, Any]:
    """The feed file the refresh command wrote under `workspace`."""
    feed: dict[str, Any] = json.loads((workspace / "out" / "feed.json").read_text(encoding="utf-8"))
    return feed


def post(own_picture: bool) -> bytes:
    """A Reddit feed with one link post to `ARTICLE`, with or without its own thumbnail picture."""
    thumbnail = f'<media:thumbnail url="{OWN}"/>' if own_picture else ""
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<feed xmlns="http://www.w3.org/2005/Atom" xmlns:media="http://search.yahoo.com/mrss/">'
        "<updated>2026-11-24T11:00:00+00:00</updated><id>/r/steelers/top/.rss</id>"
        "<title>top : steelers</title>"
        "<entry><id>t3_t1</id><title>Film room: how the line held up</title>"
        '<link href="https://www.reddit.com/r/steelers/comments/t1/film_room/"/>'
        f"{thumbnail}"
        "<updated>2026-11-24T09:00:00+00:00</updated><published>2026-11-24T09:00:00+00:00</published>"
        f'<content type="html">&lt;a href="{ARTICLE}"&gt;[link]&lt;/a&gt;</content></entry></feed>'
    ).encode()


def article(preview: str | None) -> bytes:
    """An article page, with an `og:image` of `preview` when given."""
    tag = f'<meta property="og:image" content="{preview}">' if preview else ""
    return f"<html><head><title>Film room</title>{tag}</head><body>text</body></html>".encode()


def entries(count: int) -> list[dict[str, object]]:
    """Feed entries whose titles share no words, so no two are read as one story."""

    def title(number: int) -> str:
        digest = hashlib.sha256(str(number).encode()).hexdigest()
        return " ".join(digest[start : start + 8] for start in range(0, 40, 8))

    return [
        {
            "title": title(number),
            "link": f"https://example.com/post/{number}",
            "published": NOW - timedelta(minutes=number),
            "description": "A short teaser.",
        }
        for number in range(1, count + 1)
    ]


class FakePages:
    """A page fetcher that never touches the network, with a fake clock.

    `pages` is the page every URL answers with, or a map from URL to its page (a URL not in it answers
    with an empty page). A page that is an exception is raised instead. Every fetch moves the fake clock
    by `seconds`; `clock()` reads it, and `calls` lists the pages asked for, in order.
    """

    def __init__(
        self,
        pages: bytes | Exception | Mapping[str, bytes | Exception] = EMPTY_PAGE,
        *,
        seconds: float = 0.0,
    ) -> None:
        self._pages = pages
        self._seconds = seconds
        self.calls: list[str] = []
        self.elapsed = 0.0

    def fetch_page(self, url: str) -> bytes:
        self.calls.append(url)
        self.elapsed += self._seconds
        page = self._pages.get(url, EMPTY_PAGE) if isinstance(self._pages, Mapping) else self._pages
        if isinstance(page, Exception):
            raise page
        return page

    def clock(self) -> float:
        return 1000.0 + self.elapsed


class HostileServer:
    """A fake clock that moves only when the refresh's own thread looks at it, and the case's switches.

    The test's own thread (the one that creates the server and runs the refresh) sees time move one server
    step per look at the clock, so a refresh's deadline is always first seen at the same moment. A step
    taken on any other thread (a page read the refresh has given up) is only counted as pending, so
    nothing it does after the refresh stops looking can move `seen`. `released` ends the case; `hurry`
    makes the steps that follow skip their real pause.
    """

    SECONDS_PER_STEP = 4.0
    REAL_PAUSE = 0.05

    def __init__(self) -> None:
        self.seen = 1000.0
        self.steps = 0
        self.hops = 0
        self.released = threading.Event()
        self.hurry = threading.Event()
        self._owner = threading.get_ident()
        self._pending = 0
        self._lock = threading.Lock()

    def __call__(self) -> float:
        """The clock: on the owning thread take one pending step first; on any thread return the time seen."""
        if threading.get_ident() == self._owner:
            with self._lock:
                if self._pending:
                    self._pending -= 1
                    self.seen += self.SECONDS_PER_STEP
        return self.seen

    def step(self) -> bool:
        """The server stays quiet for 4 seconds of the clock; True when the case is over."""
        with self._lock:
            self.steps += 1
            if threading.get_ident() == self._owner:
                self.seen += self.SECONDS_PER_STEP
            else:
                self._pending += 1
        return self.released.wait(0 if self.hurry.is_set() else self.REAL_PAUSE)
