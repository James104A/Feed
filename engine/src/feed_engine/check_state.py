"""The check the save job runs on the working memory the refresh job passed on (SLICE-032).

The passed-on folder must hold exactly one regular file, `items.json`, of at most `MAX_STATE_BYTES`
bytes, that matches the engine state contract. The checks run in that order and the first to fail
decides the refusal. Nothing in the folder is trusted: the listing stops at the second entry, a link is
refused, and the file is never read past the limit (ADR-0006).
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from feed_engine.check_feed import feed_problems

MAX_STATE_BYTES = 5_000_000
STATE_FILE_NAME = "items.json"

NOT_SINGLE_FILE = "The working memory to save must be the single file state/items.json; nothing was saved."
TOO_LARGE = f"The working memory to save is larger than {MAX_STATE_BYTES} bytes; nothing was saved."
CONTRACT_MISMATCH = "The working memory to save does not match its contract; nothing was saved."


@dataclass(frozen=True)
class Refused:
    """The one refusal message for a working memory that must not be saved."""

    message: str


def _single_file(folder: Path) -> Path | None:
    """Return the path of the one regular file `items.json` in `folder`, or None."""
    try:
        with os.scandir(folder) as entries:
            found = []
            for entry in entries:
                found.append(entry)
                if len(found) == 2:
                    return None
            if len(found) != 1:
                return None
            entry = found[0]
            if entry.name != STATE_FILE_NAME or not entry.is_file(follow_symlinks=False):
                return None
            return Path(entry.path)
    except OSError:
        return None


def _read_limited(path: Path) -> bytes | None:
    """Read at most `MAX_STATE_BYTES + 1` bytes of the file, or None when it cannot be opened as a file."""
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        return None
    with os.fdopen(descriptor, "rb") as file:
        return file.read(MAX_STATE_BYTES + 1)


def _matches_contract(content: bytes, schema: dict[str, Any]) -> bool:
    try:
        document = json.loads(content.decode("utf-8"))
        return not feed_problems(document, schema)
    except (ValueError, RecursionError):
        return False


def check_memory(folder: Path, schema: dict[str, Any]) -> bytes | Refused:
    """Return the checked bytes of the working memory in `folder`, or the refusal that applies."""
    path = _single_file(folder)
    content = None if path is None else _read_limited(path)
    if content is None:
        return Refused(NOT_SINGLE_FILE)
    if len(content) > MAX_STATE_BYTES:
        return Refused(TOO_LARGE)
    if not _matches_contract(content, schema):
        return Refused(CONTRACT_MISMATCH)
    return content
