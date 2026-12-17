"""Scenarios of SLICE-007: the feed reshuffles by what is good and fresh."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from feed_engine import rank as ranking
from feed_engine.cli import main
from feed_engine.config import Config, Source, Topic
from feed_engine.normalize import Item, normalize_source
from feed_engine.refresh import Judging, run_refresh
from feed_engine.score import JudgeAnswer, ScoreItem
from feed_engine.state import Budget, State, StoredItem

NOW = datetime(2026, 11, 26, 12, 0, tzinfo=UTC)
BLOG = Source(id="example-blog", url="https://example.com/blog.xml", topic="ai", paywalled=False)
CONFIG = Config(
    window_hours=36, max_items=60, source_share=100, topics=(Topic(id="ai", label="AI"),), sources=(BLOG,)
)
STAND_IN_REASON = "Stand-in reason"


def make_item(
    item_id: str,
    *,
    hours_ago: float = 1.0,
    source_id: str = "blog",
    points: int | None = None,
    covered_by: int = 0,
) -> Item:
    return Item(
        id=item_id,
        title=f"Title {item_id}",
        url=f"https://example.com/{item_id}",
        source_id=source_id,
        source_name=source_id,
        topic="ai",
        published_at=NOW - timedelta(hours=hours_ago),
        summary="",
        score=points,
        also_covered_by=tuple(f"other-{number}" for number in range(covered_by)),
    )


def rank(items: list[Item], scores: dict[str, int]) -> list[ranking.Ranked]:
    return ranking.rank_items(
        items,
        now=NOW,
        scores=scores,
        priors={},
        kinds={},
        quality_floor=35,
        max_items=60,
    )


def hot_of(ranked: list[ranking.Ranked], item_id: str) -> float:
    return next(entry.hot for entry in ranked if entry.item.id == item_id)


class StandInJudge:
    """A judging service that never leaves the test; it answers only the titles it has a quality for."""

    def __init__(self, qualities: dict[str, int]) -> None:
        self._qualities = qualities

    def judge(self, batch: list[dict[str, str]], interests: str) -> JudgeAnswer:
        scores = [
            ScoreItem(id=entry["id"], quality=self._qualities[entry["title"]], why=STAND_IN_REASON)
            for entry in batch
            if entry["title"] in self._qualities
        ]
        return JudgeAnswer(scores=scores, input_tokens=100, output_tokens=20)


def refresh(
    rss: Callable[..., bytes],
    fake_fetcher: Callable[..., Any],
    posts: dict[str, float],
    qualities: dict[str, int],
) -> dict[str, Any]:
    """Run one refresh over one source whose posts are `{title: hours ago}`, judged by a stand-in.

    The stand-in gives each title in `qualities` that quality and leaves the other titles unanswered.
    """
    entries = [
        {
            "title": title,
            "link": f"https://example.com/{title.lower().replace(' ', '-')}",
            "published": NOW - timedelta(hours=hours_ago),
            "description": f"Teaser of {title}.",
        }
        for title, hours_ago in posts.items()
    ]
    budget = Budget(date=NOW.date(), items_scored=0, input_tokens=0, output_tokens=0, est_usd=0)
    state = State(items={}, budget=budget, last_refresh=None)
    judging = Judging(judge=StandInJudge(qualities), interests="I follow the Steelers.", state=state)
    fetcher = fake_fetcher({BLOG.id: rss("Example Blog", entries)})
    return run_refresh(CONFIG, fetcher, NOW, judging=judging)


def test_ac04_boosts_are_capped() -> None:
    """AC-04, INV-01: engagement adds at most 50% and coverage at most 30%, so the rank is q x f x 1.8."""
    # Given an item with points a billion times its kind's median, covered by 10 sources
    huge = make_item("huge", source_id="s1", points=10**9, covered_by=10)
    crowd = [make_item(f"crowd-{number}", source_id=f"c{number}", points=1) for number in range(3)]
    only_engagement = make_item("only-engagement", source_id="s2", points=10**9)
    only_coverage = make_item("only-coverage", source_id="s3", covered_by=10)
    scores = {"huge": 80, "only-engagement": 80, "only-coverage": 80}

    # When the ranks are computed
    ranked = rank([huge, only_engagement, only_coverage, *crowd], scores)

    # Then engagement adds exactly 50%, coverage exactly 30%, and together 80%
    base = 0.8 * ranking.freshness(huge.published_at, now=NOW)
    assert hot_of(ranked, "only-engagement") == pytest.approx(base * 1.5)
    assert hot_of(ranked, "only-coverage") == pytest.approx(base * 1.3)
    assert hot_of(ranked, "huge") == pytest.approx(base * 1.8)


def test_ac05_same_inputs_same_order() -> None:
    """AC-05, INV-02: the same 20 items at the same moment give the same order and the same ranks."""
    # Given 20 items with mixed scores, ages, engagement and coverage
    items = [
        make_item(
            f"item-{number}",
            hours_ago=(number * 7 % 11) + 0.5,
            source_id=f"s{number % 4}",
            points=None if number % 3 == 0 else number * 13,
            covered_by=number % 5,
        )
        for number in range(20)
    ]
    scores = {item.id: 20 + (number * 17 % 80) for number, item in enumerate(items) if number % 6 != 0}

    # When the order is computed twice, the second time from a reversed list
    first = rank(items, scores)
    second = rank(items[::-1], scores)

    # Then both orders and all rank values are identical
    assert [entry.item.id for entry in first] == [entry.item.id for entry in second]
    assert [entry.hot for entry in first] == [entry.hot for entry in second]


def test_ac10_engagement_is_compared_within_one_kind_of_source() -> None:
    """AC-10, FR-09: Hacker News items are compared with each other, and a blog item gets no boost."""
    # Given two Hacker News items (300 and 30 points) and a blog item with no engagement, all scored 70
    popular = make_item("popular", source_id="hn-top", points=300)
    quiet = make_item("quiet", source_id="hn-new", points=30)
    blog = make_item("blog-post", source_id="blog")
    kinds = {"hn-top": "hn", "hn-new": "hn", "blog": "feed"}

    # When the ranks are computed
    ranked = ranking.rank_items(
        [popular, quiet, blog],
        now=NOW,
        scores={"popular": 70, "quiet": 70, "blog-post": 70},
        priors={},
        kinds=kinds,
        quality_floor=35,
        max_items=60,
    )

    # Then the 300-point item has the larger boost and the blog item has none
    base = 0.7 * ranking.freshness(popular.published_at, now=NOW)
    boosts = {entry.item.id: entry.hot / base - 1 for entry in ranked}
    assert boosts["popular"] > boosts["quiet"] > 0
    assert boosts["blog-post"] == pytest.approx(0.0)


def test_ac01_fresh_good_items_lead(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-01, FR-01, FR-04: A (80, 1 hour old) leads B (80, 8 hours old); each rank is 0.8 x freshness."""
    # Given A scored 80 posted 1 hour ago and B scored 80 posted 8 hours ago, from one source
    # When a refresh runs
    feed = refresh(rss, fake_fetcher, {"Item B": 8, "Item A": 1}, {"Item A": 80, "Item B": 80})

    # Then A appears above B, each ranked at 0.8 x its freshness
    assert_valid_feed(feed)
    assert [published["title"] for published in feed["items"]] == ["Item A", "Item B"]
    expected = [0.8 * ranking.freshness(NOW - timedelta(hours=hours), now=NOW) for hours in (1, 8)]
    assert [published["rank_score"] for published in feed["items"]] == pytest.approx(expected)


def test_ac02_quality_beats_a_small_freshness_gap(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-02, FR-01: A (90, 3 hours old) comes before B (40, 2 hours old)."""
    # Given A scored 90 posted 3 hours ago and B scored 40 posted 2 hours ago
    # When a refresh runs
    feed = refresh(rss, fake_fetcher, {"Item B": 2, "Item A": 3}, {"Item A": 90, "Item B": 40})

    # Then A appears above B
    assert_valid_feed(feed)
    assert [published["title"] for published in feed["items"]] == ["Item A", "Item B"]


def test_ac03_below_floor_items_are_left_out(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-03, FR-02: with a floor of 35 an item scored 20 is not in the feed or counted; one scored 80 is."""
    # Given a quality floor of 35 and items scored 20 and 80
    assert CONFIG.quality_floor == 35

    # When a refresh runs
    feed = refresh(rss, fake_fetcher, {"Item Low": 1, "Item High": 2}, {"Item Low": 20, "Item High": 80})

    # Then the item scored 20 is left out and not counted, and the item scored 80 is in the feed
    assert_valid_feed(feed)
    assert [published["title"] for published in feed["items"]] == ["Item High"]
    assert feed["status"]["item_count"] == 1


def test_ac07_the_bottom_keeps_the_best_60_not_the_newest_60(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-07, FR-06: of 75 eligible items the feed keeps the 60 highest-ranked, not the 60 newest."""
    # Given 10 newest items (10 to 55 minutes old) scored 36 and 65 older ones (1 to 7 hours old) scored 90
    newest = {f"Recent {number}": (10 + 5 * number) / 60 for number in range(10)}
    older = {f"Good {number}": 1 + 6 * number / 64 for number in range(65)}
    qualities = {title: 36 for title in newest} | {title: 90 for title in older}

    # When a refresh runs
    feed = refresh(rss, fake_fetcher, newest | older, qualities)

    # Then the feed holds exactly 60 items, in non-increasing rank, none of them one of the 10 newest
    assert_valid_feed(feed)
    ranks = [published["rank_score"] for published in feed["items"]]
    assert len(feed["items"]) == 60
    assert ranks == sorted(ranks, reverse=True)
    assert not any(published["title"].startswith("Recent") for published in feed["items"])


def test_ac08_an_unscored_item_is_ranked_like_ai_off(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-08, FR-07: judging on, an item with no result ranks at 0.5 x freshness; one scored 20 is out."""
    # Given judging is on, the stand-in gives A no result and B a score of 20, both posted 1 hour ago
    # When a refresh runs
    feed = refresh(rss, fake_fetcher, {"Item A": 1, "Item B": 1}, {"Item B": 20})

    # Then A is in the feed at 0.5 x freshness and B is not
    assert_valid_feed(feed)
    [published] = feed["items"]
    assert published["title"] == "Item A"
    assert published["rank_score"] == pytest.approx(
        0.5 * ranking.freshness(NOW - timedelta(hours=1), now=NOW)
    )


def test_ac09_source_adjustments_default_to_zero(
    tmp_path: Path, rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-09, FR-08: in AI off mode a source with `prior: 0.1` ranks above one with none (0.6 against 0.5)."""
    # Given AI off (no API key), "Example Blog" with an adjustment of 0.1 and "Example Daily" with none,
    # each with one item posted 1 hour ago; the source ids put "Example Daily" first on the tie-break alone
    (tmp_path / "feeds.yaml").write_text(
        "settings: { window_hours: 36, max_items: 60 }\n"
        "topics:\n"
        "  - id: ai\n"
        "    label: AI\n"
        "    sources:\n"
        '      - { id: b-blog, url: "https://example.com/blog.xml", prior: 0.1 }\n'
        '      - { id: a-daily, url: "https://example.com/daily.xml" }\n',
        encoding="utf-8",
    )
    samples = tmp_path / "samples"
    samples.mkdir()
    for source_id, name in (("b-blog", "Example Blog"), ("a-daily", "Example Daily")):
        entry = {
            "title": f"{name} post",
            "link": f"https://example.com/{source_id}-post",
            "published": NOW - timedelta(hours=1),
            "description": "A teaser.",
        }
        (samples / f"{source_id}.xml").write_bytes(rss(name, [entry]))
    out = tmp_path / "out" / "feed.json"

    # When a refresh runs
    exit_code = main(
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

    # Then the "Example Blog" item comes first, ranked at 0.6 x freshness against 0.5 x freshness
    assert exit_code == 0
    feed = json.loads(out.read_text(encoding="utf-8"))
    assert_valid_feed(feed)
    assert feed["status"]["ai"] == "off"
    assert [published["source"]["name"] for published in feed["items"]] == ["Example Blog", "Example Daily"]
    fresh = ranking.freshness(NOW - timedelta(hours=1), now=NOW)
    assert [published["rank_score"] for published in feed["items"]] == pytest.approx(
        [0.6 * fresh, 0.5 * fresh]
    )


def test_ac06_ai_off_still_orders_by_freshness(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any], assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-06, FR-03, FR-05: with no judge a stored score of 20 is not read; rank is 0.5 x freshness."""
    # Given scores kept from an earlier refresh (20 for the newest item, 90 for the oldest) and no judge
    hours = {"Item Newest": 1, "Item Middle": 2, "Item Oldest": 3}
    entries = [
        {
            "title": title,
            "link": f"https://example.com/{title.lower().replace(' ', '-')}",
            "published": NOW - timedelta(hours=hours_ago),
            "description": f"Teaser of {title}.",
        }
        for title, hours_ago in hours.items()
    ]
    data = rss("Example Blog", entries)
    ids = {item.title: item.id for item in normalize_source(BLOG, data)}
    earlier = NOW - timedelta(hours=1)
    state = State(
        items={
            ids["Item Newest"]: StoredItem(judged_at=earlier, score=20, why="Old reason", scored_by="m"),
            ids["Item Oldest"]: StoredItem(judged_at=earlier, score=90, why="Old reason", scored_by="m"),
        },
        budget=Budget(date=NOW.date(), items_scored=2, input_tokens=0, output_tokens=0, est_usd=0),
        last_refresh=None,
    )

    # When a refresh runs without a judge
    feed = run_refresh(
        CONFIG,
        fake_fetcher({BLOG.id: data}),
        NOW,
        judging=Judging(judge=None, interests="I follow the Steelers.", state=state),
    )

    # Then every item is in the feed at 0.5 x its freshness, ordered by freshness, and the feed says AI off
    assert_valid_feed(feed)
    assert feed["status"]["ai"] == "off"
    assert [published["title"] for published in feed["items"]] == [
        "Item Newest",
        "Item Middle",
        "Item Oldest",
    ]
    expected = [0.5 * ranking.freshness(NOW - timedelta(hours=hours_ago), now=NOW) for hours_ago in (1, 2, 3)]
    assert [published["rank_score"] for published in feed["items"]] == pytest.approx(expected)
