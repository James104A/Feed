"""Scenario AC-08 of SLICE-039: the refresh lists a relayed feed over 5 MB or too slow with today's reasons.

The journey runs the refresh command (`feed_engine.cli.main`). The command's `HttpFetcher` is replaced by the
real one on a mock transport that holds a stand-in relay and a stand-in host, so nothing reaches a network or
the relay itself (ADR-0004); the refresh's clock is the command's own `--now`, so no real time passes.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path

import httpx
import pytest

from feed_engine.cli import main
from feed_engine.fetch import HttpFetcher
from shared_scaffolding import live_args, written_feed
from slice034_scaffolding import item_id, one_post
from slice035_scaffolding import GOOD_BLOG, GOOD_POST, GOOD_TITLE
from slice036_scaffolding import RecordingHost
from slice039_scaffolding import (
    NEWSLETTERS,
    StandInRelay,
    relay_failure,
    routing_transport,
    write_source_list,
)

OVER_5_MB = "The source sent more than 5 MB"
TOO_SLOW = "The source timed out after 15 seconds"


def test_ac08_the_refresh_lists_a_relayed_feed_over_5_mb_or_too_slow_with_todays_reasons(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-08 (FR-07, FR-08): "stealing-signals" and "clouded-judgement" have relay: true and the stand-in
    relay reports over 5 MB and too slow; the command ends successfully, the feed lists the first with "The
    source sent more than 5 MB" and the second with "The source timed out after 15 seconds", and the item
    from "good-blog" is in the feed.
    """
    relay = StandInRelay(
        {
            NEWSLETTERS["stealing-signals"]: relay_failure(502, "too-large"),
            NEWSLETTERS["clouded-judgement"]: relay_failure(504, "too-slow"),
        }
    )
    good_feed = rss("Good Blog", [{**one_post(GOOD_POST), "title": GOOD_TITLE}])
    good = RecordingHost(lambda request: httpx.Response(200, content=good_feed))
    transport = routing_transport(relay, {GOOD_BLOG.url: good})
    monkeypatch.setattr("feed_engine.cli.HttpFetcher", lambda: HttpFetcher(httpx.Client(transport=transport)))
    write_source_list(
        tmp_path,
        [
            {"id": "stealing-signals", "url": NEWSLETTERS["stealing-signals"], "relay": True},
            {"id": "clouded-judgement", "url": NEWSLETTERS["clouded-judgement"], "relay": True},
            {"id": GOOD_BLOG.id, "url": GOOD_BLOG.url},
        ],
    )

    code = main(live_args(tmp_path))

    assert code == 0
    feed = written_feed(tmp_path)
    assert_valid_feed(feed)
    summary = json.loads(capsys.readouterr().out.splitlines()[0])
    assert summary["sources_failing"] == ["stealing-signals", "clouded-judgement"]
    reasons = {entry["id"]: entry["error"] for entry in feed["status"]["sources_failing"]}
    assert reasons == {"stealing-signals": OVER_5_MB, "clouded-judgement": TOO_SLOW}
    assert [item["id"] for item in feed["items"]] == [item_id(GOOD_POST)]
    assert sorted(relay.asked_links()) == sorted(
        [NEWSLETTERS["stealing-signals"], NEWSLETTERS["clouded-judgement"]]
    )
    assert len(good.requests) == 1
