"""Scenario AC-05 of SLICE-039: a host that still refuses through the relay keeps today's reason.

Runs the real `run_refresh` with the real `HttpFetcher` on a mock transport, so nothing reaches a network or
the relay itself (ADR-0004).
"""

from __future__ import annotations

from collections.abc import Callable

import httpx

from feed_engine.config import Source
from feed_engine.fetch import HttpFetcher
from feed_engine.refresh import run_refresh
from shared_scaffolding import BLOG_CONFIG, NOW
from slice034_scaffolding import item_id, one_post
from slice035_scaffolding import GOOD_BLOG, GOOD_POST, GOOD_TITLE, failing
from slice036_scaffolding import RecordingHost, turned_away
from slice039_scaffolding import (
    NEWSLETTERS,
    RELAY_URL,
    StandInRelay,
    host_answer,
    routing_transport,
)

CLOUDED = Source(
    id="clouded-judgement", url=NEWSLETTERS["clouded-judgement"], topic="ai", relay_url=RELAY_URL
)


def test_ac05_a_host_that_still_refuses_through_the_relay_keeps_todays_reason(
    rss: Callable[..., bytes],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-05 (FR-03, INV-07): the host's refusal passed back by the relay as answer 403 is listed as "The
    source answered with HTTP status 403"; "good-blog" is in the feed; the relay was asked once for
    "clouded-judgement" and its host was not asked directly.
    """
    good_feed = rss("Good Blog", [{**one_post(GOOD_POST), "title": GOOD_TITLE}])
    relay = StandInRelay({CLOUDED.url: host_answer(403, b"forbidden")})
    clouded_host = RecordingHost(turned_away(403))
    good_host = RecordingHost(lambda request: httpx.Response(200, content=good_feed))
    transport = routing_transport(relay, {CLOUDED.url: clouded_host, GOOD_BLOG.url: good_host})
    fetcher = HttpFetcher(httpx.Client(transport=transport))
    config = BLOG_CONFIG.model_copy(update={"sources": (CLOUDED, GOOD_BLOG)})

    feed = run_refresh(config, fetcher, NOW)

    assert_valid_feed(feed)
    assert failing(feed) == {"clouded-judgement": "The source answered with HTTP status 403"}
    assert [item["id"] for item in feed["items"]] == [item_id(GOOD_POST)]
    assert relay.asked_links() == [CLOUDED.url]
    assert clouded_host.requests == []
