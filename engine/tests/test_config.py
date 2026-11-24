"""The reader's source list loads (FR-01)."""

from __future__ import annotations

from pathlib import Path

import pytest

from feed_engine.config import ConfigError, load_config

SOURCE_LIST = """\
settings:
  window_hours: 36
  max_items: 60
  quality_floor: 35

topics:
  - id: ai
    label: AI
    sources:
      - { id: example-blog, url: "https://example.com/feed.xml" }
      - { id: reddit-claudeai, kind: reddit, subreddit: ClaudeAI, min_score: 100 }
  - id: nfl
    label: NFL
    sources:
      - { id: example-sports, url: "https://sports.example.com/atom", paywalled: true }
"""


def write_config(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "feeds.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def test_fr01_settings_are_read_from_the_source_list(tmp_path: Path) -> None:
    """FR-01: window_hours and max_items come from `settings`."""
    config = load_config(write_config(tmp_path, SOURCE_LIST))

    assert config.window_hours == 36
    assert config.max_items == 60


def test_fr01_every_source_loads_with_id_url_topic_and_paywalled_flag(tmp_path: Path) -> None:
    """FR-01: each source keeps its id, url and topic; `paywalled` defaults to false."""
    config = load_config(write_config(tmp_path, SOURCE_LIST))

    assert [(s.id, s.url, s.topic, s.paywalled) for s in config.sources] == [
        ("example-blog", "https://example.com/feed.xml", "ai", False),
        ("example-sports", "https://sports.example.com/atom", "nfl", True),
    ]


def test_fr01_reddit_sources_are_not_loaded(tmp_path: Path) -> None:
    """FR-01: sources with `kind: reddit` are left to a later slice."""
    config = load_config(write_config(tmp_path, SOURCE_LIST))

    assert "reddit-claudeai" not in [s.id for s in config.sources]


def test_fr01_topics_are_loaded_with_their_labels(tmp_path: Path) -> None:
    """FR-01: the topics of the source list are kept for the feed file."""
    config = load_config(write_config(tmp_path, SOURCE_LIST))

    assert [(t.id, t.label) for t in config.topics] == [("ai", "AI"), ("nfl", "NFL")]


def test_fr01_a_missing_file_raises_config_error_with_a_one_line_reason(tmp_path: Path) -> None:
    """FR-01: a missing source list is refused with a one-line reason."""
    with pytest.raises(ConfigError) as error:
        load_config(tmp_path / "absent.yaml")

    assert str(error.value)
    assert "\n" not in str(error.value)


def test_fr01_unreadable_yaml_raises_config_error_with_a_one_line_reason(tmp_path: Path) -> None:
    """FR-01: YAML that cannot be parsed is refused with a one-line reason."""
    path = write_config(tmp_path, "settings: [unclosed\ntopics: {oops\n")

    with pytest.raises(ConfigError) as error:
        load_config(path)

    assert str(error.value)
    assert "\n" not in str(error.value)


@pytest.mark.parametrize(
    "text",
    [
        "settings: { window_hours: 36, max_items: 60 }\ntopics: []\n",
        (
            "settings: { window_hours: 36, max_items: 60 }\n"
            "topics:\n"
            "  - id: ai\n"
            "    label: AI\n"
            "    sources:\n"
            "      - { id: reddit-claudeai, kind: reddit, subreddit: ClaudeAI }\n"
        ),
    ],
    ids=["no-topics", "only-reddit-sources"],
)
def test_fr01_a_list_with_no_sources_raises_config_error(tmp_path: Path, text: str) -> None:
    """FR-01: a source list that names no readable source is refused."""
    with pytest.raises(ConfigError) as error:
        load_config(write_config(tmp_path, text))

    assert str(error.value)
    assert "\n" not in str(error.value)
