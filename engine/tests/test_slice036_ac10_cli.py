"""Scenario AC-10 of SLICE-036: the refresh command completes with all three newsletters turned away.

The command's `HttpFetcher` is replaced by the real one on a mock transport, as `test_slice035_cli.py` does,
so nothing reaches a network (ADR-0004).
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
from slice036_scaffolding import RecordingHost, asked_as_feed_reader, turned_away

NEWSLETTERS = {
    "stealing-signals": "https://bengretch.substack.com/feed",
    "clouded-judgement": "https://cloudedjudgement.substack.com/feed",
    "fintech-business-weekly": "https://fintechbusinessweekly.substack.com/feed",
}


def test_ac10_the_refresh_command_completes_with_all_three_newsletters_turned_away(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-10 (FR-04, FR-07, INV-03): the three newsletters' hosts turn away every request; the command ends
    successfully, writes a valid feed holding the item from "good-blog", and lists each newsletter with "The
    source answered with HTTP status 403"; each newsletter was asked for its feed once.
    """
    sources = [*NEWSLETTERS.items(), (GOOD_BLOG.id, GOOD_BLOG.url)]
    lines = [f"      - {{ id: {name}, url: {json.dumps(url)} }}" for name, url in sources]
    (tmp_path / "feeds.yaml").write_text(
        "settings: { window_hours: 36, max_items: 60 }\ntopics:\n  - id: ai\n    label: AI\n    sources:\n"
        + "\n".join(lines)
        + "\n",
        encoding="utf-8",
    )
    good_feed = rss("Good Blog", [{**one_post(GOOD_POST), "title": GOOD_TITLE}])
    hosts = {url: RecordingHost(turned_away(403)) for url in NEWSLETTERS.values()}

    def serve(request: httpx.Request) -> httpx.Response:
        if str(request.url) == GOOD_BLOG.url:
            return httpx.Response(200, content=good_feed)
        if str(request.url) in hosts:
            return hosts[str(request.url)](request)
        return httpx.Response(404)

    monkeypatch.setattr(
        "feed_engine.cli.HttpFetcher", lambda: HttpFetcher(httpx.Client(transport=httpx.MockTransport(serve)))
    )

    assert main(live_args(tmp_path)) == 0

    feed = written_feed(tmp_path)
    assert_valid_feed(feed)
    assert [item["id"] for item in feed["items"]] == [item_id(GOOD_POST)]
    summary = json.loads(capsys.readouterr().out.splitlines()[0])
    assert summary["sources_failing"] == list(NEWSLETTERS)
    reasons = {entry["id"]: entry["error"] for entry in feed["status"]["sources_failing"]}
    assert reasons == dict.fromkeys(NEWSLETTERS, "The source answered with HTTP status 403")
    for url, host in hosts.items():
        assert [str(request.url) for request in host.requests] == [url]
        assert all(asked_as_feed_reader(request) for request in host.requests)
