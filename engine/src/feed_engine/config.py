"""The reader's source list (`feeds.yaml`), loaded and validated into a frozen `Config`."""

from __future__ import annotations

import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Final, cast
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import yaml
from pydantic import BaseModel, ConfigDict, StrictBool, ValidationError

from feed_engine.text import one_line

# The reason given for YAML nested past Python's recursion limit (PyYAML raises a RecursionError for it).
NESTED_TOO_DEEPLY = "it is nested too deeply to read"

# The most Reddit items one published feed may hold, as a percent of max_items, when none is set (FR-03).
DEFAULT_REDDIT_SHARE: int = 25

# FR-03: the most items one source may put in one feed, as a percent of max_items, when none is set.
DEFAULT_SOURCE_SHARE: int = 15

# The most X posts read in one UTC day when none is set. X charges $0.005 for each post it returns, so 32 a
# day is at most $4.96 in any 31 days (ADR-0014).
DEFAULT_X_POSTS_PER_DAY: Final[int] = 32
# X returns at least 10 posts' worth of results per request when there are that many, so a lower limit
# could never be kept to and nothing would be read.
MIN_X_POSTS_PER_DAY: Final[int] = 10
MAX_X_POSTS_PER_DAY: Final[int] = 200
MAX_X_ACCOUNTS: Final[int] = 20
_X_ACCOUNT: Final[re.Pattern[str]] = re.compile(r"[A-Za-z0-9_]{1,15}")

MAX_RELAY_URL_CHARS: Final[int] = 200
RELAY_URL_PROBLEM: Final[str] = (
    "relay_url must be an https address of at most 200 characters with no ?, # or @"
)


# SLICE-044: at most this many games may be listed, and a game's name at most this many characters.
MAX_GAMES: Final[int] = 10
MAX_GAME_NAME_CHARS: Final[int] = 60

# The day a game card belongs to is read in this zone, from this hour, unless the settings say otherwise.
DEFAULT_TIMEZONE: Final[str] = "America/New_York"
DEFAULT_FIRST_ACTIVE_HOUR: Final[int] = 6
MAX_TIMEZONE_CHARS: Final[int] = 64
_TIMEZONE_CHARACTERS: Final[frozenset[str]] = frozenset(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_+-/"
)


class ConfigError(Exception):
    """The source list cannot be used; the message is a one-line reason."""


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore")


class Source(_Frozen):
    id: str
    url: str
    topic: str
    paywalled: bool = False
    min_score: int | None = None
    prior: float = 0.0
    kind: str = "feed"
    subreddit: str | None = None
    # The X handle an X source (`kind: x`) reads, without the @.
    account: str | None = None
    # INV-02: a Reddit source's own limit; None means no limit of its own.
    max_items: int | None = None
    # The relay address this source is read through; None reads directly.
    relay_url: str | None = None


class Topic(_Frozen):
    id: str
    label: str


class Game(_Frozen):
    """One listed game (SLICE-044 FR-01): its name and its https link."""

    name: str
    link: str


class AiSettings(_Frozen):
    """How items are judged: the model and the most items judged per refresh and per day (ADR-0007)."""

    model: str = "claude-haiku-5-5"
    max_items_per_run: int = 150
    max_items_per_day: int = 600


class Config(_Frozen):
    window_hours: int
    max_items: int
    quality_floor: int = 35
    topics: tuple[Topic, ...]
    sources: tuple[Source, ...]
    ai: AiSettings = AiSettings()
    # FR-02, FR-03: the most Reddit items one feed may hold, as a whole-number percent of max_items.
    reddit_share: int = DEFAULT_REDDIT_SHARE
    # FR-02, FR-03: the most items one source may put in one feed, as a whole-number percent of max_items.
    source_share: int = DEFAULT_SOURCE_SHARE
    # The most X posts read in one UTC day, over all X sources.
    x_posts_per_day: int = DEFAULT_X_POSTS_PER_DAY
    # SLICE-044 FR-01: the games that get a daily card, and the day those cards belong to.
    games: tuple[Game, ...] = ()
    timezone: str = DEFAULT_TIMEZONE
    first_active_hour: int = DEFAULT_FIRST_ACTIVE_HOUR


class _Settings(_Frozen):
    window_hours: object
    max_items: object
    quality_floor: int = 35
    # Read as written and bounded before use (SLICE-044), so pydantic never refuses them first (INV-05).
    timezone: object = None
    active_hours: object = None
    # Read as written and bounded by `setting_range_problems` (FR-04, FR-05).
    reddit_share: object = DEFAULT_REDDIT_SHARE
    # Read as written, bounded by `setting_range_problems`.
    source_share: object = DEFAULT_SOURCE_SHARE
    # Read as written, bounded by `setting_range_problems`.
    x_posts_per_day: object = DEFAULT_X_POSTS_PER_DAY
    # Read as written and bounded by `relay_url_problem` (FR-15, INV-09).
    relay_url: object = None


class _RawSource(_Frozen):
    id: str
    url: str | None = None
    kind: str | None = None
    paywalled: bool = False
    min_score: int | None = None
    prior: float = 0.0
    subreddit: str | None = None
    # Read as written and judged by `x_source_problems`.
    account: object = None
    # Read as written and bounded by `setting_range_problems` (FR-06, FR-07).
    max_items: object = None
    # FR-13: only YAML true or false.
    relay: StrictBool = False


class _RawTopic(_Frozen):
    id: str
    label: str
    sources: tuple[_RawSource, ...] = ()


class _RawConfig(_Frozen):
    settings: _Settings
    topics: tuple[_RawTopic, ...]
    ai: AiSettings = AiSettings()
    # Read as written and bounded by `game_problems` (SLICE-044 FR-08, FR-09, INV-05).
    games: object = None


def _written(value: object) -> str:
    """Show a setting as YAML wrote it: `true` and `false` for booleans, the text itself for text."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _whole_number(name: str, value: object, highest: int, lowest: int = 1) -> int | str:
    """Return `value` when it is a whole number from `lowest` to `highest`, else the reason it is refused."""
    if isinstance(value, int) and not isinstance(value, bool) and lowest <= value <= highest:
        return value
    return f"{name} must be a whole number from {lowest} to {highest}, not {_written(value)}"


Problem = tuple[tuple[str | int, ...], str]

# The lowest and highest value of each whole-number setting that `setting_range_problems` judges.
_SETTING_RANGES = {
    "source_share": (1, 100),
    "reddit_share": (0, 100),
    "x_posts_per_day": (MIN_X_POSTS_PER_DAY, MAX_X_POSTS_PER_DAY),
}


def _written_sources(topics: object) -> Iterator[tuple[tuple[str | int, ...], dict[Any, Any]]]:
    """Each source in the parsed `topics` that is a mapping, in file order, with its location."""
    for topic_index, topic in enumerate(topics if isinstance(topics, list) else []):
        sources = topic.get("sources") if isinstance(topic, dict) else None
        for source_index, source in enumerate(sources if isinstance(sources, list) else []):
            if isinstance(source, dict):
                yield ("topics", topic_index, "sources", source_index), source


def _source_max_items_problems(topics: object) -> list[Problem]:
    """FR-07: each source whose own max_items is set and is not a whole number from 1 to 60."""
    found: list[Problem] = []
    for where, source in _written_sources(topics):
        if "max_items" not in source:
            continue
        name = f"source {_written(source.get('id'))} max_items"
        checked = _whole_number(name, source["max_items"], 60)
        if isinstance(checked, str):
            found.append(((*where, "max_items"), checked))
    return found


def x_source_problems(data: object) -> list[Problem]:
    """Each problem with an X source (`kind: x`) in the parsed source list, in file order, as (location,
    reason): an account that is not an X handle, relay: true, and each X source after the first
    MAX_X_ACCOUNTS."""
    found: list[Problem] = []
    count = 0
    for where, source in _written_sources(data.get("topics") if isinstance(data, dict) else None):
        if source.get("kind") != "x":
            continue
        name = f"source {_written(source.get('id'))}"
        count += 1
        if count > MAX_X_ACCOUNTS:
            found.append((where, f"{name} is one X source too many: at most {MAX_X_ACCOUNTS} can be read"))
            break
        account = source.get("account")
        if not isinstance(account, str) or _X_ACCOUNT.fullmatch(account) is None:
            reason = "account must be an X handle without the @: 1 to 15 letters, digits or _"
            found.append(((*where, "account"), f"{name} {reason}"))
        if source.get("relay") is True:
            found.append(((*where, "relay"), f"{name} is an X source and cannot be read through the relay"))
    return found


def setting_range_problems(data: object) -> list[Problem]:
    """FR-04 to FR-08, INV-03: each out-of-range setting of `_SETTING_RANGES` or source max_items (1 to 60,
    any kind of source) in the parsed source list, in file order, as (location, reason). Locations:
    ("settings", name), ("topics", t, "sources", s, "max_items"). A missing setting is not a problem; an
    empty or null one is."""
    found: list[Problem] = []
    if not isinstance(data, dict):
        return found
    for key, value in data.items():  # A parsed mapping keeps the file's key order.
        if key == "settings" and isinstance(value, dict):
            for name, written in value.items():  # The settings keep the file's key order too.
                if name in _SETTING_RANGES:
                    # Bound first: a huge number is only compared, never computed on.
                    lowest, highest = _SETTING_RANGES[name]
                    checked = _whole_number(name, written, highest, lowest=lowest)
                    if isinstance(checked, str):
                        found.append((("settings", name), checked))
        elif key == "topics":
            found.extend(_source_max_items_problems(value))
    return found


def relay_url_problem(value: object) -> str | None:
    """RELAY_URL_PROBLEM when `value` is not text, is longer than MAX_RELAY_URL_CHARS (judged first), does not
    start with "https://", or holds "?", "#" or "@"; else None (FR-15, INV-09)."""
    if not isinstance(value, str) or len(value) > MAX_RELAY_URL_CHARS:
        return RELAY_URL_PROBLEM
    if not value.startswith("https://") or any(mark in value for mark in "?#@"):
        return RELAY_URL_PROBLEM
    return None


def relay_setting_problems(data: object) -> list[Problem]:
    """FR-14, FR-15, FR-16: each relay problem in the parsed source list, in file order, as (location,
    reason). Locations: ("settings", "relay_url") for RELAY_URL_PROBLEM; ("topics", t, "sources", s,
    "relay") for "source <id> has relay: true but settings.relay_url is not set" and
    "source <id> is a Reddit source and cannot be read through the relay". Only a relay value that is the
    boolean True counts as relay: true."""
    found: list[Problem] = []
    if not isinstance(data, dict):
        return found
    settings = data.get("settings")
    relay_url_set = isinstance(settings, dict) and "relay_url" in settings
    if relay_url_set:
        problem = relay_url_problem(cast("dict[str, object]", settings)["relay_url"])
        if problem is not None:
            found.append((("settings", "relay_url"), problem))
    for source_at, source in _written_sources(data.get("topics")):
        if source.get("relay") is not True or source.get("kind") == "x":
            continue  # `x_source_problems` refuses relay: true on an X source.
        name = _written(source.get("id"))
        where = (*source_at, "relay")
        if source.get("kind") == "reddit":
            reason = f"source {name} is a Reddit source and cannot be read through the relay"
            found.append((where, reason))
        elif not relay_url_set:
            found.append((where, f"source {name} has relay: true but settings.relay_url is not set"))
    return found


def game_problems(data: object) -> list[Problem]:
    """FR-08, FR-09, INV-03: each games problem in the parsed source list, in file order, as
    (location, reason). A missing or null `games` key is not a problem (FR-11).
    Locations: ("games",) for the list itself, ("games", i, "name"), ("games", i, "link"), i counted from 0.
    Reasons: "games must list at most 10 games, not N" (N the count; then no game is judged),
    "game K name must be text of 1 to 60 characters", "game K link must start with https://"
    (K the game's place, counted from 1), and "games must be a list of games, each with a name and a link"
    for a games value that is not a list."""
    games = data.get("games") if isinstance(data, dict) else None
    if games is None or games == [] or games == {}:
        return []
    if not isinstance(games, list):
        return [(("games",), "games must be a list of games, each with a name and a link")]
    if len(games) > MAX_GAMES:
        # Bound first: a very long list costs one length check, and no game is judged.
        return [(("games",), f"games must list at most {MAX_GAMES} games, not {len(games)}")]
    found: list[Problem] = []
    for index, game in enumerate(games):
        number = index + 1
        mapping = game if isinstance(game, dict) else {}
        if not _game_name_ok(mapping.get("name")):
            reason = f"game {number} name must be text of 1 to {MAX_GAME_NAME_CHARS} characters"
            found.append((("games", index, "name"), reason))
        link = mapping.get("link")
        if not (isinstance(link, str) and link.startswith("https://")):
            found.append((("games", index, "link"), f"game {number} link must start with https://"))
    return found


def _game_name_ok(name: object) -> bool:
    """A game's name is text of 1 to MAX_GAME_NAME_CHARS characters, not blank after trimming spaces."""
    return isinstance(name, str) and len(name) <= MAX_GAME_NAME_CHARS and bool(name.strip())


def _reader_timezone(value: object) -> str:
    """The timezone setting when it is short zone-name text naming a known zone, else DEFAULT_TIMEZONE."""
    if not isinstance(value, str) or not 0 < len(value) <= MAX_TIMEZONE_CHARS:
        return DEFAULT_TIMEZONE
    if not all(character in _TIMEZONE_CHARACTERS for character in value):
        return DEFAULT_TIMEZONE
    try:
        ZoneInfo(value)
    except (ZoneInfoNotFoundError, ValueError, OSError):
        return DEFAULT_TIMEZONE
    return value


def _first_active_hour(value: object) -> int:
    """The first of active_hours when it is a whole number from 0 to 23, else DEFAULT_FIRST_ACTIVE_HOUR."""
    first = value[0] if isinstance(value, list) and value else None
    if isinstance(first, int) and not isinstance(first, bool) and 0 <= first <= 23:
        return first
    return DEFAULT_FIRST_ACTIVE_HOUR


def _read_yaml(path: Path) -> object:
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except OSError as error:
        reason = f"Cannot read the source list {path}: {error.strerror or error}"
        raise ConfigError(one_line(reason)) from error
    except (yaml.YAMLError, ValueError) as error:
        raise ConfigError(one_line(f"The source list {path} is not valid YAML: {error}")) from error
    except RecursionError as error:
        reason = f"The source list {path} is not valid YAML: {NESTED_TOO_DEEPLY}"
        raise ConfigError(one_line(reason)) from error


def load_config(path: Path) -> Config:
    """Load the source list at `path`, or raise `ConfigError` with a one-line reason."""
    data = _read_yaml(path)
    try:
        raw = _RawConfig.model_validate(data)
    except ValidationError as error:
        details = "; ".join(
            f"{'.'.join(str(part) for part in item['loc'])}: {item['msg']}" for item in error.errors()
        )
        raise ConfigError(one_line(f"The source list {path} is not usable: {details}")) from error

    window_hours = _whole_number("window_hours", raw.settings.window_hours, 168)
    max_items = _whole_number("max_items", raw.settings.max_items, 60)
    if isinstance(window_hours, str) or isinstance(max_items, str):
        problems = [found for found in (window_hours, max_items) if isinstance(found, str)]
        raise ConfigError(one_line(f"The source list {path} is not usable: {'; '.join(problems)}"))
    # INV-03, INV-04: source and Reddit settings are judged only once window_hours and max_items pass.
    range_problems = [reason for _, reason in setting_range_problems(data)]
    if range_problems:
        raise ConfigError(one_line(f"The source list {path} is not usable: {'; '.join(range_problems)}"))

    # FR-14 to FR-16, INV-09: a relay address the refresh will not use refuses the whole source list.
    relay_problems = [reason for _, reason in relay_setting_problems(data)]
    if relay_problems:
        raise ConfigError(one_line(f"The source list {path} is not usable: {'; '.join(relay_problems)}"))
    # SLICE-044 FR-08, FR-09, INV-03: a games list out of range refuses the whole source list, after the
    # shipped checks above so their reasons stay exactly as shipped (INV-05).
    games_problems = [reason for _, reason in game_problems(data)]
    if games_problems:
        raise ConfigError(one_line(f"The source list {path} is not usable: {'; '.join(games_problems)}"))
    x_problems = [reason for _, reason in x_source_problems(data)]
    if x_problems:
        raise ConfigError(one_line(f"The source list {path} is not usable: {'; '.join(x_problems)}"))
    relay_url = raw.settings.relay_url if isinstance(raw.settings.relay_url, str) else None
    sources: list[Source] = []
    for topic in raw.topics:
        for source in topic.sources:
            if source.kind == "reddit" and not source.subreddit:
                continue
            url = source.url
            if source.kind == "reddit":
                url = f"https://old.reddit.com/r/{source.subreddit}/"
            # Judged above: an X source's account is a handle.
            account = cast("str", source.account) if source.kind == "x" else None
            if account is not None:
                url = f"https://x.com/{account}"
            if url is None:
                raise ConfigError(f"Source {source.id} in the source list {path} has no url")
            sources.append(
                Source(
                    id=source.id,
                    url=url,
                    topic=topic.id,
                    paywalled=source.paywalled,
                    min_score=source.min_score,
                    prior=source.prior,
                    kind=source.kind or "feed",
                    subreddit=source.subreddit,
                    account=account,
                    # FR-04, INV-02: bounded above; each source's own limit, whatever its kind.
                    max_items=cast("int | None", source.max_items),
                    # FR-01, FR-02: only a source marked relay: true is read through the relay's address.
                    relay_url=relay_url if source.relay else None,
                )
            )
    if not sources:
        raise ConfigError(f"The source list {path} names no sources to read")
    return Config(
        window_hours=window_hours,
        max_items=max_items,
        quality_floor=raw.settings.quality_floor,
        topics=tuple(Topic(id=topic.id, label=topic.label) for topic in raw.topics),
        sources=tuple(sources),
        ai=raw.ai,
        # FR-02, FR-03: bounded above; a missing reddit_share keeps DEFAULT_REDDIT_SHARE.
        reddit_share=cast(int, raw.settings.reddit_share),
        # FR-02, FR-03: bounded above; a missing source_share keeps DEFAULT_SOURCE_SHARE.
        source_share=cast(int, raw.settings.source_share),
        # Bounded above; a missing x_posts_per_day keeps DEFAULT_X_POSTS_PER_DAY.
        x_posts_per_day=cast(int, raw.settings.x_posts_per_day),
        # SLICE-044: judged above; the reader's day falls back to the shipped zone and hour.
        games=tuple(_read_games(raw.games)),
        timezone=_reader_timezone(raw.settings.timezone),
        first_active_hour=_first_active_hour(raw.settings.active_hours),
    )


def _read_games(value: object) -> list[Game]:
    """The games of a games list that `game_problems` found nothing wrong with."""
    if not isinstance(value, list):
        return []
    return [
        Game(name=cast("str", game["name"]).strip(), link=cast("str", game["link"]))
        for game in value
        if isinstance(game, dict)
    ]
