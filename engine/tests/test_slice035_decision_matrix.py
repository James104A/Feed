"""A broken source link cannot stop the refresh: decision matrix R1 to R3 (SLICE-035).

The cases are copied from `decision_matrix.cases` in the slice's spec.json, one row per case. Each runs the
real `run_refresh` with the real `HttpFetcher` on a mock transport, so nothing reaches a network (ADR-0004).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import NamedTuple

import httpx
import pytest

from feed_engine.config import Source
from slice034_scaffolding import Broken, item_id, one_post
from slice035_scaffolding import GOOD_POST, failing, refresh_sources

INVALID_LINK = "https://999.1.1.1/feed.xml"
READABLE_LINK = "https://example.com/feed.xml"
OWN_POST = "https://example.com/post/1"
OWN_TITLE = "Local library extends opening hours"


class Case(NamedTuple):
    """One decision matrix case: its two conditions, and the error kind the failing reason names."""

    link_can_be_requested: bool
    read_breaks: bool
    kind: str | None


CASES = [
    pytest.param(Case(False, True, "InvalidURL"), id="R1-1"),
    pytest.param(Case(False, False, "InvalidURL"), id="R1-2"),
    pytest.param(Case(True, True, "StreamConsumed"), id="R2-1"),
    pytest.param(Case(True, False, None), id="R3-1"),
]


@pytest.mark.parametrize("case", CASES)
def test_decision_matrix_r1_to_r3(
    case: Case,
    rss: Callable[..., bytes],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """FR-01, FR-02, FR-03, INV-01, INV-02, INV-04: each case ends with a built feed, as the spec says."""
    own_feed = rss("Own Blog", [{**one_post(OWN_POST), "title": OWN_TITLE}])

    def answer(request: httpx.Request) -> httpx.Response:
        if case.read_breaks:
            return httpx.Response(200, stream=Broken(httpx.StreamConsumed()))
        return httpx.Response(200, content=own_feed if case.link_can_be_requested else b"")

    source = Source(
        id="broken-blog", url=READABLE_LINK if case.link_can_be_requested else INVALID_LINK, topic="ai"
    )

    feed = refresh_sources(rss, source, answer)

    assert_valid_feed(feed)
    shown = {item["id"] for item in feed["items"]}
    assert item_id(GOOD_POST) in shown
    if case.kind is None:
        assert item_id(OWN_POST) in shown
        assert failing(feed) == {}
    else:
        reasons = failing(feed)
        assert reasons == {"broken-blog": f"The source could not be fetched ({case.kind})"}
        assert "\n" not in reasons["broken-blog"]
        assert len(reasons["broken-blog"]) <= 300
        assert item_id(OWN_POST) not in shown
