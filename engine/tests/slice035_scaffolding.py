"""Test scaffolding the SLICE-035 tests share: a good source beside a broken one, every `httpx` error kind.

Every test runs the real `run_refresh` with the real `HttpFetcher` on an `httpx.MockTransport`, so nothing
reaches a network (ADR-0004). The feed is built with the `rss` fixture and the shared helpers in
`shared_scaffolding.py` and `slice034_scaffolding.py`; only what does not exist there is here.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, cast

import httpx

from feed_engine.config import Source
from feed_engine.fetch import HttpFetcher
from feed_engine.refresh import run_refresh
from shared_scaffolding import BLOG_CONFIG, NOW
from slice034_scaffolding import one_post

GOOD_BLOG = Source(id="good-blog", url="https://good.example/feed.xml", topic="ai")
GOOD_POST = "https://good.example/post/1"
GOOD_TITLE = "Quarterly widget shipments climb"
ERROR_TEXT = "text of the error that no reason may hold"


class FutureError(Exception):
    """Stands for an error kind a later `httpx` adds: it says it comes from the `httpx` package."""

    __module__ = "httpx"


def web_reader_error_kinds(outside_failed_fetch: bool) -> list[type[Exception]]:
    """Every exception class `httpx` exports, read at run time so a kind an upgrade adds is tested too.

    With `outside_failed_fetch`, only the kinds that are not under `httpx.HTTPError`, which the source
    read does not report as a failed fetch.
    """
    kinds = [
        value
        for value in vars(httpx).values()
        if isinstance(value, type) and issubclass(value, Exception)
        if not (outside_failed_fetch and issubclass(value, httpx.HTTPError))
    ]
    return sorted(kinds, key=lambda kind: kind.__name__)


def later_kinds(outside_failed_fetch: bool) -> list[type[Exception]]:
    """Stand for kinds a later version adds on top of today's: one subclass of each `web_reader_error_kinds`.

    Each is defined here, outside the `httpx` package, as a kind derived from one of its kinds may be
    (`LaterStreamError` from `httpx.StreamError`), so only its base class says it is the web reader's.
    """
    return [
        cast(type[Exception], type(f"Later{kind.__name__}", (kind,), {"__module__": __name__}))
        for kind in web_reader_error_kinds(outside_failed_fetch)
    ]


def an_error(kind: type[Exception]) -> Exception:
    """Build one instance of `kind` (an `httpx` error class), with `ERROR_TEXT` where it takes a message."""
    request = httpx.Request("GET", "https://example.com/feed.xml")
    if issubclass(kind, httpx.HTTPStatusError):
        return kind(ERROR_TEXT, request=request, response=httpx.Response(500, request=request))
    if issubclass(kind, httpx.RequestError):
        return kind(ERROR_TEXT, request=request)
    try:
        return kind()
    except TypeError:
        return kind(ERROR_TEXT)


def refresh_sources(
    rss: Callable[..., bytes],
    broken: Source,
    answer: Callable[[httpx.Request], httpx.Response],
) -> dict[str, Any]:
    """Run `run_refresh` over `broken` and "good-blog", both read by an `HttpFetcher` on a mock transport.

    "good-blog" answers one readable item; every other request is answered by `answer`.
    """
    good_feed = rss("Good Blog", [{**one_post(GOOD_POST), "title": GOOD_TITLE}])

    def serve(request: httpx.Request) -> httpx.Response:
        if str(request.url) == GOOD_BLOG.url:
            return httpx.Response(200, content=good_feed)
        return answer(request)

    fetcher = HttpFetcher(httpx.Client(transport=httpx.MockTransport(serve)))
    return run_refresh(BLOG_CONFIG.model_copy(update={"sources": (broken, GOOD_BLOG)}), fetcher, NOW)


def failing(feed: dict[str, Any]) -> dict[str, str]:
    """The feed's failing sources, as a map from source id to the reason shown."""
    return {entry["id"]: entry["error"] for entry in feed["status"]["sources_failing"]}
