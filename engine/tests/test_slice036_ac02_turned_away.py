"""Scenario AC-02 of SLICE-036: a source its host turns away stays failing and the refresh completes.

The refresh runs the real `run_refresh` with the real `HttpFetcher` on a mock transport, so nothing reaches
a network (ADR-0004).
"""

from __future__ import annotations

from collections.abc import Callable

from feed_engine.config import Source
from slice034_scaffolding import item_id
from slice035_scaffolding import GOOD_POST, failing, refresh_sources
from slice036_scaffolding import RecordingHost, asked_as_feed_reader, turned_away

CLOUDED_JUDGEMENT = Source(
    id="clouded-judgement", url="https://cloudedjudgement.substack.com/feed", topic="ai"
)


def test_ac02_a_source_its_host_turns_away_stays_failing_and_the_refresh_completes(
    rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-02 (FR-04, FR-07, INV-03): "clouded-judgement" is listed with "The source answered with HTTP status
    403", the item from "good-blog" is in a valid feed, and its host was asked for its feed once.
    """
    host = RecordingHost(turned_away(403))

    feed = refresh_sources(rss, CLOUDED_JUDGEMENT, host)

    assert_valid_feed(feed)
    assert failing(feed) == {"clouded-judgement": "The source answered with HTTP status 403"}
    assert item_id(GOOD_POST) in {item["id"] for item in feed["items"]}
    assert [str(request.url) for request in host.requests] == [CLOUDED_JUDGEMENT.url]
    assert all(asked_as_feed_reader(request) for request in host.requests)
