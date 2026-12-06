"""The refresh command looks pictures up and keeps them (SLICE-015, FR-02, INV-02, AC-02).

`HttpFetcher` is replaced by a fake that serves the blog and its article pages, so nothing here reaches
a network (ADR-0004).
"""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from feed_engine.cli import main
from test_slice015_state import state_validator

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
SOURCE_LIST = """\
settings: { window_hours: 36, max_items: 60 }
topics:
  - id: ai
    label: AI
    sources:
      - { id: example-blog, url: "https://example.com/blog.xml" }
"""
ARTICLE = "https://example.com/prompt-caching"
PREVIEW = "https://example.com/prompt-caching.jpg"
ENTRY = {
    "title": "Prompt caching cuts the cost of long conversations",
    "link": ARTICLE,
    "published": NOW - timedelta(hours=3),
    "description": "A short teaser.",
}


class BlogAndPages:
    """Serves the blog's feed and its article page; `pages` lists the article pages asked for."""

    def __init__(self, feed: bytes) -> None:
        self._feed = feed
        self.pages: list[str] = []

    def fetch(self, source: Any) -> bytes:
        return self._feed

    def fetch_page(self, url: str) -> bytes:
        self.pages.append(url)
        return f'<html><head><meta property="og:image" content="{PREVIEW}"></head></html>'.encode()


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    (tmp_path / "feeds.yaml").write_text(SOURCE_LIST, encoding="utf-8")
    return tmp_path


@pytest.fixture
def blog(monkeypatch: pytest.MonkeyPatch, rss: Callable[..., bytes]) -> BlogAndPages:
    """Replace the command's `HttpFetcher` by a fake that can also fetch pages; returns the fake."""
    fetcher = BlogAndPages(rss("Example Blog", [ENTRY]))
    monkeypatch.setattr("feed_engine.cli.HttpFetcher", lambda: fetcher)
    return fetcher


def live_args(workspace: Path, now: datetime = NOW) -> list[str]:
    """A refresh with no `--sample-feeds`, so the command reaches its sources the live way."""
    return [
        "refresh",
        "--config",
        str(workspace / "feeds.yaml"),
        "--out",
        str(workspace / "out" / "feed.json"),
        "--now",
        now.isoformat(),
    ]


def written_feed(workspace: Path) -> dict[str, Any]:
    feed: dict[str, Any] = json.loads((workspace / "out" / "feed.json").read_text(encoding="utf-8"))
    return feed


def written_state(workspace: Path) -> dict[str, Any]:
    state: dict[str, Any] = json.loads((workspace / "state" / "items.json").read_text(encoding="utf-8"))
    return state


def test_fr02_a_live_refresh_writes_the_preview_into_the_feed_and_the_state(
    workspace: Path, blog: BlogAndPages
) -> None:
    """FR-02: the preview is the item's image, and a valid `previews` entry is saved in the state."""
    assert main(live_args(workspace)) == 0

    assert blog.pages == [ARTICLE]
    assert [item["image"] for item in written_feed(workspace)["items"]] == [PREVIEW]
    state = written_state(workspace)
    assert not list(state_validator().iter_errors(state))
    (entry,) = state["previews"].values()
    assert entry == {"looked_up_at": NOW.isoformat(), "image": PREVIEW}


def test_inv02_a_second_run_looks_nothing_up_and_still_shows_the_picture(
    workspace: Path, blog: BlogAndPages
) -> None:
    """INV-02, AC-02: the kept result is shown again, with no page fetched."""
    assert main(live_args(workspace)) == 0
    assert main(live_args(workspace, NOW + timedelta(hours=1))) == 0

    assert blog.pages == [ARTICLE]
    assert [item["image"] for item in written_feed(workspace)["items"]] == [PREVIEW]
    assert len(written_state(workspace)["previews"]) == 1


def test_fr02_a_sample_feeds_refresh_looks_nothing_up(workspace: Path, rss: Callable[..., bytes]) -> None:
    """FR-02: with `--sample-feeds` the fetcher cannot fetch pages, so no preview is looked up or kept."""
    samples = workspace / "samples"
    samples.mkdir()
    (samples / "example-blog.xml").write_bytes(rss("Example Blog", [ENTRY]))

    assert main([*live_args(workspace), "--sample-feeds", str(samples)]) == 0

    assert all("image" not in item for item in written_feed(workspace)["items"])
    assert "previews" not in written_state(workspace)


def test_fr02_a_fetcher_with_no_fetch_page_looks_nothing_up(
    workspace: Path,
    monkeypatch: pytest.MonkeyPatch,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[..., Any],
) -> None:
    """FR-02: a fetcher that cannot fetch pages, as in SLICE-012's command tests, looks nothing up."""
    fetcher = fake_fetcher({"example-blog": rss("Example Blog", [ENTRY])})
    monkeypatch.setattr("feed_engine.cli.HttpFetcher", lambda: fetcher)

    assert main(live_args(workspace)) == 0

    assert all("image" not in item for item in written_feed(workspace)["items"])
    assert "previews" not in written_state(workspace)
