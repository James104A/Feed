"""A kept preview outlives a refresh in which its source failed (SLICE-015, INV-02).

With a long window (the setting allows up to 168 hours) an item can still be in the feed after its
lookup is more than 72 hours old. If its source fails in one refresh, the item is not eligible in that
refresh, and pruning by eligibility alone would forget the lookup and make a second one.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import timedelta

from feed_engine.config import Config, Source, Topic
from feed_engine.fetch import FetchError
from feed_engine.previews import prune_previews
from feed_engine.refresh import Pictures, run_refresh
from feed_engine.state import Preview
from shared_scaffolding import FOUND, NOW, FakePages, article, blank_state, entries

BLOG = Source(id="example-blog", url="https://example.com/feed.xml", topic="ai")
LONG_WINDOW = Config(window_hours=168, max_items=60, topics=(Topic(id="ai", label="AI"),), sources=(BLOG,))
PICTURE = "https://example.com/a.jpg"


class ScriptedBlog:
    """A fetcher that answers each read of the blog with the next answer: bytes, or an error to raise."""

    def __init__(self, *answers: bytes | Exception) -> None:
        self._answers = list(answers)

    def fetch(self, source: Source) -> bytes:
        answer = self._answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer


def test_inv02_an_old_lookup_is_kept_while_its_source_fails_and_the_item_is_not_looked_up_again(
    rss: Callable[..., bytes], assert_valid_feed: Callable[[object], None]
) -> None:
    """INV-02: window 168; looked up, then the source fails 80 hours later, then it is back: one lookup."""
    feed_bytes = rss("Example Blog", entries(1))
    blog = ScriptedBlog(feed_bytes, FetchError("The source timed out after 15 seconds"), feed_bytes)
    state = blank_state()
    pages = FakePages(article(FOUND))

    first = run_refresh(LONG_WINDOW, blog, NOW, pictures=Pictures(pages, state, pages.clock))
    kept = dict(state.previews)
    second = run_refresh(
        LONG_WINDOW, blog, NOW + timedelta(hours=80), pictures=Pictures(pages, state, pages.clock)
    )
    third = run_refresh(
        LONG_WINDOW, blog, NOW + timedelta(hours=81), pictures=Pictures(pages, state, pages.clock)
    )

    for feed in (first, second, third):
        assert_valid_feed(feed)
    assert second["items"] == []
    assert len(kept) == 1
    assert state.previews == kept
    assert pages.calls == ["https://example.com/post/1"]
    assert [item["image"] for item in third["items"]] == [FOUND]


def test_inv02_prune_previews_keeps_an_entry_while_its_item_may_still_be_in_the_window() -> None:
    """INV-02: with a 168-hour window an entry 100 hours old is kept, and one over 168 hours is dropped."""
    young = Preview(looked_up_at=NOW - timedelta(hours=1), image=PICTURE)
    hundred = Preview(looked_up_at=NOW - timedelta(hours=100), image=None)
    edge = Preview(looked_up_at=NOW - timedelta(hours=168), image=PICTURE)
    over_edge = Preview(looked_up_at=NOW - timedelta(hours=168, seconds=1), image=None)
    previews = {"a" * 16: young, "b" * 16: hundred, "c" * 16: edge, "d" * 16: over_edge}

    kept = prune_previews(previews, [], NOW, window_hours=168)

    assert kept == {"a" * 16: young, "b" * 16: hundred, "c" * 16: edge}
    assert len(previews) == 4


def test_inv02_prune_previews_with_a_short_window_keeps_72_hours() -> None:
    """INV-02: a window under 72 hours does not shorten the 72 hours an entry is kept."""
    sixty = Preview(looked_up_at=NOW - timedelta(hours=60), image=None)
    eighty = Preview(looked_up_at=NOW - timedelta(hours=80), image=None)

    kept = prune_previews({"a" * 16: sixty, "b" * 16: eighty}, [], NOW, window_hours=36)

    assert kept == {"a" * 16: sixty}
