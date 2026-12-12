"""Test scaffolding the SLICE-036 tests share: the reader identity, the feed formats and stand-in hosts.

Every test runs the real `HttpFetcher`, `LinkFetcher` or `RedditReader` on an `httpx.MockTransport`, so
nothing reaches a network or Reddit (ADR-0004, SLICE-012/INV-01). A good source beside a broken one and the
failing-source map come from `slice035_scaffolding.py`, and the refresh command's arguments and written
feed from `shared_scaffolding.py`; only what does not exist there is here.
"""

from __future__ import annotations

from collections.abc import Callable

import httpx

import feed_engine

READER_IDENTITY = (
    "Mozilla/5.0 (compatible; feed-engine/"
    + feed_engine.__version__
    + "; +https://github.com/James104A/Feed)"
)
FEED_FORMATS: tuple[str, ...] = ("application/rss+xml", "application/atom+xml", "application/xml")

PERSON_CHECK_PAGE = (
    b"<!DOCTYPE html><html><head><title>Just a moment...</title></head>"
    b"<body><h1>Checking that you are a person</h1>"
    b"<p>Please confirm you are a person to continue to this site.</p>"
    b'<form action="/verify" method="post"><button type="submit">I am a person</button></form>'
    b"</body></html>"
)


def carries_identity(request: httpx.Request) -> bool:
    """True when the request's User-Agent is exactly the reader identity."""
    return request.headers.get("user-agent") == READER_IDENTITY


def asks_for_feed_formats(request: httpx.Request) -> bool:
    """True when the request's Accept names every one of `FEED_FORMATS`."""
    accept = request.headers.get("accept", "")
    return all(kind in accept for kind in FEED_FORMATS)


def asked_as_feed_reader(request: httpx.Request) -> bool:
    """True when the request carries the reader identity and asks for RSS, Atom and XML feeds."""
    return carries_identity(request) and asks_for_feed_formats(request)


class RecordingHost:
    """A stand-in host: records every request in `requests` and answers with `answer`."""

    def __init__(self, answer: Callable[[httpx.Request], httpx.Response]) -> None:
        self._answer = answer
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        return self._answer(request)


def feed_reader_only(content: bytes) -> Callable[[httpx.Request], httpx.Response]:
    """A host that answers 200 with `content` to a request asked as a feed reader, and 403 to any other."""

    def answer(request: httpx.Request) -> httpx.Response:
        if asked_as_feed_reader(request):
            return httpx.Response(200, content=content)
        return httpx.Response(403, content=b"forbidden")

    return answer


def feed_readers_only(
    serve: Callable[[httpx.Request], httpx.Response],
) -> Callable[[httpx.Request], httpx.Response]:
    """A host that passes a request asked as a feed reader on to `serve`, and answers 403 to any other.

    Put before a stand-in's routes (`RedditStandIn().transport().handle_request`), only feed readers reach
    them.
    """

    def answer(request: httpx.Request) -> httpx.Response:
        if asked_as_feed_reader(request):
            return serve(request)
        return httpx.Response(403, content=b"forbidden")

    return answer


def turned_away(status: int) -> Callable[[httpx.Request], httpx.Response]:
    """A host that answers `status` to every request (403 turns it away, 429 asks it to slow down)."""

    def answer(request: httpx.Request) -> httpx.Response:
        return httpx.Response(status, content=b"turned away")

    return answer
