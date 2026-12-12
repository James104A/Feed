"""Scenario AC-09 of SLICE-036: every source is asked for the same way.

The refresh runs the real `run_refresh` with the real `HttpFetcher` on a mock transport, so nothing reaches
a network (ADR-0004).
"""

from __future__ import annotations

from collections.abc import Callable

import httpx

from feed_engine.config import Source
from feed_engine.fetch import HttpFetcher
from feed_engine.refresh import run_refresh
from shared_scaffolding import BLOG_CONFIG, NOW
from slice034_scaffolding import item_id, one_post
from slice035_scaffolding import failing
from slice036_scaffolding import FEED_FORMATS, READER_IDENTITY, RecordingHost

GO_LONG = Source(id="go-long", url="https://www.golongtheboxes.com/feed", topic="ai")
NET_INTEREST = Source(id="net-interest", url="https://www.netinterest.co/feed", topic="ai")
POSTS = {
    GO_LONG.url: ("https://www.golongtheboxes.com/p/freight", "Freight rates turn the corner"),
    NET_INTEREST.url: ("https://www.netinterest.co/p/banks", "Regional banks rethink deposits"),
}


def test_ac09_every_source_is_asked_for_the_same_way(
    rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-09 (INV-02): "go-long" and "net-interest", on different hosts, each with one readable item; both
    feed requests carried the same reader identity and asked for the same feed formats.
    """
    feeds = {
        url: rss("Newsletter", [{**one_post(link), "title": title}]) for url, (link, title) in POSTS.items()
    }
    host = RecordingHost(lambda request: httpx.Response(200, content=feeds[str(request.url)]))
    fetcher = HttpFetcher(httpx.Client(transport=httpx.MockTransport(host)))

    feed = run_refresh(BLOG_CONFIG.model_copy(update={"sources": (GO_LONG, NET_INTEREST)}), fetcher, NOW)

    assert_valid_feed(feed)
    assert failing(feed) == {}
    shown = {item["id"] for item in feed["items"]}
    assert all(item_id(link) in shown for link, _ in POSTS.values())
    go_long, net_interest = host.requests
    assert {go_long.url.host, net_interest.url.host} == {"www.golongtheboxes.com", "www.netinterest.co"}
    assert go_long.headers["user-agent"] == net_interest.headers["user-agent"] == READER_IDENTITY
    assert go_long.headers.get("accept") == net_interest.headers.get("accept")
    assert all(kind in go_long.headers.get("accept", "") for kind in FEED_FORMATS)
