"""Scenario AC-02 of SLICE-039, the identity half: the relay asks hosts with the engine's own identity.

Reads the file the relay is built with (`web/src/relay/relay-feeds.json`) and compares it with the engine's
`USER_AGENT` and `FEED_ACCEPT`; nothing reaches a network.
"""

from __future__ import annotations

import json
from pathlib import Path

from feed_engine.fetch import FEED_ACCEPT, USER_AGENT
from feed_engine.relay_list import RELAY_FEEDS_FILE

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_ac02_the_relays_identity_and_feed_formats_equal_the_engines() -> None:
    """AC-02 (FR-04, INV-04, INV-05, INV-06, INV-08): the relay asks a host as the refresh does, so its
    identity and feed formats equal `USER_AGENT` and `FEED_ACCEPT`; the file holds nothing else secret."""
    settings = json.loads((PROJECT_ROOT / RELAY_FEEDS_FILE).read_text(encoding="utf-8"))

    assert USER_AGENT
    assert FEED_ACCEPT
    assert settings["userAgent"] == USER_AGENT
    assert settings["accept"] == FEED_ACCEPT
    # INV-08: the relay's file holds only its list, identity and formats; no key, password or sign-in.
    assert set(settings) == {"allowedFeeds", "userAgent", "accept"}
