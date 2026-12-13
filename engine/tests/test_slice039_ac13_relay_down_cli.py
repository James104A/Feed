"""Scenario AC-13 of SLICE-039: with the relay down the relayed sources fail and the rest of the feed appears.

The journey runs the refresh command (`feed_engine.cli.main`). The command's `HttpFetcher` is replaced by the
real one on a mock transport whose stand-in relay accepts no connection, so nothing reaches a network or the
relay itself (ADR-0004); the refresh's clock is the command's own `--now`, so no real time passes.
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
from slice035_scaffolding import GOOD_POST, GOOD_TITLE
from slice036_scaffolding import RecordingHost, turned_away
from slice039_scaffolding import (
    NEWSLETTERS,
    RelayAnswer,
    StandInRelay,
    routing_transport,
    write_source_list,
)

DIRECT_ID = "go-long"
DIRECT_URL = "https://golong.example/feed.xml"
NOT_CONNECTING = "Could not connect to the source"


def test_ac13_when_the_relay_is_down_the_relayed_sources_fail_and_the_rest_of_the_feed_appears(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-13 (FR-11, INV-07): the three newsletters have relay: true, the relay accepts no connection and
    "go-long" is read directly; the command ends successfully, the feed lists each newsletter with "Could not
    connect to the source", the item from "go-long" is in the feed, and none of the newsletters' hosts was
    asked directly.
    """
    relay = StandInRelay({link: RelayAnswer(0, connect_error=True) for link in NEWSLETTERS.values()})
    direct_feed = rss("Go Long", [{**one_post(GOOD_POST), "title": GOOD_TITLE}])
    direct = RecordingHost(lambda request: httpx.Response(200, content=direct_feed))
    newsletter_hosts = {link: RecordingHost(turned_away(403)) for link in NEWSLETTERS.values()}
    transport = routing_transport(relay, {DIRECT_URL: direct, **newsletter_hosts})
    monkeypatch.setattr("feed_engine.cli.HttpFetcher", lambda: HttpFetcher(httpx.Client(transport=transport)))
    write_source_list(
        tmp_path,
        [
            *({"id": source_id, "url": link, "relay": True} for source_id, link in NEWSLETTERS.items()),
            {"id": DIRECT_ID, "url": DIRECT_URL},
        ],
    )

    code = main(live_args(tmp_path))

    assert code == 0
    feed = written_feed(tmp_path)
    assert_valid_feed(feed)
    summary = json.loads(capsys.readouterr().out.splitlines()[0])
    assert summary["sources_failing"] == list(NEWSLETTERS)
    reasons = {entry["id"]: entry["error"] for entry in feed["status"]["sources_failing"]}
    assert reasons == dict.fromkeys(NEWSLETTERS, NOT_CONNECTING)
    assert [item["id"] for item in feed["items"]] == [item_id(GOOD_POST)]
    assert sorted(relay.asked_links()) == sorted(NEWSLETTERS.values())
    assert all(host.requests == [] for host in newsletter_hosts.values())
    assert [str(request.url) for request in direct.requests] == [DIRECT_URL]
