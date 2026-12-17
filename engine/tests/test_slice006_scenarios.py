"""Scenarios AC-01 to AC-08: judging through a refresh with a stand-in service (SLICE-006)."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, FormatChecker

from feed_engine.cli import main
from feed_engine.config import Config, Source, Topic
from feed_engine.normalize import normalize_source
from feed_engine.refresh import Judging, run_refresh
from feed_engine.score import JudgeAnswer, ScoreItem
from feed_engine.state import Budget, State, load_state, save_state

NOW = datetime(2026, 5, 1, 12, 0, tzinfo=UTC)
BLOG = Source(id="example-blog", url="https://example.com/blog.xml", topic="ai", paywalled=False)
CONFIG = Config(
    window_hours=36, max_items=60, source_share=100, topics=(Topic(id="ai", label="AI"),), sources=(BLOG,)
)
INTERESTS = "I follow AI tools and the Steelers."
CONTRACTS_DIR = Path(__file__).resolve().parents[2] / "contracts"
SOURCE_LIST = """\
settings: { window_hours: 36, max_items: 60 }
topics:
  - id: ai
    label: AI
    sources:
      - { id: example-blog, url: "https://example.com/blog.xml" }
"""


class StandInJudge:
    """A judging service that never leaves the test: it records each batch and answers from a table.

    `answers` maps an item title to `(quality, reason)`; a title it does not list gets no result.
    """

    def __init__(
        self, answers: dict[str, tuple[int, str]], input_tokens: int = 100, output_tokens: int = 20
    ) -> None:
        self._answers = answers
        self._usage = (input_tokens, output_tokens)
        self.batches: list[list[dict[str, str]]] = []

    def judge(self, batch: list[dict[str, str]], interests: str) -> JudgeAnswer:
        self.batches.append(batch)
        scores = []
        for entry in batch:
            if entry["title"] in self._answers:
                quality, why = self._answers[entry["title"]]
                scores.append(ScoreItem(id=entry["id"], quality=quality, why=why))
        return JudgeAnswer(scores=scores, input_tokens=self._usage[0], output_tokens=self._usage[1])

    @property
    def sent_titles(self) -> list[str]:
        return [entry["title"] for batch in self.batches for entry in batch]


def blog_feed(rss: Callable[..., bytes], titles: list[str]) -> bytes:
    entries = [
        {
            "title": title,
            "link": f"https://example.com/{title.lower().replace(' ', '-')}",
            "published": NOW - timedelta(hours=number + 1),
            "description": f"Teaser for {title}.",
        }
        for number, title in enumerate(titles)
    ]
    return rss("Example Blog", entries)


def empty_state() -> State:
    return State(
        items={},
        budget=Budget(date=NOW.date(), items_scored=0, input_tokens=0, output_tokens=0, est_usd=0),
        last_refresh=None,
    )


def test_ac01_a_new_item_is_judged_and_shows_its_reason(
    rss: Callable[..., bytes],
    fake_fetcher: Callable[..., Any],
    assert_valid_feed: Callable[[object], None],
    tmp_path: Path,
) -> None:
    """AC-01: the card shows the reason and the score 82 is stored (FR-01, FR-02, INV-03)."""
    data = blog_feed(rss, ["Steelers sign a new kicker"])
    item_id = normalize_source(BLOG, data)[0].id
    judge = StandInJudge({"Steelers sign a new kicker": (82, "Roster move you care about")})
    state = empty_state()

    feed = run_refresh(
        CONFIG,
        fake_fetcher({BLOG.id: data}),
        NOW,
        judging=Judging(judge=judge, interests=INTERESTS, state=state),
    )
    save_state(state, tmp_path / "state" / "items.json")

    assert_valid_feed(feed)
    assert [item["why"] for item in feed["items"]] == ["Roster move you care about"]
    assert load_state(tmp_path / "state" / "items.json").items[item_id].score == 82


def test_ac02_a_judged_item_is_never_judged_again(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any], tmp_path: Path
) -> None:
    """AC-02: the second refresh does not send the item and keeps its stored reason (INV-01)."""
    data = blog_feed(rss, ["Steelers sign a new kicker"])
    judge = StandInJudge({"Steelers sign a new kicker": (82, "Roster move you care about")})
    state_path = tmp_path / "state" / "items.json"
    feeds = []

    for refreshed_at in (NOW, NOW + timedelta(minutes=30)):
        state = load_state(state_path)
        judging = Judging(judge=judge, interests=INTERESTS, state=state)
        feeds.append(run_refresh(CONFIG, fake_fetcher({BLOG.id: data}), refreshed_at, judging=judging))
        save_state(state, state_path)

    assert judge.sent_titles == ["Steelers sign a new kicker"]
    assert [item["why"] for item in feeds[1]["items"]] == ["Roster move you care about"]


def refresh_workspace(tmp_path: Path, rss: Callable[..., bytes], titles: list[str]) -> list[str]:
    """Write feeds.yaml, interests.md and a sample feed into `tmp_path`; return the refresh arguments."""
    (tmp_path / "feeds.yaml").write_text(SOURCE_LIST, encoding="utf-8")
    (tmp_path / "interests.md").write_text(INTERESTS, encoding="utf-8")
    samples = tmp_path / "samples"
    samples.mkdir()
    (samples / "example-blog.xml").write_bytes(blog_feed(rss, titles))
    return [
        "refresh",
        "--config",
        str(tmp_path / "feeds.yaml"),
        "--sample-feeds",
        str(samples),
        "--out",
        str(tmp_path / "out" / "feed.json"),
        "--now",
        NOW.isoformat(),
    ]


def test_ac03_no_key_means_ai_off_not_a_broken_feed(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    rss: Callable[..., bytes],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-03: with no key the refresh exits 0 and publishes teasers with AI off (FR-03, FR-04)."""
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    titles = ["Steelers sign a new kicker", "Claude gets a new tool"]

    assert main(refresh_workspace(tmp_path, rss, titles)) == 0

    feed = json.loads((tmp_path / "out" / "feed.json").read_text(encoding="utf-8"))
    assert_valid_feed(feed)
    assert [item["summary"] for item in feed["items"]] == [f"Teaser for {title}." for title in titles]
    assert all("why" not in item for item in feed["items"])
    assert feed["status"]["ai"] == "off"
    state = json.loads((tmp_path / "state" / "items.json").read_text(encoding="utf-8"))
    schema = json.loads((CONTRACTS_DIR / "data" / "engine-state.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(state)
    assert state["last_refresh"]["items_judged"] == 0
    summary = json.loads(capsys.readouterr().out)
    assert sorted(summary) == ["generated_at", "item_count", "path", "source_count", "sources_failing"]


def test_ac04_the_daily_limit_stops_judging(
    rss: Callable[..., bytes],
    fake_fetcher: Callable[..., Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-04: with 600 of 600 judged today, 20 new items are not sent and AI is off (INV-02, FR-03)."""
    titles = [f"New item {number}" for number in range(20)]
    judge = StandInJudge({title: (50, "Worth a look") for title in titles})
    state = empty_state()
    state.budget = Budget(date=NOW.date(), items_scored=600, input_tokens=0, output_tokens=0, est_usd=0)

    feed = run_refresh(
        CONFIG,
        fake_fetcher({BLOG.id: blog_feed(rss, titles)}),
        NOW,
        judging=Judging(judge=judge, interests=INTERESTS, state=state),
    )

    assert_valid_feed(feed)
    assert judge.batches == []
    assert len(feed["items"]) == 20
    assert all("why" not in item for item in feed["items"])
    assert feed["status"]["ai"] == "off"


def test_ac05_paywalled_items_are_judged_from_the_teaser_only(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any]
) -> None:
    """AC-05: a paywalled item is sent as exactly its id, title and teaser (INV-04)."""
    sports = Source(id="example-sports", url="https://example.com/sports.xml", topic="nfl", paywalled=True)
    config = Config(window_hours=36, max_items=60, topics=(Topic(id="nfl", label="NFL"),), sources=(sports,))
    entry = {
        "title": "Steelers sign a new kicker",
        "link": "https://example.com/paywalled-kicker",
        "published": NOW - timedelta(hours=2),
        "description": "A short teaser.",
    }
    data = rss("Example Sports", [entry])
    item_id = normalize_source(sports, data)[0].id
    judge = StandInJudge({"Steelers sign a new kicker": (82, "Roster move you care about")})

    run_refresh(
        config,
        fake_fetcher({sports.id: data}),
        NOW,
        judging=Judging(judge=judge, interests=INTERESTS, state=empty_state()),
    )

    assert judge.batches == [
        [{"id": item_id, "title": "Steelers sign a new kicker", "teaser": "A short teaser."}]
    ]


def test_ac06_usage_is_recorded_every_refresh(
    rss: Callable[..., bytes], fake_fetcher: Callable[..., Any]
) -> None:
    """AC-06: 25 judged items record their tokens and estimated cost, and add to the day's budget (FR-04)."""
    titles = [f"New item {number}" for number in range(25)]
    judge = StandInJudge(
        {title: (50, "Worth a look") for title in titles}, input_tokens=12_000, output_tokens=3_000
    )
    state = empty_state()
    state.budget = Budget(
        date=NOW.date(), items_scored=10, input_tokens=5_000, output_tokens=1_000, est_usd=0.001
    )
    cost = 12_000 * 0.10 / 1e6 + 3_000 * 0.50 / 1e6

    run_refresh(
        CONFIG,
        fake_fetcher({BLOG.id: blog_feed(rss, titles)}),
        NOW,
        judging=Judging(judge=judge, interests=INTERESTS, state=state),
    )

    last = state.last_refresh
    assert last is not None
    assert (last.items_judged, last.input_tokens, last.output_tokens) == (25, 12_000, 3_000)
    assert last.est_usd == pytest.approx(cost)
    assert state.budget.items_scored == 35
    assert (state.budget.input_tokens, state.budget.output_tokens) == (17_000, 4_000)
    assert state.budget.est_usd == pytest.approx(0.001 + cost)


def test_ac07_a_bad_result_for_one_item_does_not_stop_the_others(
    rss: Callable[..., bytes],
    fake_fetcher: Callable[..., Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-07: with no result for 1 of 3 items, 2 show reasons and the third its teaser (FR-05)."""
    titles = ["First item", "Second item", "Third item"]
    judge = StandInJudge({"First item": (80, "First reason"), "Third item": (60, "Third reason")})

    feed = run_refresh(
        CONFIG,
        fake_fetcher({BLOG.id: blog_feed(rss, titles)}),
        NOW,
        judging=Judging(judge=judge, interests=INTERESTS, state=empty_state()),
    )

    assert_valid_feed(feed)
    by_title = {item["title"]: item for item in feed["items"]}
    assert by_title["First item"]["why"] == "First reason"
    assert by_title["Third item"]["why"] == "Third reason"
    assert "why" not in by_title["Second item"]
    assert by_title["Second item"]["summary"] == "Teaser for Second item."
    assert feed["status"]["ai"] == "on"


def test_ac08_checks_never_use_the_real_service(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    rss: Callable[..., bytes],
    judging_stand_in: Any,
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-08: with a key set, a stand-in answers and no HTTP request is attempted (INV-05)."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "not-a-real-key")
    titles = ["Steelers sign a new kicker", "Claude gets a new tool"]

    assert main(refresh_workspace(tmp_path, rss, titles)) == 0

    feed = json.loads((tmp_path / "out" / "feed.json").read_text(encoding="utf-8"))
    assert_valid_feed(feed)
    assert [item["why"] for item in feed["items"]] == ["Stand-in reason", "Stand-in reason"]
    assert feed["status"]["ai"] == "on"
    assert len(judging_stand_in.instances) == 1
    assert len(judging_stand_in.instances[0].calls) == 1
    assert judging_stand_in.http_attempts == []
