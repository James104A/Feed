"""The decision matrix of SLICE-039, rules R1 to R10 (the refresh's side); R11 to R13 are in Vitest.

The cases are `fixtures/slice039_matrix_cases.json`, a copy of the cell's `matrix-cases.json`, which holds all
112 cases of R1 to R13. Each case of R1 to R10 turns into one call of the real `run_refresh` with the real
`HttpFetcher` on a mock transport that holds a stand-in relay and stand-in hosts, so nothing reaches a network
or the relay itself (ADR-0004). Each case is asserted for its outcome, its exact message and its side effects;
a refusal leaves the feed's other source as it is and asks no host directly (INV-07).
"""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any, NamedTuple

import httpx
import pytest

from feed_engine.config import Source
from feed_engine.fetch import HttpFetcher
from feed_engine.refresh import run_refresh
from shared_scaffolding import BLOG_CONFIG, NOW
from slice034_scaffolding import item_id, one_post
from slice035_scaffolding import GOOD_BLOG, GOOD_POST, GOOD_TITLE, failing
from slice036_scaffolding import RecordingHost, asked_as_feed_reader
from slice039_scaffolding import (
    NEWSLETTERS,
    RELAY_URL,
    RelayAnswer,
    StandInRelay,
    host_answer,
    relay_failure,
    relay_feed,
    routing_transport,
)

CASES: list[dict[str, Any]] = json.loads(
    (Path(__file__).parent / "fixtures" / "slice039_matrix_cases.json").read_text(encoding="utf-8")
)
PLAN_CASE_IDS = [
    *(f"R1-{number}" for number in range(1, 29)),
    *(f"R2-{number}" for number in range(1, 15)),
    *(f"R3-{number}" for number in range(1, 8)),
    *(f"R{rule}-1" for rule in range(4, 11)),
    *(f"R11-{number}" for number in range(1, 29)),
    *(f"R12-{number}" for number in range(1, 13)),
    *(f"R13-{number}" for number in range(1, 17)),
]
REFRESH_CASES = [case for case in CASES if case["rule"] in {f"R{number}" for number in range(1, 11)}]

LINK = NEWSLETTERS["stealing-signals"]
POST = "https://bengretch.substack.com/p/signals"
TITLE = "Signals from the quarter"
NOT_A_FEED = b"<html><body>This page is not a feed.</body></html>"
NOT_ON_THE_LIST = b"This feed is not on the relay's list."
STATUS_REFUSED = 403
# The reason a direct read of the host's answer gives today (R1 reads the host directly).
DIRECT_REASONS = {
    "Feed": None,
    "Refused": "The source answered with HTTP status 403",
    "Not a feed": "The source did not return a readable RSS or Atom feed",
    "Over 5 MB": "The source sent more than 5 MB",
    "Too slow": "The source timed out after 15 seconds",
    "Unreachable": "Could not connect to the source",
    "Other failure": "The source could not be fetched (RemoteProtocolError)",
}


class Outcome(NamedTuple):
    """What one case's refresh did: the feed it built, the relay and the newsletter's host as asked."""

    feed: dict[str, Any]
    relay: StandInRelay
    host: RecordingHost


def host_reply(answer: str, newsletter: bytes) -> Callable[[httpx.Request], httpx.Response]:
    """The newsletter's own host, answering as the case's "Feed host answer" says."""

    def reply(request: httpx.Request) -> httpx.Response:
        if answer == "Feed":
            return httpx.Response(200, content=newsletter)
        if answer == "Refused":
            return httpx.Response(STATUS_REFUSED, content=b"forbidden")
        if answer == "Not a feed":
            return httpx.Response(200, content=NOT_A_FEED)
        if answer == "Over 5 MB":
            return httpx.Response(200, content=b"a" * 5_000_001)
        if answer == "Too slow":
            raise httpx.ReadTimeout("no answer", request=request)
        if answer == "Unreachable":
            raise httpx.ConnectError("connection refused", request=request)
        raise httpx.RemoteProtocolError("broken answer", request=request)

    return reply


def relay_reply(answer: str, on_list: bool, reachable: bool, newsletter: bytes) -> RelayAnswer:
    """What the stand-in relay answers for the source's link, from the case's conditions."""
    if not reachable:
        return RelayAnswer(0, connect_error=True)
    if not on_list:
        return relay_failure(403, "not-allowed", NOT_ON_THE_LIST)
    return {
        "Feed": relay_feed(newsletter),
        "Refused": host_answer(STATUS_REFUSED, b"forbidden"),
        "Not a feed": host_answer(200, NOT_A_FEED),
        "Over 5 MB": relay_failure(502, "too-large"),
        "Too slow": relay_failure(504, "too-slow"),
        "Unreachable": relay_failure(502, "unreachable"),
        "Other failure": relay_failure(502, "failed"),
    }[answer]


def run_case(case: dict[str, Any], rss: Callable[..., bytes]) -> Outcome:
    """Turn a case's conditions into one refresh of the newsletter beside "good-blog"."""
    conditions = case["conditions"]
    answer = conditions["Feed host answer"]
    relayed = conditions["Source has relay true"] == "Yes"
    newsletter = rss("Stealing Signals", [{**one_post(POST), "title": TITLE}])
    good_feed = rss("Good Blog", [{**one_post(GOOD_POST), "title": GOOD_TITLE}])
    relay = StandInRelay(
        {
            LINK: relay_reply(
                answer,
                conditions["Link on the relay's list"] == "Yes",
                conditions["Relay reachable"] == "Yes",
                newsletter,
            )
        }
    )
    host = RecordingHost(host_reply(answer, newsletter))
    good = RecordingHost(lambda request: httpx.Response(200, content=good_feed))
    transport = routing_transport(relay, {LINK: host, GOOD_BLOG.url: good})
    source = Source(id="stealing-signals", url=LINK, topic="ai", relay_url=RELAY_URL if relayed else None)
    config = BLOG_CONFIG.model_copy(update={"sources": (source, GOOD_BLOG)})

    feed = run_refresh(config, HttpFetcher(httpx.Client(transport=transport)), NOW)

    assert good.requests, "the refresh read the other source"
    return Outcome(feed, relay, host)


def test_the_copy_holds_every_case_the_plan_names() -> None:
    """R1 to R13: the cases read are the matrix's 112, each once, with the rule its id names."""
    assert [case["id"] for case in CASES] == PLAN_CASE_IDS
    assert len(CASES) == 112
    assert all(case["id"].startswith(case["rule"] + "-") for case in CASES)


@pytest.mark.parametrize("case", REFRESH_CASES, ids=[case["id"] for case in REFRESH_CASES])
def test_decision_matrix_cases(
    case: dict[str, Any],
    rss: Callable[..., bytes],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """R1 to R10 (FR-01, FR-02, FR-03, FR-06, FR-07, FR-08, FR-09, FR-10, FR-11, INV-07, INV-12): each case
    gives the matrix's outcome, its exact message and its side effects; a refusal changes nothing."""
    outcome = run_case(case, rss)
    feed = outcome.feed
    rule = case["rule"]

    assert_valid_feed(feed)
    shown = {item["id"] for item in feed["items"]}
    assert item_id(GOOD_POST) in shown  # "other sources still appear"
    if rule == "R1":  # FR-02: read directly as today; the relay is not asked.
        assert outcome.relay.requests == []
        assert [str(request.url) for request in outcome.host.requests] == [LINK]
        reason = DIRECT_REASONS[case["conditions"]["Feed host answer"]]
        assert failing(feed) == ({} if reason is None else {"stealing-signals": reason})
        assert (item_id(POST) in shown) == (reason is None)
        return
    # R2 to R10 (FR-01, INV-07): the relay is asked once, for exactly the link, as a feed reader, and the
    # newsletter's own host is not asked at all.
    assert outcome.relay.asked_links() == [LINK]
    assert [request.method for request in outcome.relay.requests] == ["GET"]
    assert all(asked_as_feed_reader(request) for request in outcome.relay.requests)
    assert outcome.host.requests == []
    message = case["message"].replace("<status>", str(STATUS_REFUSED))
    if rule == "R4":  # FR-01, FR-03: the items appear, nothing fails.
        assert message == ""
        assert failing(feed) == {}
        assert item_id(POST) in shown
    else:  # the source is left out and listed with the case's exact one-line message.
        assert message
        assert failing(feed) == {"stealing-signals": message}
        assert item_id(POST) not in shown
        assert "\n" not in message
        assert len(message) <= 300
        assert LINK not in message
