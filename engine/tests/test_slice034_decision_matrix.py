"""A broken article link cannot stop the refresh: decision matrix R1 to R4 (SLICE-034).

The cases are copied from `decision_matrix.cases` in the slice's spec.json, one row per case. Each runs the
real `run_refresh` with the real `HttpFetcher` on a mock transport, so nothing reaches a network (ADR-0004).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import timedelta
from pathlib import Path
from typing import Any, NamedTuple

import httpx
import pytest

from feed_engine.state import Preview
from shared_scaffolding import FOUND, NOW, article, blank_state
from slice034_scaffolding import (
    GOOD_LINK,
    Broken,
    Pages,
    assert_state_matches_contract,
    item_id,
    one_post,
    refresh,
)

BROKEN_LINK = "https://999.1.1.1/post"


class Case(NamedTuple):
    """One decision matrix case: its conditions."""

    looked_up_before: bool
    link_can_be_requested: bool
    read_breaks: bool


CASES = [
    pytest.param(Case(True, True, True), id="R1-1"),
    pytest.param(Case(True, True, False), id="R1-2"),
    pytest.param(Case(True, False, True), id="R1-3"),
    pytest.param(Case(True, False, False), id="R1-4"),
    pytest.param(Case(False, False, True), id="R2-1"),
    pytest.param(Case(False, False, False), id="R2-2"),
    pytest.param(Case(False, True, True), id="R3-1"),
    pytest.param(Case(False, True, False), id="R4-1"),
]


@pytest.mark.parametrize("case", CASES)
def test_decision_matrix_r1_to_r4(
    case: Case,
    tmp_path: Path,
    rss: Callable[..., bytes],
    fake_fetcher: Callable[[Mapping[str, bytes | Exception]], Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """FR-01, FR-02, FR-03, INV-01, INV-02, AC-12, FR-07: each case ends with a built feed."""
    link = GOOD_LINK if case.link_can_be_requested else BROKEN_LINK
    breaking = httpx.Response(200, stream=Broken(httpx.StreamConsumed()))
    pages = Pages(
        lambda request: breaking if case.read_breaks else httpx.Response(200, content=article(FOUND))
    )
    kept = {item_id(link): Preview(looked_up_at=NOW - timedelta(minutes=30), image=FOUND)}
    state = blank_state(kept if case.looked_up_before else None)
    before = dict(state.previews)

    feed = refresh(rss, fake_fetcher, [one_post(link)], pages, state)

    assert_valid_feed(feed)
    assert_state_matches_contract(state, tmp_path)
    (shown,) = feed["items"]
    lookup = state.previews[item_id(link)]
    if case.looked_up_before:
        assert pages.requested == []
        assert feed["status"]["sources_failing"] == []
        assert shown["image"] == FOUND
        assert state.previews == before
    elif case.link_can_be_requested and not case.read_breaks:
        assert shown["image"] == FOUND
        assert lookup.image == FOUND
    else:
        assert "image" not in shown
        assert lookup.image is None
        assert lookup.looked_up_at == NOW
