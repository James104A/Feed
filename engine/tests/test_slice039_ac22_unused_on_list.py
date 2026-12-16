"""Scenario AC-22 of SLICE-039: the project's checks fail when the relay's list holds a link no relayed
source uses.

Runs the real `relay_list_problems` on files written to a temporary folder; nothing reaches a network.
"""

from __future__ import annotations

import json
from pathlib import Path

from feed_engine.relay_list import relay_list_problems
from slice039_scaffolding import NEWSLETTERS, write_source_list

UNUSED = "https://www.oneusefulthing.org/feed"


def test_ac22_a_listed_link_no_relayed_source_uses_fails_the_checks(tmp_path: Path) -> None:
    """AC-22 (FR-18): the list holds an extra link no source with relay: true uses; the checks fail with
    exactly that link named, and only that problem is reported."""
    config = write_source_list(
        tmp_path,
        [{"id": "stealing-signals", "url": NEWSLETTERS["stealing-signals"], "relay": True}],
    )
    relay_feeds = tmp_path / "relay-feeds.json"
    relay_feeds.write_text(
        json.dumps(
            {"allowedFeeds": [NEWSLETTERS["stealing-signals"], UNUSED], "userAgent": "", "accept": ""}
        ),
        encoding="utf-8",
    )
    before = (config.read_bytes(), relay_feeds.read_bytes())

    problems = relay_list_problems(config, relay_feeds)

    assert problems == [
        f"The relay's list of allowed feeds holds a link no source with relay: true uses: {UNUSED}"
    ]
    assert (config.read_bytes(), relay_feeds.read_bytes()) == before
