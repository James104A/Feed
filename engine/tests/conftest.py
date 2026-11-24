"""Shared test helpers: feed builders, a fake fetcher and the feed.json schema validator.

Everything here is offline (ADR-0004): sample feeds are built in memory, the fetcher is a fake and
the schema is read from the repository's `contracts/` folder.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from email.utils import format_datetime
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

import pytest
from jsonschema import Draft202012Validator, FormatChecker

CONTRACTS_DIR = Path(__file__).resolve().parents[2] / "contracts"

EntrySpec = Mapping[str, Any]
"""One feed entry to build: optional keys `title`, `link`, `published`, `description` (a missing key
leaves that element out of the feed)."""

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
    entry_id = escape(str(entry.get("link", "no-link")))
    return f"<entry><id>urn:test:{entry_id}</id>" + "".join(parts) + "</entry>"


def build_rss(title: str, entries: list[EntrySpec]) -> bytes:
    body = "".join(_rss_entry(entry) for entry in entries)
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
        f"<title>{escape(title)}</title><link>https://example.com/</link>"
        f"<description>Sample</description>{body}</channel></rss>"
    )
    return xml.encode("utf-8")


def build_atom(title: str, entries: list[EntrySpec]) -> bytes:
    body = "".join(_atom_entry(entry) for entry in entries)
    stamp = datetime(2026, 1, 1, tzinfo=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?><feed xmlns="http://www.w3.org/2005/Atom">'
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


@pytest.fixture(scope="session")
def assert_valid_feed() -> Callable[[object], None]:
    """Return a function that fails the test unless the given feed dict validates against feed.schema.json."""
    schema = json.loads((CONTRACTS_DIR / "feed.schema.json").read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema, format_checker=FormatChecker())

    def check(feed: object) -> None:
        errors = sorted(validator.iter_errors(feed), key=lambda error: list(error.absolute_path))
        assert not errors, "; ".join(f"{list(error.absolute_path)}: {error.message}" for error in errors)

    return check
