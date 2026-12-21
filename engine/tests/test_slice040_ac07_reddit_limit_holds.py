"""AC-07 (FR-01, INV-01, INV-05): the Reddit limit still holds under the source limit.

Runs the real `run_refresh` with no Reddit reader, so every subreddit is read from its public feed through
`fake_fetcher` and nothing reaches a network. Judging is off, so items rank by freshness alone, newest first.
The feeds and sources are built with the helpers of `test_slice037_reddit_limits.py`.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

from slice045_scaffolding import assert_spread
from test_slice037_reddit_limits import refresh, spread_ranked, subreddit_source

FakeFetcherMaker = Callable[[Mapping[str, bytes | Exception]], Any]


def test_ac07_the_reddit_limit_holds_under_the_source_limit(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-07 (FR-01, INV-01, INV-05): max_items 60, no source_share setting (so 15, a limit of 9 per source)
    and reddit_share 25 (a limit of 15); seven subreddits of 25 posts all newer than every blog item, and
    80 blog items from nine blogs, none with more than 9. The feed holds 60 items: at most 15 from Reddit
    and no more than 9 from any one source, the best of each by spread rank (SLICE-045).
    """
    # Subreddit `index` posts 25 * index + 1 to 25 * index + 25 minutes ago; blogs are 200+ minutes old.
    reddit = {
        subreddit_source(f"sub{index}"): [25 * index + post for post in range(1, 26)] for index in range(7)
    }
    blog_ids = [f"blog-{letter}" for letter in "abcdefghi"]  # eight blogs of 9 items, one of 8: 80 items
    blogs: dict[str, list[int]] = {}
    minute = 200
    for source_id in blog_ids:
        count = 9 if source_id != "blog-i" else 8
        blogs[source_id] = list(range(minute, minute + count))
        minute += count

    feed, items = refresh(fake_fetcher, reddit, blogs, reddit_share=25)

    assert_valid_feed(feed)
    assert feed["status"]["sources_failing"] == []
    per_source: dict[str, int] = {}
    for item in feed["items"]:
        per_source[item["source"]["id"]] = per_source.get(item["source"]["id"], 0) + 1
    # INV-05: no more than 15 Reddit items; INV-01: no more than 9 from any one source.
    reddit_count = sum(count for source_id, count in per_source.items() if source_id.startswith("reddit-"))
    assert reddit_count == 15
    assert max(per_source.values()) <= 9
    # FR-01: the eligible items of highest spread rank (SLICE-045), passing over each that would break a
    # limit: the 15 best Reddit posts, spread over the subreddits, then the 45 best blog items.
    spread = spread_ranked(items, reddit)
    best_reddit = [entry.item.url for entry in spread if entry.item.source_id.startswith("reddit-")][:15]
    best_blogs = [entry.item.url for entry in spread if not entry.item.source_id.startswith("reddit-")][:45]
    assert sorted(item["url"] for item in feed["items"]) == sorted(best_reddit + best_blogs)
    assert len(feed["items"]) == 60
    assert_spread(feed["items"])
