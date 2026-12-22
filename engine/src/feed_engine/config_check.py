"""Check the reader's settings and name each problem in plain English (SLICE-014, FR-01, FR-02).

The settings are the source list (`feeds.yaml`) and the interests file (`interests.md` beside it). The
check judges them exactly as the refresh does: it calls the refresh's own loader and reader, so it never
passes settings the refresh treats as broken. The lines are those of
`contracts/cli/feed-engine-check-config.schema.json`.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import ValidationError

from feed_engine.config import (
    NESTED_TOO_DEEPLY,
    ConfigError,
    _RawConfig,
    _whole_number,
    game_problems,
    load_config,
    relay_setting_problems,
    setting_range_problems,
    x_source_problems,
)
from feed_engine.relay_list import RELAY_FEEDS_FILE, relay_list_problems
from feed_engine.state import MAX_SETTINGS_BYTES
from feed_engine.text import one_line

INTERESTS_FILE = "interests.md"
MAX_PROBLEM_LINES = 20
MAX_LINE_CHARS = 300

# The plain words for what pydantic calls a wrong kind of value.
_KINDS = {
    "string_type": "text",
    "bool_parsing": "true or false",
    "bool_type": "true or false",
    "int_type": "a whole number",
    "int_parsing": "a whole number",
    "float_type": "a number",
    "float_parsing": "a number",
    "tuple_type": "a list",
    "list_type": "a list",
    "model_type": "a mapping",
    "dict_type": "a mapping",
}


@dataclass(frozen=True)
class Unusable:
    """Why a settings file cannot be used: `kind` is missing, blank, unreadable or too-large."""

    kind: Literal["missing", "blank", "unreadable", "too-large"]
    reason: str = ""


def read_settings_text(path: Path) -> str | Unusable:
    """Read the settings file at `path` as UTF-8, at most `MAX_SETTINGS_BYTES` + 1 bytes of it."""
    try:
        with path.open("rb") as handle:
            data = handle.read(MAX_SETTINGS_BYTES + 1)
    except FileNotFoundError as error:
        return Unusable("missing", error.strerror or "No such file or directory")
    except OSError as error:
        return Unusable("unreadable", error.strerror or str(error))
    if len(data) > MAX_SETTINGS_BYTES:
        return Unusable("too-large")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return Unusable("unreadable", "it is not valid UTF-8")


def read_interests(path: Path) -> str | Unusable:
    """Return the interests text, or why the file is unusable (the reader the refresh and the check share)."""
    text = read_settings_text(path)
    if isinstance(text, str) and not text.strip():
        return Unusable("blank")
    return text


def _interests_problems(path: Path) -> list[str]:
    result = read_interests(path)
    if isinstance(result, str):
        return []
    if result.kind == "missing":
        return [f"{path}: the interests file is missing"]
    if result.kind == "blank":
        return [f"{path}: the interests file is blank"]
    if result.kind == "too-large":
        return [f"{path}: the interests file is larger than {MAX_SETTINGS_BYTES} bytes"]
    return [f"{path}: the interests file cannot be read ({result.reason})"]


def _line(node: yaml.Node | None, parts: tuple[str | int, ...]) -> int:
    """The 1-based line of the node at `parts` below `node`, or of the deepest node that exists."""
    if node is None:
        return 1
    for part in parts:
        found: yaml.Node | None = None
        if isinstance(node, yaml.MappingNode):
            found = next((value for key, value in node.value if getattr(key, "value", None) == part), None)
        elif isinstance(node, yaml.SequenceNode) and isinstance(part, int) and 0 <= part < len(node.value):
            found = node.value[part]
        if found is None:
            break
        node = found
    return int(node.start_mark.line) + 1


def _games_line(node: yaml.Node | None, where: tuple[str | int, ...]) -> int:
    """The line of a games problem; a problem with the list itself is at the line of its `games:` key, not
    at the first game below it."""
    if where == ("games",) and isinstance(node, yaml.MappingNode):
        key = next((key for key, _ in node.value if getattr(key, "value", None) == "games"), None)
        if key is not None:
            return int(key.start_mark.line) + 1
    return _line(node, where)


def _field(loc: tuple[str | int, ...]) -> str:
    name = "".join(f"[{part}]" if isinstance(part, int) else f".{part}" for part in loc)
    return name.removeprefix(".") or "the source list"


def _problem_text(error_type: str, field: str, message: str) -> str:
    if error_type == "missing":
        return f"{field} is missing"
    if error_type in _KINDS:
        return f"{field} must be {_KINDS[error_type]}"
    return f"{field}: {message}"


def _located(node: yaml.Node | None, data: Any) -> list[tuple[int, str]]:
    """The problems in the parsed source list that have a line: (line, text) pairs."""
    found: list[tuple[int, str]] = []
    settings = data.get("settings") if isinstance(data, dict) else None
    if isinstance(settings, dict):
        for name, highest in (("window_hours", 168), ("max_items", 60)):
            if name in settings:
                checked = _whole_number(name, settings[name], highest)
                if isinstance(checked, str):
                    found.append((_line(node, ("settings", name)), checked))
    # FR-07, FR-08: each out-of-range source or Reddit setting at its line, judged by the refresh's own rule.
    found.extend((_line(node, where), reason) for where, reason in setting_range_problems(data))
    # FR-14 to FR-16: each relay problem at its line, judged by the refresh's own rule.
    found.extend((_line(node, where), reason) for where, reason in relay_setting_problems(data))
    # SLICE-044 FR-09, FR-10: each games problem at its line, judged by the refresh's own rule.
    found.extend((_games_line(node, where), reason) for where, reason in game_problems(data))
    # Each X source problem at its line, judged by the refresh's own rule.
    found.extend((_line(node, where), reason) for where, reason in x_source_problems(data))
    try:
        _RawConfig.model_validate(data)
    except ValidationError as error:
        for item in error.errors():
            if item["type"] == "none_required":
                continue
            loc = tuple(item["loc"])
            found.append((_line(node, loc), _problem_text(item["type"], _field(loc), item["msg"])))
    topics = data.get("topics") if isinstance(data, dict) else None
    for topic_index, topic in enumerate(topics if isinstance(topics, list) else []):
        sources = topic.get("sources") if isinstance(topic, dict) else None
        for source_index, source in enumerate(sources if isinstance(sources, list) else []):
            if not isinstance(source, dict) or source.get("kind") in ("reddit", "x"):
                continue
            if source.get("url") is None and isinstance(source.get("id"), str):
                where = ("topics", topic_index, "sources", source_index)
                found.append((_line(node, where), f"source {source['id']} is missing its link (url)"))
    return sorted(found, key=lambda problem: problem[0])


def _names_no_sources(data: Any) -> bool:
    topics = data.get("topics") if isinstance(data, dict) else None
    for topic in topics if isinstance(topics, list) else []:
        for source in topic.get("sources") or [] if isinstance(topic, dict) else []:
            if isinstance(source, dict) and (source.get("kind") != "reddit" or source.get("subreddit")):
                return False
    return True


def _source_list_problems(path: Path) -> list[str]:
    text = read_settings_text(path)
    if isinstance(text, Unusable):
        if text.kind == "too-large":
            return [f"{path}: the source list is larger than {MAX_SETTINGS_BYTES} bytes"]
        return [f"{path}: the source list cannot be read ({text.reason})"]
    loader = yaml.SafeLoader(text)
    try:
        node = loader.get_single_node()
        data = None if node is None else loader.construct_document(node)
    except (yaml.YAMLError, ValueError, RecursionError) as error:
        # PyYAML raises a plain ValueError for an impossible date or an integer past Python's digit limit,
        # and a RecursionError for nesting past the recursion limit; none of them is a YAMLError.
        mark = getattr(error, "problem_mark", None)
        line = 1 if mark is None else int(mark.line) + 1
        problem = NESTED_TOO_DEEPLY if isinstance(error, RecursionError) else getattr(error, "problem", None)
        return [f"{path} line {line}: this is not valid YAML ({problem or error})"]
    finally:
        loader.dispose()
    problems = [f"{path} line {line}: {message}" for line, message in _located(node, data)]
    if not problems and _names_no_sources(data):
        return [f"{path}: the source list names no sources to read"]
    if not problems:
        try:
            load_config(path)
        except ConfigError as error:
            problems.append(f"{path}: {error}")
    return problems


def _relay_list_check(config_path: Path) -> list[str]:
    """FR-17, FR-18: the relay's list problems for a valid source list, when the project's list is there."""
    relay_feeds = config_path.parent / RELAY_FEEDS_FILE
    if not relay_feeds.is_file():
        return []
    try:
        return relay_list_problems(config_path, relay_feeds)
    except (OSError, ValueError, KeyError, TypeError):
        return [f"{RELAY_FEEDS_FILE}: the relay's list of allowed feeds cannot be read"]


def config_problems(config_path: Path) -> list[str]:
    """Every problem in the source list at `config_path` and the interests file beside it, one line each.

    Source list problems come first, in file order (then the relay's list problems, when the project's
    relay list is beside the source list), then interests problems. At most 20 lines are
    returned, then a count of the rest; each line is on one line and at most 300 characters.
    """
    source_problems = _source_list_problems(config_path)
    problems = (
        source_problems
        + ([] if source_problems else _relay_list_check(config_path))
        + _interests_problems(config_path.parent / INTERESTS_FILE)
    )
    lines = [one_line(problem)[:MAX_LINE_CHARS] for problem in problems[:MAX_PROBLEM_LINES]]
    if len(problems) > MAX_PROBLEM_LINES:
        lines.append(f"... and {len(problems) - MAX_PROBLEM_LINES} more problems")
    return lines
