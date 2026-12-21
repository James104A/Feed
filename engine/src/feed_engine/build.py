"""Build the feed file's dictionary (contracts/feed.schema.json, ADR-0010) and write it atomically."""

from __future__ import annotations

import json
import os
import tempfile
from collections.abc import Mapping, Sequence
from datetime import datetime
from pathlib import Path
from typing import Any

from feed_engine.config import Config
from feed_engine.games import GAMES_TOPIC_ID, GAMES_TOPIC_LABEL
from feed_engine.normalize import Item

FEED_VERSION = 1
MAX_ERROR_CHARS = 300


def _engagement(item: Item) -> dict[str, int | None] | None:
    """The item's score and comment count, or None when neither is known."""
    if item.score is None and item.comments is None:
        return None
    return {"score": item.score, "comments": item.comments}


def build_feed(
    config: Config,
    now: datetime,
    items: Sequence[Item],
    failing: Sequence[tuple[str, str]],
    *,
    reasons: Mapping[str, str] | None = None,
    ai_on: bool = False,
    rank_scores: Mapping[str, float] | None = None,
) -> dict[str, Any]:
    """Return the feed dictionary for the selected `items` and the `failing` (source id, reason) pairs.

    An item with an entry in `reasons` gets it as `why`, and one with an entry in `rank_scores` gets it
    as `rank_score`; `ai_on` sets the feed's AI status.
    """
    reasons = {} if reasons is None else reasons
    rank_scores = {} if rank_scores is None else rank_scores
    paywalled = {source.id: source.paywalled for source in config.sources}
    return {
        "version": FEED_VERSION,
        "generated_at": now.isoformat(),
        "next_refresh_at": None,
        "status": {
            "item_count": len(items),
            "source_count": len(config.sources),
            "sources_failing": [
                {"id": source_id, "error": reason[:MAX_ERROR_CHARS]} for source_id, reason in failing
            ],
            "ai": "on" if ai_on else "off",
        },
        "topics": [
            *({"id": topic.id, "label": topic.label} for topic in config.topics),
            # SLICE-044 FR-07, FR-11: the Games topic is listed only when the feed holds a game card.
            *(
                [{"id": GAMES_TOPIC_ID, "label": GAMES_TOPIC_LABEL}]
                if any(item.topic == GAMES_TOPIC_ID for item in items)
                else []
            ),
        ],
        "items": [
            {
                "id": item.id,
                "title": item.title,
                "url": item.url,
                "source": {"id": item.source_id, "name": item.source_name},
                "topic": item.topic,
                "published_at": item.published_at.isoformat(),
                "summary": item.summary,
                # A game card's source is no listed source, so it is never paywalled.
                "paywalled": paywalled.get(item.source_id, False),
                "kind": item.kind,
                "also_covered_by": list(item.also_covered_by),
                "engagement": _engagement(item),
                **({"body": item.body} if item.body is not None else {}),
                **({"image": item.image} if item.image is not None else {}),
                **({"thread_url": item.thread_url} if item.thread_url is not None else {}),
                **({"why": reasons[item.id]} if item.id in reasons else {}),
                **({"rank_score": rank_scores[item.id]} if item.id in rank_scores else {}),
            }
            for item in items
        ],
    }


def write_feed(feed: dict[str, Any], path: Path) -> None:
    """Write `feed` as JSON to `path`, creating parent folders and replacing any earlier file.

    The JSON goes to a temporary file in the same folder and is renamed into place, so a reader never
    sees a half-written feed.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            json.dump(feed, file, ensure_ascii=False, indent=2)
            file.write("\n")
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise
