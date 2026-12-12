"""Scenario AC-01 of SLICE-036: a newsletter whose host serves only feed readers is read.

The refresh runs the real `run_refresh` with the real `HttpFetcher` on a mock transport, so nothing reaches
a network (ADR-0004).
"""

from __future__ import annotations

from collections.abc import Callable

from feed_engine.config import Source
from slice034_scaffolding import item_id, one_post
from slice035_scaffolding import failing, refresh_sources
from slice036_scaffolding import (
    FEED_FORMATS,
    RecordingHost,
    asked_as_feed_reader,
    carries_identity,
    feed_reader_only,
)

STEALING_SIGNALS = Source(id="stealing-signals", url="https://bengretch.substack.com/feed", topic="ai")
NEWSLETTER_POST = "https://bengretch.substack.com/p/signals-of-the-week"
NEWSLETTER_TITLE = "Signals of the week in consumer technology"


def test_ac01_a_newsletter_whose_host_serves_only_feed_readers_is_read(
    rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-01 (FR-01, INV-01, INV-02): the host serves its one item only to a feed reader; the item is in the
    feed, the source is not failing, and its one request carried the reader identity and asked for RSS, Atom
    and XML feeds.
    """
    newsletter = rss("Stealing Signals", [{**one_post(NEWSLETTER_POST), "title": NEWSLETTER_TITLE}])
    host = RecordingHost(feed_reader_only(newsletter))

    feed = refresh_sources(rss, STEALING_SIGNALS, host)

    assert_valid_feed(feed)
    assert item_id(NEWSLETTER_POST) in {item["id"] for item in feed["items"]}
    assert "stealing-signals" not in failing(feed)
    (request,) = host.requests
    assert str(request.url) == STEALING_SIGNALS.url
    assert carries_identity(request)
    assert all(kind in request.headers["accept"] for kind in FEED_FORMATS)
    assert asked_as_feed_reader(request)
