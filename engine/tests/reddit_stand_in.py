"""A stand-in for Reddit: answers the engine's requests from saved examples (INV-01, ADR-0004).

Build a `httpx.MockTransport` (or a `httpx.Client` on it) from `RedditStandIn`. It records every request
it receives, so a test can show what the engine asked for, and it never touches the network.

Routes it serves, each from `fixtures/reddit/`:

- `token`: `POST https://www.reddit.com/api/v1/access_token` answers `token.json`
- `listing`: `GET https://oauth.reddit.com/r/<sub>/top?t=day` answers `<sub>-top-day.json` when saved
- `feed`: `GET https://www.reddit.com/r/<sub>/top/.rss?t=day` answers `<sub>-top-day.rss` when saved
- `old-feed`: `GET https://old.reddit.com/r/<sub>/top/.rss?t=day` answers `<sub>-top-day.rss` when saved

Anything else, and a route with no saved example, answers 404.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote

import httpx

from feed_engine.config import Source

FIXTURES = Path(__file__).parent / "fixtures" / "reddit"
STEELERS = Source(
    id="reddit-steelers",
    url="https://old.reddit.com/r/steelers/",
    topic="steelers",
    kind="reddit",
    subreddit="steelers",
)
NFL = Source(
    id="reddit-nfl",
    url="https://old.reddit.com/r/nfl/",
    topic="nfl",
    kind="reddit",
    subreddit="nfl",
)


def saved(name: str) -> bytes:
    """The bytes of the saved example `fixtures/reddit/<name>`."""
    return (FIXTURES / name).read_bytes()


@dataclass(frozen=True)
class _Answer:
    content: bytes
    status: int


class RedditStandIn:
    """Answers Reddit requests from saved examples and records each one in `requests`."""

    def __init__(self, *, refusing: bool = False) -> None:
        """With `refusing`, every request answers 403."""
        self.requests: list[httpx.Request] = []
        self._refusing = refusing
        self._answers: dict[str, _Answer] = {}
        self._disconnected: set[str] = set()

    def answer(self, route: str, content: bytes = b"", status: int = 200) -> None:
        """Make `route` answer `status` and `content` instead of its saved example."""
        self._answers[route] = _Answer(content, status)

    def disconnect(self, route: str) -> None:
        """Make `route` fail to connect, as a network outage does."""
        self._disconnected.add(route)

    def transport(self) -> httpx.MockTransport:
        return httpx.MockTransport(self._handle)

    def client(self) -> httpx.Client:
        return httpx.Client(transport=self.transport())

    def seen(self) -> list[str]:
        """Each request received so far, as `METHOD url`, in order."""
        return [f"{request.method} {request.url}" for request in self.requests]

    def hosts(self) -> set[str]:
        return {request.url.host for request in self.requests}

    @staticmethod
    def _route(request: httpx.Request) -> tuple[str, str] | None:
        url = request.url
        if request.method == "POST" and url.host == "www.reddit.com" and url.path == "/api/v1/access_token":
            return "token", ""
        parts = [unquote(part) for part in url.path.strip("/").split("/")]
        if request.method != "GET" or url.params.get("t") != "day" or parts[:1] != ["r"] or len(parts) < 3:
            return None
        if url.host == "oauth.reddit.com" and parts[2:] == ["top"]:
            return "listing", parts[1]
        if url.host == "www.reddit.com" and parts[2:] == ["top", ".rss"]:
            return "feed", parts[1]
        if url.host == "old.reddit.com" and parts[2:] == ["top", ".rss"]:
            return "old-feed", parts[1]
        return None

    def _handle(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        route = self._route(request)
        if route is None:
            return httpx.Response(404, content=b"not found")
        name, subreddit = route
        if name in self._disconnected:
            raise httpx.ConnectError("The stand-in cannot be reached", request=request)
        if self._refusing:
            return httpx.Response(403, content=b"forbidden")
        if name in self._answers:
            answer = self._answers[name]
            return httpx.Response(answer.status, content=answer.content)
        example = {
            "token": "token.json",
            "listing": f"{subreddit}-top-day.json",
            "feed": f"{subreddit}-top-day.rss",
            "old-feed": f"{subreddit}-top-day.rss",
        }[name]
        if not (FIXTURES / example).is_file():
            return httpx.Response(404, content=b"not found")
        return httpx.Response(200, content=saved(example))
