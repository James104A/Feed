"""SLICE-039: the relay's contract says what the relay sends.

Reads `contracts/relay/feed-relay.openapi.yaml` and `web/src/relay/relay.ts` as the project holds them and
compares the relay's own failure answers (FR-05, FR-07, FR-08, FR-10, INV-05); nothing reaches a network.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = PROJECT_ROOT / "contracts" / "relay" / "feed-relay.openapi.yaml"
RELAY_SOURCE = PROJECT_ROOT / "web" / "src" / "relay" / "relay.ts"
REFUSAL = "This feed is not on the relay's list."
FAILURE_LINE = re.compile(r'^\s*"?([a-z-]+)"?: \{ status: (\d+), text: (?:"([^"]*)"|RELAY_REFUSAL) \},?$')


def _contract() -> dict[str, Any]:
    document = yaml.safe_load(CONTRACT.read_text(encoding="utf-8"))
    assert isinstance(document, dict)
    return document


def _relay_failures() -> dict[str, tuple[int, str]]:
    """The relay's FAILURES table: kind -> (status, fixed text)."""
    failures: dict[str, tuple[int, str]] = {}
    for line in RELAY_SOURCE.read_text(encoding="utf-8").splitlines():
        found = FAILURE_LINE.match(line)
        if found:
            kind, status, text = found.groups()
            failures[kind] = (int(status), text if text is not None else REFUSAL)
    return failures


def _body_schema(response: dict[str, Any]) -> dict[str, Any]:
    schema = response["content"]["text/plain"]["schema"]
    assert isinstance(schema, dict)
    return schema


def test_the_contract_failure_bodies_equal_the_sentences_the_relay_sends() -> None:
    """FR-05, FR-07, FR-08, FR-10, INV-05: a relay failure's body is the relay's own fixed sentence, so
    the contract gives each body exactly as `relay.ts` sends it, never an empty one."""
    failures = _relay_failures()
    assert set(failures) == {"not-allowed", "too-large", "too-slow", "unreachable", "failed"}
    responses = _contract()["components"]["responses"]

    assert _body_schema(responses["NotAllowed"])["const"] == failures["not-allowed"][1]
    assert _body_schema(responses["TooSlow"])["const"] == failures["too-slow"][1]
    relay_failed = _body_schema(responses["RelayFailed"])
    assert "maxLength" not in relay_failed
    assert set(relay_failed["enum"]) == {failures[kind][1] for kind in ("too-large", "unreachable", "failed")}


def test_the_contract_failure_statuses_equal_the_statuses_the_relay_sends() -> None:
    """FR-07, FR-08, FR-10: 403 for a refusal, 502 for too-large, unreachable and failed, 504 for too-slow."""
    failures = _relay_failures()
    statuses = {status for status, _ in failures.values()}
    listed = {int(code) for code in _contract()["paths"]["/api/relay"]["get"]["responses"] if code.isdigit()}

    assert statuses == {403, 502, 504}
    assert listed == statuses


def test_the_contract_says_a_hosts_own_403_502_or_504_carries_no_failure_header() -> None:
    """FR-04, FR-11, INV-12: a feed host's own answer with one of the relay's failure statuses passes back
    with that status and without X-Feed-Relay-Failure, and the contract says so on each of the three."""
    responses = _contract()["paths"]["/api/relay"]["get"]["responses"]

    for code in ("403", "502", "504"):
        description = responses[code]["description"]
        assert "own answer" in description, code
        assert "carries no X-Feed-Relay-Failure header" in description, code
