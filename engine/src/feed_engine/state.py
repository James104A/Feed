"""What the engine remembers between refreshes: judged items and the day's judging budget.

The file's shape is `contracts/data/engine-state.schema.json` (ADR-0003). A missing, unreadable or
invalid file reads as empty, which at worst judges a day of items again.
"""

from __future__ import annotations

import datetime as dt
import json
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Annotated, Any, Literal

from pydantic import AwareDatetime, ConfigDict, Field, StringConstraints, TypeAdapter, ValidationError
from pydantic.dataclasses import dataclass as pydantic_dataclass

from feed_engine.build import write_feed

STATE_VERSION = 1
KEEP_HOURS = 72
MAX_SETTINGS_BYTES = 100_000
MAX_X_POSTS = 1000
MAX_X_TEXT_CHARS = 4000

ItemId = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{16}$")]
Score = Annotated[int, Field(ge=0, le=100)]
Reason = Annotated[str, Field(min_length=1, max_length=140)]
Count = Annotated[int, Field(ge=0)]
Dollars = Annotated[float, Field(ge=0)]
PreviewImage = Annotated[str, StringConstraints(pattern=r"^https?://", max_length=2048)]
SettingsText = Annotated[str, Field(min_length=1, max_length=MAX_SETTINGS_BYTES)]
InterestsText = Annotated[str, Field(min_length=1, max_length=MAX_SETTINGS_BYTES, pattern=r"\S")]

XPostId = Annotated[str, StringConstraints(pattern=r"^[0-9]{1,19}$")]
XAccount = Annotated[str, StringConstraints(pattern=r"^[a-z0-9_]{1,15}$")]
XText = Annotated[str, Field(max_length=MAX_X_TEXT_CHARS)]


@dataclass(frozen=True)
class StoredItem:
    """An item the judging service has answered for; `score` and `why` are None without a usable result."""

    judged_at: dt.datetime
    score: Score | None
    why: Reason | None
    scored_by: str


@dataclass(frozen=True)
class Budget:
    """The judging used on one UTC day, summed over that day's refreshes."""

    date: dt.date
    items_scored: Count
    input_tokens: Count
    output_tokens: Count
    est_usd: Dollars


@dataclass(frozen=True)
class LastRefresh:
    """What the most recent refresh used, whether or not it judged anything."""

    at: dt.datetime
    model: str
    items_judged: Count
    input_tokens: Count
    output_tokens: Count
    est_usd: Dollars
    ai: Literal["on", "off"]


@dataclass(frozen=True)
class Preview:
    """The result of looking up one item's article for a preview picture.

    `image` is an absolute http(s) link, or None when the page had no usable picture or could not be read.
    """

    looked_up_at: dt.datetime
    image: PreviewImage | None


@pydantic_dataclass(frozen=True, config=ConfigDict(extra="forbid"))
class LastGoodConfig:
    """The source list and the interests file of the last refresh that ran with both valid, word for word."""

    saved_at: dt.datetime
    feeds: SettingsText
    interests: InterestsText


@pydantic_dataclass(frozen=True, config=ConfigDict(extra="forbid"))
class XPost:
    """A post read from X, kept so that it is paid for once; `text` is plain text, "" for a picture alone."""

    account: XAccount
    posted_at: AwareDatetime
    text: XText


@pydantic_dataclass(frozen=True, config=ConfigDict(extra="forbid"))
class XMemory:
    """The X posts still in use, by post id, and how many posts X returned on the UTC day `date`."""

    date: dt.date
    posts_read: Count
    posts: Annotated[dict[XPostId, XPost], Field(max_length=MAX_X_POSTS)]


def _zero_budget(day: dt.date) -> Budget:
    return Budget(date=day, items_scored=0, input_tokens=0, output_tokens=0, est_usd=0)


@dataclass
class State:
    items: dict[ItemId, StoredItem]
    budget: Budget
    last_refresh: LastRefresh | None
    previews: dict[ItemId, Preview] = field(default_factory=dict)
    last_good_config: LastGoodConfig | None = None
    x: XMemory | None = None


def _empty() -> State:
    return State(items={}, budget=_zero_budget(dt.date.min), last_refresh=None)


_FILE = TypeAdapter(State)
_PREVIEWS = TypeAdapter(dict[ItemId, Preview])
_LAST_GOOD = TypeAdapter(LastGoodConfig)
_X = TypeAdapter(XMemory)


def _previews_of(document: dict[str, Any]) -> dict[ItemId, Preview]:
    """Take `previews` out of `document` and validate it alone; a bad value reads as no previews."""
    try:
        return _PREVIEWS.validate_python(document.pop("previews", {}))
    except ValidationError:
        return {}


def _optional_part[Part](document: dict[str, Any], key: str, shape: TypeAdapter[Part]) -> Part | None:
    """Take `key` out of `document` and validate it alone; a bad value reads as none."""
    value = document.pop(key, None)
    if value is None:
        return None
    try:
        return shape.validate_python(value)
    except ValidationError:
        return None


def load_state(path: Path) -> State:
    """Read the state file at `path`; an empty state when it is missing, not JSON or not valid."""
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(document, dict) or document.pop("version", None) != STATE_VERSION:
            return _empty()
        if document.get("last_refresh") is None:
            return _empty()
        previews = _previews_of(document)
        last_good = _optional_part(document, "last_good_config", _LAST_GOOD)
        x = _optional_part(document, "x", _X)
        state = _FILE.validate_python(document)
        state.previews = previews
        state.last_good_config = last_good
        state.x = x
        return state
    except (OSError, ValueError, ValidationError):
        return _empty()


def _document(state: State) -> dict[str, Any]:
    document: dict[str, Any] = {
        "version": STATE_VERSION,
        "items": {
            item_id: {
                "judged_at": item.judged_at.isoformat(),
                "score": item.score,
                "why": item.why,
                "scored_by": item.scored_by,
            }
            for item_id, item in state.items.items()
        },
        "budget": {
            "date": state.budget.date.isoformat(),
            "items_scored": state.budget.items_scored,
            "input_tokens": state.budget.input_tokens,
            "output_tokens": state.budget.output_tokens,
            "est_usd": state.budget.est_usd,
        },
        "last_refresh": None
        if state.last_refresh is None
        else {
            "at": state.last_refresh.at.isoformat(),
            "model": state.last_refresh.model,
            "items_judged": state.last_refresh.items_judged,
            "input_tokens": state.last_refresh.input_tokens,
            "output_tokens": state.last_refresh.output_tokens,
            "est_usd": state.last_refresh.est_usd,
            "ai": state.last_refresh.ai,
        },
    }
    if state.previews:
        document["previews"] = {
            item_id: {"looked_up_at": preview.looked_up_at.isoformat(), "image": preview.image}
            for item_id, preview in state.previews.items()
        }
    if state.last_good_config is not None:
        document["last_good_config"] = {
            "saved_at": state.last_good_config.saved_at.isoformat(),
            "feeds": state.last_good_config.feeds,
            "interests": state.last_good_config.interests,
        }
    if state.x is not None:
        document["x"] = {
            "date": state.x.date.isoformat(),
            "posts_read": state.x.posts_read,
            "posts": {
                post_id: {"account": post.account, "posted_at": post.posted_at.isoformat(), "text": post.text}
                for post_id, post in state.x.posts.items()
            },
        }
    return document


def save_state(state: State, path: Path) -> None:
    """Write `state` to `path` atomically, creating parent folders."""
    write_feed(_document(state), path)


def prune(state: State, now: dt.datetime) -> State:
    """Return `state` without the items judged, and the X posts posted, more than 72 hours before `now`."""
    oldest = now - dt.timedelta(hours=KEEP_HOURS)
    kept = {item_id: item for item_id, item in state.items.items() if item.judged_at >= oldest}
    x = state.x
    if x is not None:
        x = replace(x, posts={key: post for key, post in x.posts.items() if post.posted_at >= oldest})
    return State(
        items=kept,
        budget=state.budget,
        last_refresh=state.last_refresh,
        previews=state.previews,
        last_good_config=state.last_good_config,
        x=x,
    )


def budget_for(state: State, today: dt.date) -> Budget:
    """Return the stored budget when it is for `today`, else a zero budget for `today`."""
    if state.budget.date == today:
        return state.budget
    return _zero_budget(today)
