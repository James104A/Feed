"""Reddit's answers become items: the API listing and the public Atom feed (FR-02, FR-03, INV-02).

Pure parsing from saved examples under `fixtures/reddit/`; nothing here touches the network.
"""

from __future__ import annotations

import hashlib
import html
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from feed_engine.sources.reddit import parse_feed, parse_listing

from feed_engine.config import Source
from feed_engine.normalize import Item, SourceUnreadable
from feed_engine.text import to_plain_text

FIXTURES = Path(__file__).parent / "fixtures" / "reddit"
STEELERS = Source(
    id="reddit-steelers",
    url="https://old.reddit.com/r/steelers/",
    topic="steelers",
    kind="reddit",
    subreddit="steelers",
)
NFL = Source(
    id="reddit-nfl",
    url="https://old.reddit.com/r/nfl/",
    topic="nfl",
    kind="reddit",
    subreddit="nfl",
)
FILM_URL = "https://steelersdepot.com/2026/11/film-room-line/"
THREAD_URL = "https://old.reddit.com/r/steelers/comments/t2/weekly_thoughts/"
FILM_TITLE = "Film room: how the line held up in the fourth quarter"
TEXT_TITLE = "Weekly thoughts: what did you notice on Sunday?"


def saved(name: str) -> bytes:
    return (FIXTURES / name).read_bytes()


def by_title(items: list[Item], title: str) -> Item:
    return next(item for item in items if item.title == title)


def post(**more: Any) -> dict[str, Any]:
    """One inline `t3` post that parses as a plain link post unless `more` changes it."""
    data: dict[str, Any] = {
        "title": "An inline post about the offensive line",
        "permalink": "/r/steelers/comments/z1/inline_post/",
        "url": "https://example.com/story",
        "is_self": False,
        "score": 10,
        "num_comments": 2,
        "created_utc": 1795510800.0,
        "removed_by_category": None,
    }
    data.update(more)
    return {"kind": "t3", "data": data}


def listing_of(*children: dict[str, Any]) -> bytes:
    return json.dumps({"kind": "Listing", "data": {"children": list(children)}}).encode("utf-8")


def parsed_one(**more: Any) -> Item:
    items = parse_listing(STEELERS, listing_of(post(**more)))
    assert len(items) == 1
    return items[0]


@pytest.fixture
def listing_items() -> list[Item]:
    return parse_listing(STEELERS, saved("steelers-top-day.json"))


def test_fr02_a_link_post_keeps_its_link_score_comments_and_picture(listing_items: list[Item]) -> None:
    """FR-02: a link post has kind link, its external link, score, comments and preview picture."""
    item = by_title(listing_items, FILM_TITLE)

    assert item.kind == "link"
    assert item.url == FILM_URL
    assert item.score == 812
    assert item.comments == 140
    assert item.image == "https://external-preview.redd.it/film.jpg?width=640&s=abc"
    assert item.body is None
    assert item.thread_url is None
    assert item.source_id == "reddit-steelers"
    assert item.source_name == "r/steelers"
    assert item.topic == "steelers"
    assert item.published_at == datetime(2026, 11, 24, 9, 0, tzinfo=UTC)
    assert item.summary == ""
    assert item.id == hashlib.sha256(FILM_URL.encode("utf-8")).hexdigest()[:16]
    assert item.removed is False
    assert item.picture_only is False


def test_fr02_a_text_post_keeps_its_thread_and_plain_text_body(listing_items: list[Item]) -> None:
    """FR-02, INV-02: a text post has kind text, its thread url and a plain body of 4,000 at most."""
    item = by_title(listing_items, TEXT_TITLE)
    raw = json.loads(saved("steelers-top-day.json"))["data"]["children"][1]["data"]["selftext_html"]
    whole = to_plain_text(html.unescape(raw), 100_000)

    assert len(whole) > 4000
    assert item.kind == "text"
    assert item.url == THREAD_URL
    assert item.thread_url == THREAD_URL
    assert item.score == 95
    assert item.comments == 30
    assert item.published_at == datetime(2026, 11, 24, 7, 30, tzinfo=UTC)
    assert item.body == whole[:4000].rstrip()
    assert item.body is not None
    assert len(item.body) <= 4000
    assert item.summary == whole[:600].rstrip()


def test_inv02_a_text_post_body_has_no_markup_and_decoded_entities(listing_items: list[Item]) -> None:
    """INV-02: the body holds no tag, the doubled entity is decoded once and whitespace is collapsed."""
    body = by_title(listing_items, TEXT_TITLE).body

    assert body is not None
    assert "<" not in body
    assert ">" not in body
    assert "&amp;" not in body
    assert "&lt;" not in body
    assert "pressure & run blocking" in body
    assert "line stats page" in body
    assert "\n" not in body
    assert "  " not in body


def test_fr02_a_removed_post_comes_back_marked_removed() -> None:
    """FR-02: a post removed by a moderator is parsed with `removed` true, for the clean-up to drop."""
    assert parsed_one(removed_by_category="moderator").removed is True


def test_fr02_a_link_to_a_picture_comes_back_picture_only() -> None:
    """FR-02: a link post that points at a picture is marked `picture_only`."""
    assert parsed_one(url="https://i.redd.it/x.jpg").picture_only is True


@pytest.mark.parametrize(
    "host", ["reddit.com", "www.reddit.com", "new.reddit.com", "m.reddit.com", "np.reddit.com"]
)
def test_fr02_a_link_into_reddit_is_rewritten_to_old_reddit(host: str) -> None:
    """FR-02: any reddit.com host in a post's link is rewritten to old.reddit.com (ADR-0008)."""
    item = parsed_one(url=f"https://{host}/r/nfl/comments/z/y/")

    assert item.url == "https://old.reddit.com/r/nfl/comments/z/y/"


def test_fr02_a_post_with_an_unsafe_link_is_left_out() -> None:
    """FR-02: a post whose link is not http(s) is left out."""
    assert parse_listing(STEELERS, listing_of(post(url="javascript:alert(1)"))) == []


def test_fr02_a_preview_that_is_not_a_web_link_gives_no_image() -> None:
    """FR-02: a preview picture is kept only when it is an http(s) link."""
    preview = {"images": [{"source": {"url": "javascript:alert(1)"}}]}

    assert parsed_one(preview=preview).image is None


def test_fr02_children_that_are_not_posts_are_skipped() -> None:
    """FR-02: a child of kind t1 (a comment) is skipped; the posts beside it stay."""
    data = listing_of({"kind": "t1", "data": {"body": "a comment"}}, post())

    assert [item.title for item in parse_listing(STEELERS, data)] == [
        "An inline post about the offensive line"
    ]


@pytest.mark.parametrize(
    "data",
    [b"<html>not json</html>", b"", b'["not", "a", "listing"]', b'{"error": 403, "message": "Forbidden"}'],
    ids=["not-json", "empty", "json-not-a-listing-list", "json-not-a-listing-object"],
)
def test_fr02_an_unreadable_listing_raises_source_unreadable(data: bytes) -> None:
    """FR-02: bytes that are not a Listing raise `SourceUnreadable`."""
    with pytest.raises(SourceUnreadable):
        parse_listing(STEELERS, data)


@pytest.fixture
def nfl_items() -> list[Item]:
    return parse_feed(NFL, saved("nfl-top-day.rss"))


def test_fr03_the_public_feed_gives_every_post_with_no_score_or_comments(nfl_items: list[Item]) -> None:
    """FR-03: the public feed's 5 posts come in, each with score and comments unknown."""
    assert len(nfl_items) == 5
    assert [(item.score, item.comments) for item in nfl_items] == [(None, None)] * 5
    assert {item.source_id for item in nfl_items} == {"reddit-nfl"}
    assert {item.source_name for item in nfl_items} == {"r/nfl"}


def test_fr03_link_posts_in_the_public_feed_keep_their_external_link_and_thumbnail(
    nfl_items: list[Item],
) -> None:
    """FR-02, FR-03: a link post has its external url, kind link, no body or thread and its thumbnail."""
    links = [item for item in nfl_items if item.kind == "link"]

    assert [item.url for item in links] == [
        "https://nflnews.example.com/2026/11/ravens-clinch-division/",
        "https://leaguewire.example.com/2026/11/kickoff-rule-trial/",
        "https://injuryreport.example.com/2026/11/thursday-night-injuries/",
    ]
    assert [item.image for item in links] == [
        "https://external-preview.redd.it/ravens.jpg?width=640&s=n1",
        "https://external-preview.redd.it/kickoff.jpg?width=640&s=n2",
        None,
    ]
    assert [(item.body, item.thread_url) for item in links] == [(None, None)] * 3
    assert links[0].published_at == datetime(2026, 11, 24, 10, 30, tzinfo=UTC)


def test_fr03_text_posts_in_the_public_feed_have_a_thread_and_a_plain_text_body(
    nfl_items: list[Item],
) -> None:
    """FR-02, FR-03, INV-02: a text post has kind text, an old.reddit.com url and thread and a plain body."""
    texts = [item for item in nfl_items if item.kind == "text"]

    assert len(texts) == 2
    for item in texts:
        assert item.url.startswith("https://old.reddit.com/r/nfl/comments/")
        assert item.thread_url == item.url
        assert item.body
        assert len(item.body) <= 4000
        assert "<" not in item.body
        assert "&lt;" not in item.body
        assert "\n" not in item.body
    assert texts[0].body is not None
    assert texts[0].body.startswith("Teams keep going for two")


def test_fr03_the_public_feed_and_the_listing_agree_on_urls_kinds_and_ids(listing_items: list[Item]) -> None:
    """FR-02, FR-03: the same two posts from the Atom form and the API form have the same url, kind and id."""
    from_feed = parse_feed(STEELERS, saved("steelers-top-day.rss"))

    assert [(item.url, item.kind, item.id) for item in from_feed] == [
        (item.url, item.kind, item.id) for item in listing_items
    ]
    assert [item.title for item in from_feed] == [item.title for item in listing_items]


@pytest.mark.parametrize(
    "data", [b"this is not a feed", b"", b'{"kind": "Listing"}'], ids=["text", "empty", "json"]
)
def test_fr03_bytes_that_are_not_a_feed_raise_source_unreadable(data: bytes) -> None:
    """FR-03: bytes that are not an Atom or RSS feed raise `SourceUnreadable`."""
    with pytest.raises(SourceUnreadable):
        parse_feed(NFL, data)
