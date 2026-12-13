"""Scenario AC-12 of SLICE-039: text the relay sends never becomes a reason.

The refresh runs the real `run_refresh` with the real `HttpFetcher` on a mock transport, so nothing reaches
a network or the relay itself (ADR-0004).
"""

from __future__ import annotations

from collections.abc import Callable

import httpx

from feed_engine.config import Source
from slice035_scaffolding import failing, refresh_sources
from slice039_scaffolding import NEWSLETTERS, RELAY_URL, StandInRelay, relay_failure

MAX_REASON_CHARS = 300
STEALING_SIGNALS_LINK = NEWSLETTERS["stealing-signals"]
STEALING_SIGNALS = Source(id="stealing-signals", url=STEALING_SIGNALS_LINK, topic="ai", relay_url=RELAY_URL)
RELAY_MESSAGE = ("Relay says: the newsletter exploded at " + STEALING_SIGNALS_LINK + " ") * 200


def test_ac12_text_the_relay_sends_never_becomes_a_reason(rss: Callable[..., bytes]) -> None:
    """AC-12 (FR-11, INV-12): a 502 naming an undefined failure kind and a 10,000-character message is
    judged as the host's answer: only its number is shown, on one line, with none of the relay's text."""
    assert len(RELAY_MESSAGE) >= 10_000
    relay = StandInRelay({STEALING_SIGNALS_LINK: relay_failure(502, "meltdown", RELAY_MESSAGE.encode())})

    def answer(request: httpx.Request) -> httpx.Response:
        return relay(request)

    feed = refresh_sources(rss, STEALING_SIGNALS, answer)

    reasons = failing(feed)
    assert reasons == {"stealing-signals": "The source answered with HTTP status 502"}
    reason = reasons["stealing-signals"]
    assert "\n" not in reason
    assert len(reason) <= MAX_REASON_CHARS
    assert RELAY_MESSAGE not in reason
    assert "Relay says" not in reason
    assert "meltdown" not in reason
    assert STEALING_SIGNALS_LINK not in reason
    # The relay was asked once for the source's link, and the source's own host was not asked (INV-07).
    assert relay.asked_links() == [STEALING_SIGNALS_LINK]
