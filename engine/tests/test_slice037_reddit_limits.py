"""Reddit cannot take over the feed: the limit scenarios of SLICE-037 (AC-01 to AC-05).

Each runs the real `run_refresh` with no Reddit reader, so every Reddit source is read from its public feed
through `fake_fetcher`, and nothing reaches Reddit or a network (ADR-0004, SLICE-012/INV-01). Judging is off,
so items rank by freshness alone and the newest rank first (ADR-0009). The feeds are built with the helpers
of `test_slice037_decision_matrix.py`.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Iterable, Mapping
from typing import Any

from feed_engine.config import Config, Source, Topic
from feed_engine.normalize import Item, normalize_source
from feed_engine.rank import Ranked, rank_items, spread_rank
from feed_engine.refresh import run_refresh
from feed_engine.sources.reddit import parse_feed
from shared_scaffolding import NOW
from slice035_scaffolding import failing
from slice045_scaffolding import assert_spread
from test_slice037_decision_matrix import blog_feed, blog_link, reddit_feed, reddit_thread

FakeFetcherMaker = Callable[[Mapping[str, bytes | Exception]], Any]
TOPICS = (Topic(id="reddit", label="Reddit"), Topic(id="ai", label="AI"))


def subreddit_source(subreddit: str, max_items: int | None = None) -> Source:
    """A Reddit source for `subreddit`, as the source list makes one (kind reddit), with its own limit."""
    return Source(
        id=f"reddit-{subreddit}",
        url=f"https://old.reddit.com/r/{subreddit}/",
        topic="reddit",
        kind="reddit",
        subreddit=subreddit,
        max_items=max_items,
    )


def blog_source(source_id: str) -> Source:
    return Source(id=source_id, url=f"https://{source_id}.example/feed.xml", topic="ai")


def refresh(
    fake_fetcher: FakeFetcherMaker,
    reddit: Mapping[Source, list[int]],
    blogs: Mapping[str, list[int]],
    **settings: Any,
) -> tuple[dict[str, Any], list[Item]]:
    """Run `run_refresh` over the Reddit sources and blogs, each item published the given minutes before NOW.

    Returns the feed and every item the sources sent, as the refresh reads them.
    """
    feeds: dict[str, bytes] = {}
    sources: list[Source] = []
    items: list[Item] = []
    for source, minutes in reddit.items():
        feeds[source.id] = reddit_feed(source.subreddit or "", minutes)
        sources.append(source)
        items.extend(parse_feed(source, feeds[source.id]))
    for source_id, minutes in blogs.items():
        feeds[source_id] = blog_feed(source_id, minutes)
        sources.append(blog_source(source_id))
        items.extend(normalize_source(sources[-1], feeds[source_id]))
    config = Config(window_hours=36, max_items=60, topics=TOPICS, sources=tuple(sources), **settings)
    return run_refresh(config, fake_fetcher(feeds), NOW), items


def links_of(feed: Mapping[str, Any], *, reddit: bool) -> list[str]:
    """The links of the feed's Reddit items (or of its other items), in feed order."""
    return [item["url"] for item in feed["items"] if item["source"]["id"].startswith("reddit-") == reddit]


def spread_ranked(items: list[Item], reddit_sources: Iterable[Source]) -> list[Ranked]:
    """Every item the sources sent with its spread rank (SLICE-045 FR-01), best first, judging off."""
    ranked = rank_items(
        items,
        now=NOW,
        scores=None,
        priors={},
        kinds={source.id: "reddit" for source in reddit_sources},
        quality_floor=35,
        max_items=len(items),
    )
    return spread_rank(ranked)


def test_ac01_with_no_reddit_share_setting_reddit_holds_at_most_15_of_60_places(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-01 (FR-01, FR-02, FR-03, INV-01): seven subreddits send 25 posts each and blogs 30 items; with no
    reddit_share setting the share is 25, so the feed holds exactly 15 Reddit items (25% of 60) and all 30
    blog items, and the 15 are the 15 of the 175 Reddit posts with the highest spread rank (SLICE-045).
    """
    subreddits = [subreddit_source(f"sub{number}") for number in range(1, 8)]
    # Reddit posts and blog items alternate in age, so neither kind is all above the other.
    reddit = {
        source: [2 * (25 * index + post) + 1 for post in range(25)] for index, source in enumerate(subreddits)
    }
    blogs = {"blog-a": [4 * item + 2 for item in range(15)], "blog-b": [4 * item + 4 for item in range(15)]}

    feed, items = refresh(fake_fetcher, reddit, blogs, source_share=100)

    assert_valid_feed(feed)
    assert failing(feed) == {}
    # SLICE-045 FR-01, FR-02: each further post of a subreddit counts for less, so the 15 best are spread over
    # the seven subreddits (3, 3, 2, 2, 2, 2 and 1 posts, the best of each), not the newest 15 of one.
    spread = spread_ranked(items, subreddits)
    best_reddit = [entry.item.url for entry in spread if entry.item.source_id.startswith("reddit-")][:15]
    assert len(links_of(feed, reddit=True)) == 15  # FR-02: 25% of 60, rounded down
    assert sorted(links_of(feed, reddit=True)) == sorted(best_reddit)
    sources = (item["source"]["id"] for item in feed["items"])
    counts = Counter(source for source in sources if source.startswith("reddit-"))
    expected_counts = (3, 3, 2, 2, 2, 2, 1)
    assert counts == {f"reddit-sub{number}": count for number, count in enumerate(expected_counts, start=1)}
    assert sorted(links_of(feed, reddit=False)) == sorted(
        blog_link(source_id, number) for source_id in blogs for number in range(1, 16)
    )
    assert len(feed["items"]) == 45
    assert all(link.startswith("https://old.reddit.com/r/sub") for link in best_reddit)
    assert reddit_thread("sub1", 1) in best_reddit


def test_ac02_the_places_reddit_cannot_take_go_to_the_next_best_other_items(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-02 (FR-01, FR-02, INV-01): with reddit_share 25, 100 Reddit posts all newer than 80 blog items; the
    feed holds 60 items: the 15 Reddit posts and the 45 blog items with the highest spread rank (SLICE-045).
    """
    # Four subreddits of 25 posts, published 1 to 100 minutes ago; two blogs of 40, 101 to 180 minutes ago.
    reddit = {
        subreddit_source(f"sub{index}"): [25 * index + post for post in range(1, 26)] for index in range(4)
    }
    blogs = {"blog-a": list(range(101, 141)), "blog-b": list(range(141, 181))}

    feed, items = refresh(fake_fetcher, reddit, blogs, source_share=100, reddit_share=25)

    assert_valid_feed(feed)
    assert failing(feed) == {}
    # SLICE-045 FR-01, FR-02: each further post of a subreddit counts for less, so the 15 Reddit places go to
    # the best of every subreddit (4, 4, 4 and 3 posts), not to the newest 15 of one.
    posts_kept = (4, 4, 4, 3)
    best_reddit = [
        reddit_thread(f"sub{index}", post)
        for index, count in enumerate(posts_kept)
        for post in range(1, count + 1)
    ]
    spread = spread_ranked(items, reddit)
    best_blogs = [entry.item.url for entry in spread if not entry.item.source_id.startswith("reddit-")][:45]
    assert sorted(item["url"] for item in feed["items"]) == sorted(best_reddit + best_blogs)
    assert len(links_of(feed, reddit=True)) == 15  # FR-02: 25% of 60
    assert len(feed["items"]) == 60
    assert_spread(feed["items"])


def test_ac03_a_reddit_share_of_0_keeps_reddit_out_of_the_feed(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-03 (FR-01, FR-02, INV-01): with reddit_share 0, two subreddits of 10 posts and 5 blog items, the
    feed holds the 5 blog items and no Reddit item, and neither Reddit source is listed as failing.
    """
    reddit = {subreddit_source("sub0"): list(range(1, 11)), subreddit_source("sub1"): list(range(11, 21))}

    feed, _ = refresh(fake_fetcher, reddit, {"blog-a": list(range(21, 26))}, reddit_share=0)

    assert_valid_feed(feed)
    assert links_of(feed, reddit=True) == []
    assert links_of(feed, reddit=False) == [blog_link("blog-a", item) for item in range(1, 6)]
    assert feed["status"]["sources_failing"] == []


def test_ac04_a_reddit_share_of_100_leaves_only_the_feeds_own_bottom(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-04 (FR-01, FR-02, INV-01): with max_items 60 and reddit_share 100, 175 Reddit posts all newer than
    every blog item; no limit passes anything over, so the feed holds the 60 items of highest spread rank
    (SLICE-045), which now include the blog's best item.
    """
    # Seven subreddits of 25 posts, 1 to 175 minutes old; the blog's 10 items are 200 to 209 minutes old.
    reddit = {
        subreddit_source(f"sub{index}"): [25 * index + post for post in range(1, 26)] for index in range(7)
    }

    feed, items = refresh(
        fake_fetcher, reddit, {"blog-a": list(range(200, 210))}, source_share=100, reddit_share=100
    )

    assert_valid_feed(feed)
    assert failing(feed) == {}
    best = [entry.item.url for entry in spread_ranked(items, reddit)][:60]
    assert sorted(item["url"] for item in feed["items"]) == sorted(best)
    assert len(feed["items"]) == 60
    # FR-01: the blog's best item (spread rank near 0.6) outranks the later posts of every subreddit.
    assert links_of(feed, reddit=False)[0] == blog_link("blog-a", 1)
    assert_spread(feed["items"])


def test_ac05_a_subreddits_own_max_items_keeps_only_its_best_ranked_posts(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-05 (FR-01, INV-02): with reddit_share 50, "reddit-nfl" (max_items 5) sends 25 posts,
    "reddit-steelers" (no max_items) 10 and the blogs 20 items; the feed holds exactly the 5 highest-ranked
    of "reddit-nfl"'s 25, all 10 from "reddit-steelers" and all 20 blog items.
    """
    nfl = subreddit_source("nfl", max_items=5)
    steelers = subreddit_source("steelers")
    # "reddit-nfl"'s posts are the newest, so without its own limit they would take more places.
    reddit = {nfl: list(range(1, 26)), steelers: list(range(26, 36))}

    feed, _ = refresh(
        fake_fetcher, reddit, {"blog-a": list(range(36, 56))}, source_share=100, reddit_share=50
    )

    assert_valid_feed(feed)
    assert failing(feed) == {}
    by_source: dict[str, list[str]] = {}
    for item in feed["items"]:
        by_source.setdefault(item["source"]["id"], []).append(item["url"])
    assert by_source["reddit-nfl"] == [reddit_thread("nfl", post) for post in range(1, 6)]
    all_steelers = [reddit_thread("steelers", post) for post in range(1, 11)]
    assert sorted(by_source["reddit-steelers"]) == sorted(all_steelers)
    assert sorted(by_source["blog-a"]) == sorted(blog_link("blog-a", item) for item in range(1, 21))
    assert len(feed["items"]) == 35
