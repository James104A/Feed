"""The ranking settings are read from the source list (SLICE-007, FR-02, FR-08, FR-09)."""

from __future__ import annotations

from pathlib import Path

from feed_engine.config import load_config

SETTINGS = "settings: { window_hours: 36, max_items: 60 }\n"

TOPICS = """\
topics:
  - id: ai
    label: AI
    sources:
      - { id: example-blog, url: "https://example.com/feed.xml" }
"""

TOPICS_WITH_PRIOR_AND_KIND = """\
topics:
  - id: ai
    label: AI
    sources:
      - { id: example-blog, url: "https://example.com/feed.xml", prior: 0.1 }
      - { id: example-news, url: "https://news.example.com/rss", kind: hn }
      - { id: example-plain, url: "https://plain.example.com/feed.xml" }
"""


def write_config(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "feeds.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def test_fr02_the_quality_floor_is_35_when_the_source_list_gives_none(tmp_path: Path) -> None:
    """FR-02: without `settings.quality_floor` the floor is 35."""
    config = load_config(write_config(tmp_path, SETTINGS + TOPICS))

    assert config.quality_floor == 35


def test_fr02_the_quality_floor_is_read_from_the_settings(tmp_path: Path) -> None:
    """FR-02: `settings.quality_floor: 50` gives a floor of 50."""
    text = "settings: { window_hours: 36, max_items: 60, quality_floor: 50 }\n" + TOPICS

    config = load_config(write_config(tmp_path, text))

    assert config.quality_floor == 50


def test_fr08_a_source_gives_its_prior_and_defaults_to_zero(tmp_path: Path) -> None:
    """FR-08: `prior: 0.1` is read for a source; a source with none has 0.0."""
    config = load_config(write_config(tmp_path, SETTINGS + TOPICS_WITH_PRIOR_AND_KIND))

    assert {source.id: source.prior for source in config.sources} == {
        "example-blog": 0.1,
        "example-news": 0.0,
        "example-plain": 0.0,
    }


def test_fr09_a_source_gives_its_kind_and_defaults_to_feed(tmp_path: Path) -> None:
    """FR-09: `kind: hn` is read for a source; a source with none has the kind "feed"."""
    config = load_config(write_config(tmp_path, SETTINGS + TOPICS_WITH_PRIOR_AND_KIND))

    assert {source.id: source.kind for source in config.sources} == {
        "example-blog": "feed",
        "example-news": "hn",
        "example-plain": "feed",
    }


def test_fr08_an_existing_source_list_without_the_new_keys_loads_unchanged(tmp_path: Path) -> None:
    """FR-02, FR-08, FR-09: a source list with none of the new keys still loads as before."""
    config = load_config(write_config(tmp_path, SETTINGS + TOPICS))

    assert (config.window_hours, config.max_items) == (36, 60)
    assert [(topic.id, topic.label) for topic in config.topics] == [("ai", "AI")]
    assert [(s.id, s.url, s.topic, s.paywalled, s.min_score, s.prior, s.kind) for s in config.sources] == [
        ("example-blog", "https://example.com/feed.xml", "ai", False, None, 0.0, "feed")
    ]
