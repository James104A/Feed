"""The `feed-engine check-links` command and AC-04 (SLICE-014, FR-04, AC-04).

Every link is read from saved sample feeds (`--sample-feeds`), so nothing reaches the network (ADR-0004).
"""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from feed_engine.cli import main
from shared_scaffolding import CONTRACTS_DIR
from test_slice014_link_check import ENTRY, NOT_A_FEED, UNREADABLE

SCHEMA = json.loads(
    (CONTRACTS_DIR / "cli" / "feed-engine-check-links.schema.json").read_text(encoding="utf-8")
)
NO_SAMPLE = "No sample feed saved for this source"
OVER_5_MB = "The source sent more than 5 MB"
NOT_CHECKED = "Not checked: only the first 200 links are checked"
RssBuilder = Callable[..., bytes]


def write_links(folder: Path, ids: Sequence[str]) -> Path:
    """Write a source list naming one feed source per id; return its path."""
    sources = "".join(f"      - {{ id: {name}, url: https://example.com/{name}.xml }}\n" for name in ids)
    config = folder / "feeds.yaml"
    config.write_text(
        "settings:\n  window_hours: 36\n  max_items: 60\ntopics:\n  - id: ai\n    label: AI\n    sources:\n"
        + sources,
        encoding="utf-8",
    )
    return config


def save_sample(folder: Path, name: str, content: bytes) -> None:
    samples = folder / "samples"
    samples.mkdir(exist_ok=True)
    (samples / f"{name}.xml").write_bytes(content)


def run(capsys: pytest.CaptureFixture[str], folder: Path, *extra: str) -> tuple[int, str, str]:
    """Run `feed-engine check-links` on the folder's source list and samples; return code, stdout, stderr."""
    capsys.readouterr()
    code = main(
        [
            "check-links",
            "--config",
            str(folder / "feeds.yaml"),
            "--sample-feeds",
            str(folder / "samples"),
            *extra,
        ]
    )
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def test_ac04_the_report_lists_25_working_and_2_failing_links(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], rss: RssBuilder
) -> None:
    """AC-04 (FR-04): 27 feed links, one with no saved sample and one whose sample is not a feed."""
    ids = [f"feed-{number:02d}" for number in range(27)]
    write_links(tmp_path, ids)
    for name in ids:
        if name != "feed-10":
            save_sample(tmp_path, name, NOT_A_FEED if name == "feed-20" else rss(name, ENTRY))
    summary = tmp_path / "summary.md"
    summary.write_text("An earlier step's text.\n", encoding="utf-8")

    code, out, err = run(capsys, tmp_path, "--summary", str(summary))

    assert code == 1
    assert err == ""
    assert out.count("\n") == 1
    result = json.loads(out)
    assert not list(Draft202012Validator(SCHEMA).iter_errors(result))
    assert result["checked"] == 27
    assert result["working"] == [name for name in ids if name not in ("feed-10", "feed-20")]
    assert result["failing"] == [
        {"id": "feed-10", "reason": NO_SAMPLE},
        {"id": "feed-20", "reason": UNREADABLE},
    ]
    assert result["skipped"] == []
    report = summary.read_text(encoding="utf-8")
    assert report.startswith("An earlier step's text.\n")
    lines = report.splitlines()
    assert "25 working, 2 failing, of 27 links" in lines
    assert f"| feed-10 | {NO_SAMPLE} |" in lines
    assert f"| feed-20 | {UNREADABLE} |" in lines
    assert len([line for line in lines if line.startswith("- ")]) == 25


def test_fr04_all_links_working_exits_0(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], rss: RssBuilder
) -> None:
    """FR-04: when every link works the command exits 0 and prints the summary."""
    write_links(tmp_path, ["blog-a", "blog-b"])
    for name in ("blog-a", "blog-b"):
        save_sample(tmp_path, name, rss(name, ENTRY))

    code, out, err = run(capsys, tmp_path)

    assert code == 0
    assert err == ""
    assert json.loads(out) == {
        "checked": 2,
        "working": ["blog-a", "blog-b"],
        "failing": [],
        "skipped": [],
    }


def test_fr04_a_broken_source_list_exits_2_with_the_loaders_reason(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """FR-04: a source list the refresh refuses is refused with its one-line reason; stdout stays empty."""
    config = write_links(tmp_path, ["blog-a"])
    config.write_text(config.read_text(encoding="utf-8").replace("max_items: 60", "max_items: 61"))

    code, out, err = run(capsys, tmp_path)

    assert code == 2
    assert out == ""
    assert err == (
        f"The source list {config} is not usable: max_items must be a whole number from 1 to 60, not 61\n"
    )


def test_fr04_a_summary_file_that_cannot_be_written_exits_2_with_a_one_line_reason(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], rss: RssBuilder
) -> None:
    """FR-04: a --summary path inside a folder that does not exist is refused with one line."""
    write_links(tmp_path, ["blog-a"])
    save_sample(tmp_path, "blog-a", rss("blog-a", ENTRY))
    summary = tmp_path / "missing-folder" / "summary.md"

    code, _out, err = run(capsys, tmp_path, "--summary", str(summary))

    assert code == 2
    assert err == f"Cannot write the summary file {summary}: No such file or directory\n"


def test_fr04_a_sample_over_5_mb_fails_its_link_and_the_command_completes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """FR-04: a sample of 5,000,001 bytes is reported failing with the 5 MB reason."""
    write_links(tmp_path, ["huge-feed"])
    save_sample(tmp_path, "huge-feed", b"x" * 5_000_001)

    code, out, _err = run(capsys, tmp_path)

    assert code == 1
    assert json.loads(out)["failing"] == [{"id": "huge-feed", "reason": OVER_5_MB}]


def test_fr04_only_the_first_200_links_are_checked_and_the_command_completes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], rss: RssBuilder
) -> None:
    """FR-04: a source list of 201 feed sources checks 200 and reports the 201st as not checked."""
    ids = [f"feed-{number:03d}" for number in range(201)]
    write_links(tmp_path, ids)
    feed = rss("A feed", ENTRY)
    for name in ids:
        save_sample(tmp_path, name, feed)

    code, out, _err = run(capsys, tmp_path)

    assert code == 1
    result = json.loads(out)
    assert result["checked"] == 201
    assert result["working"] == ids[:200]
    assert result["failing"] == [{"id": ids[200], "reason": NOT_CHECKED}]
