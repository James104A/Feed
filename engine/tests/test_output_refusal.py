"""A feed file that cannot be written is refused in one line, leaving everything as it was (SLICE-026)."""

from __future__ import annotations

from pathlib import Path

import pytest

from feed_engine.cli import main

NOW = "2026-11-24T12:00:00+00:00"
BLOCKER = b"this is a file, not a folder\n"


def prepare(tmp_path: Path) -> tuple[Path, Path]:
    """Write a one-source list, its empty sample folder and a file named `blocker`."""
    config = tmp_path / "feeds.yaml"
    config.write_text(
        "\n".join(
            [
                "settings: { window_hours: 36, max_items: 60 }",
                "topics:",
                "  - id: ai",
                "    label: AI",
                "    sources:",
                '      - { id: example-blog, url: "https://example.com/example-blog.xml" }',
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    samples = tmp_path / "samples"
    samples.mkdir()
    (tmp_path / "blocker").write_bytes(BLOCKER)
    return config, samples


def listing(folder: Path) -> list[str]:
    return sorted(str(path.relative_to(folder)) for path in folder.rglob("*"))


@pytest.mark.parametrize(
    "out_name",
    ["blocker/feed.json", "existing-folder"],
    ids=["parent-is-a-file", "output-is-a-folder"],
)
def test_fr06_inv05_inv06_an_unwritable_output_is_refused_in_one_line_and_nothing_changes(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], out_name: str
) -> None:
    """FR-06, INV-05, INV-06: an output path that cannot be written gives exit 2 and one line, no trace."""
    config, samples = prepare(tmp_path)
    (tmp_path / "existing-folder").mkdir()
    out = tmp_path / out_name
    before = listing(tmp_path)

    exit_code = main(
        [
            "refresh",
            "--config",
            str(config),
            "--sample-feeds",
            str(samples),
            "--out",
            str(out),
            "--now",
            NOW,
        ]
    )

    captured = capsys.readouterr()
    assert exit_code == 2
    assert captured.err.startswith(f"Cannot write the feed file {out}: ")
    assert captured.err.endswith("\n")
    assert len(captured.err.splitlines()) == 1
    assert "Traceback" not in captured.err
    assert captured.out == ""
    assert (tmp_path / "blocker").read_bytes() == BLOCKER
    assert (tmp_path / "existing-folder").is_dir()
    assert listing(tmp_path) == before
