"""AC-04 of SLICE-044: a game card ranks by freshness among the articles and is never judged."""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

from feed_engine.config import Config, Game, Source, Topic
from feed_engine.refresh import Judging, run_refresh
from slice044_scaffolding import KRILLION
from test_slice006_scenarios import StandInJudge, empty_state

# 10:00 on Thu 17 December 2026 in New York (UTC-5); the card is dated 06:00 that day (FR-04).
NOW = datetime(2026, 12, 17, 15, 0, tzinfo=UTC)
BLOG = Source(id="example-blog", url="https://example.com/blog.xml", topic="ai", paywalled=False)
CARD_TITLE = "Krillion · Thu, Dec 17"
LATE_ARTICLE = "Morning article at nine"
EARLY_ARTICLE = "Early article at five"
# Both articles get the same score. The floor equals it, so both stay, and it is above the card's middle
# quality (50), so only INV-04 keeps the card in. A score of 50 under a floor of 60 would leave the
# articles out (plan T06 defect), so 55 is used.
ARTICLE_QUALITY = 55
QUALITY_FLOOR = 55


def test_ac04_game_card_ranks_by_freshness_and_is_never_judged(
    rss: Callable[..., bytes],
    fake_fetcher: Callable[..., Any],
    assert_valid_feed: Callable[[object], None],
) -> None:
    """AC-04, FR-05, INV-04: 09:00 article, Krillion card, 05:00 article; the judge never saw the card."""
    config = Config(
        window_hours=36,
        max_items=60,
        quality_floor=QUALITY_FLOOR,
        topics=(Topic(id="ai", label="AI"),),
        sources=(BLOG,),
        games=(Game(name=KRILLION[0], link=KRILLION[1]),),
        timezone="America/New_York",
        first_active_hour=6,
    )
    data = rss(
        "Example Blog",
        [
            {
                "title": EARLY_ARTICLE,
                "link": "https://example.com/early",
                "published": datetime(2026, 12, 17, 10, 0, tzinfo=UTC),
                "description": "Dated 05:00 New York.",
            },
            {
                "title": LATE_ARTICLE,
                "link": "https://example.com/late",
                "published": datetime(2026, 12, 17, 14, 0, tzinfo=UTC),
                "description": "Dated 09:00 New York.",
            },
        ],
    )
    judge = StandInJudge(
        {LATE_ARTICLE: (ARTICLE_QUALITY, "Fresh"), EARLY_ARTICLE: (ARTICLE_QUALITY, "Older")}
    )

    feed = run_refresh(
        config,
        fake_fetcher({BLOG.id: data}),
        NOW,
        judging=Judging(judge=judge, interests="Anything.", state=empty_state()),
    )

    assert_valid_feed(feed)
    assert [item["title"] for item in feed["items"]] == [LATE_ARTICLE, CARD_TITLE, EARLY_ARTICLE]
    card = feed["items"][1]
    assert card["topic"] == "games"
    # The judge was asked about both articles (judging is on), and never about the card (INV-04).
    assert sorted(judge.sent_titles) == sorted([LATE_ARTICLE, EARLY_ARTICLE])
    sent_ids = [entry["id"] for batch in judge.batches for entry in batch]
    assert card["id"] not in sent_ids
    assert CARD_TITLE not in judge.sent_titles
