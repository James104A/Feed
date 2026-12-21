"""When too few other items are left, the feed is shorter: SLICE-040 AC-04 (FR-01, INV-01).

Runs the real `run_refresh` with a fake fetcher and a fixed time, so nothing reaches a network. Judging is
off, so items rank by freshness alone and the newest rank first (ADR-0009). The feeds are built with the
helpers of `test_slice037_decision_matrix.py`.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Mapping
from typing import Any

from feed_engine.config import Config, Source, Topic
from feed_engine.refresh import run_refresh
from shared_scaffolding import NOW
from test_slice037_decision_matrix import blog_feed, blog_link

FakeFetcherMaker = Callable[[Mapping[str, bytes | Exception]], Any]
TOPICS = (Topic(id="ai", label="AI"),)


def blog_source(source_id: str) -> Source:
    return Source(id=source_id, url=f"https://{source_id}.example/feed.xml", topic="ai")


def test_ac04_when_too_few_other_items_are_left_the_feed_is_shorter(
    fake_fetcher: FakeFetcherMaker, assert_valid_feed: Callable[[object], None]
) -> None:
    """AC-04 (FR-01, INV-01): with max_items 60 and source_share 15, "steelers-depot" sends 30 eligible items
    and "good-blog" 5; the refresh publishes 14 items, the 9 highest-ranked of "steelers-depot" and all 5 of
    "good-blog", the two sources alternating until "good-blog" runs out (SLICE-045), and the feed is valid.
    """
    # steelers-depot: 30 items published 1, 3, ..., 59 minutes ago; good-blog: 5 items 10, 20, ..., 50 ago.
    steelers = [2 * number - 1 for number in range(1, 31)]
    good_blog = [10, 20, 30, 40, 50]
    feeds = {
        "steelers-depot": blog_feed("steelers-depot", steelers),
        "good-blog": blog_feed("good-blog", good_blog),
    }
    config = Config(
        window_hours=36,
        max_items=60,
        source_share=15,
        topics=TOPICS,
        sources=(blog_source("steelers-depot"), blog_source("good-blog")),
    )

    feed = run_refresh(config, fake_fetcher(feeds), NOW)

    assert_valid_feed(feed)
    assert feed["status"]["sources_failing"] == []
    links = [item["url"] for item in feed["items"]]
    # The 9 best of "steelers-depot" are its 9 newest (1 to 17 minutes ago); all 5 of "good-blog" are kept.
    published = {blog_link("steelers-depot", n): steelers[n - 1] for n in range(1, 10)}
    published |= {blog_link("good-blog", n): good_blog[n - 1] for n in range(1, 6)}
    assert len(links) == 14  # FR-01: the feed is shorter than max_items, never padded
    assert sorted(links) == sorted(published)
    # FR-01: each source's items newest first; SLICE-045 FR-03, FR-04: the sources alternate while both have
    # items left, and the last 4 items of "steelers-depot" sit together at the end.
    alternating = [
        blog_link(source, number) for number in range(1, 6) for source in ("steelers-depot", "good-blog")
    ]
    assert links == alternating + [blog_link("steelers-depot", number) for number in range(6, 10)]
    per_source = Counter(item["source"]["id"] for item in feed["items"])
    assert per_source == {"steelers-depot": 9, "good-blog": 5}  # INV-01: no source over its limit of 9
