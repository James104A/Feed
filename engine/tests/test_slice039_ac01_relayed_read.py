"""Scenario AC-01 of SLICE-039: a newsletter marked for the relay is read through it.

The refresh runs the real `run_refresh` with the real `HttpFetcher` on a mock transport, so nothing reaches
a network or the relay itself (ADR-0004).
"""

from __future__ import annotations

from collections.abc import Callable

from feed_engine.config import Source
from slice034_scaffolding import item_id, one_post
from slice035_scaffolding import failing, refresh_sources
from slice036_scaffolding import RecordingHost, asked_as_feed_reader, turned_away
from slice039_scaffolding import NEWSLETTERS, RELAY_URL, StandInRelay, relay_feed, routing_transport

LINK = NEWSLETTERS["stealing-signals"]
POST = "https://bengretch.substack.com/p/signals-in-the-noise"
STEALING_SIGNALS = Source(id="stealing-signals", url=LINK, topic="ai", relay_url=RELAY_URL)


def test_ac01_a_newsletter_marked_for_the_relay_is_read_through_it(
    rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-01 (FR-01, FR-03, INV-07): the item from "stealing-signals" is in the feed and the source is not
    failing; the relay was asked once, for exactly its link, as a feed reader, and its host was not asked.
    """
    relay = StandInRelay({LINK: relay_feed(rss("Stealing Signals", [one_post(POST)]))})
    host = RecordingHost(turned_away(403))
    transport = routing_transport(relay, {LINK: host})

    feed = refresh_sources(rss, STEALING_SIGNALS, transport.handle_request)

    assert_valid_feed(feed)
    assert failing(feed) == {}
    assert item_id(POST) in {item["id"] for item in feed["items"]}
    # FR-01, INV-07: the relay is asked once, for exactly this source's link, as one `url` parameter.
    assert relay.asked_links() == [LINK]
    assert [list(request.url.params.keys()) for request in relay.requests] == [["url"]]
    assert [request.method for request in relay.requests] == ["GET"]
    assert [str(request.url.copy_with(query=None)) for request in relay.requests] == [RELAY_URL]
    assert all(asked_as_feed_reader(request) for request in relay.requests)
    # INV-07: the host behind the link is not asked anything.
    assert host.requests == []
