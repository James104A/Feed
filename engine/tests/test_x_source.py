"""X accounts as sources (ADR-0014): what is asked, what is shown, and that the paid reads stay limited.

Every refresh runs through the command line, with X played by a stand-in transport (ADR-0004).
"""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import datetime, timedelta
from functools import partial
from pathlib import Path
from typing import Any

import httpx
import pytest

from feed_engine.cli import main
from feed_engine.config import load_config
from feed_engine.sources.x import BAD_KEY, NO_KEY, UNREADABLE
from shared_scaffolding import NOW, live_args, state_validator, written_feed

KEY = "test%2Fkey"
Answer = Callable[[httpx.Request], httpx.Response]


def x_post(number: int, text: str, *, hours_ago: float = 1, **more: object) -> dict[str, object]:
    created = (NOW - timedelta(hours=hours_ago)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    return {"id": str(number), "text": text, "created_at": created, **more}


def listing(*posts: dict[str, object]) -> httpx.Response:
    return httpx.Response(200, json={"data": list(posts), "meta": {"result_count": len(posts)}})


NOTHING = httpx.Response(200, json={"meta": {"result_count": 0}})


class XStandIn:
    """Answers each account's search with `answers[account]`, else with no posts, and records the requests."""

    def __init__(self) -> None:
        self.answers: dict[str, Answer | httpx.Response] = {}
        self.requests: list[httpx.Request] = []

    def handle(self, request: httpx.Request) -> httpx.Response:
        if request.url.host != "api.x.com":
            return httpx.Response(404)
        self.requests.append(request)
        answer = self.answers.get(self.account(request), NOTHING)
        if callable(answer):
            return answer(request)
        return httpx.Response(answer.status_code, content=answer.content)

    @staticmethod
    def account(request: httpx.Request) -> str:
        return request.url.params["query"].split()[0].removeprefix("from:")

    def asked(self) -> list[str]:
        return [self.account(request) for request in self.requests]


@pytest.fixture
def x(monkeypatch: pytest.MonkeyPatch) -> XStandIn:
    stand_in = XStandIn()
    transport = httpx.MockTransport(stand_in.handle)
    monkeypatch.setattr(httpx, "Client", partial(httpx.Client, transport=transport))
    monkeypatch.setenv("X_BEARER_TOKEN", KEY)
    return stand_in


def write_list(folder: Path, *accounts: str, settings: str = "") -> None:
    sources = [f"      - {{ id: x-{name.lower()}, kind: x, account: {name} }}" for name in accounts]
    lines = [
        f"settings: {{ window_hours: 36, max_items: 60{settings} }}",
        "topics:",
        "  - id: ai",
        "    label: AI",
        "    sources:",
        *sources,
    ]
    (folder / "feeds.yaml").write_text("\n".join(lines) + "\n", encoding="utf-8")


def refresh(folder: Path, now: datetime = NOW) -> dict[str, Any]:
    assert main(live_args(folder, now)) == 0
    return written_feed(folder)


def failing(feed: dict[str, Any]) -> dict[str, str]:
    return {entry["id"]: entry["error"] for entry in feed["status"]["sources_failing"]}


def saved_x(folder: Path) -> dict[str, Any]:
    document = json.loads((folder / "state" / "items.json").read_text(encoding="utf-8"))
    assert not list(state_validator().iter_errors(document))
    found: dict[str, Any] = document["x"]
    return found


def test_a_post_is_shown_as_text_that_opens_inside_feed(
    tmp_path: Path, x: XStandIn, assert_valid_feed: Callable[[object], None]
) -> None:
    write_list(tmp_path, "Karpathy")
    long_text = "word " * 100
    x.answers["karpathy"] = listing(
        x_post(11, "Nets &amp; <b>trees</b> https://t.co/abc123"),
        x_post(12, "cut short…", note_tweet={"text": long_text}),
        x_post(13, "https://t.co/onlyapicture"),
    )

    feed = refresh(tmp_path)

    assert_valid_feed(feed)
    items = {item["url"]: item for item in feed["items"]}
    assert set(items) == {"https://x.com/Karpathy/status/11", "https://x.com/Karpathy/status/12"}
    short, long = items["https://x.com/Karpathy/status/11"], items["https://x.com/Karpathy/status/12"]
    assert (short["title"], short["kind"], short["summary"]) == ("Nets & trees", "text", "")
    assert short["source"] == {"id": "x-karpathy", "name": "@Karpathy"}
    assert long["title"].endswith("word…")
    assert long["body"] == long_text.strip()
    assert failing(feed) == {}


def test_the_request_carries_the_key_and_asks_for_nothing_x_charges_extra_for(
    tmp_path: Path, x: XStandIn
) -> None:
    write_list(tmp_path, "karpathy")

    refresh(tmp_path)

    (request,) = x.requests
    assert request.headers["Authorization"] == f"Bearer {KEY}"
    assert dict(request.url.params) == {
        "query": "from:karpathy -is:retweet -is:reply",
        "max_results": "10",
        "tweet.fields": "created_at,note_tweet",
        "start_time": "2026-11-23T12:00:00Z",
    }


def test_a_kept_post_is_shown_again_and_only_newer_ones_are_asked_for(tmp_path: Path, x: XStandIn) -> None:
    write_list(tmp_path, "karpathy")
    x.answers["karpathy"] = listing(x_post(9, "The first post"), x_post(10, "The second post here"))
    refresh(tmp_path)
    x.answers["karpathy"] = NOTHING

    feed = refresh(tmp_path, NOW + timedelta(minutes=30))

    assert len(feed["items"]) == 2
    assert x.requests[-1].url.params["since_id"] == "10"
    assert "start_time" not in x.requests[-1].url.params
    assert saved_x(tmp_path)["posts_read"] == 2


def test_an_old_post_is_forgotten_so_it_is_never_used_as_the_starting_point(
    tmp_path: Path, x: XStandIn
) -> None:
    """X refuses a since_id older than seven days."""
    write_list(tmp_path, "karpathy")
    x.answers["karpathy"] = listing(x_post(9, "The first post"))
    refresh(tmp_path)
    x.answers["karpathy"] = NOTHING

    refresh(tmp_path, NOW + timedelta(hours=80))

    assert "since_id" not in x.requests[-1].url.params
    assert saved_x(tmp_path)["posts"] == {}


def busy(request: httpx.Request) -> httpx.Response:
    """An account that always has ten new posts."""
    first = int(request.url.params.get("since_id", int.from_bytes(XStandIn.account(request).encode())))
    return listing(*(x_post(first + step, f"Post {first + step}") for step in range(1, 11)))


def test_the_days_limit_is_never_passed_and_starts_again_the_next_day(tmp_path: Path, x: XStandIn) -> None:
    write_list(tmp_path, "one", "two")
    x.answers = {"one": busy, "two": busy}

    for step in range(6):
        feed = refresh(tmp_path, NOW + timedelta(minutes=30 * step))
    assert len(x.requests) == 3
    assert saved_x(tmp_path)["posts_read"] == 30
    assert failing(feed) == {}
    assert feed["items"]

    refresh(tmp_path, NOW + timedelta(days=1))
    assert saved_x(tmp_path)["posts_read"] == 20


def test_the_account_with_the_fewest_kept_posts_is_read_first(tmp_path: Path, x: XStandIn) -> None:
    write_list(tmp_path, "one", "two", settings=", x_posts_per_day: 10")
    x.answers = {"one": busy}
    refresh(tmp_path)
    assert x.asked() == ["one"]

    refresh(tmp_path, NOW + timedelta(days=1))

    assert x.asked()[1] == "two"


@pytest.mark.parametrize("status", [401, 402, 403, 429, 503])
def test_when_x_refuses_the_kept_posts_stay_and_no_other_account_is_tried(
    tmp_path: Path, x: XStandIn, status: int
) -> None:
    write_list(tmp_path, "one", "two")
    x.answers["one"] = listing(x_post(5, "Still worth reading"))
    refresh(tmp_path)
    x.requests.clear()
    x.answers = dict.fromkeys(["one", "two"], httpx.Response(status, json={"detail": "SECRET DETAIL"}))

    feed = refresh(tmp_path, NOW + timedelta(minutes=30))

    assert len(x.requests) == 1
    assert [item["title"] for item in feed["items"]] == ["Still worth reading"]
    assert set(failing(feed)) == {"x-one", "x-two"}
    assert "SECRET" not in json.dumps(feed)
    assert saved_x(tmp_path)["posts_read"] == 1


def test_a_handle_x_does_not_accept_fails_alone(tmp_path: Path, x: XStandIn) -> None:
    write_list(tmp_path, "one", "two")
    x.answers = {"one": httpx.Response(400), "two": listing(x_post(5, "A post"))}

    feed = refresh(tmp_path)

    assert failing(feed) == {"x-one": "X did not accept the request for @one: check the handle"}
    assert len(feed["items"]) == 1


def test_a_read_that_x_may_have_charged_for_counts_in_full(tmp_path: Path, x: XStandIn) -> None:
    def time_out(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("slow", request=request)

    def unreachable(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("down", request=request)

    write_list(tmp_path, "one", "two")
    x.answers["one"] = time_out
    assert set(failing(refresh(tmp_path))) == {"x-one", "x-two"}
    assert saved_x(tmp_path)["posts_read"] == 10

    x.answers["one"] = unreachable
    assert set(failing(refresh(tmp_path))) == {"x-one", "x-two"}
    assert saved_x(tmp_path)["posts_read"] == 10


@pytest.mark.parametrize(
    "content",
    [b"not json", b"[]", b"{}", b'{"data": 5}', b"[" * 200_000, b'{"data": ' + b"9" * 5000 + b"}"],
    ids=["text", "list", "empty", "number", "nested", "long-number"],
)
def test_an_unreadable_answer_fails_the_source_and_counts_in_full(
    tmp_path: Path, x: XStandIn, content: bytes
) -> None:
    write_list(tmp_path, "one")
    x.answers["one"] = httpx.Response(200, content=content)

    assert failing(refresh(tmp_path)) == {"x-one": UNREADABLE}
    assert saved_x(tmp_path)["posts_read"] == 10


def test_an_answer_over_the_size_limit_is_refused(tmp_path: Path, x: XStandIn) -> None:
    write_list(tmp_path, "one")
    x.answers["one"] = listing(x_post(1, "a" * 1_000_001))

    assert set(failing(refresh(tmp_path))) == {"x-one"}


def test_odd_and_oversized_posts_cannot_stop_the_refresh(
    tmp_path: Path, x: XStandIn, assert_valid_feed: Callable[[object], None]
) -> None:
    write_list(tmp_path, "one")
    good = [x_post(1, "b" * 60_000), x_post(2, "Half a pair \ud800 here"), x_post(3, "Ahead", hours_ago=-900)]
    bad: list[Any] = [
        5,
        x_post(4, "No zone") | {"created_at": "2026-11-24T11:00:00"},
        x_post(5, "Bad time") | {"created_at": "9" * 5000},
        x_post(6, "Bad id") | {"id": "9" * 5000},
        x_post(7, "No text") | {"text": None},
    ]
    x.answers["one"] = httpx.Response(200, content=json.dumps({"data": good + bad}).encode())

    feed = refresh(tmp_path)

    assert_valid_feed(feed)
    assert {item["url"].rsplit("/", 1)[1] for item in feed["items"]} == {"1", "2", "3"}
    assert saved_x(tmp_path)["posts_read"] == 8


def test_more_posts_than_asked_for_are_counted_but_not_kept(tmp_path: Path, x: XStandIn) -> None:
    write_list(tmp_path, "one")
    x.answers["one"] = listing(*(x_post(number, f"Post {number}") for number in range(1, 501)))

    refresh(tmp_path)

    assert len(saved_x(tmp_path)["posts"]) == 10
    assert saved_x(tmp_path)["posts_read"] == 500


@pytest.mark.parametrize(
    ("key", "reason"),
    [("", NO_KEY), ("two words", BAD_KEY), ("clé", BAD_KEY), ("k" * 1001, BAD_KEY)],
    ids=["none", "space", "not-ascii", "too-long"],
)
def test_without_a_usable_key_x_is_not_asked(
    tmp_path: Path, x: XStandIn, monkeypatch: pytest.MonkeyPatch, key: str, reason: str
) -> None:
    write_list(tmp_path, "one")
    monkeypatch.setenv("X_BEARER_TOKEN", key)

    assert failing(refresh(tmp_path)) == {"x-one": reason}
    assert x.requests == []


def test_a_malformed_memory_of_x_is_read_as_absent(tmp_path: Path, x: XStandIn) -> None:
    write_list(tmp_path, "one")
    refresh(tmp_path)
    path = tmp_path / "state" / "items.json"
    document = json.loads(path.read_text(encoding="utf-8"))
    document["x"]["posts"] = {"1": {"account": "one", "posted_at": "2026-11-24T11:00:00", "text": "No zone"}}
    path.write_text(json.dumps(document), encoding="utf-8")

    assert refresh(tmp_path)["items"] == []


def test_a_sample_feeds_refresh_reads_a_saved_answer_and_never_x(tmp_path: Path, x: XStandIn) -> None:
    write_list(tmp_path, "one")
    (tmp_path / "x-one.xml").write_bytes(listing(x_post(5, "A saved post")).content)

    assert main([*live_args(tmp_path), "--sample-feeds", str(tmp_path)]) == 0

    assert [item["title"] for item in written_feed(tmp_path)["items"]] == ["A saved post"]
    assert x.requests == []


@pytest.mark.parametrize(
    ("line", "problem"),
    [
        ("account: '@karpathy'", "account must be an X handle without the @"),
        ("account: " + "a" * 16, "account must be an X handle without the @"),
        ("account: 12345", "account must be an X handle without the @"),
        ("max_items: 3", "account must be an X handle without the @"),
        ("account: karpathy, relay: true", "is an X source and cannot be read through the relay"),
    ],
)
def test_a_bad_x_source_is_named_with_its_line_and_refuses_the_list(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], line: str, problem: str
) -> None:
    write_list(tmp_path)
    path = tmp_path / "feeds.yaml"
    path.write_text(path.read_text(encoding="utf-8") + f"      - {{ id: x-one, kind: x, {line} }}\n")
    (tmp_path / "interests.md").write_text("Everything", encoding="utf-8")

    assert main(["check-config", "--config", str(path)]) == 1
    (shown,) = capsys.readouterr().err.splitlines()
    assert f"line 6: source x-one {problem}" in shown
    assert main(live_args(tmp_path)) == 2


@pytest.mark.parametrize("value", ["9", "201", "true", "9" * 400])
def test_a_day_limit_out_of_range_is_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], value: str
) -> None:
    write_list(tmp_path, "one", settings=f", x_posts_per_day: {value}")

    assert main(live_args(tmp_path)) == 2
    assert "x_posts_per_day must be a whole number from 10 to 200" in capsys.readouterr().err


def test_too_many_x_sources_are_refused(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    write_list(tmp_path, *(f"account{number}" for number in range(25)))

    assert main(live_args(tmp_path)) == 2
    assert "at most 20 can be read" in capsys.readouterr().err


def test_the_link_check_lists_x_sources_as_skipped(
    tmp_path: Path, x: XStandIn, capsys: pytest.CaptureFixture[str]
) -> None:
    write_list(tmp_path, "one")
    report = tmp_path / "report.md"

    assert main(["check-links", "--config", str(tmp_path / "feeds.yaml"), "--summary", str(report)]) == 0

    assert json.loads(capsys.readouterr().out)["skipped"] == ["x-one"]
    assert "1 X sources not checked" in report.read_text(encoding="utf-8")
    assert "Reddit" not in report.read_text(encoding="utf-8")
    assert x.requests == []


def test_the_shipped_limit_costs_at_most_five_dollars_in_any_31_days() -> None:
    shipped = load_config(Path(__file__).resolve().parents[2] / "feeds.yaml")

    assert shipped.x_posts_per_day * 31 * 0.005 <= 5
