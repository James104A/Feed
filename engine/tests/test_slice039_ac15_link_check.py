"""Scenario AC-15 of SLICE-039: the weekly link check checks relayed sources through the relay.

Runs the real `check_links` with the real `LinkFetcher` on a mock transport, so nothing reaches a network or
the relay itself (ADR-0004).
"""

from __future__ import annotations

from collections.abc import Callable

import httpx

from feed_engine.config import Source
from feed_engine.link_check import LinkFailure, LinkFetcher, check_links
from shared_scaffolding import BLOG_CONFIG
from slice034_scaffolding import one_post
from slice036_scaffolding import RecordingHost, turned_away
from slice039_scaffolding import (
    NEWSLETTERS,
    RELAY_URL,
    StandInRelay,
    host_answer,
    relay_feed,
    routing_transport,
)

STEALING_SIGNALS = Source(
    id="stealing-signals", url=NEWSLETTERS["stealing-signals"], topic="ai", relay_url=RELAY_URL
)
CLOUDED_JUDGEMENT = Source(
    id="clouded-judgement", url=NEWSLETTERS["clouded-judgement"], topic="ai", relay_url=RELAY_URL
)


def test_ac15_the_weekly_link_check_checks_relayed_sources_through_the_relay(
    rss: Callable[..., bytes],
) -> None:
    """AC-15 (FR-12): "stealing-signals", for which the relay passes back a readable feed, is reported as
    working; "clouded-judgement", for which it passes back answer 403, as failing with "The source answered
    with HTTP status 403"; each link was asked of the relay once and neither host was asked directly.
    """
    newsletter = rss("Stealing Signals", [one_post("https://bengretch.substack.com/p/signals")])
    relay = StandInRelay(
        {
            STEALING_SIGNALS.url: relay_feed(newsletter),
            CLOUDED_JUDGEMENT.url: host_answer(403, b"forbidden"),
        }
    )
    hosts = {
        STEALING_SIGNALS.url: RecordingHost(turned_away(403)),
        CLOUDED_JUDGEMENT.url: RecordingHost(turned_away(403)),
    }
    transport = routing_transport(relay, hosts)
    fetcher = LinkFetcher(httpx.Client(transport=transport), clock=lambda: 1000.0)
    config = BLOG_CONFIG.model_copy(update={"sources": (STEALING_SIGNALS, CLOUDED_JUDGEMENT)})

    report = check_links(config, fetcher)

    assert report.working == ("stealing-signals",)
    assert report.failing == (LinkFailure("clouded-judgement", "The source answered with HTTP status 403"),)
    assert relay.asked_links() == [STEALING_SIGNALS.url, CLOUDED_JUDGEMENT.url]
    assert all(host.requests == [] for host in hosts.values())
