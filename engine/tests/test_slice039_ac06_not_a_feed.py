"""Scenario AC-06 of SLICE-039: a page that is not a feed passed back through the relay keeps today's reason.

The refresh runs the real `run_refresh` with the real `HttpFetcher` on a mock transport, so nothing reaches
a network or the relay itself (ADR-0004).
"""

from __future__ import annotations

from collections.abc import Callable

from feed_engine.config import Source
from slice034_scaffolding import item_id
from slice035_scaffolding import GOOD_POST, failing, refresh_sources
from slice036_scaffolding import PERSON_CHECK_PAGE, RecordingHost, turned_away
from slice039_scaffolding import NEWSLETTERS, RELAY_URL, StandInRelay, relay_feed, routing_transport

LINK = NEWSLETTERS["fintech-business-weekly"]
FINTECH = Source(id="fintech-business-weekly", url=LINK, topic="ai", relay_url=RELAY_URL)


def test_ac06_a_page_that_is_not_a_feed_passed_back_through_the_relay_keeps_todays_reason(
    rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-06 (FR-03): "fintech-business-weekly" is listed with "The source did not return a readable RSS or
    Atom feed", the item from "good-blog" is in the feed, and the host was not asked (nothing else changes).
    """
    relay = StandInRelay({LINK: relay_feed(PERSON_CHECK_PAGE)})
    host = RecordingHost(turned_away(403))
    transport = routing_transport(relay, {LINK: host})

    feed = refresh_sources(rss, FINTECH, transport.handle_request)

    assert_valid_feed(feed)
    assert failing(feed) == {
        "fintech-business-weekly": "The source did not return a readable RSS or Atom feed"
    }
    assert item_id(GOOD_POST) in {item["id"] for item in feed["items"]}
    assert relay.asked_links() == [LINK]
    assert host.requests == []
