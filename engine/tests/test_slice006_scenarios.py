"""Scenarios AC-01 to AC-08: judging through a refresh with a stand-in service (SLICE-006)."""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from feed_engine.config import Config, Source, Topic
from feed_engine.normalize import normalize_source
from feed_engine.refresh import Judging, run_refresh
from feed_engine.score import JudgeAnswer, ScoreItem
from feed_engine.state import Budget, State, load_state, save_state

NOW = datetime(2026, 5, 1, 12, 0, tzinfo=UTC)
BLOG = Source(id="example-blog", url="https://example.com/blog.xml", topic="ai", paywalled=False)
CONFIG = Config(window_hours=36, max_items=60, topics=(Topic(id="ai", label="AI"),), sources=(BLOG,))
INTERESTS = "I follow AI tools and the Steelers."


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
        CONFIG, fake_fetcher({BLOG.id: data}), NOW, judging=Judging(judge=judge, interests=INTERESTS, state=state)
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
