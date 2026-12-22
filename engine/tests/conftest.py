"""Shared test helpers: feed builders, a fake fetcher and the feed.json schema validator.

Everything here is offline (ADR-0004): sample feeds are built in memory, the fetcher is a fake and
the schema is read from the repository's `contracts/` folder.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator, Mapping
from datetime import UTC, date, datetime
from email.utils import format_datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from xml.sax.saxutils import escape

import anthropic
import httpx
import pytest
from jsonschema import Draft202012Validator, FormatChecker

from feed_engine.score import ScoreBatch, ScoreItem
from feed_engine.state import Budget, LastRefresh, State, StoredItem, save_state
from git_host_stand_in import GitHostStandIn, serve_origin_of
from git_sandbox import Sandbox

CONTRACTS_DIR = Path(__file__).resolve().parents[2] / "contracts"

EntrySpec = Mapping[str, Any]
"""One feed entry to build: optional keys `title`, `link`, `published`, `description` (a missing key
leaves that element out of the feed) and `extra`, raw markup added to the entry as it is (the `media:`
prefix is declared on the feed)."""

MEDIA_NAMESPACE = "http://search.yahoo.com/mrss/"

RssBuilder = Callable[[str, list[EntrySpec]], bytes]
AtomBuilder = Callable[[str, list[EntrySpec]], bytes]


def _rss_entry(entry: EntrySpec) -> str:
    parts: list[str] = []
    if "title" in entry:
        parts.append(f"<title>{escape(entry['title'])}</title>")
    if "link" in entry:
        parts.append(f"<link>{escape(entry['link'])}</link>")
    if "published" in entry:
        stamp = format_datetime(entry["published"].astimezone(UTC), usegmt=True)
        parts.append(f"<pubDate>{stamp}</pubDate>")
    if "description" in entry:
        parts.append(f"<description>{escape(entry['description'])}</description>")
    parts.append(entry.get("extra", ""))
    return "<item>" + "".join(parts) + "</item>"


def _atom_entry(entry: EntrySpec) -> str:
    parts: list[str] = []
    if "title" in entry:
        parts.append(f"<title>{escape(entry['title'])}</title>")
    if "link" in entry:
        parts.append(f'<link href="{escape(entry["link"], {chr(34): "&quot;"})}"/>')
    if "published" in entry:
        stamp = entry["published"].astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        parts.append(f"<published>{stamp}</published><updated>{stamp}</updated>")
    if "description" in entry:
        parts.append(f"<summary>{escape(entry['description'])}</summary>")
    parts.append(entry.get("extra", ""))
    entry_id = escape(str(entry.get("link", "no-link")))
    return f"<entry><id>urn:test:{entry_id}</id>" + "".join(parts) + "</entry>"


def build_rss(title: str, entries: list[EntrySpec]) -> bytes:
    body = "".join(_rss_entry(entry) for entry in entries)
    xml = (
        f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:media="{MEDIA_NAMESPACE}"><channel>'
        f"<title>{escape(title)}</title><link>https://example.com/</link>"
        f"<description>Sample</description>{body}</channel></rss>"
    )
    return xml.encode("utf-8")


def build_atom(title: str, entries: list[EntrySpec]) -> bytes:
    body = "".join(_atom_entry(entry) for entry in entries)
    stamp = datetime(2026, 1, 1, tzinfo=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?><feed xmlns="http://www.w3.org/2005/Atom"'
        f' xmlns:media="{MEDIA_NAMESPACE}">'
        f"<title>{escape(title)}</title><id>urn:test:feed</id><updated>{stamp}</updated>{body}</feed>"
    )
    return xml.encode("utf-8")


class FakeFetcher:
    """A fetcher that never touches the network.

    `responses` maps a source id to the bytes to return, or to an exception to raise. A source with no
    entry raises `KeyError`, so a test cannot read a source it did not set up. `calls` lists the source
    ids fetched, in order.
    """

    def __init__(self, responses: Mapping[str, bytes | Exception]) -> None:
        self._responses = dict(responses)
        self.calls: list[str] = []

    def fetch(self, source: Any) -> bytes:
        self.calls.append(source.id)
        response = self._responses[source.id]
        if isinstance(response, Exception):
            raise response
        return response


@pytest.fixture
def rss() -> RssBuilder:
    """Build an RSS 2.0 feed (bytes) from a title and entry specs."""
    return build_rss


@pytest.fixture
def atom() -> AtomBuilder:
    """Build an Atom feed (bytes) from a title and entry specs."""
    return build_atom


@pytest.fixture
def fake_fetcher() -> Callable[[Mapping[str, bytes | Exception]], FakeFetcher]:
    """Make a `FakeFetcher` from a source id to bytes-or-exception map."""
    return FakeFetcher


@pytest.fixture
def engine_state(tmp_path: Path) -> bytes:
    """The bytes of a valid working memory (state/items.json) written by `save_state`.

    It holds one judged item, a day's budget and a `last_refresh`, so it matches
    `contracts/data/engine-state.schema.json`.
    """
    judged_at = datetime(2026, 12, 3, 9, 0, tzinfo=UTC)
    state = State(
        items={
            "0123456789abcdef": StoredItem(
                judged_at=judged_at, score=72, why="A useful read.", scored_by="claude-test"
            )
        },
        budget=Budget(
            date=date(2026, 12, 3), items_scored=1, input_tokens=120, output_tokens=30, est_usd=0.01
        ),
        last_refresh=LastRefresh(
            at=judged_at,
            model="claude-test",
            items_judged=1,
            input_tokens=120,
            output_tokens=30,
            est_usd=0.01,
            ai="on",
        ),
    )
    path = tmp_path / "engine-state-source" / "items.json"
    save_state(state, path)
    return path.read_bytes()


@pytest.fixture
def git_host() -> Iterator[Callable[..., GitHostStandIn]]:
    """Start a `GitHostStandIn` for a `Sandbox` and point its `work` checkout's `origin` at it.

    Call it as `git_host(sandbox, require_sign_in=False)`; every host it started is stopped at teardown.
    """
    started: list[GitHostStandIn] = []

    def start(sandbox: Sandbox, *, require_sign_in: bool = False) -> GitHostStandIn:
        host = serve_origin_of(sandbox, require_sign_in=require_sign_in)
        started.append(host)
        return host

    yield start
    for host in started:
        host.stop()


@pytest.fixture(scope="session")
def assert_valid_feed() -> Callable[[object], None]:
    """Return a function that fails the test unless the given feed dict validates against feed.schema.json."""
    schema = json.loads((CONTRACTS_DIR / "feed.schema.json").read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())

    def check(feed: object) -> None:
        errors = sorted(validator.iter_errors(feed), key=lambda error: list(error.absolute_path))
        assert not errors, "; ".join(f"{list(error.absolute_path)}: {error.message}" for error in errors)

    return check


class StandInAnthropic:
    """Stands in for `anthropic.Anthropic` (INV-05): answers every item with quality 50 and a fixed reason."""

    instances: list[StandInAnthropic] = []  # noqa: RUF012

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        self.calls: list[dict[str, Any]] = []
        self.messages = SimpleNamespace(parse=self._parse)
        StandInAnthropic.instances.append(self)

    def _parse(self, **kwargs: Any) -> Any:
        self.calls.append(kwargs)
        batch = json.loads(kwargs["messages"][0]["content"])
        scores = [ScoreItem(id=entry["id"], quality=50, why="Stand-in reason") for entry in batch]
        return SimpleNamespace(
            stop_reason="end_turn",
            parsed_output=ScoreBatch(scores=scores),
            usage=SimpleNamespace(
                input_tokens=10,
                output_tokens=5,
                cache_read_input_tokens=None,
                cache_creation_input_tokens=None,
            ),
        )


@pytest.fixture(autouse=True)
def no_source_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remove the reader's Reddit and X keys from the environment, so no test can reach for them (INV-01)."""
    monkeypatch.delenv("REDDIT_CLIENT_ID", raising=False)
    monkeypatch.delenv("REDDIT_CLIENT_SECRET", raising=False)
    monkeypatch.delenv("X_BEARER_TOKEN", raising=False)


@pytest.fixture(autouse=True)
def judging_stand_in(monkeypatch: pytest.MonkeyPatch) -> SimpleNamespace:
    """Keep every test away from the real judging service (INV-05, ADR-0004).

    The API key is removed, `anthropic.Anthropic` is replaced by `StandInAnthropic`, and a request
    sent by an `httpx` client that has no mock transport fails the test. Returns the stand-in's
    `instances` and the `http_attempts` that were refused.
    """
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    StandInAnthropic.instances = []
    attempts: list[str] = []
    real_send = httpx.Client.send
    real_async_send = httpx.AsyncClient.send

    def refuse(client: Any, request: httpx.Request) -> None:
        if not isinstance(client._transport_for_url(request.url), httpx.MockTransport):
            attempts.append(str(request.url))
            pytest.fail(f"A test tried to send a real HTTP request to {request.url}")

    def send(self: httpx.Client, request: httpx.Request, **kwargs: Any) -> httpx.Response:
        refuse(self, request)
        return real_send(self, request, **kwargs)

    async def send_async(self: httpx.AsyncClient, request: httpx.Request, **kwargs: Any) -> httpx.Response:
        refuse(self, request)
        return await real_async_send(self, request, **kwargs)

    monkeypatch.setattr(anthropic, "Anthropic", StandInAnthropic)
    monkeypatch.setattr(httpx.Client, "send", send)
    monkeypatch.setattr(httpx.AsyncClient, "send", send_async)
    return SimpleNamespace(instances=StandInAnthropic.instances, http_attempts=attempts)
