"""Scenario AC-08 of SLICE-036: the weekly link check asks as a feed reader and reports a refused link.

The check runs the real `check_links` with the real `LinkFetcher` on a mock transport, so nothing reaches a
network (ADR-0004).
"""

from __future__ import annotations

from collections.abc import Callable

import httpx

from feed_engine.config import Source
from feed_engine.link_check import LinkFailure, LinkFetcher, check_links
from shared_scaffolding import BLOG_CONFIG
from slice034_scaffolding import one_post
from slice036_scaffolding import RecordingHost, asked_as_feed_reader, feed_reader_only, turned_away

STEALING_SIGNALS = Source(id="stealing-signals", url="https://bengretch.substack.com/feed", topic="ai")
CLOUDED_JUDGEMENT = Source(
    id="clouded-judgement", url="https://cloudedjudgement.substack.com/feed", topic="ai"
)


def test_ac08_the_weekly_link_check_asks_as_a_feed_reader_and_reports_a_refused_link(
    rss: Callable[..., bytes],
) -> None:
    """AC-08 (FR-01, INV-01): "stealing-signals", served only to a feed reader, is reported as working, and
    "clouded-judgement", whose host turns away every request, is failing with "The source answered with HTTP
    status 403"; each link was asked for as a feed reader with the reader identity.
    """
    newsletter = rss("Stealing Signals", [one_post("https://bengretch.substack.com/p/signals")])
    hosts = {
        STEALING_SIGNALS.url: RecordingHost(feed_reader_only(newsletter)),
        CLOUDED_JUDGEMENT.url: RecordingHost(turned_away(403)),
    }

    def serve(request: httpx.Request) -> httpx.Response:
        return hosts[str(request.url)](request)

    fetcher = LinkFetcher(httpx.Client(transport=httpx.MockTransport(serve)), clock=lambda: 1000.0)
    config = BLOG_CONFIG.model_copy(update={"sources": (STEALING_SIGNALS, CLOUDED_JUDGEMENT)})

    report = check_links(config, fetcher)

    assert report.working == ("stealing-signals",)
    assert report.failing == (LinkFailure("clouded-judgement", "The source answered with HTTP status 403"),)
    for url, host in hosts.items():
        assert [str(request.url) for request in host.requests] == [url]
        assert all(asked_as_feed_reader(request) for request in host.requests)
