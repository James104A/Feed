"""A source's optional minimum score loads from the source list (FR-04)."""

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
      - { id: example-blog, url: "https://example.com/feed.xml", min_score: 50 }
      - { id: plain-blog, url: "https://plain.example.com/feed.xml" }
      - { id: reddit-claudeai, kind: reddit, subreddit: ClaudeAI, min_score: 100 }
"""


def write_config(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "feeds.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def test_fr04_a_source_min_score_is_read_onto_the_source(tmp_path: Path) -> None:
    """FR-04: `min_score: 50` on a source stays 50 on `Source.min_score`."""
    config = load_config(write_config(tmp_path, SOURCE_LIST))

    scores = {source.id: source.min_score for source in config.sources}

    assert scores["example-blog"] == 50


def test_fr04_a_source_without_min_score_gets_none(tmp_path: Path) -> None:
    """FR-04: a source that does not set `min_score` has none."""
    config = load_config(write_config(tmp_path, SOURCE_LIST))

    scores = {source.id: source.min_score for source in config.sources}

    assert scores["plain-blog"] is None


def test_fr04_a_reddit_source_keeps_its_min_score(tmp_path: Path) -> None:
    """FR-04: a `kind: reddit` source keeps its `min_score`."""
    config = load_config(write_config(tmp_path, SOURCE_LIST))

    scores = {source.id: source.min_score for source in config.sources}

    assert [source.id for source in config.sources] == ["example-blog", "plain-blog", "reddit-claudeai"]
    assert scores["reddit-claudeai"] == 100
