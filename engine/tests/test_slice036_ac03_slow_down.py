"""Scenario AC-03 of SLICE-036: a source whose host asks the refresh to slow down stays failing.

The refresh runs the real `run_refresh` with the real `HttpFetcher` on a mock transport, so nothing reaches
a network (ADR-0004).
"""

from __future__ import annotations

from collections.abc import Callable

from feed_engine.config import Source
from slice034_scaffolding import item_id
from slice035_scaffolding import GOOD_POST, failing, refresh_sources
from slice036_scaffolding import RecordingHost, asked_as_feed_reader, turned_away

FINTECH_BUSINESS_WEEKLY = Source(
    id="fintech-business-weekly", url="https://fintechbusinessweekly.substack.com/feed", topic="ai"
)


def test_ac03_a_source_whose_host_asks_the_refresh_to_slow_down_stays_failing(
    rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-03 (FR-04, FR-07, INV-03): "fintech-business-weekly" is listed with "The source answered with HTTP
    status 429", the item from "good-blog" is in the feed, and its host was asked for its feed once.
    """
    host = RecordingHost(turned_away(429))

    feed = refresh_sources(rss, FINTECH_BUSINESS_WEEKLY, host)

    assert_valid_feed(feed)
    assert failing(feed) == {"fintech-business-weekly": "The source answered with HTTP status 429"}
    assert item_id(GOOD_POST) in {item["id"] for item in feed["items"]}
    assert [str(request.url) for request in host.requests] == [FINTECH_BUSINESS_WEEKLY.url]
    assert all(asked_as_feed_reader(request) for request in host.requests)
