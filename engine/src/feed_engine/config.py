"""The reader's source list (`feeds.yaml`), loaded and validated into a frozen `Config`."""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, ValidationError


class ConfigError(Exception):
    """The source list cannot be used; the message is a one-line reason."""


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore")


class Source(_Frozen):
    id: str
    url: str
    topic: str
    paywalled: bool = False


class Topic(_Frozen):
    id: str
    label: str


class Config(_Frozen):
    window_hours: int
    max_items: int
    topics: tuple[Topic, ...]
    sources: tuple[Source, ...]


class _Settings(_Frozen):
    window_hours: int
    max_items: int


class _RawSource(_Frozen):
    id: str
    url: str | None = None
    kind: str | None = None
    paywalled: bool = False


class _RawTopic(_Frozen):
    id: str
    label: str
    sources: tuple[_RawSource, ...] = ()


class _RawConfig(_Frozen):
    settings: _Settings
    topics: tuple[_RawTopic, ...]


def _one_line(text: str) -> str:
    return " ".join(text.split())


def _read_yaml(path: Path) -> object:
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except OSError as error:
        reason = f"Cannot read the source list {path}: {error.strerror or error}"
        raise ConfigError(_one_line(reason)) from error
    except yaml.YAMLError as error:
        raise ConfigError(_one_line(f"The source list {path} is not valid YAML: {error}")) from error


def load_config(path: Path) -> Config:
    """Load the source list at `path`, or raise `ConfigError` with a one-line reason."""
    try:
        raw = _RawConfig.model_validate(_read_yaml(path))
    except ValidationError as error:
        details = "; ".join(
            f"{'.'.join(str(part) for part in item['loc'])}: {item['msg']}" for item in error.errors()
        )
        raise ConfigError(_one_line(f"The source list {path} is not usable: {details}")) from error

    sources: list[Source] = []
    for topic in raw.topics:
        for source in topic.sources:
            if source.kind == "reddit":
                continue
            if source.url is None:
                raise ConfigError(f"Source {source.id} in the source list {path} has no url")
            sources.append(Source(id=source.id, url=source.url, topic=topic.id, paywalled=source.paywalled))
    if not sources:
        raise ConfigError(f"The source list {path} names no sources to read")
    return Config(
        window_hours=raw.settings.window_hours,
        max_items=raw.settings.max_items,
        topics=tuple(Topic(id=topic.id, label=topic.label) for topic in raw.topics),
        sources=tuple(sources),
    )
