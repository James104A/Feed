"""Finding and looking up preview pictures, as units (SLICE-015, FR-02, FR-03, INV-01, INV-02)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

import pytest

from feed_engine import previews as lookup
from feed_engine.fetch import FetchError
from feed_engine.normalize import Item
from feed_engine.state import Budget, Preview, State

NOW = datetime(2026, 5, 1, 12, 0, tzinfo=UTC)
PAGE_URL = "https://example.com/post/1"
PICTURE = "https://example.com/a.jpg"


def meta(content: str, *, attribute: str = "property", name: str = "og:image") -> bytes:
    return f'<html><head><meta {attribute}="{name}" content="{content}"></head><body></body></html>'.encode()


FOUND = [
    pytest.param(meta(PICTURE), PICTURE, id="property"),
    pytest.param(meta(PICTURE, attribute="name"), PICTURE, id="name"),
    pytest.param(
        f'<HTML><HEAD><META PROPERTY="OG:IMAGE" CONTENT="{PICTURE}"></HEAD></HTML>'.encode(),
        PICTURE,
        id="any-case",
    ),
    pytest.param(
        meta("https://example.com/a.jpg?x=1&amp;y=2&#38;z=3"),
        "https://example.com/a.jpg?x=1&y=2&z=3",
        id="entities-decoded",
    ),
    pytest.param(meta(f"  \n {PICTURE}\t "), PICTURE, id="whitespace-stripped"),
    pytest.param(
        f'<meta property="og:image" content="{PICTURE}"><meta property="og:image" content="https://example.com/b.jpg">'.encode(),
        PICTURE,
        id="first-of-two",
    ),
    pytest.param(
        f'<meta property="og:image:width" content="600"><meta name="twitter:image" content="https://example.com/t.jpg">'
        f'<meta property="og:image" content="{PICTURE}">'.encode(),
        PICTURE,
        id="other-meta-tags-ignored",
    ),
    pytest.param(meta("/img/a.jpg"), "https://example.com/img/a.jpg", id="root-relative"),
    pytest.param(meta("img/a.jpg"), "https://example.com/post/img/a.jpg", id="path-relative"),
    pytest.param(meta("//cdn.example.com/a.jpg"), "https://cdn.example.com/a.jpg", id="scheme-relative"),
    pytest.param(
        b"\xff\xfe not text \x80 " + meta(PICTURE),
        PICTURE,
        id="bytes-that-are-not-text",
    ),
]

LONGEST = "https://example.com/" + "a" * (lookup.MAX_PREVIEW_URL_CHARS - len("https://example.com/"))

NOT_FOUND = [
    pytest.param(b"", id="empty-page"),
    pytest.param(b"<html><head><title>No tags</title></head></html>", id="no-tag"),
    pytest.param(meta(""), id="empty-value"),
    pytest.param(meta("   "), id="blank-value"),
    pytest.param(b'<meta property="og:image">', id="no-content"),
    pytest.param(meta("javascript:alert(1)"), id="javascript-scheme"),
    pytest.param(meta("data:image/png;base64,AAAA"), id="data-scheme"),
    pytest.param(meta("ftp://example.com/a.jpg"), id="ftp-scheme"),
    pytest.param(meta("https:///a.jpg"), id="no-host"),
    pytest.param(meta(LONGEST + "b"), id="over-2048-characters"),
    pytest.param(meta("https://example.com/" + "a" * 5000), id="far-over-2048-characters"),
    pytest.param(meta(PICTURE, name="twitter:image"), id="only-twitter-image"),
]


@pytest.mark.parametrize(("page", "expected"), FOUND)
def test_fr02_find_preview_returns_the_first_og_image(page: bytes, expected: str) -> None:
    """FR-02: the first og:image is the preview, decoded, stripped and resolved against the page."""
    assert lookup.find_preview(page, PAGE_URL) == expected


def test_inv01_find_preview_accepts_a_link_of_exactly_2048_characters() -> None:
    """INV-01: the link limit is 2048 characters; a link of exactly that length is kept."""
    assert len(LONGEST) == lookup.MAX_PREVIEW_URL_CHARS == 2048

    assert lookup.find_preview(meta(LONGEST), PAGE_URL) == LONGEST


@pytest.mark.parametrize("page", NOT_FOUND)
def test_fr03_find_preview_returns_none_when_there_is_no_usable_picture(page: bytes) -> None:
    """FR-03: no tag, an empty value, another scheme, no host or an overlong link is no preview."""
    assert lookup.find_preview(page, PAGE_URL) is None


def item(number: int, *, image: str | None = None) -> Item:
    return Item(
        id=f"{number:016x}",
        title=f"Post {number}",
        url=f"https://example.com/post/{number}",
        source_id="example-blog",
        source_name="Example blog",
        topic="ai",
        published_at=NOW - timedelta(hours=number),
        summary="A summary",
        image=image,
    )


def empty_state(previews: dict[str, Preview] | None = None) -> State:
    return State(
        items={},
        budget=Budget(date=date(2026, 5, 1), items_scored=0, input_tokens=0, output_tokens=0, est_usd=0),
        last_refresh=None,
        previews=previews or {},
    )


class FakePages:
    """A page fetcher that never touches the network and moves a fake clock by `seconds` per fetch."""

    def __init__(self, pages: dict[str, bytes | Exception], *, seconds: float = 0) -> None:
        self._pages = pages
        self._seconds = seconds
        self.calls: list[str] = []
        self.elapsed = 0.0

    def fetch_page(self, url: str) -> bytes:
        self.calls.append(url)
        self.elapsed += self._seconds
        page = self._pages.get(url, b"<html></html>")
        if isinstance(page, Exception):
            raise page
        return page

    def clock(self) -> float:
        return 1000.0 + self.elapsed


def test_fr02_a_new_item_without_a_picture_is_looked_up_once_and_the_picture_kept() -> None:
    """FR-02, R2: the article's og:image becomes the item's image and is kept in the state."""
    pages = FakePages({"https://example.com/post/1": meta(PICTURE)})
    state = empty_state()

    (result,) = lookup.look_up_previews([item(1)], state, pages, NOW, pages.clock)

    assert result.image == PICTURE
    assert pages.calls == ["https://example.com/post/1"]
    assert state.previews == {item(1).id: Preview(looked_up_at=NOW, image=PICTURE)}


def test_fr03_an_article_with_no_picture_is_kept_as_none() -> None:
    """FR-03, R3: a page with no og:image leaves the item without an image and records the lookup."""
    pages = FakePages({})
    state = empty_state()

    (result,) = lookup.look_up_previews([item(1)], state, pages, NOW, pages.clock)

    assert result.image is None
    assert state.previews == {item(1).id: Preview(looked_up_at=NOW, image=None)}


def test_inv02_a_page_that_cannot_be_fetched_is_kept_as_none() -> None:
    """INV-02: a failed lookup counts as the one lookup, so it is never tried again."""
    pages = FakePages({"https://example.com/post/1": FetchError("The source timed out after 5 seconds")})
    state = empty_state()

    (result,) = lookup.look_up_previews([item(1)], state, pages, NOW, pages.clock)

    assert result.image is None
    assert state.previews == {item(1).id: Preview(looked_up_at=NOW, image=None)}


def test_r1_an_item_with_its_own_picture_is_not_looked_up() -> None:
    """R1: an item that has an image keeps it, with no page fetched and nothing recorded."""
    pages = FakePages({"https://example.com/post/1": meta("https://example.com/other.jpg")})
    state = empty_state()

    own = item(1, image="https://i.redd.it/own.jpg")

    (result,) = lookup.look_up_previews([own], state, pages, NOW, pages.clock)

    assert result.image == "https://i.redd.it/own.jpg"
    assert pages.calls == []
    assert state.previews == {}


def test_r4_an_item_already_looked_up_is_not_looked_up_again_and_shows_its_kept_picture() -> None:
    """R4, INV-02: a kept picture is shown again and a kept None stays None, with no page fetched."""
    kept = {
        item(1).id: Preview(looked_up_at=NOW - timedelta(hours=5), image=PICTURE),
        item(2).id: Preview(looked_up_at=NOW - timedelta(hours=5), image=None),
    }
    pages = FakePages({"https://example.com/post/1": meta("https://example.com/new.jpg")})
    state = empty_state(dict(kept))

    first, second = lookup.look_up_previews([item(1), item(2)], state, pages, NOW, pages.clock)

    assert (first.image, second.image) == (PICTURE, None)
    assert pages.calls == []
    assert state.previews == kept


def test_inv01_at_most_60_items_are_looked_up_in_feed_order_when_given_90() -> None:
    """INV-01: the 61st to 90th items are left alone, unrecorded, for the next refresh."""
    assert lookup.MAX_PREVIEW_LOOKUPS == 60
    items = [item(number) for number in range(1, 91)]
    pages = FakePages({entry.url: meta(f"https://example.com/{entry.id}.jpg") for entry in items})
    state = empty_state()

    results = lookup.look_up_previews(items, state, pages, NOW, pages.clock)

    assert pages.calls == [entry.url for entry in items[:60]]
    assert sorted(state.previews) == sorted(entry.id for entry in items[:60])
    assert [entry.image is not None for entry in results] == [True] * 60 + [False] * 30
    assert [entry.id for entry in results] == [entry.id for entry in items]


def test_inv01_items_that_need_no_lookup_do_not_use_up_the_limit() -> None:
    """INV-01: only items that are looked up count towards the 60."""
    own = [item(number, image="https://i.redd.it/own.jpg") for number in range(1, 31)]
    others = [item(number) for number in range(31, 121)]
    pages = FakePages({})
    state = empty_state()

    lookup.look_up_previews([*own, *others], state, pages, NOW, pages.clock)

    assert pages.calls == [entry.url for entry in others[:60]]


def test_inv01_no_lookup_starts_once_60_seconds_have_passed() -> None:
    """INV-01: with 30 seconds per page, two lookups start and the rest are left unrecorded."""
    assert lookup.MAX_LOOKUP_SECONDS == 60
    items = [item(number) for number in range(1, 6)]
    pages = FakePages({entry.url: meta(PICTURE) for entry in items}, seconds=30)
    state = empty_state()

    results = lookup.look_up_previews(items, state, pages, NOW, pages.clock)

    assert pages.calls == [entry.url for entry in items[:2]]
    assert sorted(state.previews) == sorted(entry.id for entry in items[:2])
    assert [entry.image for entry in results] == [PICTURE, PICTURE, None, None, None]


def test_inv01_a_lookup_that_started_before_the_time_is_up_is_still_recorded() -> None:
    """INV-01: lookups start while under 60 seconds, so a slow third page is allowed to finish."""
    items = [item(number) for number in range(1, 6)]
    pages = FakePages({entry.url: meta(PICTURE) for entry in items}, seconds=25)
    state = empty_state()

    lookup.look_up_previews(items, state, pages, NOW, pages.clock)

    assert pages.calls == [entry.url for entry in items[:3]]
    assert sorted(state.previews) == sorted(entry.id for entry in items[:3])


def test_inv02_a_second_pass_over_the_same_state_looks_nothing_up() -> None:
    """INV-02: lookups made in one pass are not made again in the next."""
    items = [item(1), item(2)]
    pages = FakePages({items[0].url: meta(PICTURE)})
    state = empty_state()

    lookup.look_up_previews(items, state, pages, NOW, pages.clock)
    again = lookup.look_up_previews(items, state, pages, NOW + timedelta(hours=1), pages.clock)

    assert pages.calls == [items[0].url, items[1].url]
    assert [entry.image for entry in again] == [PICTURE, None]


def test_inv02_prune_previews_drops_an_old_entry_only_when_its_item_is_no_longer_eligible() -> None:
    """INV-02: entries over 72 hours old go unless their item is still eligible for the feed."""
    old = Preview(looked_up_at=NOW - timedelta(hours=80), image=PICTURE)
    edge = Preview(looked_up_at=NOW - timedelta(hours=72), image=None)
    over_edge = Preview(looked_up_at=NOW - timedelta(hours=72, seconds=1), image=None)
    young = Preview(looked_up_at=NOW - timedelta(hours=1), image=PICTURE)
    previews = {
        item(1).id: old,
        item(2).id: old,
        item(3).id: edge,
        item(4).id: over_edge,
        item(5).id: young,
    }

    kept = lookup.prune_previews(previews, [item(1)], NOW)

    assert kept == {item(1).id: old, item(3).id: edge, item(5).id: young}
    assert len(previews) == 5
