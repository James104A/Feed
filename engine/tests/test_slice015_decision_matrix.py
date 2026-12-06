"""The decision matrix of SLICE-015, every case run through `run_refresh` with fake pages.

R1 (FR-01): an item with its own picture keeps it. R2 (FR-02, INV-02): an item with no picture gets the
article's preview picture, kept for later. R3 (FR-02, FR-03): no preview leaves the topic placeholder and
the lookup is kept. R4 (INV-02): an item looked up before is not looked up again.
"""

from __future__ import annotations

import copy
from collections.abc import Callable, Mapping
from datetime import UTC, date, datetime, timedelta
from typing import Any

import pytest

from feed_engine.config import Config, Source, Topic
from feed_engine.refresh import Pictures, run_refresh
from feed_engine.sources.reddit import parse_feed
from feed_engine.state import Budget, Preview, State

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
EARLIER = NOW - timedelta(hours=5)
YES, NO = "Yes", "No"
ARTICLE = "https://example.com/article"
OWN = "https://i.redd.it/own.jpg"
FOUND = "https://example.com/preview.jpg"
KEPT = "https://example.com/kept.jpg"

# One row per case of `decision_matrix.cases` in spec.json:
# (case id, rule, picture in feed, looked up before, preview found)
CASES = [
    ("R1-1", "R1", YES, YES, YES),
    ("R1-2", "R1", YES, YES, NO),
    ("R1-3", "R1", YES, NO, YES),
    ("R1-4", "R1", YES, NO, NO),
    ("R2-1", "R2", NO, NO, YES),
    ("R3-1", "R3", NO, NO, NO),
    ("R4-1", "R4", NO, YES, YES),
    ("R4-2", "R4", NO, YES, NO),
]

SOURCE = Source(
    id="reddit-steelers",
    url="https://old.reddit.com/r/steelers/",
    topic="steelers",
    kind="reddit",
    subreddit="steelers",
)
TOPICS = (Topic(id="steelers", label="Steelers"),)
CONFIG = Config(window_hours=36, max_items=60, topics=TOPICS, sources=(SOURCE,))


def post(own_picture: bool) -> bytes:
    thumbnail = f'<media:thumbnail url="{OWN}"/>' if own_picture else ""
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<feed xmlns="http://www.w3.org/2005/Atom" xmlns:media="http://search.yahoo.com/mrss/">'
        "<updated>2026-11-24T11:00:00+00:00</updated><id>/r/steelers/top/.rss</id>"
        "<title>top : steelers</title>"
        "<entry><id>t3_t1</id><title>Film room: how the line held up</title>"
        '<link href="https://www.reddit.com/r/steelers/comments/t1/film_room/"/>'
        f"{thumbnail}"
        "<updated>2026-11-24T09:00:00+00:00</updated><published>2026-11-24T09:00:00+00:00</published>"
        f'<content type="html">&lt;a href="{ARTICLE}"&gt;[link]&lt;/a&gt;</content></entry></feed>'
    ).encode()


def article(preview: str | None) -> bytes:
    tag = f'<meta property="og:image" content="{preview}">' if preview else ""
    return f"<html><head><title>Film room</title>{tag}</head><body>text</body></html>".encode()


class FakePages:
    """A page fetcher that never touches the network; `calls` lists the pages asked for."""

    def __init__(self, page: bytes) -> None:
        self._page = page
        self.calls: list[str] = []

    def fetch_page(self, url: str) -> bytes:
        self.calls.append(url)
        return self._page


def blank_state() -> State:
    return State(
        items={},
        budget=Budget(date=date(2026, 11, 24), items_scored=0, input_tokens=0, output_tokens=0, est_usd=0),
        last_refresh=None,
    )


@pytest.mark.parametrize(
    ("case_id", "rule", "picture", "before", "found"), CASES, ids=[case[0] for case in CASES]
)
def test_decision_matrix_cases(
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
    case_id: str,
    rule: str,
    picture: str,
    before: str,
    found: str,
) -> None:
    """R1 to R4 (FR-01 to FR-03, INV-02): each case gives the matrix's outcome and side effects."""
    item_id = parse_feed(SOURCE, post(picture == YES))[0].id
    state = blank_state()
    kept = Preview(looked_up_at=EARLIER, image=KEPT if found == YES else None)
    if before == YES:
        state.previews[item_id] = kept
    untouched = copy.deepcopy(state)
    pages = FakePages(article(FOUND if found == YES else None))
    fetcher = fake_fetcher({"reddit-steelers": post(picture == YES)})

    feed = run_refresh(CONFIG, fetcher, NOW, pictures=Pictures(pages, state, lambda: 0.0))

    assert_valid_feed(feed)
    (shown,) = feed["items"]
    assert shown["id"] == item_id, case_id
    assert (state.items, state.budget, state.last_refresh) == (
        untouched.items,
        untouched.budget,
        untouched.last_refresh,
    ), case_id
    if rule == "R1":
        assert shown["image"] == OWN, case_id
        assert pages.calls == [], case_id
        assert state.previews == untouched.previews, case_id
    elif rule == "R2":
        assert shown["image"] == FOUND, case_id
        assert pages.calls == [ARTICLE], case_id
        assert state.previews == {item_id: Preview(looked_up_at=NOW, image=FOUND)}, case_id
    elif rule == "R3":
        assert "image" not in shown, case_id
        assert pages.calls == [ARTICLE], case_id
        assert state.previews == {item_id: Preview(looked_up_at=NOW, image=None)}, case_id
    else:
        assert shown.get("image") == kept.image, case_id
        assert pages.calls == [], case_id
        assert state.previews == {item_id: kept}, case_id
