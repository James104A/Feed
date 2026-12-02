"""The refresh command picks how to reach Reddit (FR-01, FR-03).

`HttpFetcher` and `RedditReader` are replaced by recorders, so nothing here reaches a network.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from feed_engine.cli import main
from feed_engine.config import Source
from feed_engine.normalize import Item
from reddit_stand_in import saved

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
SOURCE_LIST = """\
settings: { window_hours: 36, max_items: 60 }
topics:
  - id: ai
    label: AI
    sources:
      - { id: example-blog, url: "https://example.com/blog.xml" }
  - id: nfl
    label: NFL
    sources:
      - { id: reddit-nfl, kind: reddit, subreddit: nfl }
"""
BLOG_ENTRY = {
    "title": "Prompt caching cuts the cost of long conversations",
    "link": "https://example.com/prompt-caching",
    "published": NOW - timedelta(hours=3),
    "description": "A short teaser.",
}


@pytest.fixture
def workspace(tmp_path: Path, rss: Callable[..., bytes]) -> Path:
    """A source list and a sample-feeds folder holding a saved sample for each source."""
    (tmp_path / "feeds.yaml").write_text(SOURCE_LIST, encoding="utf-8")
    samples = tmp_path / "samples"
    samples.mkdir()
    (samples / "example-blog.xml").write_bytes(rss("Example Blog", [BLOG_ENTRY]))
    (samples / "reddit-nfl.xml").write_bytes(saved("nfl-top-day.rss"))
    return tmp_path


@pytest.fixture
def readers(monkeypatch: pytest.MonkeyPatch) -> list[Any]:
    """Replace the command's `RedditReader` by a recorder; the list holds every reader it built."""
    built: list[Any] = []

    class RecordingReader:
        def __init__(self, credentials: Any, client: Any = None) -> None:
            self.credentials = credentials
            self.asked: list[str] = []
            built.append(self)

        def posts(self, source: Source) -> list[Item]:
            self.asked.append(source.id)
            return []

    monkeypatch.setattr("feed_engine.cli.RedditReader", RecordingReader)
    return built


def live_args(workspace: Path) -> list[str]:
    """A refresh with no `--sample-feeds`, so the command reaches its sources the live way."""
    return [
        "refresh",
        "--config",
        str(workspace / "feeds.yaml"),
        "--out",
        str(workspace / "out" / "feed.json"),
        "--now",
        NOW.isoformat(),
    ]


@pytest.fixture
def blog_fetcher(
    monkeypatch: pytest.MonkeyPatch, rss: Callable[..., bytes], fake_fetcher: Callable[..., Any]
) -> Any:
    """Replace the command's `HttpFetcher` by a fake that serves the blog; returns the fake."""
    fetcher = fake_fetcher({"example-blog": rss("Example Blog", [BLOG_ENTRY])})
    monkeypatch.setattr("feed_engine.cli.HttpFetcher", lambda: fetcher)
    return fetcher


def test_fr01_with_both_keys_set_the_command_builds_one_reader_and_hands_it_the_reddit_source(
    workspace: Path, readers: list[Any], blog_fetcher: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """FR-01: both variables set; one reader with those keys reads the Reddit source, the fetcher the blog."""
    monkeypatch.setenv("REDDIT_CLIENT_ID", "test-id")
    monkeypatch.setenv("REDDIT_CLIENT_SECRET", "-".join(["test", "secret"]))

    assert main(live_args(workspace)) == 0

    (reader,) = readers
    assert reader.credentials is not None
    assert reader.credentials.client_id == "test-id"
    assert reader.credentials.client_secret == "-".join(["test", "secret"])
    assert reader.asked == ["reddit-nfl"]
    assert blog_fetcher.calls == ["example-blog"]


@pytest.mark.parametrize(
    "variables",
    [
        {"REDDIT_CLIENT_ID": "", "REDDIT_CLIENT_SECRET": "-".join(["test", "secret"])},
        {"REDDIT_CLIENT_ID": "test-id", "REDDIT_CLIENT_SECRET": ""},
        {"REDDIT_CLIENT_ID": "test-id"},
        {},
    ],
    ids=["blank-id", "blank-secret", "no-secret", "no-keys"],
)
def test_fr03_with_a_blank_or_missing_key_the_reader_gets_no_credentials(
    workspace: Path,
    readers: list[Any],
    blog_fetcher: Any,
    monkeypatch: pytest.MonkeyPatch,
    variables: dict[str, str],
) -> None:
    """FR-03: either variable blank or missing means no keys: the reader is built with None."""
    for name, value in variables.items():
        monkeypatch.setenv(name, value)

    assert main(live_args(workspace)) == 0

    (reader,) = readers
    assert reader.credentials is None
    assert reader.asked == ["reddit-nfl"]


def test_fr03_with_sample_feeds_no_reader_is_built_and_the_reddit_source_reads_its_saved_file(
    workspace: Path, readers: list[Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    """FR-03: `--sample-feeds` reads `<source-id>.xml` for the Reddit source and never builds a reader."""
    monkeypatch.setenv("REDDIT_CLIENT_ID", "test-id")
    monkeypatch.setenv("REDDIT_CLIENT_SECRET", "-".join(["test", "secret"]))

    exit_code = main([*live_args(workspace), "--sample-feeds", str(workspace / "samples")])

    assert exit_code == 0
    assert readers == []
    feed = json.loads((workspace / "out" / "feed.json").read_text(encoding="utf-8"))
    reddit_titles = [item["title"] for item in feed["items"] if item["source"]["id"] == "reddit-nfl"]
    assert len(reddit_titles) == 5
