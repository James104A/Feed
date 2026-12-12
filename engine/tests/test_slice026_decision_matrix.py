"""The decision matrix of SLICE-026, every case run through `feed-engine refresh` in sample-feeds mode.

Rules R1 to R3 (FR-01, FR-02, FR-03, INV-01, INV-02, INV-05, INV-06) refuse bad settings, R4 (FR-06) an
unwritable output, R5 (FR-04, INV-03) an oversized source, R6 (FR-05, INV-04) lower-cases a link's
scheme and R7 (INV-04) leaves a lower-case link alone.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from feed_engine.cli import main

NOW = "2026-11-24T12:00:00+00:00"
EARLIER_FEED = b'{"earlier": "feed file"}\n'
BLOCKER = b"this is a file, not a folder\n"
OVER_5_MB = 5_000_001

IN, OUT = "In range", "Out of range"
YES, NO = "Yes", "No"
UP_TO, OVER = "Up to 5 MB", "Over 5 MB"
LOWER, MIXED = "Lower case", "Upper or mixed case"

# One row per case of `decision_matrix.cases` in spec.json:
# (case id, rule, window_hours, max_items, output path writable, source response size, link scheme case)
CASES = [
    ("R1-1", "R1", OUT, IN, YES, UP_TO, LOWER),
    ("R1-2", "R1", OUT, IN, YES, UP_TO, MIXED),
    ("R1-3", "R1", OUT, IN, YES, OVER, LOWER),
    ("R1-4", "R1", OUT, IN, YES, OVER, MIXED),
    ("R1-5", "R1", OUT, IN, NO, UP_TO, LOWER),
    ("R1-6", "R1", OUT, IN, NO, UP_TO, MIXED),
    ("R1-7", "R1", OUT, IN, NO, OVER, LOWER),
    ("R1-8", "R1", OUT, IN, NO, OVER, MIXED),
    ("R2-1", "R2", IN, OUT, YES, UP_TO, LOWER),
    ("R2-2", "R2", IN, OUT, YES, UP_TO, MIXED),
    ("R2-3", "R2", IN, OUT, YES, OVER, LOWER),
    ("R2-4", "R2", IN, OUT, YES, OVER, MIXED),
    ("R2-5", "R2", IN, OUT, NO, UP_TO, LOWER),
    ("R2-6", "R2", IN, OUT, NO, UP_TO, MIXED),
    ("R2-7", "R2", IN, OUT, NO, OVER, LOWER),
    ("R2-8", "R2", IN, OUT, NO, OVER, MIXED),
    ("R3-1", "R3", OUT, OUT, YES, UP_TO, LOWER),
    ("R3-2", "R3", OUT, OUT, YES, UP_TO, MIXED),
    ("R3-3", "R3", OUT, OUT, YES, OVER, LOWER),
    ("R3-4", "R3", OUT, OUT, YES, OVER, MIXED),
    ("R3-5", "R3", OUT, OUT, NO, UP_TO, LOWER),
    ("R3-6", "R3", OUT, OUT, NO, UP_TO, MIXED),
    ("R3-7", "R3", OUT, OUT, NO, OVER, LOWER),
    ("R3-8", "R3", OUT, OUT, NO, OVER, MIXED),
    ("R4-1", "R4", IN, IN, NO, UP_TO, LOWER),
    ("R4-2", "R4", IN, IN, NO, UP_TO, MIXED),
    ("R4-3", "R4", IN, IN, NO, OVER, LOWER),
    ("R4-4", "R4", IN, IN, NO, OVER, MIXED),
    ("R5-1", "R5", IN, IN, YES, OVER, LOWER),
    ("R5-2", "R5", IN, IN, YES, OVER, MIXED),
    ("R6-1", "R6", IN, IN, YES, UP_TO, MIXED),
    ("R7-1", "R7", IN, IN, YES, UP_TO, LOWER),
]

BAD_WINDOW = "window_hours must be a whole number from 1 to 168, not 0"
BAD_MAX = "max_items must be a whole number from 1 to 60, not 61"
REFUSALS = {"R1": BAD_WINDOW, "R2": BAD_MAX, "R3": f"{BAD_WINDOW}; {BAD_MAX}"}


def listing(folder: Path) -> list[str]:
    return sorted(str(path.relative_to(folder)) for path in folder.rglob("*"))


@pytest.mark.parametrize(
    ("case_id", "rule", "window", "max_items", "writable", "size", "link_case"),
    CASES,
    ids=[case[0] for case in CASES],
)
def test_decision_matrix_cases(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
    assert_valid_feed: Callable[[object], None],
    case_id: str,
    rule: str,
    window: str,
    max_items: str,
    writable: str,
    size: str,
    link_case: str,
) -> None:
    """R1 to R7 (FR-01 to FR-06, INV-01 to INV-06): each case gives the matrix's outcome and side effects."""
    config = tmp_path / "feeds.yaml"
    config.write_text(
        "\n".join(
            [
                f"settings: {{ window_hours: {'0' if window == OUT else '36'},"
                f" max_items: {'61' if max_items == OUT else '60'} }}",
                "topics:",
                "  - id: ai",
                "    label: AI",
                "    sources:",
                '      - { id: example-blog, url: "https://example.com/example-blog.xml" }',
                '      - { id: big-feed, url: "https://example.com/big-feed.xml" }',
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    now = datetime.fromisoformat(NOW)
    scheme = "HtTpS" if link_case == MIXED else "https"
    blog_entry = {
        "title": "Blog post",
        "link": f"{scheme}://example.com/blog/post",
        "published": now - timedelta(hours=1),
        "description": "Teaser.",
    }
    big_entry = {
        "title": "Big post",
        "link": "https://example.com/big/post",
        "published": now - timedelta(hours=2),
        "description": "Teaser.",
    }
    samples = tmp_path / "samples"
    samples.mkdir()
    (samples / "example-blog.xml").write_bytes(rss("Example Blog", [blog_entry]))
    big = rss("Big Feed", [big_entry])
    if size == OVER:
        big = big + b" " * (OVER_5_MB - len(big))
    (samples / "big-feed.xml").write_bytes(big)
    (tmp_path / "blocker").write_bytes(BLOCKER)
    if writable == YES:
        out = tmp_path / "feed.json"
        out.write_bytes(EARLIER_FEED)
    else:
        out = tmp_path / "blocker" / "feed.json"
    before = listing(tmp_path)

    exit_code = main(
        ["refresh", "--config", str(config), "--sample-feeds", str(samples), "--out", str(out), "--now", NOW]
    )

    captured = capsys.readouterr()
    if rule in REFUSALS:
        assert exit_code == 2, case_id
        assert captured.err == f"The source list {config} is not usable: {REFUSALS[rule]}\n", case_id
        assert captured.out == "", case_id
        assert listing(tmp_path) == before, case_id
        assert (tmp_path / "blocker").read_bytes() == BLOCKER, case_id
        if writable == YES:
            assert out.read_bytes() == EARLIER_FEED, case_id
    elif rule == "R4":
        assert exit_code == 2, case_id
        assert captured.err.startswith(f"Cannot write the feed file {out}: "), case_id
        assert len(captured.err.splitlines()) == 1, case_id
        assert captured.out == "", case_id
        assert listing(tmp_path) == before, case_id
        assert (tmp_path / "blocker").read_bytes() == BLOCKER, case_id
    else:
        assert exit_code == 0, case_id
        feed = json.loads(out.read_text(encoding="utf-8"))
        assert_valid_feed(feed)
        urls = {item["title"]: item["url"] for item in feed["items"]}
        if rule == "R5":
            assert feed["status"]["sources_failing"] == [
                {"id": "big-feed", "error": "The source sent more than 5 MB"}
            ], case_id
            assert set(urls) == {"Blog post"}, case_id
        else:
            assert feed["status"]["sources_failing"] == [], case_id
            assert urls["Blog post"] == "https://example.com/blog/post", case_id
