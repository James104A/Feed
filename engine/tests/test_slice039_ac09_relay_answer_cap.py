"""Scenario AC-09 of SLICE-039: the refresh never reads more than 5 MB from the relay itself.

The refresh command's `HttpFetcher` is the real one on a mock transport; the stand-in relay answers with a
body that counts what the refresh takes from it, so nothing reaches a network or the relay (ADR-0004).
"""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from pathlib import Path

import httpx
import pytest

from feed_engine.cli import main
from feed_engine.fetch import HttpFetcher
from shared_scaffolding import live_args, written_feed
from slice034_scaffolding import item_id, one_post
from slice035_scaffolding import GOOD_BLOG, GOOD_POST, GOOD_TITLE
from slice039_scaffolding import NEWSLETTERS, RELAY_URL, write_source_list

STEALING_SIGNALS = NEWSLETTERS["stealing-signals"]
ANSWER_BYTES = 6_000_000
CAP_PLUS_ONE = 5_000_001


class CountingBody(httpx.SyncByteStream):
    """A 6,000,000-byte answer sent as one piece of 5,000,001 bytes, then the rest; counts what is taken."""

    def __init__(self) -> None:
        self.taken = 0

    def __iter__(self) -> Iterator[bytes]:
        for size in (CAP_PLUS_ONE, ANSWER_BYTES - CAP_PLUS_ONE):
            self.taken += size
            yield b"x" * size


def test_ac09_the_refresh_reads_at_most_5_000_001_bytes_of_a_6_mb_relay_answer(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-09 (FR-03): the stand-in relay answers "stealing-signals" with 6,000,000 bytes of feed text; the
    source is listed with "The source sent more than 5 MB", no more than 5,000,001 bytes of the answer were
    read, the command ends successfully and the feed file is valid with the item from "good-blog".
    """
    write_source_list(
        tmp_path,
        [
            {"id": "stealing-signals", "url": STEALING_SIGNALS, "relay": True},
            {"id": GOOD_BLOG.id, "url": GOOD_BLOG.url},
        ],
    )
    body = CountingBody()
    asked: list[str] = []
    good_feed = rss("Good Blog", [{**one_post(GOOD_POST), "title": GOOD_TITLE}])

    def serve(request: httpx.Request) -> httpx.Response:
        asked.append(str(request.url))
        if str(request.url.copy_with(query=None)) == RELAY_URL:
            return httpx.Response(200, stream=body)
        if str(request.url) == GOOD_BLOG.url:
            return httpx.Response(200, content=good_feed)
        return httpx.Response(404)

    monkeypatch.setattr(
        "feed_engine.cli.HttpFetcher",
        lambda: HttpFetcher(httpx.Client(transport=httpx.MockTransport(serve))),
    )

    assert main(live_args(tmp_path)) == 0

    feed = written_feed(tmp_path)
    assert_valid_feed(feed)
    assert [item["id"] for item in feed["items"]] == [item_id(GOOD_POST)]
    assert feed["status"]["sources_failing"] == [
        {"id": "stealing-signals", "error": "The source sent more than 5 MB"}
    ]
    assert json.loads(capsys.readouterr().out.splitlines()[0])["sources_failing"] == ["stealing-signals"]
    assert 0 < body.taken <= CAP_PLUS_ONE  # the second piece was never taken
    assert len([url for url in asked if url.startswith(RELAY_URL)]) == 1
    assert STEALING_SIGNALS not in asked  # never read directly instead
