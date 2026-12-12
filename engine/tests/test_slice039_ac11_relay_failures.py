"""Scenario AC-11 of SLICE-039: the refresh lists unreachable and other relay failures with one-line reasons.

The refresh runs the real `run_refresh` with the real `HttpFetcher` on a mock transport, so nothing reaches
a network or the relay itself (ADR-0004).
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
from slice039_scaffolding import (
    NEWSLETTERS,
    RELAY_URL,
    RelayAnswer,
    StandInRelay,
    relay_failure,
    routing_transport,
)

RELAY_TEXT = b"relay internals: connect to 10.0.0.7 failed after 3 tries"
SOURCES = tuple(
    Source(id=source_id, url=NEWSLETTERS[source_id], topic="ai", relay_url=RELAY_URL)
    for source_id in ("stealing-signals", "clouded-judgement")
)


def test_ac11_the_refresh_lists_unreachable_and_other_relay_failures_with_one_line_reasons(
    rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-11 (FR-09, FR-10, INV-12): "stealing-signals" is listed with "Could not connect to the source",
    "clouded-judgement" with "The source could not be fetched (relay)", no text of the relay's answer is in
    any reason, the item from "good-blog" is in the feed, and each relayed link was asked once.
    """
    relay = StandInRelay(
        {
            NEWSLETTERS["stealing-signals"]: relay_failure(502, "unreachable", RELAY_TEXT),
            NEWSLETTERS["clouded-judgement"]: relay_failure(502, "failed", RELAY_TEXT),
        }
    )
    good_feed = rss("Good Blog", [{**one_post(GOOD_POST), "title": GOOD_TITLE}])
    hosts = {GOOD_BLOG.url: lambda request: httpx.Response(200, content=good_feed)}
    fetcher = HttpFetcher(httpx.Client(transport=routing_transport(relay, hosts)))

    feed = run_refresh(BLOG_CONFIG.model_copy(update={"sources": (*SOURCES, GOOD_BLOG)}), fetcher, NOW)

    assert_valid_feed(feed)
    reasons = failing(feed)
    # FR-09, FR-10: one-line reasons, each exactly as the spec words it.
    assert reasons == {
        "stealing-signals": "Could not connect to the source",
        "clouded-judgement": "The source could not be fetched (relay)",
    }
    # INV-12: nothing the relay said becomes part of a reason.
    assert all(RELAY_TEXT.decode() not in reason and "\n" not in reason for reason in reasons.values())
    assert item_id(GOOD_POST) in {item["id"] for item in feed["items"]}
    assert sorted(relay.asked_links()) == sorted(NEWSLETTERS[source.id] for source in SOURCES)


def test_ac11_a_relay_that_cannot_be_reached_is_listed_as_not_connecting(
    rss: Callable[..., bytes],
) -> None:
    """AC-11 (FR-09, INV-12): a connection error asking the relay itself is the same one-line reason."""
    relay = StandInRelay({NEWSLETTERS["stealing-signals"]: RelayAnswer(0, connect_error=True)})
    good_feed = rss("Good Blog", [{**one_post(GOOD_POST), "title": GOOD_TITLE}])
    hosts = {GOOD_BLOG.url: lambda request: httpx.Response(200, content=good_feed)}
    fetcher = HttpFetcher(httpx.Client(transport=routing_transport(relay, hosts)))

    feed = run_refresh(BLOG_CONFIG.model_copy(update={"sources": (SOURCES[0], GOOD_BLOG)}), fetcher, NOW)

    assert failing(feed) == {"stealing-signals": "Could not connect to the source"}
    assert item_id(GOOD_POST) in {item["id"] for item in feed["items"]}
