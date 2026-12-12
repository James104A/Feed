"""Scenario AC-04 of SLICE-036: a source that answers with a check that the visitor is a person
stays failing.

The refresh runs the real `run_refresh` with the real `HttpFetcher` on a mock transport, so nothing reaches
a network (ADR-0004).
"""

from __future__ import annotations

from collections.abc import Callable

import httpx

from feed_engine.config import Source
from slice034_scaffolding import item_id
from slice035_scaffolding import GOOD_POST, failing, refresh_sources
from slice036_scaffolding import PERSON_CHECK_PAGE, RecordingHost, asked_as_feed_reader

CLOUDED_JUDGEMENT = Source(
    id="clouded-judgement", url="https://cloudedjudgement.substack.com/feed", topic="ai"
)


def test_ac04_a_source_that_answers_with_a_person_check_stays_failing(
    rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-04 (FR-05, FR-07, INV-03): the host answers 200 with a page asking the visitor to prove they are a
    person; "clouded-judgement" is listed with "The source did not return a readable RSS or Atom feed", and
    the item from "good-blog" is in a valid feed.
    """
    host = RecordingHost(lambda request: httpx.Response(200, content=PERSON_CHECK_PAGE))

    feed = refresh_sources(rss, CLOUDED_JUDGEMENT, host)

    assert_valid_feed(feed)
    assert failing(feed) == {"clouded-judgement": "The source did not return a readable RSS or Atom feed"}
    assert item_id(GOOD_POST) in {item["id"] for item in feed["items"]}
    assert [str(request.url) for request in host.requests] == [CLOUDED_JUDGEMENT.url]
    assert all(asked_as_feed_reader(request) for request in host.requests)
