"""Scenario AC-04 of SLICE-039: a relayed source whose link the relay refuses is listed with a clear reason.

The refresh command's `HttpFetcher` is the real one on a mock transport with a stand-in relay and stand-in
hosts, so nothing reaches a network or the relay itself (ADR-0004).
"""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path

import httpx
import pytest

from feed_engine.cli import main
from feed_engine.fetch import HttpFetcher
from shared_scaffolding import live_args, written_feed
from slice034_scaffolding import item_id, one_post
from slice035_scaffolding import GOOD_BLOG, GOOD_POST, GOOD_TITLE
from slice036_scaffolding import RecordingHost, asked_as_feed_reader
from slice039_scaffolding import (
    RELAY_URL,
    StandInRelay,
    relay_failure,
    routing_transport,
    write_source_list,
)

NEW_LETTER = "https://newletter.substack.com/feed"
REFUSAL_TEXT = b"This feed is not on the relay's list."


def test_ac04_a_relayed_source_the_relay_refuses_is_listed_and_the_rest_of_the_feed_appears(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-04 (FR-06, INV-07): "new-letter" has relay: true and a link the relay refuses as not on its list;
    the command ends successfully, lists it with "The relay does not allow this source's link" and nothing
    else from the relay's text, writes a valid feed holding only the item from "good-blog", asks the relay
    for the link once and never asks the newsletter's host directly.
    """
    write_source_list(
        tmp_path,
        [
            {"id": "new-letter", "url": NEW_LETTER, "relay": True},
            {"id": GOOD_BLOG.id, "url": GOOD_BLOG.url},
        ],
    )
    relay = StandInRelay({NEW_LETTER: relay_failure(403, "not-allowed", REFUSAL_TEXT)})
    newsletter_host = RecordingHost(lambda request: httpx.Response(200, content=b"never asked"))
    good_host = RecordingHost(
        lambda request: httpx.Response(
            200, content=rss("Good Blog", [{**one_post(GOOD_POST), "title": GOOD_TITLE}])
        )
    )
    transport = routing_transport(relay, {NEW_LETTER: newsletter_host, GOOD_BLOG.url: good_host})
    monkeypatch.setattr("feed_engine.cli.HttpFetcher", lambda: HttpFetcher(httpx.Client(transport=transport)))

    assert main(live_args(tmp_path)) == 0

    feed = written_feed(tmp_path)
    assert_valid_feed(feed)
    assert [item["id"] for item in feed["items"]] == [item_id(GOOD_POST)]  # FR-06: left out
    assert feed["status"]["sources_failing"] == [
        {"id": "new-letter", "error": "The relay does not allow this source's link"}
    ]
    assert REFUSAL_TEXT.decode() not in json.dumps(feed["status"])  # INV-12: no relay text in a reason
    summary = json.loads(capsys.readouterr().out.splitlines()[0])
    assert summary["sources_failing"] == ["new-letter"]
    assert relay.asked_links() == [NEW_LETTER]  # INV-07: asked once
    assert all(str(request.url).startswith(RELAY_URL) for request in relay.requests)
    assert all(asked_as_feed_reader(request) for request in relay.requests)
    assert newsletter_host.requests == []  # INV-07: no direct read after the refusal
    assert [str(request.url) for request in good_host.requests] == [GOOD_BLOG.url]
