"""A Reddit source loads from the source list (FR-01, FR-03)."""

from __future__ import annotations

from pathlib import Path

from feed_engine.config import load_config

SOURCE_LIST = """\
settings:
  window_hours: 36
  max_items: 60

topics:
  - id: ai
    label: AI
    sources:
      - { id: example-blog, url: "https://example.com/feed.xml" }
  - id: steelers
    label: Steelers
    sources:
      - { id: reddit-steelers, kind: reddit, subreddit: steelers, min_score: 50 }
      - { id: steelers-news, url: "https://news.example.com/steelers.xml" }
"""

ONLY_REDDIT = """\
settings:
  window_hours: 36
  max_items: 60

topics:
  - id: steelers
    label: Steelers
    sources:
      - { id: reddit-steelers, kind: reddit, subreddit: steelers }
      - { id: reddit-nfl, kind: reddit, subreddit: nfl }
"""

REDDIT_WITHOUT_SUBREDDIT = """\
settings:
  window_hours: 36
  max_items: 60

topics:
  - id: steelers
    label: Steelers
    sources:
      - { id: reddit-nowhere, kind: reddit, min_score: 50 }
      - { id: steelers-news, url: "https://news.example.com/steelers.xml" }
"""


def write_config(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "feeds.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def test_fr01_a_reddit_source_loads_with_its_subreddit_score_and_url(tmp_path: Path) -> None:
    """FR-01: a `kind: reddit` source keeps its subreddit and min_score and gets an old.reddit.com url."""
    config = load_config(write_config(tmp_path, SOURCE_LIST))

    source = next(found for found in config.sources if found.id == "reddit-steelers")

    assert source.topic == "steelers"
    assert source.kind == "reddit"
    assert source.subreddit == "steelers"
    assert source.min_score == 50
    assert source.paywalled is False
    assert source.url == "https://old.reddit.com/r/steelers/"


def test_fr01_a_reddit_source_keeps_its_listed_place_among_the_feed_sources(tmp_path: Path) -> None:
    """FR-01: sources load in the order the source list names them, Reddit ones included."""
    config = load_config(write_config(tmp_path, SOURCE_LIST))

    assert [source.id for source in config.sources] == [
        "example-blog",
        "reddit-steelers",
        "steelers-news",
    ]


def test_fr03_a_source_list_naming_only_reddit_sources_loads(tmp_path: Path) -> None:
    """FR-03: a source list with nothing but Reddit sources is usable."""
    config = load_config(write_config(tmp_path, ONLY_REDDIT))

    assert [(source.id, source.kind, source.subreddit) for source in config.sources] == [
        ("reddit-steelers", "reddit", "steelers"),
        ("reddit-nfl", "reddit", "nfl"),
    ]


def test_fr01_a_feed_source_has_no_subreddit(tmp_path: Path) -> None:
    """FR-01: a feed source has `subreddit` None and keeps kind `feed`."""
    config = load_config(write_config(tmp_path, SOURCE_LIST))

    source = next(found for found in config.sources if found.id == "example-blog")

    assert source.subreddit is None
    assert source.kind == "feed"


def test_fr01_a_reddit_source_without_a_subreddit_is_still_left_out(tmp_path: Path) -> None:
    """FR-01: a `kind: reddit` source that names no subreddit is skipped, as before."""
    config = load_config(write_config(tmp_path, REDDIT_WITHOUT_SUBREDDIT))

    assert [source.id for source in config.sources] == ["steelers-news"]
