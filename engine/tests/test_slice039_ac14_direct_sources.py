"""Scenario AC-14 of SLICE-039: sources without relay are read directly and the relay is not asked for them.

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
from slice036_scaffolding import RecordingHost, asked_as_feed_reader
from slice039_scaffolding import (
    NEWSLETTERS,
    StandInRelay,
    relay_feed,
    routing_transport,
    write_source_list,
)

GO_LONG = "https://www.golongtd.com/feed"
NET_INTEREST = "https://netinterest.substack.com/feed"
STEALING_SIGNALS = NEWSLETTERS["stealing-signals"]
POSTS = {
    "go-long": "https://www.golongtd.com/post/1",
    "net-interest": "https://netinterest.substack.com/p/1",
    "stealing-signals": "https://bengretch.substack.com/p/1",
}
TITLES = {
    "go-long": "Long positions in semiconductors",
    "net-interest": "Bank margins after the rate cuts",
    "stealing-signals": "Signals from the quarter",
}


def test_ac14_sources_without_relay_are_read_directly_and_only_the_relayed_link_is_asked_of_the_relay(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-14 (FR-02): "go-long" and "net-interest" have no relay and one item each, "stealing-signals" has
    relay: true; the items from "go-long" and "net-interest" are in the feed, read directly from their hosts
    (once each, asked as a feed reader), and the relay was asked only for
    "https://bengretch.substack.com/feed".
    """
    write_source_list(
        tmp_path,
        [
            {"id": "go-long", "url": GO_LONG},
            {"id": "net-interest", "url": NET_INTEREST},
            {"id": "stealing-signals", "url": STEALING_SIGNALS, "relay": True},
        ],
    )

    def feed_of(name: str) -> bytes:
        # Each post has a title of its own, so the refresh does not take two of them for one story.
        return rss(name, [{**one_post(POSTS[name]), "title": TITLES[name]}])

    relay = StandInRelay({STEALING_SIGNALS: relay_feed(feed_of("stealing-signals"))})
    hosts = {
        GO_LONG: RecordingHost(lambda request: httpx.Response(200, content=feed_of("go-long"))),
        NET_INTEREST: RecordingHost(lambda request: httpx.Response(200, content=feed_of("net-interest"))),
        STEALING_SIGNALS: RecordingHost(lambda request: httpx.Response(200, content=b"never asked")),
    }
    transport = routing_transport(relay, hosts)
    monkeypatch.setattr("feed_engine.cli.HttpFetcher", lambda: HttpFetcher(httpx.Client(transport=transport)))

    assert main(live_args(tmp_path)) == 0

    feed = written_feed(tmp_path)
    assert_valid_feed(feed)
    assert {item["id"] for item in feed["items"]} == {item_id(link) for link in POSTS.values()}
    assert feed["status"]["sources_failing"] == []
    assert json.loads(capsys.readouterr().out.splitlines()[0])["sources_failing"] == []
    for url in (GO_LONG, NET_INTEREST):
        assert [str(request.url) for request in hosts[url].requests] == [url]
        assert all(asked_as_feed_reader(request) for request in hosts[url].requests)
    assert relay.asked_links() == [STEALING_SIGNALS]  # FR-02: the relay is asked for nothing else
    assert hosts[STEALING_SIGNALS].requests == []  # and its host is not asked directly
