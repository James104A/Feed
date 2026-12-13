"""Test scaffolding the SLICE-039 tests share: a stand-in relay, hosts behind it and a written source list.

Every test runs the real `HttpFetcher`, `LinkFetcher` or the refresh command on an `httpx.MockTransport`, so
nothing reaches a network or the relay itself (ADR-0004). The reader identity and feed formats come from
`slice036_scaffolding.py`, the refresh command's arguments from `shared_scaffolding.py`.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final
from urllib.parse import parse_qs

import httpx
import yaml

from feed_engine.fetch import RELAY_FAILURE_HEADER

RELAY_URL: Final[str] = "https://feed.example.com/api/relay"
NEWSLETTERS: Final[dict[str, str]] = {
    "stealing-signals": "https://bengretch.substack.com/feed",
    "clouded-judgement": "https://cloudedjudgement.substack.com/feed",
    "fintech-business-weekly": "https://fintechbusinessweekly.substack.com/feed",
}


@dataclass(frozen=True)
class RelayAnswer:
    """What the stand-in relay answers for one link."""

    status: int
    body: bytes = b""
    failure: str | None = None  # X-Feed-Relay-Failure value
    connect_error: bool = False


def relay_feed(content: bytes) -> RelayAnswer:
    """The host's feed passed back unchanged: status 200 and `content`."""
    return RelayAnswer(200, content)


def relay_failure(status: int, kind: str, body: bytes = b"") -> RelayAnswer:
    """The relay's own failure: `status` with `kind` in the failure header."""
    return RelayAnswer(status, body, failure=kind)


def host_answer(status: int, body: bytes = b"") -> RelayAnswer:
    """The feed host's own answer passed back by the relay: `status` and `body`, no failure header."""
    return RelayAnswer(status, body)


class StandInRelay:
    """Answers GET <RELAY_URL>?url=<link> from `answers`; records every request."""

    def __init__(self, answers: Mapping[str, RelayAnswer]) -> None:
        self._answers = dict(answers)
        self.requests: list[httpx.Request] = []

    def asked_links(self) -> list[str]:
        """The `url` parameter of each request, in the order asked."""
        return [value for request in self.requests for value in parse_qs(request.url.query.decode())["url"]]

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        links = parse_qs(request.url.query.decode()).get("url", [])
        answer = self._answers.get(links[0]) if len(links) == 1 else None
        if answer is None:
            return httpx.Response(404, content=b"no answer for this link")
        if answer.connect_error:
            raise httpx.ConnectError("connection refused", request=request)
        headers = {RELAY_FAILURE_HEADER: answer.failure} if answer.failure is not None else {}
        return httpx.Response(answer.status, content=answer.body, headers=headers)


def routing_transport(
    relay: StandInRelay | None,
    hosts: Mapping[str, Callable[[httpx.Request], httpx.Response]],
) -> httpx.MockTransport:
    """Sends requests for RELAY_URL to `relay`, others to the host whose link they ask for; 404 otherwise."""

    def route(request: httpx.Request) -> httpx.Response:
        if str(request.url.copy_with(query=None)) == RELAY_URL:
            return relay(request) if relay is not None else httpx.Response(404, content=b"no relay")
        host = hosts.get(str(request.url))
        return host(request) if host is not None else httpx.Response(404, content=b"no such host")

    return httpx.MockTransport(route)


def write_source_list(
    directory: Path, sources: Sequence[Mapping[str, object]], *, relay_url: object = RELAY_URL
) -> Path:
    """Writes feeds.yaml with the settings, one topic and `sources`; relay_url omitted when it is None."""
    settings: dict[str, object] = {"window_hours": 36, "max_items": 60}
    if relay_url is not None:
        settings["relay_url"] = relay_url
    document = {
        "settings": settings,
        "topics": [{"id": "news", "label": "News", "sources": [dict(source) for source in sources]}],
    }
    path = directory / "feeds.yaml"
    path.write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")
    return path
