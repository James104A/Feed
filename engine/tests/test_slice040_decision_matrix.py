"""The decision matrix of SLICE-040, rules R1 to R5: one row per case, read from the matrix's own cases.

The cases are `fixtures/slice040_matrix_cases.json`, a copy of the cell's `matrix-cases.json`: 16 cases. Each
runs the refresh command (`feed_engine.cli.main`, sample-feeds mode, `--now`) on a written source list and
saved sample feeds, with and without last good settings in the state. Nothing reaches a network (ADR-0004).

Requirements covered: FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, FR-07, INV-01, INV-02, INV-03, INV-04, INV-05.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

from feed_engine.cli import main
from slice035_scaffolding import failing
from test_slice014_decision_matrix import (
    MARK,
    NINE,
    TEN_THIRTY,
    read_feed,
    read_state,
    snapshot,
    write_settings,
)
from test_slice037_decision_matrix import blog_feed, blog_link, reddit_feed, reddit_thread

CASES: list[dict[str, Any]] = json.loads(
    (Path(__file__).parent / "fixtures" / "slice040_matrix_cases.json").read_text(encoding="utf-8")
)
PLAN_CASE_IDS = [
    *(f"R1-{number}" for number in range(1, 9)),
    *(f"R2-{number}" for number in range(1, 3)),
    *(f"R3-{number}" for number in range(1, 3)),
    *(f"R4-{number}" for number in range(1, 3)),
    *(f"R5-{number}" for number in range(1, 3)),
]

INTERESTS = "I follow the Steelers.\n"
FEED_LIMIT = "max_items must be a whole number from 1 to 60, not 61"  # INV-04: exactly as shipped.
SHARE_PROBLEMS = (  # FR-05, FR-06, FR-07: both named, in file order, joined by "; ".
    "source_share must be a whole number from 1 to 100, not 150; "
    "source capped-blog max_items must be a whole number from 1 to 60, not 0"
)

# Sources of the source list under test: id -> (the source's own max_items when it has one, items saved).
# "Items past a source's limit" Yes saves more items than a source may show; No saves no more than it may.
BLOGS = ("busy-blog", "capped-blog", "wide-blog", "good-blog")
OWN_MAX = {"capped-blog": 4, "wide-blog": 15}
SAVED = {
    True: {"busy-blog": 20, "capped-blog": 10, "wide-blog": 20, "good-blog": 5, "reddit-steelers": 20},
    False: {"busy-blog": 5, "capped-blog": 3, "wide-blog": 5, "good-blog": 5, "reddit-steelers": 3},
}
NEW_BLOG_ITEMS = 5
# Each source's saved items are published at distinct times, so the best-ranked are the newest.
OFFSET = {
    "busy-blog": 1,
    "capped-blog": 2,
    "wide-blog": 3,
    "good-blog": 4,
    "new-blog": 5,
    "reddit-steelers": 6,
}
SOURCE_LIMIT = 9  # FR-02, FR-03: 15% of max_items 60, from the default share.
REDDIT_LIMIT = 6  # reddit_share 10 of 60 (INV-05).


def minutes(source: str, count: int) -> list[int]:
    return [OFFSET[source] + 10 * number for number in range(1, count + 1)]


def source_list(*, feed_limits_ok: bool, settings_ok: bool, with_new_blog: bool) -> str:
    """The source list: settings in range, or the feed's max_items at 61 (R1) and/or source_share 150 with
    "capped-blog" at max_items 0 (R2). No source_share is written when in range, so the default 15 applies."""
    settings = (
        f"settings:\n  window_hours: 36\n  max_items: {60 if feed_limits_ok else 61}\n  reddit_share: 10\n"
    )
    if not settings_ok:
        settings += "  source_share: 150\n"
    blogs = []
    for source in BLOGS:
        own = OWN_MAX.get(source)
        if source == "capped-blog" and not settings_ok:
            own = 0
        extra = "" if own is None else f"        max_items: {own}\n"
        blogs.append(f"      - id: {source}\n        url: https://{source}.example/feed.xml\n{extra}")
    if with_new_blog:
        blogs.append("      - id: new-blog\n        url: https://new-blog.example/feed.xml\n")
    return (
        settings
        + "topics:\n  - id: ai\n    label: AI\n    sources:\n"
        + "".join(blogs)
        + "  - id: steelers\n    label: Steelers\n    sources:\n"
        + "      - id: reddit-steelers\n        kind: reddit\n        subreddit: steelers\n"
    )


def write_samples(folder: Path, past_a_limit: bool) -> None:
    samples = folder / "samples"
    samples.mkdir(exist_ok=True)
    saved = SAVED[past_a_limit]
    for source in BLOGS:
        (samples / f"{source}.xml").write_bytes(blog_feed(source, minutes(source, saved[source])))
    (samples / "new-blog.xml").write_bytes(blog_feed("new-blog", minutes("new-blog", NEW_BLOG_ITEMS)))
    reddit = reddit_feed("steelers", minutes("reddit-steelers", saved["reddit-steelers"]))
    (samples / "reddit-steelers.xml").write_bytes(reddit)


def expected_items(past_a_limit: bool, with_new_blog: bool) -> dict[str, list[str]]:
    """FR-01, FR-02, FR-03, FR-04, INV-01, INV-02, INV-05: each source's best items within its limit, by
    source: the source limit 9, lowered by its own max_items (4; 15 cannot raise it), Reddit's total at 6."""
    saved = SAVED[past_a_limit]
    expected: dict[str, list[str]] = {}
    for source in BLOGS:
        limit = min(SOURCE_LIMIT, OWN_MAX.get(source, SOURCE_LIMIT))
        expected[source] = [blog_link(source, number) for number in range(1, min(saved[source], limit) + 1)]
    if with_new_blog:
        expected["new-blog"] = [
            blog_link("new-blog", n) for n in range(1, min(NEW_BLOG_ITEMS, SOURCE_LIMIT) + 1)
        ]
    reddit_kept = min(saved["reddit-steelers"], SOURCE_LIMIT, REDDIT_LIMIT)
    expected["reddit-steelers"] = [reddit_thread("steelers", number) for number in range(1, reddit_kept + 1)]
    return expected


def refresh(folder: Path, now: str) -> int:
    """The refresh command on the folder's source list and sample feeds, at `now`."""
    return main(
        [
            "refresh",
            "--config",
            str(folder / "feeds.yaml"),
            "--sample-feeds",
            str(folder / "samples"),
            "--out",
            str(folder / "site" / "data" / "feed.json"),
            "--now",
            now,
        ]
    )


@dataclass
class Outcome:
    code: int
    out: str
    err: str
    before: dict[str, bytes | None]
    earlier: bytes
    last_good: bool
    feed_limits_ok: bool
    settings_ok: bool
    past_a_limit: bool


def run_case(case: dict[str, Any], folder: Path, capsys: pytest.CaptureFixture[str]) -> Outcome:
    """Turn a case into a call: set up the folder from its four conditions, then run the refresh command."""
    conditions = case["conditions"]
    feed_limits_ok = conditions["Feed limits in range"] == "Yes"
    settings_ok = conditions["Share and source settings in range"] == "Yes"
    last_good = conditions["Last good settings exist"] == "Yes"
    past_a_limit = conditions["Items past a source's limit"] == "Yes"
    write_samples(folder, past_a_limit)
    earlier = b'{"earlier": "feed file"}\n'
    if last_good:
        good = source_list(feed_limits_ok=True, settings_ok=True, with_new_blog=False)
        write_settings(folder, good, INTERESTS)
        assert refresh(folder, NINE) == 0
        assert read_state(folder)["last_good_config"]["feeds"] == good
    else:
        (folder / "site" / "data").mkdir(parents=True)
        (folder / "site" / "data" / "feed.json").write_bytes(earlier)
    current = source_list(feed_limits_ok=feed_limits_ok, settings_ok=settings_ok, with_new_blog=True)
    write_settings(folder, current, INTERESTS)
    before = snapshot(folder)
    capsys.readouterr()
    code = refresh(folder, TEN_THIRTY)
    captured = capsys.readouterr()
    return Outcome(
        code,
        captured.out,
        captured.err,
        before,
        earlier,
        last_good,
        feed_limits_ok,
        settings_ok,
        past_a_limit,
    )


def assert_kept(feed: dict[str, Any], expected: dict[str, list[str]]) -> None:
    by_source: dict[str, list[str]] = {}
    for item in feed["items"]:
        by_source.setdefault(item["source"]["id"], []).append(item["url"])
    assert {source: sorted(urls) for source, urls in by_source.items()} == {
        source: sorted(urls) for source, urls in expected.items()
    }
    ranks = [item["rank_score"] for item in feed["items"]]
    assert ranks == sorted(ranks, reverse=True)
    assert feed["status"]["item_count"] == len(feed["items"]) == sum(map(len, expected.values()))
    assert failing(feed) == {}
    reddit_items = by_source.get("reddit-steelers", [])
    assert len(reddit_items) <= REDDIT_LIMIT  # INV-05
    assert all(len(urls) <= SOURCE_LIMIT for urls in by_source.values())  # INV-01, INV-02


def test_the_copy_holds_every_case_the_plan_names() -> None:
    """R1 to R5: the cases read are the matrix's 16, each once, with the rule its id names."""
    assert [case["id"] for case in CASES] == PLAN_CASE_IDS
    assert len(CASES) == 16
    assert all(case["id"].startswith(case["rule"] + "-") for case in CASES)


@pytest.mark.parametrize("case", CASES, ids=[case["id"] for case in CASES])
def test_decision_matrix_cases(
    case: dict[str, Any],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """R1 to R5 (FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, FR-07, INV-01, INV-02, INV-03, INV-04, INV-05):
    each case gives the matrix's outcome, exact message and side effects; a refusal changes nothing."""
    outcome = run_case(case, tmp_path, capsys)
    rule = case["rule"]
    refused = rule == "R2" or (rule == "R1" and not outcome.last_good)
    if refused:
        # R1 (INV-04): the shipped max_items reason alone, whatever the share and source settings hold.
        # R2 (FR-05, FR-06, FR-07, INV-03): both out-of-range settings named in file order, one line.
        if rule == "R2":
            assert case["message"] == "The source list <path> is not usable: <problems>"
            template = case["message"]
            problems = SHARE_PROBLEMS
        else:
            template = "The source list <path> is not usable: <problems>"
            problems = FEED_LIMIT
        reason = template.replace("<path>", str(tmp_path / "feeds.yaml")).replace("<problems>", problems)
        assert outcome.code == 2
        assert outcome.out == ""
        assert outcome.err == reason + "\n"
        assert snapshot(tmp_path) == outcome.before  # side effects: none
        assert (tmp_path / "site" / "data" / "feed.json").read_bytes() == outcome.earlier
        assert not (tmp_path / "state").exists()
        return
    assert outcome.code == 0
    feed = read_feed(tmp_path)
    assert_valid_feed(feed)
    if rule in {"R1", "R3"}:
        # R1 with last good settings (INV-04, as shipped) and R3 (FR-05, INV-03): the feed is built from
        # the 14:00 settings, not the broken ones; "new-blog" is not read.
        assert feed["status"]["config_note"] == MARK
        assert f" · {feed['status']['config_note']}" == (case["message"] or f" · {MARK}")
        if rule == "R3":
            assert case["message"] == " · Using last good config"
        assert feed["status"]["source_count"] == 5
        assert read_state(tmp_path)["last_good_config"]["feeds"] == source_list(
            feed_limits_ok=True, settings_ok=True, with_new_blog=False
        )
        assert_kept(feed, expected_items(outcome.past_a_limit, with_new_blog=False))
        return
    # R4 and R5 (FR-01, FR-02, FR-03, FR-04, INV-01, INV-02, INV-05): the current settings are used.
    assert case["message"] == ""
    assert feed["status"].get("config_note") is None
    assert feed["status"]["source_count"] == 6
    expected = expected_items(outcome.past_a_limit, with_new_blog=True)
    assert_kept(feed, expected)
    if rule == "R4":  # FR-01: nothing is past a limit, so every saved item appears.
        assert sum(SAVED[False].values()) + NEW_BLOG_ITEMS == len(feed["items"])
    else:  # Some source is past its limit: fewer items than saved.
        assert len(feed["items"]) < sum(SAVED[True].values()) + NEW_BLOG_ITEMS
