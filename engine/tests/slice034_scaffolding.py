"""Test scaffolding the SLICE-034 tests share: broken links, a page read that breaks, a refresh runner.

Every test runs the real `run_refresh` with the real `HttpFetcher` on an `httpx.MockTransport`, so nothing
reaches a network (ADR-0004). The feed is built with the `rss` and `fake_fetcher` fixtures and the shared
helpers in `shared_scaffolding.py`; only what does not exist there is here.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Iterator, Mapping
from dataclasses import replace
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import httpx
import pytest

from feed_engine.fetch import HttpFetcher
from feed_engine.refresh import Pictures, run_refresh
from feed_engine.state import LastRefresh, State, save_state
from shared_scaffolding import BLOG_CONFIG, NOW, state_validator

BROKEN_LINKS = [
    pytest.param("https://999.1.1.1/post", id="invalid-address"),
    pytest.param("https://example.com:abc/post", id="port-not-a-number"),
    pytest.param("https://\N{GRINNING FACE}.example/post", id="emoji-host-name"),
    pytest.param("https://example.com:" + "9" * 5000 + "/post", id="5000-digit-port"),
]
GOOD_LINK = "https://example.com/post/1"


class Broken(httpx.SyncByteStream):
    """An answer whose body breaks with `error` when it is read, in a way the page reader does not report."""

    def __init__(self, error: Exception) -> None:
        self._error = error

    def __iter__(self) -> Iterator[bytes]:
        raise self._error


class Pages:
    """A recording mock-transport handler: `answer(request)` replies; `requested` lists the URLs asked."""

    def __init__(self, answer: Callable[[httpx.Request], httpx.Response]) -> None:
        self._answer = answer
        self.requested: list[str] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requested.append(str(request.url))
        return self._answer(request)

    def fetcher(self) -> HttpFetcher:
        return HttpFetcher(httpx.Client(transport=httpx.MockTransport(self)))


def item_id(link: str) -> str:
    """The id the engine gives the item whose article link is `link`."""
    return hashlib.sha256(link.encode("utf-8")).hexdigest()[:16]


def one_post(link: str, minutes_ago: int = 180) -> dict[str, object]:
    """One entry for the `rss` builder: a post at `link`, published `minutes_ago` before the refresh."""
    return {
        "title": "A post",
        "link": link,
        "published": NOW - timedelta(minutes=minutes_ago),
        "description": "A short teaser.",
    }


def refresh(
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    entries: list[dict[str, object]],
    pages: Pages,
    state: State,
    *,
    now: datetime = NOW,
) -> dict[str, Any]:
    """Run `run_refresh` over one blog feed of `entries`, with pictures looked up through `pages`."""
    return run_refresh(
        BLOG_CONFIG,
        fake_fetcher({"example-blog": rss("Example Blog", entries)}),
        now,
        pictures=Pictures(pages.fetcher(), state, lambda: 1000.0),
    )


def assert_state_matches_contract(state: State, folder: Path) -> None:
    """Save `state` under `folder` and fail unless the written file is valid against the state contract.

    A refresh leaves `last_refresh` to the command that runs it, and the contract requires one, so the state
    is saved with a fixed one; what is checked is the kept lookups.
    """
    last = LastRefresh(
        at=NOW, model="none", items_judged=0, input_tokens=0, output_tokens=0, est_usd=0, ai="off"
    )
    path = folder / "items.json"
    save_state(replace(state, last_refresh=last), path)
    document = json.loads(path.read_text(encoding="utf-8"))
    assert not list(state_validator().iter_errors(document))
