"""Scenario AC-23 of SLICE-039: the three newsletters are relayed and the relay's list matches them exactly.

Reads the project's own `feeds.yaml` and `web/src/relay/relay-feeds.json` as this slice leaves them and runs
the project's own checks on them; nothing is written and nothing reaches a network (ADR-0004).
"""

from __future__ import annotations

import json
from urllib.parse import urlsplit

import yaml

from feed_engine.config_check import config_problems
from feed_engine.relay_list import RELAY_FEEDS_FILE, relay_list_problems
from refresh_workflow import REPO_ROOT

FEEDS = REPO_ROOT / "feeds.yaml"
RELAY_FEEDS = REPO_ROOT / RELAY_FEEDS_FILE
RELAYED = ["stealing-signals", "clouded-judgement", "fintech-business-weekly"]
ALLOWED = [
    "https://bengretch.substack.com/feed",
    "https://cloudedjudgement.substack.com/feed",
    "https://fintechbusinessweekly.substack.com/feed",
]


def sources_in(document: dict[str, object]) -> list[dict[str, object]]:
    """Every source of every topic in the parsed source list, in file order."""
    topics = document["topics"]
    assert isinstance(topics, list)
    return [source for topic in topics for source in topic["sources"]]


def test_ac23_the_three_newsletters_are_relayed_and_the_relays_list_matches_them_exactly() -> None:
    """AC-23 (FR-19, INV-02): exactly "stealing-signals", "clouded-judgement" and "fintech-business-weekly"
    have relay: true, relay_url is an https address on Feed's Vercel site, the relay's list holds exactly the
    three newsletters' links, and the project's checks pass on the files as they stand.
    """
    before = (FEEDS.read_bytes(), RELAY_FEEDS.read_bytes())
    document = yaml.safe_load(FEEDS.read_text(encoding="utf-8"))

    # FR-19: the sources marked for the relay, no others, each marked with the boolean true.
    relayed = [source for source in sources_in(document) if "relay" in source]
    assert [source["id"] for source in relayed] == RELAYED
    assert all(source["relay"] is True for source in relayed)

    # FR-19: relay_url is the relay's address on Feed's own Vercel site (ADR-0012, ADR-0013).
    relay_url = document["settings"]["relay_url"]
    assert isinstance(relay_url, str)
    assert relay_url.startswith("https://")
    address = urlsplit(relay_url)
    assert address.hostname is not None
    assert address.hostname.endswith(".vercel.app")
    assert address.path == "/api/relay"
    assert len(relay_url) <= 200

    # INV-02: the relay's list is part of the project's reviewed files and holds exactly these links.
    listed = json.loads(RELAY_FEEDS.read_text(encoding="utf-8"))["allowedFeeds"]
    assert listed == ALLOWED
    assert [source["url"] for source in relayed] == ALLOWED

    # The project's checks pass, and running them changes nothing.
    assert relay_list_problems(FEEDS, RELAY_FEEDS) == []
    assert config_problems(FEEDS) == []
    assert (FEEDS.read_bytes(), RELAY_FEEDS.read_bytes()) == before
