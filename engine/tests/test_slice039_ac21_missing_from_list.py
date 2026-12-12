"""Scenario AC-21 of SLICE-039: the checks fail when a relayed source is missing from the relay's list.

`relay_list_problems` runs on a source list and a relay list written to a temporary folder.
"""

from __future__ import annotations

import json
from pathlib import Path

from feed_engine.relay_list import relay_list_problems

NET_INTEREST = "https://www.netinterest.co/feed"
OTHER = "https://other.substack.com/feed"
FEEDS = (
    "settings:\n"
    "  window_hours: 36\n"
    "  max_items: 60\n"
    "  relay_url: https://feed.example.com/api/relay\n"
    "topics:\n"
    "  - id: news\n"
    "    label: News\n"
    "    sources:\n"
    "      - id: net-interest\n"
    f"        url: {NET_INTEREST}\n"
    "        relay: true\n"
    "      - id: other\n"
    f"        url: {OTHER}\n"
    "        relay: true\n"
)


def test_ac21_the_projects_checks_fail_when_a_relayed_source_is_missing_from_the_relays_list(
    tmp_path: Path,
) -> None:
    """AC-21 (FR-17): "net-interest" has relay: true and its link is not on the relay's list, so the checks
    give exactly the spec's line; the two files are left as they were.
    """
    feeds = tmp_path / "feeds.yaml"
    feeds.write_text(FEEDS, encoding="utf-8")
    relay_feeds = tmp_path / "relay-feeds.json"
    listed = json.dumps({"allowedFeeds": [OTHER], "userAgent": "agent", "accept": "application/rss+xml"})
    relay_feeds.write_text(listed, encoding="utf-8")

    problems = relay_list_problems(feeds, relay_feeds)

    assert problems == [
        "feeds.yaml: source net-interest has relay: true"
        " but its link is not on the relay's list of allowed feeds"
    ]
    assert feeds.read_text(encoding="utf-8") == FEEDS
    assert relay_feeds.read_text(encoding="utf-8") == listed
