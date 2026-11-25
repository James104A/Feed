"""The cleaning stage: duplicates are merged and junk is left out (FR-01 to FR-05, INV-01, INV-02)."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from feed_engine.clean import canonical_link, headlines_match
from feed_engine.normalize import Item

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)


@pytest.mark.parametrize(
    ("first", "second"),
    [
        ("https://www.example.com/trade?utm_source=x", "https://example.com/trade/"),
        ("https://WWW.Example.com/trade", "https://example.com/trade"),
        ("https://example.com/trade?fbclid=abc", "https://example.com/trade"),
        ("https://example.com/trade?gclid=abc", "https://example.com/trade"),
        ("https://example.com/trade?mc_cid=a&mc_eid=b", "https://example.com/trade"),
        ("https://example.com/trade?igshid=a&ref=b&ref_src=c", "https://example.com/trade"),
        ("https://example.com/trade?utm_medium=a&utm_campaign=b", "https://example.com/trade"),
        ("https://example.com/trade?id=7&utm_source=x", "https://example.com/trade?id=7"),
        ("https://example.com/", "https://example.com"),
    ],
    ids=[
        "www-tracking-and-trailing-slash",
        "www-and-host-case",
        "fbclid",
        "gclid",
        "mailchimp",
        "igshid-ref-ref-src",
        "utm-any",
        "other-parameter-kept-tracking-dropped",
        "root-path-and-empty-path",
    ],
)
def test_fr01_links_that_differ_only_in_tracking_www_or_trailing_slash_share_a_key(
    first: str, second: str
) -> None:
    """FR-01, INV-01: tracking parameters, "www", host case and a trailing slash do not change the key."""
    assert canonical_link(first) == canonical_link(second)


@pytest.mark.parametrize(
    ("first", "second"),
    [
        ("https://example.com/trade?id=7", "https://example.com/trade?id=8"),
        ("https://example.com/trade", "https://example.com/other"),
        ("https://example.com/trade?a=1&b=2", "https://example.com/trade?b=2&a=1"),
        ("https://example.com/trade", "https://other.example.com/trade"),
    ],
    ids=["other-parameter-value", "other-path", "parameter-order", "other-host"],
)
def test_fr01_links_that_differ_in_path_or_other_parameters_have_different_keys(
    first: str, second: str
) -> None:
    """FR-01, INV-01: other query parameters (kept in order), the path and the host still tell links apart."""
    assert canonical_link(first) != canonical_link(second)


def story(title: str, *, hours_ago: float = 3, source_id: str = "source-a") -> Item:
    return Item(
        id=title,
        title=title,
        url=f"https://example.com/{source_id}/{title}",
        source_id=source_id,
        source_name=source_id,
        topic="nfl",
        published_at=NOW - timedelta(hours=hours_ago),
        summary="",
    )


def test_fr02_near_identical_headlines_three_hours_apart_match() -> None:
    """FR-02: "star receiver" and "a star receiver" headlines, 3 hours apart, are the same story."""
    first = story("Steelers trade for star receiver", hours_ago=3, source_id="source-a")
    second = story("Steelers trade for a star receiver", hours_ago=0, source_id="source-b")

    assert headlines_match(first, second)


@pytest.mark.parametrize(
    ("first_title", "second_title", "expected"),
    [
        ("alpha bravo charlie delta", "alpha bravo charlie echo", True),
        ("alpha bravo charlie delta", "alpha bravo", False),
    ],
    ids=["sixty-percent-3-of-5", "fifty-percent-2-of-4"],
)
def test_fr02_headlines_share_at_least_sixty_percent_of_their_words(
    first_title: str, second_title: str, expected: bool
) -> None:
    """FR-02: sharing exactly 60% of the distinct words (3 of 5) matches; 50% does not."""
    first = story(first_title, source_id="source-a")
    second = story(second_title, source_id="source-b")

    assert headlines_match(first, second) is expected


def test_fr02_words_are_compared_without_case_or_punctuation() -> None:
    """FR-02: case and punctuation do not change which words a headline holds."""
    first = story("Steelers TRADE for star receiver!", source_id="source-a")
    second = story("steelers, trade: for star... receiver", source_id="source-b")

    assert headlines_match(first, second)


@pytest.mark.parametrize(
    ("gap", "expected"),
    [
        (timedelta(hours=24), True),
        (timedelta(hours=24, seconds=1), False),
    ],
    ids=["exactly-24-hours", "24-hours-and-1-second"],
)
def test_fr02_the_same_headline_matches_up_to_exactly_24_hours_apart(gap: timedelta, expected: bool) -> None:
    """FR-02: the same headline 24 hours apart matches; 24 hours and 1 second apart does not."""
    first = story("Steelers trade for star receiver", source_id="source-a")
    second = replace(
        story("Steelers trade for star receiver", source_id="source-b"),
        published_at=first.published_at + gap,
    )

    assert headlines_match(first, second) is expected


def test_fr02_either_order_of_the_two_items_gives_the_same_answer() -> None:
    """FR-02: matching is symmetric."""
    first = story("Steelers trade for star receiver", hours_ago=30, source_id="source-a")
    second = story("Steelers trade for a star receiver", hours_ago=3, source_id="source-b")
    third = story("Steelers trade for a star receiver", hours_ago=7, source_id="source-b")

    assert headlines_match(first, second) is headlines_match(second, first)
    assert headlines_match(first, third) is headlines_match(third, first)
