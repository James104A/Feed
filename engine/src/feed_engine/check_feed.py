"""Check a feed file against the feed contract before it is published (SLICE-004, ADR-0010)."""

from __future__ import annotations

from typing import Any

from jsonschema import Draft202012Validator, FormatChecker


def _field_path(path: list[Any]) -> str:
    """Render a path into the document as `items[0].url`; the top level is `$`."""
    text = ""
    for part in path:
        text += f"[{part}]" if isinstance(part, int) else f".{part}"
    return text.lstrip(".") or "$"


def feed_problems(feed: object, schema: dict[str, Any]) -> list[str]:
    """Return one line per way `feed` does not match `schema`, the field path first (FR-07)."""
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(
        validator.iter_errors(feed), key=lambda error: [str(part) for part in error.absolute_path]
    )
    return [f"{_field_path(list(error.absolute_path))}: {error.message}" for error in errors]
