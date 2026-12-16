"""Scenario AC-18 of SLICE-039: the settings check reports a relay address it will not use.

Runs the real `config_problems` on a source list named "feeds.yaml" in a temporary folder, with the file
name as the settings check prints it; nothing else is read and nothing reaches a network (ADR-0004).
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from feed_engine.config_check import config_problems
from slice039_scaffolding import NEWSLETTERS
from test_slice014_decision_matrix import snapshot

RELAY_URL_LINE = 21
PROBLEM = (
    f"feeds.yaml line {RELAY_URL_LINE}: "
    "relay_url must be an https address of at most 200 characters with no ?, # or @"
)
TOO_LONG = "https://feed.example.com/" + "a" * (201 - len("https://feed.example.com/"))
BAD_ADDRESSES = [
    "http://feed.example.com/api/relay",
    "https://feed.example.com/api/relay?key=1",
    "https://user@feed.example.com/api/relay",
    "https://feed.example.com/api/relay#top",
    TOO_LONG,
]


def source_list(address: str) -> str:
    """A source list whose `relay_url` is `address`, written on line 21, with one relayed source."""
    head = ["settings:", "  window_hours: 36", "  max_items: 60"]
    padding = [f"  # a comment line {number}" for number in range(RELAY_URL_LINE - len(head) - 1)]
    tail = [
        "topics:",
        "  - id: news",
        "    label: News",
        "    sources:",
        f"      - {{ id: stealing-signals, url: {NEWSLETTERS['stealing-signals']}, relay: true }}",
    ]
    return "\n".join([*head, *padding, f"  relay_url: {json.dumps(address)}", *tail]) + "\n"


@pytest.mark.parametrize("address", BAD_ADDRESSES, ids=["http", "query", "user", "fragment", "201-long"])
def test_ac18_the_settings_check_reports_a_relay_address_it_will_not_use(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, address: str
) -> None:
    """AC-18 (FR-15, INV-09): relay_url on line 21 that is not https, holds "?", "@" or "#", or has 201
    characters is reported as "feeds.yaml line 21: relay_url must be an https address of at most 200
    characters with no ?, # or @", as the only problem, and the check changes nothing in the folder.
    """
    monkeypatch.chdir(tmp_path)
    text = source_list(address)
    Path("feeds.yaml").write_text(text, encoding="utf-8")
    Path("interests.md").write_text("I follow newsletters about technology.\n", encoding="utf-8")
    assert text.splitlines()[RELAY_URL_LINE - 1].startswith("  relay_url: ")
    before = snapshot(tmp_path)

    problems = config_problems(Path("feeds.yaml"))

    assert problems == [PROBLEM]
    assert snapshot(tmp_path) == before  # a report changes nothing


def test_ac18_an_https_address_of_200_characters_is_not_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """AC-18 (FR-15, INV-09): the control: an https address of exactly 200 characters with no "?", "#" or "@"
    gives no problem, so the limit is the one the spec names."""
    monkeypatch.chdir(tmp_path)
    address = "https://feed.example.com/" + "a" * (200 - len("https://feed.example.com/"))
    assert len(address) == 200
    Path("feeds.yaml").write_text(source_list(address), encoding="utf-8")
    Path("interests.md").write_text("I follow newsletters about technology.\n", encoding="utf-8")

    assert config_problems(Path("feeds.yaml")) == []
