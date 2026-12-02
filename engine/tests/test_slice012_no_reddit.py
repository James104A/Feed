"""Automated checks never contact Reddit (AC-04, INV-01): saved examples answer every request."""

from __future__ import annotations

import json
import os
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from jsonschema import Draft202012Validator

from feed_engine.cli import main
from reddit_stand_in import FIXTURES, saved

CONTRACT = Path(__file__).resolve().parents[2] / "contracts" / "reddit" / "reddit-exchange.schema.json"
NOW = "2026-11-24T12:00:00+00:00"
SOURCE_LIST = """\
settings: { window_hours: 36, max_items: 60 }
topics:
  - id: nfl
    label: NFL
    sources:
      - { id: reddit-nfl, kind: reddit, subreddit: nfl }
"""
LINK_POSTS = {
    "Ravens clinch the division with a late field goal": "https://nflnews.example.com/2026/11/ravens-clinch-division/",
    "League announces new kickoff rule trial for next season": (
        "https://leaguewire.example.com/2026/11/kickoff-rule-trial/"
    ),
    "Injury report: three starters questionable for Thursday night": (
        "https://injuryreport.example.com/2026/11/thursday-night-injuries/"
    ),
}
TEXT_POSTS = [
    "Discussion: is the two point conversion chart too aggressive?",
    "A long look at replay review and the spot of the ball",
]


def test_ac04_a_refresh_from_saved_examples_never_contacts_reddit(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    judging_stand_in: SimpleNamespace,
) -> None:
    """AC-04 (INV-01): with keys in the environment, a sample-feeds refresh reads saved examples only."""
    assert "REDDIT_CLIENT_ID" not in os.environ
    assert "REDDIT_CLIENT_SECRET" not in os.environ
    monkeypatch.setenv("REDDIT_CLIENT_ID", "dummy-id")
    monkeypatch.setenv("REDDIT_CLIENT_SECRET", "dummy-" + "value")
    config = tmp_path / "feeds.yaml"
    config.write_text(SOURCE_LIST, encoding="utf-8")
    samples = tmp_path / "samples"
    samples.mkdir()
    (samples / "reddit-nfl.xml").write_bytes(saved("nfl-top-day.rss"))
    out = tmp_path / "out" / "feed.json"

    exit_code = main(
        ["refresh", "--config", str(config), "--sample-feeds", str(samples), "--out", str(out), "--now", NOW]
    )

    assert exit_code == 0
    feed: dict[str, Any] = json.loads(out.read_text(encoding="utf-8"))
    assert feed["status"]["sources_failing"] == []
    posts = {item["title"]: item for item in feed["items"]}
    assert sorted(posts) == sorted([*LINK_POSTS, *TEXT_POSTS])
    for title, url in LINK_POSTS.items():
        assert posts[title]["kind"] == "link"
        assert posts[title]["url"] == url
    for title in TEXT_POSTS:
        assert posts[title]["kind"] == "text"
        assert posts[title]["url"].startswith("https://old.reddit.com/r/nfl/comments/")
    assert judging_stand_in.http_attempts == []


def test_ac04_the_saved_examples_match_the_reddit_exchange_contract() -> None:
    """AC-04 (INV-01): the token answer and every saved listing validate against the exchange contract."""
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(contract)

    def validator_for(name: str) -> Draft202012Validator:
        return Draft202012Validator({"$defs": contract["$defs"], "$ref": f"#/$defs/{name}"})

    validator_for("tokenResponse").validate(json.loads(saved("token.json")))
    listings = sorted(FIXTURES.glob("*-top-day.json"))
    assert listings
    for listing in listings:
        validator_for("listing").validate(json.loads(listing.read_text(encoding="utf-8")))
