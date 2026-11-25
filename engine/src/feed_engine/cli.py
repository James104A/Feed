"""Command-line entry point: `feed-engine <command>`."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from feed_engine import __version__
from feed_engine.build import write_feed
from feed_engine.config import ConfigError, load_config
from feed_engine.fetch import Fetcher, HttpFetcher, SampleFeedFetcher
from feed_engine.refresh import run_refresh
from feed_engine.text import one_line

EXIT_REFUSED = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="feed-engine", description="Build Feed's feed.json from your sources."
    )
    parser.add_argument("--version", action="version", version=f"feed-engine {__version__}")
    commands = parser.add_subparsers(dest="command")
    refresh = commands.add_parser("refresh", help="read the sources and write the feed file")
    refresh.add_argument("--config", type=Path, default=Path("feeds.yaml"), help="the source list")
    refresh.add_argument("--out", type=Path, default=Path("site/data/feed.json"), help="the feed file")
    refresh.add_argument("--sample-feeds", type=Path, default=None, help="read <DIR>/<source-id>.xml")
    refresh.add_argument("--now", default=None, help="the refresh time, ISO 8601 with an offset")
    return parser


def _parse_now(value: str | None) -> datetime:
    if value is None:
        return datetime.now(UTC)
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as error:
        raise ValueError(f"--now must be an ISO 8601 date-time with an offset, not {value!r}") from error
    if parsed.tzinfo is None:
        raise ValueError(f"--now must include an offset such as +00:00, not {value!r}")
    return parsed.astimezone(UTC)


def _refuse(reason: str) -> int:
    print(one_line(reason), file=sys.stderr)
    return EXIT_REFUSED


def _refresh(args: argparse.Namespace) -> int:
    try:
        now = _parse_now(args.now)
        config = load_config(args.config)
    except (ValueError, ConfigError) as error:
        return _refuse(str(error))
    fetcher: Fetcher = HttpFetcher() if args.sample_feeds is None else SampleFeedFetcher(args.sample_feeds)
    feed = run_refresh(config, fetcher, now)
    try:
        write_feed(feed, args.out)
    except OSError as error:
        return _refuse(f"Cannot write the feed file {args.out}: {error.strerror or error}")
    summary = {
        "path": str(args.out),
        "generated_at": feed["generated_at"],
        "item_count": feed["status"]["item_count"],
        "source_count": feed["status"]["source_count"],
        "sources_failing": [failing["id"] for failing in feed["status"]["sources_failing"]],
    }
    print(json.dumps(summary))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "refresh":
        return _refresh(args)
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
