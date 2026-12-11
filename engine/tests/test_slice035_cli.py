"""The refresh command lists broken source links as failing and still writes the feed (SLICE-035, AC-07).

The command's `HttpFetcher` is replaced by the real one on a mock transport, so nothing reaches a network
(ADR-0004).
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
from slice034_scaffolding import BROKEN_LINKS, item_id, one_post
from slice035_scaffolding import GOOD_BLOG, GOOD_POST, GOOD_TITLE


def test_ac07_the_refresh_command_lists_broken_source_links_and_still_writes_the_feed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-07 (FR-01, FR-03, INV-01): four broken links are listed and the feed is written."""
    broken = {str(link.id): str(link.values[0]) for link in BROKEN_LINKS}
    sources = [*broken.items(), (GOOD_BLOG.id, GOOD_BLOG.url)]
    lines = [f"      - {{ id: {name}, url: {json.dumps(url, ensure_ascii=False)} }}" for name, url in sources]
    (tmp_path / "feeds.yaml").write_text(
        "settings: { window_hours: 36, max_items: 60 }\ntopics:\n  - id: ai\n    label: AI\n    sources:\n"
        + "\n".join(lines)
        + "\n",
        encoding="utf-8",
    )
    good_feed = rss("Good Blog", [{**one_post(GOOD_POST), "title": GOOD_TITLE}])

    def serve(request: httpx.Request) -> httpx.Response:
        if str(request.url) == GOOD_BLOG.url:
            return httpx.Response(200, content=good_feed)
        return httpx.Response(404)

    monkeypatch.setattr(
        "feed_engine.cli.HttpFetcher", lambda: HttpFetcher(httpx.Client(transport=httpx.MockTransport(serve)))
    )

    assert main(live_args(tmp_path)) == 0

    feed = written_feed(tmp_path)
    assert_valid_feed(feed)
    assert [item["id"] for item in feed["items"]] == [item_id(GOOD_POST)]
    summary = json.loads(capsys.readouterr().out.splitlines()[0])
    assert summary["sources_failing"] == list(broken)
    reasons = {entry["id"]: entry["error"] for entry in feed["status"]["sources_failing"]}
    assert reasons == dict.fromkeys(broken, "The source could not be fetched (InvalidURL)")
