"""Scenarios AC-21 and AC-22 of SLICE-039 through the project's own check, `feed-engine check-config`.

The command runs on a source list, an interests file and a relay list written to a temporary folder, the relay
list in the place the project keeps it (`web/src/relay/relay-feeds.json` beside the source list); nothing
reaches a network (ADR-0004).
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from feed_engine.cli import main
from feed_engine.relay_list import RELAY_FEEDS_FILE
from slice039_scaffolding import NEWSLETTERS, write_source_list

NET_INTEREST = "https://www.netinterest.co/feed"
UNUSED = "https://www.oneusefulthing.org/feed"
SIGNALS = NEWSLETTERS["stealing-signals"]


def write_project(folder: Path, sources: list[dict[str, object]], listed: list[str]) -> Path:
    """Write the source list, the interests file and the relay's list into `folder`; return the source list.

    The relay's list goes where the project keeps it, `RELAY_FEEDS_FILE` under `folder`.
    """
    config = write_source_list(folder, sources)
    (folder / "interests.md").write_text("I follow the Steelers and new AI tools.\n", encoding="utf-8")
    relay_feeds = folder / RELAY_FEEDS_FILE
    relay_feeds.parent.mkdir(parents=True)
    relay_feeds.write_text(
        json.dumps({"allowedFeeds": listed, "userAgent": "", "accept": ""}), encoding="utf-8"
    )
    return config


def test_ac21_check_config_names_a_relayed_source_missing_from_the_relays_list(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-21 (FR-17): net-interest has relay: true and its link is not on the relay's list, so the project's
    check-config fails with exactly the spec's line on stderr and nothing on stdout."""
    config = write_project(
        tmp_path,
        [
            {"id": "stealing-signals", "url": SIGNALS, "relay": True},
            {"id": "net-interest", "url": NET_INTEREST, "relay": True},
        ],
        [SIGNALS],
    )

    code = main(["check-config", "--config", str(config)])

    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    assert captured.err.splitlines() == [
        "feeds.yaml: source net-interest has relay: true"
        " but its link is not on the relay's list of allowed feeds"
    ]


def test_ac22_check_config_names_a_listed_link_no_relayed_source_uses(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-22 (FR-18): the relay's list holds a link no source with relay: true uses, so the project's
    check-config fails with exactly the spec's line on stderr and nothing on stdout."""
    config = write_project(
        tmp_path, [{"id": "stealing-signals", "url": SIGNALS, "relay": True}], [SIGNALS, UNUSED]
    )

    code = main(["check-config", "--config", str(config)])

    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    assert captured.err.splitlines() == [
        f"The relay's list of allowed feeds holds a link no source with relay: true uses: {UNUSED}"
    ]


def test_ac21_ac22_check_config_passes_when_the_relays_list_matches_the_relayed_sources(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """AC-21, AC-22 (FR-17, FR-18): a list holding exactly the relayed sources' links gives no problem."""
    config = write_project(tmp_path, [{"id": "stealing-signals", "url": SIGNALS, "relay": True}], [SIGNALS])

    code = main(["check-config", "--config", str(config)])

    captured = capsys.readouterr()
    assert code == 0
    assert captured.err == ""
