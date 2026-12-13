"""Scenario AC-20 of SLICE-039: a refresh with a relay address it will not use keeps the last good settings.

The journey runs the refresh command (`feed_engine.cli.main`) twice on a folder of its own: first with a
good source list, which becomes the last good settings, then with a `relay_url` of 5,000 characters. The
command's `HttpFetcher` is replaced by the real one on a mock transport, so nothing reaches a network or the
relay itself (ADR-0004); the refresh's clock is the command's own `--now`, so no real time passes.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta
from pathlib import Path

import httpx
import pytest

from feed_engine.cli import main
from feed_engine.fetch import HttpFetcher
from shared_scaffolding import NOW, live_args, written_feed
from slice034_scaffolding import item_id, one_post
from slice036_scaffolding import RecordingHost, turned_away
from slice039_scaffolding import (
    NEWSLETTERS,
    RELAY_URL,
    StandInRelay,
    relay_feed,
    routing_transport,
    write_source_list,
)

LINK = NEWSLETTERS["stealing-signals"]
POST = "https://bengretch.substack.com/p/signals"
TITLE = "Signals from the quarter"
FALLBACK_NOTE = "Using last good config"
TOO_LONG = RELAY_URL + "/" + "a" * (5000 - len(RELAY_URL) - 1)
INTERESTS = "I follow newsletters about technology.\n"


def test_ac20_a_refresh_with_a_relay_address_it_will_not_use_keeps_the_last_good_settings(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-20 (FR-14, INV-09): with last good settings stored, a source list whose relay_url has 5,000
    characters is not used: the command ends successfully on the last good source list, the feed carries the
    note "Using last good config", and no request was sent to the 5,000-character address.
    """
    newsletter = rss("Stealing Signals", [{**one_post(POST), "title": TITLE}])
    relay = StandInRelay({LINK: relay_feed(newsletter)})
    host = RecordingHost(turned_away(403))
    transport = routing_transport(relay, {LINK: host})
    monkeypatch.setattr("feed_engine.cli.HttpFetcher", lambda: HttpFetcher(httpx.Client(transport=transport)))
    sources = [{"id": "stealing-signals", "url": LINK, "relay": True}]
    (tmp_path / "interests.md").write_text(INTERESTS, encoding="utf-8")

    # 1. A refresh on a good source list reads the newsletter through the relay and keeps the settings.
    write_source_list(tmp_path, sources)
    assert main(live_args(tmp_path)) == 0
    capsys.readouterr()
    first = written_feed(tmp_path)
    assert_valid_feed(first)
    assert [item["id"] for item in first["items"]] == [item_id(POST)]
    assert relay.asked_links() == [LINK]

    # 2. The source list now has a relay_url of 5,000 characters.
    assert len(TOO_LONG) == 5000
    write_source_list(tmp_path, sources, relay_url=TOO_LONG)
    asked_before = len(relay.requests)
    seen: list[str] = []

    def record(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return transport.handle_request(request)

    monkeypatch.setattr(
        "feed_engine.cli.HttpFetcher",
        lambda: HttpFetcher(httpx.Client(transport=httpx.MockTransport(record))),
    )

    code = main(live_args(tmp_path, NOW + timedelta(hours=1)))

    captured = capsys.readouterr()
    assert code == 0
    assert captured.err == ""
    second = written_feed(tmp_path)
    assert_valid_feed(second)
    assert second["status"]["config_note"] == FALLBACK_NOTE
    assert [item["id"] for item in second["items"]] == [item_id(POST)]
    assert second["status"]["sources_failing"] == []
    assert not any(address.startswith(TOO_LONG) for address in seen)
    assert all(len(address) < 1000 for address in seen)
    assert relay.asked_links()[asked_before:] == [LINK]
    assert host.requests == []
