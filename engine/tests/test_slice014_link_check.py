"""The link check as functions: `check_links`, `report_markdown` and the live `LinkFetcher` (FR-04).

The report lines are those of `contracts/cli/feed-engine-check-links.schema.json` `x-report`. The live
fetcher runs against a mock transport on a fake clock, so nothing sleeps and nothing reaches a network
(ADR-0004).
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

import httpx
from feed_engine.link_check import LinkFailure, LinkFetcher, LinkReport, check_links, report_markdown

from feed_engine.config import Config, Source, Topic
from feed_engine.fetch import FetchError
from test_slice015_page_deadline import FakeClock, Trickle

NOT_A_FEED = b"<html><body>Not a feed</body></html>"
UNREADABLE = "The source did not return a readable RSS or Atom feed"
ENTRY = [{"title": "A post", "link": "https://example.com/post", "description": "Teaser."}]
FakeFetcherMaker = Callable[[Mapping[str, bytes | Exception]], Any]


def feed_source(source_id: str, kind: str = "feed") -> Source:
    return Source(id=source_id, url=f"https://example.com/{source_id}.xml", topic="ai", kind=kind)


def reddit_source(source_id: str) -> Source:
    return Source(
        id=source_id,
        url="https://old.reddit.com/r/steelers/",
        topic="ai",
        kind="reddit",
        subreddit="steelers",
    )


def config_of(*sources: Source) -> Config:
    return Config(window_hours=36, max_items=60, topics=(Topic(id="ai", label="AI"),), sources=sources)


def test_fr04_each_feed_link_is_fetched_once_in_order_and_reddit_sources_are_skipped(
    rss: Callable[..., bytes], fake_fetcher: FakeFetcherMaker
) -> None:
    """FR-04: feed and hn sources are fetched exactly once in source-list order; reddit is only listed."""
    feed = rss("A feed", ENTRY)
    fetcher = fake_fetcher({"blog-a": feed, "hn-top": feed, "blog-b": feed})
    config = config_of(
        feed_source("blog-a"),
        reddit_source("reddit-steelers"),
        feed_source("hn-top", "hn"),
        feed_source("blog-b"),
    )

    report = check_links(config, fetcher)

    assert fetcher.calls == ["blog-a", "hn-top", "blog-b"]
    assert report == LinkReport(
        working=("blog-a", "hn-top", "blog-b"), failing=(), skipped=("reddit-steelers",)
    )
    assert report.checked == 3


def test_fr04_a_link_that_fails_to_fetch_or_is_not_a_feed_is_reported_with_its_one_line_reason(
    rss: Callable[..., bytes], fake_fetcher: FakeFetcherMaker
) -> None:
    """FR-04: a FetchError and bytes that are not a feed each fail their link, and the rest still work."""
    fetcher = fake_fetcher(
        {
            "down": FetchError("Could not connect to the source"),
            "good": rss("A feed", ENTRY),
            "html": NOT_A_FEED,
        }
    )

    report = check_links(config_of(feed_source("down"), feed_source("good"), feed_source("html")), fetcher)

    assert report.working == ("good",)
    assert report.failing == (
        LinkFailure("down", "Could not connect to the source"),
        LinkFailure("html", UNREADABLE),
    )
    assert report.checked == 3


def test_fr04_a_reason_is_put_on_one_line_and_cut_to_300_characters(fake_fetcher: FakeFetcherMaker) -> None:
    """FR-04: a reason with a line break is joined to one line, and one of 400 characters is cut to 300."""
    fetcher = fake_fetcher(
        {"broken": FetchError("first line\n  second | line"), "long": FetchError("x" * 400)}
    )

    report = check_links(config_of(feed_source("broken"), feed_source("long")), fetcher)

    assert report.failing == (
        LinkFailure("broken", "first line second | line"),
        LinkFailure("long", "x" * 300),
    )


def test_fr04_the_report_is_markdown_with_a_failing_table_and_working_bullets() -> None:
    """FR-04: the report has the heading, the counts, the skipped line, the failing table and the bullets."""
    report = LinkReport(
        working=("blog-a",),
        failing=(LinkFailure("down", "Could not connect to the source"),),
        skipped=("reddit-steelers",),
    )

    assert report_markdown(report) == (
        "## Feed link check\n\n"
        "1 working, 1 failing, of 2 links\n\n"
        "1 Reddit sources not checked (read through Reddit's API)\n\n"
        "### Failing\n\n"
        "| Source | Reason |\n"
        "|---|---|\n"
        "| down | Could not connect to the source |\n\n"
        "### Working\n\n"
        "- blog-a\n"
    )


def test_fr04_a_report_with_nothing_failing_or_skipped_leaves_those_parts_out() -> None:
    """FR-04: with every link working there is no skipped line and no failing table."""
    report = LinkReport(working=("blog-a", "blog-b"), failing=(), skipped=())

    assert report_markdown(report) == (
        "## Feed link check\n\n2 working, 0 failing, of 2 links\n\n### Working\n\n- blog-a\n- blog-b\n"
    )


def test_fr04_feed_text_cannot_change_the_report_layout() -> None:
    """FR-04: `|`, a backtick, `<`, `*`, `_`, brackets, a backslash and line breaks are escaped or joined."""
    report = LinkReport(
        working=("odd_id`<b>",),
        failing=(LinkFailure("a|b", "bad | `x` <b>*[y]* \\ _z_\nnext line"),),
        skipped=(),
    )

    text = report_markdown(report)

    assert "| a\\|b | bad \\| \\`x\\` \\<b\\>\\*\\[y\\]\\* \\\\ \\_z\\_ next line |\n" in text
    assert "- odd\\_id\\`\\<b\\>\n" in text


def link_stand_in(clock: FakeClock, feed: bytes) -> LinkFetcher:
    """A `LinkFetcher` over a mock transport: /ok.xml is a feed, /missing.xml a 404, /slow.xml a trickle."""

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/ok.xml":
            return httpx.Response(200, content=feed)
        if request.url.path == "/slow.xml":
            return httpx.Response(200, stream=Trickle(clock))
        return httpx.Response(404)

    return LinkFetcher(httpx.Client(transport=httpx.MockTransport(handler)), clock)


def test_fr04_the_live_fetcher_reads_a_feed_and_reports_a_404_with_its_reason(
    rss: Callable[..., bytes],
) -> None:
    """FR-04: a 200 answer with a feed works; a 404 fails with the fetcher's reason."""
    fetcher = link_stand_in(FakeClock(), rss("A feed", ENTRY))

    report = check_links(config_of(feed_source("ok"), feed_source("missing")), fetcher)

    assert report.working == ("ok",)
    assert report.failing == (LinkFailure("missing", "The source answered with HTTP status 404"),)


def test_fr04_an_answer_that_trickles_in_fails_at_15_seconds_and_the_check_moves_on(
    rss: Callable[..., bytes],
) -> None:
    """FR-04: one byte every 4 fake seconds is cut off at 15 seconds, and the next link is still checked."""
    clock = FakeClock()
    started = clock()
    fetcher = link_stand_in(clock, rss("A feed", ENTRY))

    report = check_links(config_of(feed_source("slow"), feed_source("ok")), fetcher)

    assert report.failing == (LinkFailure("slow", "The source timed out after 15 seconds"),)
    assert report.working == ("ok",)
    assert clock() - started < 2 * 15
