"""The decision matrix of SLICE-037, rules R1 to R6: one row per case, read from the matrix's own cases.

The cases are `fixtures/slice037_matrix_cases.json`, a copy of the cell's `matrix-cases.json`. R1 to R3 run
the refresh command (`feed_engine.cli.main`, sample-feeds mode) on a written feeds.yaml, with and without last
good settings in the state; R4 to R6 run `run_refresh` with the real `RedditReader` on the Reddit stand-in and
blog items from `fake_fetcher`. Nothing reaches Reddit or a network (ADR-0004, SLICE-012/INV-01).

The helpers that build Reddit posts and blog items are shared with the other SLICE-037 tests.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping
from datetime import timedelta
from pathlib import Path
from typing import Any

import httpx
import pytest

from conftest import build_atom, build_rss
from feed_engine.config import Config, Source, Topic
from feed_engine.refresh import run_refresh
from feed_engine.sources.reddit import RedditReader
from reddit_stand_in import NFL, STEELERS, RedditStandIn
from shared_scaffolding import NOW
from slice035_scaffolding import failing
from slice036_scaffolding import asked_as_feed_reader
from slice045_scaffolding import assert_spread
from test_slice014_decision_matrix import (
    MARK,
    NINE,
    TEN_THIRTY,
    read_feed,
    read_state,
    refresh,
    snapshot,
    write_settings,
)

CASES: list[dict[str, Any]] = json.loads(
    (Path(__file__).parent / "fixtures" / "slice037_matrix_cases.json").read_text(encoding="utf-8")
)
PLAN_CASE_IDS = [
    *(f"R1-{number}" for number in range(1, 25)),
    *(f"R2-{number}" for number in range(1, 7)),
    *(f"R3-{number}" for number in range(1, 7)),
    *(f"R4-{number}" for number in range(1, 5)),
    *(f"R5-{number}" for number in range(1, 5)),
    *(f"R6-{number}" for number in range(1, 5)),
]

AI = Topic(id="ai", label="AI")
STEELERS_TOPIC = Topic(id="steelers", label="Steelers")
NFL_TOPIC = Topic(id="nfl", label="NFL")
GOOD_BLOG = Source(id="good-blog", url="https://good.example/feed.xml", topic="ai")
PUBLIC_FEED = "https://www.reddit.com/r/{subreddit}/top/.rss?t=day"
OLD_FEED = "https://old.reddit.com/r/{subreddit}/top/.rss?t=day"
INTERESTS = "I follow the Steelers.\n"

MAIN_SITE = "Main site answers"
ONLY_OLD = "Only old Reddit answers"
NEITHER = "Neither answers"
TOO_MANY_REQUESTS = "The source answered with HTTP status 429"


# --- Shared helpers: Reddit posts and blog items whose rank order is known (newest ranks first, AI off). ---


def distinct_title(seed: str) -> str:
    """A title made of five hex words from `seed`, sharing no words with any other seed's title."""
    digest = hashlib.sha256(seed.encode()).hexdigest()
    return " ".join(digest[start : start + 8] for start in range(0, 40, 8))


def reddit_thread(subreddit: str, number: int) -> str:
    """The link the feed shows for post `number` of `subreddit`: its thread on old Reddit."""
    return f"https://old.reddit.com/r/{subreddit}/comments/{subreddit}{number}/post/"


def blog_link(source_id: str, number: int) -> str:
    return f"https://{source_id}.example/post/{number}"


def reddit_feed(subreddit: str, minutes: list[int]) -> bytes:
    """A subreddit's public Atom feed: one text post per entry of `minutes`, published that long before NOW.

    Post `number` is published `minutes[number - 1]` minutes before NOW; its feed link is on www.reddit.com.
    """
    entries = [
        {
            "title": distinct_title(f"{subreddit}-{number}"),
            "link": f"https://www.reddit.com/r/{subreddit}/comments/{subreddit}{number}/post/",
            "published": NOW - timedelta(minutes=minute),
        }
        for number, minute in enumerate(minutes, start=1)
    ]
    return build_atom(f"top : {subreddit}", entries)


def blog_feed(source_id: str, minutes: list[int]) -> bytes:
    """A blog's RSS feed: item `number` published `minutes[number - 1]` minutes before NOW."""
    entries = [
        {
            "title": distinct_title(f"{source_id}-{number}"),
            "link": blog_link(source_id, number),
            "published": NOW - timedelta(minutes=minute),
            "description": "A short teaser.",
        }
        for number, minute in enumerate(minutes, start=1)
    ]
    return build_rss(source_id, entries)


def by_minutes(links: Mapping[str, int]) -> list[str]:
    """The links in rank order when only freshness differs: the newest (fewest minutes) first."""
    return sorted(links, key=lambda link: links[link])


def reddit_links(subreddit: str, minutes: list[int]) -> dict[str, int]:
    return {reddit_thread(subreddit, number): minute for number, minute in enumerate(minutes, start=1)}


def blog_links(source_id: str, minutes: list[int]) -> dict[str, int]:
    return {blog_link(source_id, number): minute for number, minute in enumerate(minutes, start=1)}


def reddit_client(stand_ins: Mapping[str, RedditStandIn]) -> httpx.Client:
    """One client for several subreddits: each request goes to the stand-in of the subreddit it names."""

    def serve(request: httpx.Request) -> httpx.Response:
        for subreddit, stand_in in stand_ins.items():
            if request.url.path.startswith(f"/r/{subreddit}/"):
                return stand_in.transport().handle_request(request)
        return httpx.Response(404, content=b"not found")

    return httpx.Client(transport=httpx.MockTransport(serve))


def answering(read: str, feed: bytes) -> RedditStandIn:
    """A stand-in whose public feed reads go as `read` says: the main site, only old Reddit, or neither."""
    stand_in = RedditStandIn()
    if read == MAIN_SITE:
        stand_in.answer("feed", feed)
    elif read == ONLY_OLD:
        stand_in.answer("feed", b"forbidden", 403)
        stand_in.answer("old-feed", feed)
    else:
        stand_in.answer("feed", b"forbidden", 403)
        stand_in.answer("old-feed", b"too many requests", 429)
    return stand_in


def assert_read_as(read: str, stand_in: RedditStandIn, subreddit: str) -> None:
    """FR-08, FR-09, INV-04: the main site is asked once; old Reddit once more only when it failed, the same
    way (the reader identity and the feed formats)."""
    main = "GET " + PUBLIC_FEED.format(subreddit=subreddit)
    if read == MAIN_SITE:
        assert stand_in.seen() == [main]
        return
    assert stand_in.seen() == [main, "GET " + OLD_FEED.format(subreddit=subreddit)]
    first, second = stand_in.requests
    assert asked_as_feed_reader(second)
    assert second.headers["user-agent"] == first.headers["user-agent"]
    assert second.headers["accept"] == first.headers["accept"]


# --- R1 to R3: the refresh command on a written source list. ---

GOOD_FEEDS = (
    "settings:\n  window_hours: 36\n  max_items: 60\n  reddit_share: 25\n  source_share: 100\n"
    "topics:\n"
    "  - id: steelers\n    label: Steelers\n    sources:\n"
    "      - id: reddit-steelers\n        kind: reddit\n        subreddit: steelers\n        max_items: 10\n"
    "  - id: ai\n    label: AI\n    sources:\n"
    "      - id: good-blog\n        url: https://good.example/feed.xml\n"
)
NEW_BLOG = "      - id: new-blog\n        url: https://new-blog.example/feed.xml\n"
REDDIT_PROBLEMS = (
    "reddit_share must be a whole number from 0 to 100, not 101; "
    "source reddit-steelers max_items must be a whole number from 1 to 60, not 61"
)
SHIPPED_MAX_ITEMS = "max_items must be a whole number from 1 to 60, not 61"
GOOD_BLOG_MINUTES = [20, 40, 60, 70, 80]


def current_feeds(feed_limits_in_range: bool, reddit_settings_in_range: bool) -> str:
    """The source list the refresh under test reads: the good one with "new-blog" added, then broken."""
    text = GOOD_FEEDS + NEW_BLOG
    if not feed_limits_in_range:
        text = text.replace("  max_items: 60\n", "  max_items: 61\n")
    if not reddit_settings_in_range:
        text = text.replace("  reddit_share: 25\n", "  reddit_share: 101\n")
        text = text.replace("        max_items: 10\n", "        max_items: 61\n")
    return text


def write_samples(folder: Path, read: str, reddit_posts: int) -> None:
    """Save the sample feeds; sample-feeds mode reads one saved feed per source, so a subreddit whose
    public feed answers (from the main site or only old Reddit) has its feed saved, and one where neither
    answers has none."""
    samples = folder / "samples"
    samples.mkdir(exist_ok=True)
    (samples / "good-blog.xml").write_bytes(blog_feed("good-blog", GOOD_BLOG_MINUTES))
    (samples / "new-blog.xml").write_bytes(blog_feed("new-blog", [30, 50]))
    reddit = samples / "reddit-steelers.xml"
    if read == NEITHER:
        reddit.unlink(missing_ok=True)
    else:
        reddit.write_bytes(reddit_feed("steelers", [5 * number for number in range(1, reddit_posts + 1)]))


def run_settings_case(
    case: Mapping[str, Any],
    folder: Path,
    capsys: pytest.CaptureFixture[str],
    assert_valid_feed: Callable[[object], None],
) -> None:
    conditions = case["conditions"]
    read = conditions["Public feed read"]
    reddit_posts = 20 if conditions["Reddit items past a limit"] == "Yes" else 3
    last_good = conditions["Last good settings exist"] == "Yes"
    write_samples(folder, read, reddit_posts)
    if last_good:
        write_settings(folder, GOOD_FEEDS, INTERESTS)
        assert refresh(folder, NINE) == 0
        assert read_state(folder)["last_good_config"]["feeds"] == GOOD_FEEDS
    feeds = current_feeds(
        conditions["Feed limits in range"] == "Yes", conditions["Reddit settings in range"] == "Yes"
    )
    write_settings(folder, feeds, INTERESTS)
    earlier = b'{"earlier": "feed file"}\n'
    if not last_good:
        (folder / "site" / "data").mkdir(parents=True)
        (folder / "site" / "data" / "feed.json").write_bytes(earlier)
    before = snapshot(folder)
    capsys.readouterr()

    code = refresh(folder, TEN_THIRTY)

    captured = capsys.readouterr()
    path = folder / "feeds.yaml"
    if not last_good:  # R1 refused as shipped (INV-05), R2 refused with the Reddit problems (FR-04 to FR-06).
        problems = SHIPPED_MAX_ITEMS if case["rule"] == "R1" else REDDIT_PROBLEMS
        if case["rule"] == "R2":
            assert case["message"] == "The source list <path> is not usable: <problems>"
            reason = case["message"].replace("<path>", str(path)).replace("<problems>", problems)
        else:
            reason = f"The source list {path} is not usable: {problems}"
        assert code == 2
        assert captured.out == ""
        assert captured.err == reason + "\n"
        assert snapshot(folder) == before
        assert (folder / "site" / "data" / "feed.json").read_bytes() == earlier
        assert not (folder / "state").exists()
        return
    # R1 with last good settings (as shipped by SLICE-014) and R3 (FR-04, INV-03): the 9:00 settings are used.
    assert code == 0
    feed = read_feed(folder)
    assert_valid_feed(feed)
    assert feed["status"]["config_note"] == MARK
    if case["rule"] == "R3":  # The status line shows the note after " · ".
        assert f" · {feed['status']['config_note']}" == case["message"]
    assert feed["status"]["source_count"] == 2
    assert read_state(folder)["last_good_config"]["feeds"] == GOOD_FEEDS
    by_source: dict[str, list[str]] = {}
    for item in feed["items"]:
        by_source.setdefault(item["source"]["id"], []).append(item["url"])
    assert "new-blog" not in by_source
    assert sorted(by_source["good-blog"]) == sorted(blog_links("good-blog", GOOD_BLOG_MINUTES))
    if read == NEITHER:
        assert "reddit-steelers" not in by_source
        assert "reddit-steelers" in failing(feed)
    else:
        # INV-01, INV-02 with the last good settings: Reddit limit 15 of 60, the source's own limit 10.
        kept = by_source["reddit-steelers"]
        assert len(kept) == min(reddit_posts, 10)
        assert kept == [reddit_thread("steelers", number) for number in range(1, len(kept) + 1)]
        assert failing(feed) == {}


# --- R4 to R6: run_refresh with the Reddit stand-in. ---


def run_reading_case(
    case: Mapping[str, Any],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """Last good settings only choose which settings load; with valid current settings `run_refresh` runs on
    them whether or not last good settings exist, so the row runs the same refresh for both."""
    conditions = case["conditions"]
    read = conditions["Public feed read"]
    past_a_limit = conditions["Reddit items past a limit"] == "Yes"
    if case["rule"] == "R5":
        # FR-02, FR-03: no reddit_share set, so 25% of 60 = 15; "reddit-nfl"'s own max_items is 3 (INV-02).
        nfl_minutes = list(range(1, 11))
        steelers_minutes = list(range(11, 31))
        blog_minutes = list(range(31, 81))
        nfl = NFL.model_copy(update={"max_items": 3})
        sources = (nfl, STEELERS, GOOD_BLOG)
        topics = (NFL_TOPIC, STEELERS_TOPIC, AI)
        stand_ins = {
            "nfl": answering(read, reddit_feed("nfl", nfl_minutes)),
            "steelers": answering(read, reddit_feed("steelers", steelers_minutes)),
        }
        expected = by_minutes(
            {
                **dict(list(reddit_links("nfl", nfl_minutes).items())[:3]),
                **dict(list(reddit_links("steelers", steelers_minutes).items())[:12]),
                **dict(list(blog_links("good-blog", blog_minutes).items())[:45]),
            }
        )
    else:
        steelers_minutes = [5 * number for number in range(1, 21)] if past_a_limit else [10, 30, 50]
        blog_minutes = [20, 40, 60, 70, 80]
        sources = (STEELERS, GOOD_BLOG)
        topics = (STEELERS_TOPIC, AI)
        stand_ins = {"steelers": answering(read, reddit_feed("steelers", steelers_minutes))}
        links = blog_links("good-blog", blog_minutes)
        if case["rule"] == "R4":
            links |= reddit_links("steelers", steelers_minutes)
        expected = by_minutes(links)
    config = Config(window_hours=36, max_items=60, source_share=100, topics=topics, sources=sources)
    reader = RedditReader(None, client=reddit_client(stand_ins))
    fetcher = fake_fetcher({"good-blog": blog_feed("good-blog", blog_minutes)})

    feed = run_refresh(config, fetcher, NOW, reddit=reader)

    assert_valid_feed(feed)
    if case["rule"] == "R5":
        # SLICE-045 FR-02, FR-03: the items kept are the same, since a source's best items by spread rank
        # are its best by rank; they are placed so that no two neighbours share a source.
        assert sorted(item["url"] for item in feed["items"]) == sorted(expected)
        assert_spread(feed["items"])
    else:
        assert [item["url"] for item in feed["items"]] == expected
        ranks = [item["rank_score"] for item in feed["items"]]
        assert ranks == sorted(ranks, reverse=True)
    for subreddit, stand_in in stand_ins.items():
        assert_read_as(read, stand_in, subreddit)
    if case["rule"] == "R6":  # FR-11, INV-06: failing with the old Reddit read's reason; the rest appears.
        reason = case["message"].replace("<reason>", TOO_MANY_REQUESTS)
        assert failing(feed) == {"reddit-steelers": reason}
        assert reason == "Reddit refused or could not be reached: The source answered with HTTP status 429"
    else:  # R4 (FR-01, FR-10) and R5 (FR-01, FR-02, INV-01, INV-02): nothing failing, kept by rank.
        assert failing(feed) == {}
        reddit_kept = [item for item in feed["items"] if item["source"]["id"].startswith("reddit-")]
        assert len(reddit_kept) <= (15 if case["rule"] == "R5" else 3)


def test_the_copy_holds_every_case_the_plan_names() -> None:
    """R1 to R6: the cases read are the matrix's 48, each once, with the rule its id names."""
    assert [case["id"] for case in CASES] == PLAN_CASE_IDS
    assert all(case["id"].startswith(case["rule"] + "-") for case in CASES)


@pytest.mark.parametrize("case", CASES, ids=[case["id"] for case in CASES])
def test_decision_matrix_cases(
    case: dict[str, Any],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """R1 to R6 (FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, FR-08, FR-09, FR-10, FR-11, INV-01, INV-02, INV-03,
    INV-04, INV-05, INV-06): each case gives the matrix's outcome, its exact message and its side effects; a
    refusal changes nothing."""
    if case["rule"] in {"R1", "R2", "R3"}:
        run_settings_case(case, tmp_path, capsys, assert_valid_feed)
    else:
        run_reading_case(case, fake_fetcher, assert_valid_feed)
