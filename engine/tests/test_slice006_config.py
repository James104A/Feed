"""The judging settings are read from the source list (SLICE-006, INV-02)."""

from __future__ import annotations

from pathlib import Path

from feed_engine.config import load_config

TOPICS = """\
topics:
  - id: ai
    label: AI
    sources:
      - { id: example-blog, url: "https://example.com/feed.xml" }
"""


def write_config(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "feeds.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def test_inv02_the_ai_block_gives_the_model_and_the_limits(tmp_path: Path) -> None:
    """INV-02: model, per-refresh and per-day limits come from the `ai` block."""
    text = (
        "settings: { window_hours: 36, max_items: 60 }\n"
        "ai: { model: claude-haiku-5-5, max_items_per_run: 150, max_items_per_day: 600 }\n" + TOPICS
    )

    config = load_config(write_config(tmp_path, text))

    assert config.ai.model == "claude-haiku-5-5"
    assert config.ai.max_items_per_run == 150
    assert config.ai.max_items_per_day == 600


def test_inv02_other_values_are_carried_through(tmp_path: Path) -> None:
    """INV-02: values other than the defaults are read as written."""
    text = (
        "settings: { window_hours: 36, max_items: 60 }\n"
        "ai: { model: claude-sonnet-5-5, max_items_per_run: 2, max_items_per_day: 3 }\n" + TOPICS
    )

    config = load_config(write_config(tmp_path, text))

    assert config.ai.model == "claude-sonnet-5-5"
    assert config.ai.max_items_per_run == 2
    assert config.ai.max_items_per_day == 3


def test_inv02_a_source_list_with_no_ai_block_gets_the_defaults(tmp_path: Path) -> None:
    """INV-02: without an `ai` block the defaults are Haiku 5.5, 150 per refresh and 600 per day."""
    config = load_config(write_config(tmp_path, "settings: { window_hours: 36, max_items: 60 }\n" + TOPICS))

    assert config.ai.model == "claude-haiku-5-5"
    assert config.ai.max_items_per_run == 150
    assert config.ai.max_items_per_day == 600


def test_inv02_the_existing_settings_and_sources_are_read_as_before(tmp_path: Path) -> None:
    """INV-02: adding the `ai` block changes nothing about settings, topics and sources."""
    text = (
        "settings: { window_hours: 36, max_items: 60 }\n"
        "ai: { model: claude-haiku-5-5, max_items_per_run: 2, max_items_per_day: 3 }\n" + TOPICS
    )

    config = load_config(write_config(tmp_path, text))

    assert (config.window_hours, config.max_items) == (36, 60)
    assert [(topic.id, topic.label) for topic in config.topics] == [("ai", "AI")]
    assert [(s.id, s.url, s.topic, s.paywalled) for s in config.sources] == [
        ("example-blog", "https://example.com/feed.xml", "ai", False)
    ]
