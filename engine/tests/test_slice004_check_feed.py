"""The check the refresh workflow runs on the feed file before publishing it (SLICE-004: FR-03, FR-07)."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from feed_engine.cli import main

NOW = datetime(2026, 11, 24, 14, 0, tzinfo=UTC)
CONTRACTS_DIR = Path(__file__).resolve().parents[2] / "contracts"
FEED_SCHEMA = CONTRACTS_DIR / "feed.schema.json"
CHECK_SCHEMA = json.loads(
    (CONTRACTS_DIR / "cli" / "feed-engine-check-feed.schema.json").read_text(encoding="utf-8")
)

SOURCE_LIST = """\
settings: { window_hours: 36, max_items: 60 }
topics:
  - id: ai
    label: AI
    sources:
      - { id: example-blog, url: "https://example.com/blog.xml" }
"""


@pytest.fixture
def feed_file(tmp_path: Path, rss: Callable[..., bytes]) -> Path:
    """A feed file written by `feed-engine refresh` from a saved sample feed."""
    (tmp_path / "feeds.yaml").write_text(SOURCE_LIST, encoding="utf-8")
    samples = tmp_path / "samples"
    samples.mkdir()
    entry = {
        "title": "Blog one",
        "link": "https://example.com/blog-one",
        "published": NOW - timedelta(hours=3),
        "description": "A teaser.",
    }
    (samples / "example-blog.xml").write_bytes(rss("Example Blog", [entry]))
    out = tmp_path / "site" / "data" / "feed.json"
    code = main(
        [
            "refresh",
            "--config",
            str(tmp_path / "feeds.yaml"),
            "--sample-feeds",
            str(samples),
            "--out",
            str(out),
            "--now",
            NOW.isoformat(),
        ]
    )
    assert code == 0
    return out


def check_args(feed: Path, schema: Path = FEED_SCHEMA) -> list[str]:
    return ["check-feed", "--feed", str(feed), "--schema", str(schema)]


def rewrite(feed_file: Path, change: Callable[[dict[str, Any]], None]) -> None:
    feed = json.loads(feed_file.read_text(encoding="utf-8"))
    change(feed)
    feed_file.write_text(json.dumps(feed), encoding="utf-8")


def test_the_check_schema_is_a_valid_json_schema() -> None:
    """FR-03: the contract for the `check-feed` summary is itself a valid schema."""
    Draft202012Validator.check_schema(CHECK_SCHEMA)


def test_a_valid_feed_exits_0_and_prints_one_summary(
    feed_file: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """FR-03: a feed that matches the contract exits 0 with a summary that carries its item count."""
    capsys.readouterr()

    code = main(check_args(feed_file))

    captured = capsys.readouterr()
    assert code == 0
    assert captured.err == ""
    lines = captured.out.splitlines()
    assert len(lines) == 1
    summary = json.loads(lines[0])
    Draft202012Validator(CHECK_SCHEMA, format_checker=FormatChecker()).validate(summary)
    feed = json.loads(feed_file.read_text(encoding="utf-8"))
    assert summary == {"path": str(feed_file), "valid": True, "item_count": len(feed["items"])}
    assert summary["item_count"] == 1


def test_a_feed_without_generated_at_fails_the_build(
    feed_file: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """FR-07: a feed missing a required field exits 1, prints no summary, and names the field on stderr."""
    rewrite(feed_file, lambda feed: feed.pop("generated_at"))
    capsys.readouterr()

    code = main(check_args(feed_file))

    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    lines = captured.err.splitlines()
    assert len(lines) == 1
    assert "generated_at" in lines[0]


def test_a_feed_with_a_javascript_link_fails_the_build(
    feed_file: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """FR-07: an item link that is not http or https exits 1 and the line names the field path."""

    def poison(feed: dict[str, Any]) -> None:
        feed["items"][0]["url"] = "javascript:alert(1)"

    rewrite(feed_file, poison)
    capsys.readouterr()

    code = main(check_args(feed_file))

    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    lines = captured.err.splitlines()
    assert len(lines) == 1
    assert "items" in lines[0]
    assert "url" in lines[0]


def test_every_problem_gets_its_own_stderr_line(feed_file: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """FR-07: two problems in one feed print two lines, one per problem."""

    def spoil(feed: dict[str, Any]) -> None:
        feed.pop("generated_at")
        feed["items"][0]["url"] = "javascript:alert(1)"

    rewrite(feed_file, spoil)
    capsys.readouterr()

    code = main(check_args(feed_file))

    captured = capsys.readouterr()
    assert code == 1
    assert captured.out == ""
    assert len(captured.err.splitlines()) == 2


def test_a_missing_feed_file_checks_nothing(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """FR-03: no feed file exits 2 with one line on stderr and nothing on stdout."""
    code = main(check_args(tmp_path / "absent.json"))

    captured = capsys.readouterr()
    assert code == 2
    assert captured.out == ""
    assert len(captured.err.splitlines()) == 1


def test_a_feed_file_that_is_not_json_checks_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """FR-03: a feed file that is not JSON exits 2 with one line on stderr and nothing on stdout."""
    broken = tmp_path / "feed.json"
    broken.write_text("{not json", encoding="utf-8")

    code = main(check_args(broken))

    captured = capsys.readouterr()
    assert code == 2
    assert captured.out == ""
    assert len(captured.err.splitlines()) == 1


def test_a_missing_schema_file_checks_nothing(
    feed_file: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """FR-03: no contract file exits 2 with one line on stderr and nothing on stdout."""
    capsys.readouterr()

    code = main(check_args(feed_file, tmp_path / "absent.schema.json"))

    captured = capsys.readouterr()
    assert code == 2
    assert captured.out == ""
    assert len(captured.err.splitlines()) == 1
