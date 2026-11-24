"""Choosing the eligible items (INV-01, INV-02, FR-06)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from feed_engine.normalize import Item
from feed_engine.selection import select_items

NOW = datetime(2026, 11, 24, 12, 0, tzinfo=UTC)
WINDOW_HOURS = 36
MAX_ITEMS = 60


def make_item(
    link: str, age: timedelta, source_id: str = "example-blog", title: str = "A story"
) -> Item:
    return Item(
        id="0123456789abcdef",
        title=title,
        url=link,
        source_id=source_id,
        source_name=source_id,
        topic="ai",
        published_at=NOW - age,
        summary="",
    )


def select(items: list[Item], max_items: int = MAX_ITEMS) -> list[Item]:
    return select_items(items, now=NOW, window_hours=WINDOW_HOURS, max_items=max_items)


def test_inv02_an_item_exactly_36_hours_old_is_kept() -> None:
    """INV-02: only items published more than 36 hours before the refresh are excluded."""
    item = make_item("https://example.com/edge", timedelta(hours=36))

    assert select([item]) == [item]


def test_inv02_an_item_36_hours_and_one_second_old_is_left_out() -> None:
    """INV-02: 36 hours and 1 second is more than 36 hours."""
    item = make_item("https://example.com/old", timedelta(hours=36, seconds=1))

    assert select([item]) == []


def test_fr06_a_link_listed_twice_by_one_source_gives_the_first_listed() -> None:
    """FR-06: one item per link within a source, the first one listed."""
    first = make_item("https://example.com/story", timedelta(hours=3), title="First listing")
    again = make_item("https://example.com/story", timedelta(hours=1), title="Second listing")

    assert select([first, again]) == [first]


def test_fr06_the_same_link_from_two_sources_is_kept_twice() -> None:
    """FR-06: de-duplication is per source; the same link from two sources stays."""
    from_blog = make_item("https://example.com/story", timedelta(hours=2), source_id="example-blog")
    from_sports = make_item("https://example.com/story", timedelta(hours=1), source_id="example-sports")

    assert select([from_blog, from_sports]) == [from_sports, from_blog]


def test_fr06_items_are_ordered_newest_first() -> None:
    """FR-06: the selection is newest first."""
    oldest = make_item("https://example.com/a", timedelta(hours=10))
    newest = make_item("https://example.com/b", timedelta(hours=1))
    middle = make_item("https://example.com/c", timedelta(hours=5))

    assert select([oldest, newest, middle]) == [newest, middle, oldest]


def test_fr06_equal_times_are_ordered_by_source_id_then_link() -> None:
    """FR-06: ties are broken by source id, then link, so the order is stable."""
    age = timedelta(hours=2)
    b_second = make_item("https://example.com/2", age, source_id="b-source")
    a_second = make_item("https://example.com/2", age, source_id="a-source")
    a_first = make_item("https://example.com/1", age, source_id="a-source")

    assert select([b_second, a_second, a_first]) == [a_first, a_second, b_second]


def test_inv01_75_eligible_items_are_cut_to_the_60_newest() -> None:
    """INV-01: never more than max_items; the newest are kept."""
    items = [make_item(f"https://example.com/{n}", timedelta(minutes=n + 1)) for n in range(75)]

    selected = select(items)

    assert len(selected) == 60
    assert selected == items[:60]
