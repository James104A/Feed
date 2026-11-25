"""The Claude judge's request and its failures, against a stand-in client (SLICE-006: FR-01, FR-03, INV-05)."""

from __future__ import annotations

import json
from types import SimpleNamespace
from typing import Any

import anthropic
import httpx
import pytest

from feed_engine.score import (
    ClaudeJudge,
    JudgeAnswer,
    JudgeDeclined,
    JudgeUnavailable,
    ScoreBatch,
    ScoreItem,
    make_judge,
)

MODEL = "claude-haiku-5-5"
INTERESTS = "I follow AI tools and the Steelers."
BATCH = [
    {"id": "0000000000000001", "title": "Title 1", "source": "Example Blog", "topic": "ai", "teaser": "One."},
    {"id": "0000000000000002", "title": "Title 2", "teaser": "Two."},
]


def usage(
    input_tokens: int = 100, output_tokens: int = 30, read: int | None = None, created: int | None = None
) -> Any:
    return SimpleNamespace(
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cache_read_input_tokens=read,
        cache_creation_input_tokens=created,
    )


def response(parsed: ScoreBatch | None, stop_reason: str = "end_turn", token_usage: Any = None) -> Any:
    return SimpleNamespace(
        stop_reason=stop_reason,
        parsed_output=parsed,
        usage=usage() if token_usage is None else token_usage,
    )


class StandInClient:
    """Stands in for `anthropic.Anthropic`: `messages.parse` records its keyword arguments."""

    def __init__(self, reply: Any) -> None:
        self.calls: list[dict[str, Any]] = []
        self._reply = reply
        self.messages = SimpleNamespace(parse=self._parse)

    def _parse(self, **kwargs: Any) -> Any:
        self.calls.append(kwargs)
        if isinstance(self._reply, Exception):
            raise self._reply
        return self._reply


def good_reply() -> Any:
    parsed = ScoreBatch(scores=[ScoreItem(id=BATCH[0]["id"], quality=82, why="Roster move you care about")])
    return response(parsed)


def test_fr01_the_request_is_a_structured_low_effort_call_with_no_tools() -> None:
    """FR-01: messages.parse with the configured model, the output model, effort low and no tools."""
    client = StandInClient(good_reply())

    ClaudeJudge(client, model=MODEL).judge(BATCH, INTERESTS)

    assert len(client.calls) == 1
    call = client.calls[0]
    assert call["model"] == MODEL
    assert call["output_format"] is ScoreBatch
    assert call["output_config"] == {"effort": "low"}
    assert "tools" not in call


def test_fr01_the_model_comes_from_the_settings_not_a_fixed_name() -> None:
    """FR-01: a different configured model is the one called."""
    client = StandInClient(good_reply())

    ClaudeJudge(client, model="claude-sonnet-5-5").judge(BATCH, INTERESTS)

    assert client.calls[0]["model"] == "claude-sonnet-5-5"


def test_fr01_the_system_block_holds_the_rubric_and_interests_and_is_cached() -> None:
    """FR-01: the rubric and the reader's interests are one cached system block; items are untrusted data."""
    client = StandInClient(good_reply())

    ClaudeJudge(client, model=MODEL).judge(BATCH, INTERESTS)

    system = client.calls[0]["system"]
    assert len(system) == 1
    assert system[0]["type"] == "text"
    assert system[0]["cache_control"] == {"type": "ephemeral"}
    assert INTERESTS in system[0]["text"]
    assert "untrusted" in system[0]["text"].lower()


def test_fr01_one_user_message_holds_the_batch_as_json() -> None:
    """FR-01: the user turn is the batch, serialized as JSON text."""
    client = StandInClient(good_reply())

    ClaudeJudge(client, model=MODEL).judge(BATCH, INTERESTS)

    messages = client.calls[0]["messages"]
    assert len(messages) == 1
    assert messages[0]["role"] == "user"
    assert json.loads(messages[0]["content"]) == BATCH


def test_fr01_the_answer_carries_the_scores_and_the_usage_of_the_response() -> None:
    """FR-01: the scores come from the parsed output, the tokens from `response.usage`."""
    client = StandInClient(good_reply())

    answer = ClaudeJudge(client, model=MODEL).judge(BATCH, INTERESTS)

    assert isinstance(answer, JudgeAnswer)
    assert [(score.id, score.quality, score.why) for score in answer.scores] == [
        (BATCH[0]["id"], 82, "Roster move you care about")
    ]
    assert (answer.input_tokens, answer.output_tokens) == (100, 30)


def test_fr01_cache_tokens_count_as_input_tokens() -> None:
    """FR-01: tokens read from or written to the cache are counted as input, an overestimate."""
    parsed = ScoreBatch(scores=[])
    client = StandInClient(response(parsed, token_usage=usage(100, 30, read=40, created=10)))

    answer = ClaudeJudge(client, model=MODEL).judge(BATCH, INTERESTS)

    assert (answer.input_tokens, answer.output_tokens) == (150, 30)


def test_fr03_a_refusal_raises_judge_declined() -> None:
    """FR-03: when the service declines, the call raises JudgeDeclined."""
    client = StandInClient(response(None, stop_reason="refusal"))

    with pytest.raises(JudgeDeclined):
        ClaudeJudge(client, model=MODEL).judge(BATCH, INTERESTS)


REQUEST = httpx.Request("POST", "https://api.anthropic.com/v1/messages")


@pytest.mark.parametrize(
    "failure",
    [
        anthropic.APIError("The service failed", REQUEST, body=None),
        anthropic.APIConnectionError(request=REQUEST),
    ],
    ids=["api-error", "connection-error"],
)
def test_fr03_an_api_error_raises_judge_unavailable(failure: Exception) -> None:
    """FR-03: an error from the service raises JudgeUnavailable with a one-line reason."""
    client = StandInClient(failure)

    with pytest.raises(JudgeUnavailable) as error:
        ClaudeJudge(client, model=MODEL).judge(BATCH, INTERESTS)

    assert str(error.value)
    assert "\n" not in str(error.value)


def test_fr03_a_response_without_parsed_output_raises_judge_unavailable() -> None:
    """FR-03: an answer that is not the structured output is not usable."""
    client = StandInClient(response(None, stop_reason="max_tokens"))

    with pytest.raises(JudgeUnavailable):
        ClaudeJudge(client, model=MODEL).judge(BATCH, INTERESTS)


@pytest.mark.parametrize("key", [None, ""], ids=["absent", "empty"])
def test_inv05_fr03_no_key_means_no_judge(key: str | None) -> None:
    """FR-03, INV-05: without a key there is no judge, so nothing can reach the real service."""
    assert make_judge(key, MODEL) is None
