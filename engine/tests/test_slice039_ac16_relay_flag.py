"""Scenario AC-16 of SLICE-039: the settings check reports a relay setting that is not true or false.

The check runs the real `config_problems` on a written source list and interests file; nothing else is
read and nothing reaches a network (ADR-0004).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from feed_engine.config_check import config_problems
from slice039_scaffolding import RELAY_URL

RELAY_LINE = 48


def source_list_with_relay_on_line(line: int) -> str:
    """A source list whose third source in its third topic has `relay: "sometimes"` on `line`."""
    head = [
        "settings:",
        "  window_hours: 36",
        "  max_items: 60",
        f"  relay_url: {RELAY_URL}",
        "topics:",
    ]
    for number in range(3):
        head += [f"  - id: topic{number}", f"    label: Topic {number}", "    sources:"]
        count = 3 if number == 2 else 1
        for index in range(count):
            last = number == 2 and index == 2
            name = "stealing-signals" if last else f"blog-{number}-{index}"
            head += [f"      - id: {name}", f"        url: https://example.com/{name}/feed.xml"]
    padding = [f"        # a comment line {n}" for n in range(line - len(head) - 1)]
    return "\n".join([*head, *padding, '        relay: "sometimes"']) + "\n"


@pytest.mark.parametrize("written", ['"sometimes"', '"yes"', '"true"', "1", "0"])
def test_ac16_only_a_yaml_true_or_false_is_a_relay_setting(tmp_path: Path, written: str) -> None:
    """AC-16 (FR-13): text or a number that a lenient reader would turn into true or false is reported too."""
    text = source_list_with_relay_on_line(RELAY_LINE).replace('"sometimes"', written)
    feeds = tmp_path / "feeds.yaml"
    feeds.write_text(text, encoding="utf-8")
    (tmp_path / "interests.md").write_text("I follow new AI tools.\n", encoding="utf-8")

    assert config_problems(feeds) == [f"{feeds} line 48: topics[2].sources[2].relay must be true or false"]


def test_ac16_the_settings_check_reports_a_relay_setting_that_is_not_true_or_false(tmp_path: Path) -> None:
    """AC-16 (FR-13): relay: "sometimes" on line 48 gives exactly one problem, the spec's line, and the
    source list is left as it was.
    """
    text = source_list_with_relay_on_line(RELAY_LINE)
    feeds = tmp_path / "feeds.yaml"
    feeds.write_text(text, encoding="utf-8")
    (tmp_path / "interests.md").write_text("I follow new AI tools.\n", encoding="utf-8")
    assert text.splitlines()[RELAY_LINE - 1] == '        relay: "sometimes"'

    problems = config_problems(feeds)

    # FR-13: the exact line, with the source list's file name and the topic and source positions.
    assert problems == [f"{feeds} line 48: topics[2].sources[2].relay must be true or false"]
    # A report changes nothing: the source list is byte for byte what was written.
    assert feeds.read_text(encoding="utf-8") == text
