"""Reaching Reddit with the engine's reader, against the stand-in (FR-01, FR-03, FR-04, INV-01).

Every request goes to `reddit_stand_in.RedditStandIn`, which answers from saved examples (ADR-0004).
"""

from __future__ import annotations

import base64
from collections.abc import Callable
from urllib.parse import parse_qs

import pytest

from feed_engine.fetch import MAX_SOURCE_BYTES, FetchError
from feed_engine.sources.reddit import RedditReader, credentials_from_env, parse_feed, parse_listing
from reddit_stand_in import NFL, STEELERS, RedditStandIn, saved

CLIENT_ID = "test-id"
CLIENT_SECRET = "-".join(["test", "secret"])
ENV = {"REDDIT_CLIENT_ID": CLIENT_ID, "REDDIT_CLIENT_SECRET": CLIENT_SECRET}
PREFIX = "Reddit refused or could not be reached: "
AUTH_REQUEST = "POST https://www.reddit.com/api/v1/access_token"
STEELERS_LISTING = "GET https://oauth.reddit.com/r/steelers/top?t=day"
STEELERS_FEED = "GET https://www.reddit.com/r/steelers/top/.rss?t=day"
NFL_FEED = "GET https://www.reddit.com/r/nfl/top/.rss?t=day"


def reader_for(stand_in: RedditStandIn, *, keys: bool = True) -> RedditReader:
    return RedditReader(credentials_from_env(ENV) if keys else None, stand_in.client())


@pytest.mark.parametrize(
    "env",
    [
        {"REDDIT_CLIENT_ID": "", "REDDIT_CLIENT_SECRET": CLIENT_SECRET},
        {"REDDIT_CLIENT_ID": CLIENT_ID, "REDDIT_CLIENT_SECRET": "   "},
        {"REDDIT_CLIENT_ID": CLIENT_ID},
        {"REDDIT_CLIENT_SECRET": CLIENT_SECRET},
        {},
    ],
    ids=["blank-id", "blank-secret", "no-secret", "no-id", "neither"],
)
def test_fr03_one_key_or_a_blank_key_counts_as_no_keys(env: dict[str, str]) -> None:
    """FR-03: keys are set up only when both variables are present and not blank."""
    assert credentials_from_env(env) is None


def test_fr01_both_keys_present_count_as_keys_set_up_and_the_secret_stays_out_of_repr() -> None:
    """FR-01, FR-04: both variables present gives credentials, whose repr never shows the secret."""
    credentials = credentials_from_env(ENV)

    assert credentials is not None
    assert CLIENT_SECRET not in repr(credentials)


def test_fr01_with_keys_the_reader_gets_a_token_then_reads_the_api_listing() -> None:
    """FR-01: one token request with Basic auth, then the listing with the bearer token."""
    stand_in = RedditStandIn()

    posts = reader_for(stand_in).posts(STEELERS)

    assert stand_in.seen() == [AUTH_REQUEST, STEELERS_LISTING]
    token_request, listing_request = stand_in.requests
    basic = base64.b64encode(f"{CLIENT_ID}:{CLIENT_SECRET}".encode()).decode()
    assert token_request.headers["authorization"] == f"Basic {basic}"
    assert parse_qs(token_request.content.decode()) == {"grant_type": ["client_credentials"]}
    assert listing_request.headers["authorization"] == "bearer test-token"
    for request in stand_in.requests:
        assert "feed-engine" in request.headers["user-agent"]
        assert request.extensions["timeout"]["read"] == 15.0
    assert posts == parse_listing(STEELERS, saved("steelers-top-day.json"))
    assert [(post.score, post.comments) for post in posts] == [(812, 140), (95, 30)]


def test_fr01_reading_two_subreddits_sends_one_token_request_in_all() -> None:
    """FR-01: the token is asked for once per reader, however many subreddits are read."""
    stand_in = RedditStandIn()
    reader = reader_for(stand_in)

    reader.posts(STEELERS)
    reader.posts(NFL)

    assert stand_in.seen().count(AUTH_REQUEST) == 1


@pytest.mark.parametrize(
    "setup",
    [
        lambda stand_in: stand_in.answer("token", b"forbidden", 403),
        lambda stand_in: stand_in.answer("token", b'{"error": "invalid_client"}'),
        lambda stand_in: stand_in.disconnect("token"),
        lambda stand_in: stand_in.answer("listing", b"forbidden", 403),
        lambda stand_in: stand_in.answer("listing", b"slow down", 429),
        lambda stand_in: stand_in.disconnect("listing"),
        lambda stand_in: stand_in.answer("listing", b"<html>oops</html>"),
    ],
    ids=[
        "token-refused",
        "token-without-access-token",
        "token-connection-fails",
        "listing-403",
        "listing-429",
        "api-connection-fails",
        "listing-unreadable",
    ],
)
def test_fr04_when_the_api_refuses_the_reader_reads_the_public_feed(
    setup: Callable[[RedditStandIn], None],
) -> None:
    """FR-04: a refused token or listing, or an API that cannot be reached, falls back to the public feed."""
    stand_in = RedditStandIn()
    setup(stand_in)

    posts = reader_for(stand_in).posts(STEELERS)

    assert stand_in.seen()[-1] == STEELERS_FEED
    assert posts == parse_feed(STEELERS, saved("steelers-top-day.rss"))
    assert [(post.score, post.comments) for post in posts] == [(None, None), (None, None)]


def test_fr04_a_refused_token_is_not_asked_for_again_for_the_next_subreddit() -> None:
    """FR-04: a refusal of the token is remembered for the whole refresh."""
    stand_in = RedditStandIn()
    stand_in.answer("token", b"forbidden", 403)
    reader = reader_for(stand_in)

    steelers = reader.posts(STEELERS)
    nfl = reader.posts(NFL)

    assert stand_in.seen() == [AUTH_REQUEST, STEELERS_FEED, NFL_FEED]
    assert steelers == parse_feed(STEELERS, saved("steelers-top-day.rss"))
    assert nfl == parse_feed(NFL, saved("nfl-top-day.rss"))


def test_fr03_without_keys_the_reader_sends_exactly_one_request_for_the_public_feed() -> None:
    """FR-03, INV-01: no token request and no contact with the API without keys."""
    stand_in = RedditStandIn()

    posts = reader_for(stand_in, keys=False).posts(NFL)

    assert stand_in.seen() == [NFL_FEED]
    assert stand_in.hosts() == {"www.reddit.com"}
    assert posts == parse_feed(NFL, saved("nfl-top-day.rss"))


@pytest.mark.parametrize("keys", [True, False], ids=["with-keys", "without-keys"])
def test_fr04_when_every_way_is_refused_the_reader_raises_a_one_line_reason(keys: bool) -> None:
    """FR-04: a refusal everywhere raises `FetchError` with the fixed start and the last reason."""
    stand_in = RedditStandIn(refusing=True)

    with pytest.raises(FetchError) as error:
        reader_for(stand_in, keys=keys).posts(STEELERS)

    message = str(error.value)
    assert message.startswith(PREFIX)
    assert "403" in message
    assert "\n" not in message
    assert len(message) <= 300


def test_fr04_the_failure_reason_never_holds_the_secret_or_the_token() -> None:
    """FR-04: a token was issued and both reads were refused; neither key nor token is in the reason."""
    stand_in = RedditStandIn()
    stand_in.answer("listing", b"forbidden", 403)
    stand_in.answer("feed", b"forbidden", 403)
    stand_in.answer("old-feed", b"forbidden", 403)  # SLICE-037/FR-09: old Reddit is the last way in.

    with pytest.raises(FetchError) as error:
        reader_for(stand_in).posts(STEELERS)

    message = str(error.value)
    assert message.startswith(PREFIX)
    for secret in (CLIENT_SECRET, "test-token", CLIENT_ID):
        assert secret not in message


def test_fr04_an_unreachable_reddit_gives_a_connection_reason() -> None:
    """FR-04: when nothing can be reached the reason says so, in one line."""
    stand_in = RedditStandIn()
    for route in ("token", "listing", "feed", "old-feed"):  # SLICE-037/FR-09: old Reddit too.
        stand_in.disconnect(route)

    with pytest.raises(FetchError) as error:
        reader_for(stand_in).posts(STEELERS)

    assert str(error.value) == f"{PREFIX}Could not connect to the source"


def test_fr04_an_answer_over_5_mb_is_refused_the_same_way() -> None:
    """FR-04: an answer larger than the engine's 5 MB limit counts as a refusal, never read whole."""
    stand_in = RedditStandIn()
    huge = b"x" * (MAX_SOURCE_BYTES + 1)
    stand_in.answer("listing", huge)
    stand_in.answer("feed", huge)
    stand_in.answer("old-feed", huge)  # SLICE-037/FR-09: old Reddit is the last way in.

    with pytest.raises(FetchError) as error:
        reader_for(stand_in).posts(STEELERS)

    assert str(error.value) == f"{PREFIX}The source sent more than 5 MB"


def test_inv01_every_request_went_to_the_stand_in() -> None:
    """INV-01: the reader sends nothing that the stand-in did not receive and answer."""
    stand_in = RedditStandIn()
    reader = reader_for(stand_in)

    reader.posts(STEELERS)
    reader.posts(NFL)

    assert stand_in.hosts() == {"www.reddit.com", "oauth.reddit.com"}
    assert len(stand_in.requests) == 4
