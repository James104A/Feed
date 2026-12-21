"""Shared test scaffolding of SLICE-045 (one source's posts do not bunch together)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any


def assert_spread(items: Sequence[Mapping[str, Any]]) -> None:
    """INV-01: over a published `feed["items"]` list, whenever two neighbours share a source, every
    item from the lower one down has that source too (only one source was left to place)."""
    sources = [str(item["source"]["id"]) for item in items]
    for place in range(1, len(sources)):
        if sources[place] == sources[place - 1]:
            rest = set(sources[place:])
            assert rest == {sources[place]}, (
                f"items {place - 1} and {place} share source {sources[place]!r} "
                f"while other sources are still to come: {sorted(rest - {sources[place]})}"
            )
