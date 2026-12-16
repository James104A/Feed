"""Scenario AC-17 of SLICE-039: the settings check reports a relayed source with no relay address.

Runs the real `config_problems` on a source list written to a temporary folder; nothing reaches a network.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from feed_engine.config_check import config_problems
from slice039_scaffolding import NEWSLETTERS, write_source_list


def test_ac17_a_relayed_source_with_no_relay_address_is_reported(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """AC-17 (FR-14): "stealing-signals" has relay: true and the source list sets no relay_url; the check
    reports it at the line of its relay setting, and the check changes nothing."""
    monkeypatch.chdir(tmp_path)  # the check prints the file name as it was given: "feeds.yaml"
    write_source_list(
        tmp_path,
        [{"id": "stealing-signals", "url": NEWSLETTERS["stealing-signals"], "relay": True}],
        relay_url=None,
    )
    path = Path("feeds.yaml")
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    assert "relay_url" not in text
    line = next(number for number, content in enumerate(lines, start=1) if "relay: true" in content)
    before = {entry.name: entry.read_bytes() for entry in tmp_path.iterdir()}

    problems = config_problems(path)

    expected = (
        f"feeds.yaml line {line}: source stealing-signals has relay: true but settings.relay_url is not set"
    )
    assert [problem for problem in problems if "relay" in problem] == [expected]
    assert {entry.name: entry.read_bytes() for entry in tmp_path.iterdir()} == before
