"""Posts of X accounts as feed items, read through the pay-per-post X API (ADR-0014).

X charges for every post it returns, so each post is asked for once and kept in the engine's state while it
is in use, and the posts read in one UTC day never pass the reader's limit. Every field is untrusted text
(ADR-0006).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from typing import Any, Final
from urllib.parse import urlencode

import httpx

from feed_engine.config import Config, Source
from feed_engine.fetch import TIMEOUT_SECONDS, FetchError, StatusError, read_url
from feed_engine.normalize import MAX_TITLE_CHARS, Item, SourceUnreadable, item_id
from feed_engine.state import MAX_X_POSTS, MAX_X_TEXT_CHARS, State, XMemory, XPost
from feed_engine.text import MAX_TEASER_CHARS, one_line, to_plain_text

TOKEN_VARIABLE: Final[str] = "X_BEARER_TOKEN"  # noqa: S105
SEARCH_URL: Final[str] = "https://api.x.com/2/tweets/search/recent"
X_LINK_START: Final[str] = "https://x.com/"
# The fewest results X lets a request ask for, so the most one request can cost.
POSTS_PER_REQUEST: Final[int] = 10
# How far back an account with no kept post is read.
FIRST_READ: Final[timedelta] = timedelta(hours=24)
MAX_ANSWER_BYTES: Final[int] = 1_000_000

NO_KEY: Final[str] = f"X needs its key: add the {TOKEN_VARIABLE} secret in the repository's settings"
BAD_KEY: Final[str] = f"The {TOKEN_VARIABLE} secret is not a usable key"
UNREADABLE: Final[str] = "X did not return a readable list of posts"
# Why X refuses every account alike. The spending limit set at X shows as one of the last two.
_REFUSALS: Final[dict[int, str]] = {
    401: f"X did not accept the key in the {TOKEN_VARIABLE} secret",
    403: "X does not let this key read posts",
    402: "X has stopped reads: the credits or the spending limit are used up",
    429: "X has stopped reads for now: too many requests, or the usage limit is reached",
}

_MAX_RAW_CHARS = 50_000
_SHORT_TITLE_CHARS = 140
_TOKEN = re.compile(r"[!-~]{1,1000}")
_POST_ID = re.compile(r"[0-9]{1,19}")
_SHORT_LINK = re.compile(r"https?://t\.co/\w+")


@dataclass(frozen=True)
class Answer:
    """One answer from X: the readable posts by id, and how many posts X returned (and charged for)."""

    posts: dict[str, XPost]
    returned: int


def _post_text(post: dict[str, Any]) -> str:
    """The post's whole text (a long post's is in `note_tweet`) as plain text, without its t.co links."""
    note = post.get("note_tweet")
    whole = note.get("text") if isinstance(note, dict) else None
    raw = whole if isinstance(whole, str) else post.get("text")
    if not isinstance(raw, str):
        return ""
    # Half of a surrogate pair is valid JSON but cannot be written to a file.
    written = raw[:_MAX_RAW_CHARS].encode("utf-8", errors="replace").decode("utf-8")
    text = to_plain_text(written, len(written))
    return one_line(_SHORT_LINK.sub("", text))[:MAX_X_TEXT_CHARS].rstrip()


def _post(account: str, post: object, now: datetime) -> tuple[str, XPost] | None:
    if not isinstance(post, dict):
        return None
    post_id, created = post.get("id"), post.get("created_at")
    if not isinstance(post_id, str) or _POST_ID.fullmatch(post_id) is None or not isinstance(created, str):
        return None
    try:
        posted_at = datetime.fromisoformat(created)
    except ValueError:
        return None
    if posted_at.tzinfo is None:
        return None
    # A time in the future would keep the post past its 72 hours.
    return post_id, XPost(account=account.lower(), posted_at=min(posted_at, now), text=_post_text(post))


def parse_answer(account: str, data: bytes, now: datetime) -> Answer:
    """Read X's answer to a search for `account`'s posts; an answer with no posts is not an error.

    Posts with no id or time are left out but still counted. Raises `SourceUnreadable` when `data` is not
    such an answer.
    """
    try:
        document = json.loads(data)
    except (ValueError, RecursionError) as error:
        raise SourceUnreadable(UNREADABLE) from error
    if not isinstance(document, dict) or not ("data" in document or "meta" in document):
        raise SourceUnreadable(UNREADABLE)
    listed = document.get("data", [])
    if not isinstance(listed, list):
        raise SourceUnreadable(UNREADABLE)
    posts = (_post(account, post, now) for post in listed[:POSTS_PER_REQUEST])
    return Answer(dict(post for post in posts if post is not None), len(listed))


def _item(source: Source, post_id: str, post: XPost) -> Item:
    """The post as a text item, so a tap opens it inside Feed and not in the X app. A post that fits in the
    title has no body."""
    link = f"{X_LINK_START}{source.account}/status/{post_id}"
    title, body = post.text, None
    if len(post.text) > MAX_TITLE_CHARS:
        title, body = post.text[:_SHORT_TITLE_CHARS].rsplit(" ", 1)[0] + "…", post.text
    return Item(
        id=item_id(link),
        title=title,
        url=link,
        source_id=source.id,
        source_name=f"@{source.account}",
        topic=source.topic,
        published_at=post.posted_at,
        summary=body[:MAX_TEASER_CHARS].rstrip() if body else "",
        kind="text",
        body=body,
        thread_url=link,
    )


def post_items(source: Source, posts: dict[str, XPost]) -> list[Item]:
    """The `posts` of `source`'s account as feed items; a post with no text of its own is left out."""
    account = (source.account or "").lower()
    return [
        _item(source, post_id, post)
        for post_id, post in posts.items()
        if post.account == account and post.text
    ]


class XReader:
    """Reads the source list's X accounts, all at the first call to `posts`, and remembers them in `state`.

    An account is asked only for posts newer than the newest one kept. A request is made only when the most
    it can return still fits in the day's limit, and the account with the fewest kept posts goes first, so a
    busy account cannot use up the limit every day. Once X refuses or cannot be reached, the other accounts
    are not tried in this refresh.
    """

    def __init__(
        self,
        token: str | None,
        config: Config,
        state: State,
        now: datetime,
        client: httpx.Client | None = None,
    ) -> None:
        self._token = (token or "").strip()
        self._accounts = list(
            dict.fromkeys(source.account.lower() for source in config.sources if source.account is not None)
        )
        self._limit = config.x_posts_per_day
        self._state = state
        self._now = now
        self._client = client if client is not None else httpx.Client()
        self._problems: dict[str, str] | None = None

    def posts(self, source: Source) -> tuple[list[Item], str | None]:
        """The account's kept posts, new ones included, and why X could not be read, or None."""
        if self._problems is None:
            self._problems = self._read_accounts()
        kept = {} if self._state.x is None else self._state.x.posts
        return post_items(source, kept), self._problems.get((source.account or "").lower())

    def _read_accounts(self) -> dict[str, str]:
        """Read every account the limit allows and return the problem of each that has one."""
        if _TOKEN.fullmatch(self._token) is None:
            return dict.fromkeys(self._accounts, BAD_KEY if self._token else NO_KEY)
        today = self._now.date()
        memory = self._state.x or XMemory(date=today, posts_read=0, posts={})
        if memory.date != today:
            memory = replace(memory, date=today, posts_read=0)
        self._state.x = memory
        problems: dict[str, str] = {}
        kept = [post.account for post in memory.posts.values()]
        waiting = sorted(self._accounts, key=kept.count)
        while waiting and memory.posts_read + POSTS_PER_REQUEST <= self._limit:
            account = waiting.pop(0)
            # What X charges when it answered but the answer cannot be counted.
            found: dict[str, XPost] = {}
            charged = POSTS_PER_REQUEST
            try:
                answer = parse_answer(account, self._search(account, memory), self._now)
                found, charged = answer.posts, answer.returned
            except SourceUnreadable as error:
                problems[account] = str(error)
            except StatusError as error:
                charged = 0
                if error.status == 400:
                    problems[account] = f"X did not accept the request for @{account}: check the handle"
                else:
                    reason = _REFUSALS.get(error.status, f"X answered with HTTP status {error.status}")
                    problems.update(dict.fromkeys([account, *waiting], reason))
                    waiting = []
            except FetchError as error:
                if isinstance(error.__cause__, httpx.ConnectError):
                    charged = 0
                problems.update(dict.fromkeys([account, *waiting], f"X could not be read: {error}"))
                waiting = []
            memory = self._remember(memory, found, charged)
        return problems

    def _remember(self, memory: XMemory, posts: dict[str, XPost], charged: int) -> XMemory:
        """Add `posts` and `charged` to the state's memory, keeping the newest posts when it is full."""
        newest = sorted({**memory.posts, **posts}.items(), key=lambda entry: int(entry[0]))[-MAX_X_POSTS:]
        self._state.x = replace(memory, posts_read=memory.posts_read + charged, posts=dict(newest))
        return self._state.x

    def _search(self, account: str, memory: XMemory) -> bytes:
        kept = [int(post_id) for post_id, post in memory.posts.items() if post.account == account]
        since = (
            {"since_id": str(max(kept))}
            if kept
            else {"start_time": (self._now - FIRST_READ).strftime("%Y-%m-%dT%H:%M:%SZ")}
        )
        # No expansions: X charges for each user or picture it adds to an answer.
        query = {
            "query": f"from:{account} -is:retweet -is:reply",
            "max_results": str(POSTS_PER_REQUEST),
            "tweet.fields": "created_at,note_tweet",
            **since,
        }
        return read_url(
            self._client,
            "GET",
            f"{SEARCH_URL}?{urlencode(query)}",
            headers={"Authorization": f"Bearer {self._token}"},
            max_bytes=MAX_ANSWER_BYTES,
            total_seconds=TIMEOUT_SECONDS,
        )
