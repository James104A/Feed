"""The settings of the source list stay inside their ranges (SLICE-026)."""

from __future__ import annotations

from pathlib import Path

import pytest

from feed_engine.config import ConfigError, load_config

SOURCES = """\
topics:
  - id: ai
    label: AI
    sources:
      - { id: example-blog, url: "https://example.com/feed.xml" }
"""


def write_config(tmp_path: Path, window_hours: str, max_items: str) -> Path:
    """Write a source list whose settings are the given YAML scalars, exactly as written."""
    path = tmp_path / "feeds.yaml"
    path.write_text(
        f"settings:\n  window_hours: {window_hours}\n  max_items: {max_items}\n{SOURCES}",
        encoding="utf-8",
    )
    return path


@pytest.mark.parametrize(
    ("written", "shown"),
    [
        ("0", "0"),
        ("169", "169"),
        ("-1", "-1"),
        ("36.5", "36.5"),
        ('"36"', "36"),
        ("true", "true"),
    ],
    ids=["zero", "too-large", "negative", "fraction", "text", "boolean"],
)
def test_fr01_inv02_inv05_window_hours_outside_1_to_168_is_refused_in_one_line(
    tmp_path: Path, written: str, shown: str
) -> None:
    """FR-01, INV-02, INV-05: a window_hours that is not a whole number from 1 to 168 is refused."""
    path = write_config(tmp_path, written, "60")

    with pytest.raises(ConfigError) as error:
        load_config(path)

    assert str(error.value) == (
        f"The source list {path} is not usable: "
        f"window_hours must be a whole number from 1 to 168, not {shown}"
    )


@pytest.mark.parametrize("window_hours", [1, 168])
def test_fr01_inv02_window_hours_at_the_edges_is_accepted(tmp_path: Path, window_hours: int) -> None:
    """FR-01, INV-02: window_hours of 1 and of 168 are accepted."""
    config = load_config(write_config(tmp_path, str(window_hours), "60"))

    assert config.window_hours == window_hours


@pytest.mark.parametrize(
    ("written", "shown"),
    [
        ("0", "0"),
        ("61", "61"),
        ("-5", "-5"),
        ("60.5", "60.5"),
        ('"60"', "60"),
        ("false", "false"),
    ],
    ids=["zero", "too-large", "negative", "fraction", "text", "boolean"],
)
def test_fr02_inv01_inv05_max_items_outside_1_to_60_is_refused_in_one_line(
    tmp_path: Path, written: str, shown: str
) -> None:
    """FR-02, INV-01, INV-05: a max_items that is not a whole number from 1 to 60 is refused."""
    path = write_config(tmp_path, "36", written)

    with pytest.raises(ConfigError) as error:
        load_config(path)

    assert str(error.value) == (
        f"The source list {path} is not usable: max_items must be a whole number from 1 to 60, not {shown}"
    )


@pytest.mark.parametrize("max_items", [1, 60])
def test_fr02_inv01_max_items_at_the_edges_is_accepted(tmp_path: Path, max_items: int) -> None:
    """FR-02, INV-01: max_items of 1 and of 60 are accepted."""
    config = load_config(write_config(tmp_path, "36", str(max_items)))

    assert config.max_items == max_items


def test_fr03_inv05_two_bad_settings_are_refused_in_one_line_window_hours_first(tmp_path: Path) -> None:
    """FR-03, INV-05: both bad settings are named in a single line, window_hours first."""
    path = write_config(tmp_path, "200", "-5")

    with pytest.raises(ConfigError) as error:
        load_config(path)

    assert str(error.value) == (
        f"The source list {path} is not usable: "
        "window_hours must be a whole number from 1 to 168, not 200; "
        "max_items must be a whole number from 1 to 60, not -5"
    )
