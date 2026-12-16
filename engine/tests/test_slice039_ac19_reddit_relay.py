"""Scenario AC-19 of SLICE-039: the settings check refuses the relay for a Reddit source.

Runs `config_problems` on a source list named "feeds.yaml" in a temporary folder; nothing reaches a network
(ADR-0004).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from feed_engine.config_check import config_problems
from slice039_scaffolding import RELAY_URL
from test_slice014_decision_matrix import snapshot

FILLER = "".join(f"      - {{ id: blog-{n}, url: https://blog{n}.example/feed.xml }}\n" for n in range(1, 17))


def source_list(reddit_source: str) -> str:
    """A source list whose "reddit-steelers" source is on line 31 (the line `reddit_source` gives)."""
    return (
        "settings:\n"
        "  window_hours: 36\n"
        "  max_items: 60\n"
        f"  relay_url: {RELAY_URL}\n"
        "topics:\n"
        "  - id: steelers\n"
        "    label: Steelers\n"
        "    sources:\n"
        f"{FILLER}"  # lines 9 to 24
        "      - id: steelers-depot\n"
        "        url: https://steelersdepot.com/feed/\n"
        "        max_items: 10\n"
        "        paywalled: false\n"
        "        min_score: 10\n"
        "        kind: feed\n"
        f"{reddit_source}"
    )


def test_ac19_the_settings_check_refuses_the_relay_for_a_reddit_source(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """AC-19 (FR-16): "reddit-steelers" has relay: true on line 31; the settings check reports exactly
    "feeds.yaml line 31: source reddit-steelers is a Reddit source and cannot be read through the relay",
    and the check changes nothing in the folder.
    """
    monkeypatch.chdir(tmp_path)
    reddit = "      - { id: reddit-steelers, kind: reddit, subreddit: steelers, relay: true }\n"
    text = source_list(reddit)
    Path("feeds.yaml").write_text(text, encoding="utf-8")
    Path("interests.md").write_text("I follow the Steelers.\n", encoding="utf-8")
    assert "reddit-steelers" in text.splitlines()[30]  # line 31
    before = snapshot(tmp_path)

    problems = config_problems(Path("feeds.yaml"))

    assert problems == [
        "feeds.yaml line 31: source reddit-steelers is a Reddit source and cannot be read through the relay"
    ]
    assert snapshot(tmp_path) == before  # a refusal changes nothing


def test_ac19_the_same_source_without_relay_is_not_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """AC-19 (FR-16): the control: "reddit-steelers" without relay: true gives no problem."""
    monkeypatch.chdir(tmp_path)
    Path("feeds.yaml").write_text(
        source_list("      - { id: reddit-steelers, kind: reddit, subreddit: steelers }\n"), encoding="utf-8"
    )
    Path("interests.md").write_text("I follow the Steelers.\n", encoding="utf-8")

    assert config_problems(Path("feeds.yaml")) == []
