"""The cleaning stage: duplicates are merged and junk is left out (FR-01 to FR-05, INV-01, INV-02)."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from feed_engine.clean import canonical_link, clean_items, headlines_match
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


WINDOW_HOURS = 36


def make_item(
    title: str,
    *,
    source_id: str = "source-a",
    source_name: str | None = None,
    url: str | None = None,
    hours_ago: float = 3,
    score: int | None = None,
    removed: bool = False,
    picture_only: bool = False,
) -> Item:
    slug = title.lower().replace(" ", "-")
    return Item(
        id=f"{source_id}:{slug}",
        title=title,
        url=url or f"https://example.com/{source_id}/{slug}",
        source_id=source_id,
        source_name=source_name or f"Name of {source_id}",
        topic="nfl",
        published_at=NOW - timedelta(hours=hours_ago),
        summary="",
        score=score,
        removed=removed,
        picture_only=picture_only,
    )


def clean(items: list[Item], min_scores: dict[str, int | None] | None = None) -> list[Item]:
    return clean_items(items, min_scores=min_scores or {}, now=NOW, window_hours=WINDOW_HOURS)


def test_fr05_a_removed_post_and_a_picture_only_post_are_left_out() -> None:
    """FR-05: removed posts and picture-only posts do not come back."""
    ordinary = make_item("Ordinary headline about waiver wire")
    removed = make_item("Removed headline about kickers", removed=True)
    picture = make_item("Picture headline about helmets", picture_only=True)

    assert clean([removed, ordinary, picture]) == [ordinary]


def test_fr04_a_post_scored_below_its_source_minimum_is_left_out() -> None:
    """FR-04: with a minimum of 50, 49 is left out; 50, 51 and an unknown score are kept."""
    below = make_item("Below minimum headline about punters", score=49)
    exactly = make_item("Exactly minimum headline about snaps", score=50)
    above = make_item("Above minimum headline about drafts", score=51)
    unknown = make_item("Unknown score headline about injuries", score=None)

    assert clean([below, exactly, above, unknown], {"source-a": 50}) == [exactly, above, unknown]


def test_fr04_a_minimum_applies_only_to_its_own_source() -> None:
    """FR-04: a post of a source with no minimum is kept whatever its score."""
    other = make_item("Low score headline about tackles", source_id="source-b", score=1)

    assert clean([other], {"source-a": 50, "source-b": None}) == [other]


def test_fr01_items_older_than_the_window_are_left_out_before_merging() -> None:
    """FR-01, INV-01: a stale copy never wins over, or is named by, a fresh copy of the same link."""
    stale = make_item("Shared trade story", source_id="source-a", hours_ago=37, score=900)
    fresh = make_item("Shared trade story", source_id="source-b", url=stale.url, hours_ago=2, score=1)

    assert clean([stale, fresh]) == [fresh]


def test_fr01_two_sources_sharing_a_canonical_link_give_one_item_naming_the_other() -> None:
    """FR-01, INV-01, INV-02: one item remains and its also_covered_by names the other source once."""
    first = make_item(
        "Sports trade", source_id="source-a", source_name="Example Sports",
        url="https://www.example.com/trade?utm_source=x", hours_ago=5,
    )  # fmt: skip
    second = make_item(
        "Daily trade roundup", source_id="source-b", source_name="Example Daily",
        url="https://example.com/trade/", hours_ago=2,
    )  # fmt: skip

    (kept,) = clean([first, second])

    assert kept == replace(first, also_covered_by=("Example Daily",))


@pytest.mark.parametrize(
    ("first_score", "second_score", "kept_source"),
    [
        (10, 900, "source-b"),
        (900, 10, "source-a"),
        (None, None, "source-a"),
        (10, 10, "source-a"),
        (None, 900, "source-a"),
        (900, None, "source-a"),
    ],
    ids=["second-higher", "first-higher", "both-unknown", "equal", "only-second-known", "only-first-known"],
)
def test_fr03_the_higher_score_is_kept_else_the_earlier_item(
    first_score: int | None, second_score: int | None, kept_source: str
) -> None:
    """FR-03: of a merged pair the higher score wins; equal or unknown scores keep the earlier item."""
    link = "https://example.com/t"
    earlier = make_item("Trade story", source_id="source-a", url=link, hours_ago=6, score=first_score)
    later = make_item("Trade story", source_id="source-b", url=link, hours_ago=2, score=second_score)

    (kept,) = clean([later, earlier])

    assert kept.source_id == kept_source


def test_fr03_a_tie_in_score_and_time_is_broken_by_source_id_then_link() -> None:
    """FR-03: with equal scores and times the lower source id wins, and then the lower link."""
    by_source_b = make_item("Trade story", source_id="source-b", url="https://example.com/t", score=5)
    by_source_a = make_item("Trade story", source_id="source-a", url="https://example.com/t", score=5)
    (kept,) = clean([by_source_b, by_source_a])
    assert kept.source_id == "source-a"

    first_link = make_item("Trade story", source_id="source-a", url="https://example.com/t?id=1", score=5)
    second_link = make_item("Trade story", source_id="source-b", url="https://example.com/t?id=1", score=5)
    other_link = make_item("Trade story", source_id="source-a", url="https://example.com/u", score=5)
    (kept_by_link,) = clean([other_link, first_link, second_link])
    assert kept_by_link.url == "https://example.com/t?id=1"
    assert kept_by_link.source_id == "source-a"


def test_inv02_three_sources_on_one_story_name_the_two_others_once_in_publication_order() -> None:
    """INV-02: the kept item names each other source once, oldest first, and never its own source."""
    title = "Steelers trade for star receiver"
    longer = "Steelers trade for a star receiver"
    oldest = make_item(title, source_id="source-a", source_name="Alpha", hours_ago=10, score=10)
    kept_one = make_item(title, source_id="source-b", source_name="Bravo", hours_ago=8, score=900)
    repeat = make_item(longer, source_id="source-b", source_name="Bravo", hours_ago=7, score=1)
    newest = make_item(longer, source_id="source-c", source_name="Charlie", hours_ago=5, score=5)

    (kept,) = clean([newest, repeat, oldest, kept_one])

    assert kept.source_id == "source-b"
    assert kept.url == kept_one.url
    assert kept.also_covered_by == ("Alpha", "Charlie")


def test_inv01_a_link_match_and_a_headline_match_chain_into_one_item() -> None:
    """INV-01: A matches B by link and B matches C by headline, so all three become one item."""
    a = make_item("Alpha opens", source_id="source-a", url="https://example.com/shared", hours_ago=9, score=1)
    b = make_item(
        "Steelers trade for star receiver",
        source_id="source-b",
        url="https://www.example.com/shared/",
        hours_ago=8,
        score=2,
    )
    c = make_item("Steelers trade for a star receiver", source_id="source-c", hours_ago=7, score=3)

    result = clean([a, b, c])

    assert len(result) == 1
    assert result[0].source_id == "source-c"
    assert result[0].also_covered_by == ("Name of source-a", "Name of source-b")


def test_fr01_one_source_listing_a_canonical_link_twice_keeps_its_first_listed_entry() -> None:
    """FR-01, INV-02: a source's own repeat is dropped, keeping its first-listed entry, naming no source."""
    first_listed = make_item("Trade story", url="https://example.com/trade?utm_source=x", score=1)
    repeat = make_item("Trade story again", url="https://example.com/trade/", hours_ago=9, score=900)

    result = clean([first_listed, repeat])

    assert result == [first_listed]
    assert result[0].also_covered_by == ()


def test_fr01_a_refusal_changes_nothing_else_and_keeps_input_order() -> None:
    """FR-05, FR-01: the items that are not left out or merged come back unchanged and in input order."""
    one = make_item("Zebra headline about linemen", source_id="source-c", hours_ago=1)
    removed = make_item("Removed headline about kickers", source_id="source-a", removed=True)
    two = make_item("Apple headline about quarterbacks", source_id="source-b", hours_ago=20)
    three = make_item("Mango headline about coaches", source_id="source-a", hours_ago=9)

    assert clean([one, removed, two, three]) == [one, two, three]
