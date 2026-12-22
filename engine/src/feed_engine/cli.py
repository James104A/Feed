"""Command-line entry point: `feed-engine <command>`."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx

from feed_engine import __version__
from feed_engine.build import write_feed
from feed_engine.check_feed import feed_problems
from feed_engine.check_state import Refused, check_memory
from feed_engine.config import ConfigError, load_config
from feed_engine.config_check import INTERESTS_FILE, config_problems
from feed_engine.fetch import Fetcher, HttpFetcher, PageFetcher, SampleFeedFetcher
from feed_engine.last_good import choose_settings
from feed_engine.link_check import LinkFetcher, check_links, report_markdown
from feed_engine.refresh import Judging, Pictures, run_refresh
from feed_engine.schedule import eastern, is_due
from feed_engine.score import make_judge
from feed_engine.sources.reddit import RedditReader, credentials_from_env
from feed_engine.sources.x import TOKEN_VARIABLE, XReader
from feed_engine.state import LastGoodConfig, load_state, prune, save_state
from feed_engine.text import one_line

EXIT_REFUSED = 2
FALLBACK_NOTE = "Using last good config"
STATE_FILE = Path("state") / "items.json"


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
    due = commands.add_parser("due", help="say whether a run that has started should refresh")
    due.add_argument("--event", required=True, help="what started the run: schedule or workflow_dispatch")
    due.add_argument("--now", default=None, help="the run time, ISO 8601 with an offset")
    due.add_argument("--github-output", type=Path, default=None, help="append due=true or due=false here")
    check = commands.add_parser("check-feed", help="check the feed file against the feed contract")
    check.add_argument("--feed", type=Path, required=True, help="the feed file to check")
    check.add_argument("--schema", type=Path, required=True, help="the feed contract (JSON Schema)")
    state = commands.add_parser("check-state", help="check the working memory the refresh job passed on")
    state.add_argument(
        "--artifact", type=Path, required=True, help="the folder the memory was downloaded into"
    )
    state.add_argument("--schema", type=Path, required=True, help="the engine state contract (JSON Schema)")
    state.add_argument("--out", type=Path, required=True, help="where to copy the memory when it passes")
    config_check = commands.add_parser(
        "check-config", help="check the source list and the interests file and name each problem"
    )
    config_check.add_argument("--config", type=Path, default=Path("feeds.yaml"), help="the source list")
    links = commands.add_parser("check-links", help="try every feed link in the source list and report")
    links.add_argument("--config", type=Path, default=Path("feeds.yaml"), help="the source list")
    links.add_argument("--sample-feeds", type=Path, default=None, help="read <DIR>/<source-id>.xml")
    links.add_argument("--summary", type=Path, default=None, help="append the Markdown report to this file")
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
    state_path = args.config.parent / STATE_FILE
    try:
        now = _parse_now(args.now)
        state = prune(load_state(state_path), now)
        chosen = choose_settings(args.config, state.last_good_config)
    except (ValueError, ConfigError) as error:
        return _refuse(str(error))
    config = chosen.config
    fetcher: Fetcher = HttpFetcher() if args.sample_feeds is None else SampleFeedFetcher(args.sample_feeds)
    judge = (
        None if chosen.interests is None else make_judge(os.environ.get("ANTHROPIC_API_KEY"), config.ai.model)
    )
    judging = Judging(judge=judge, interests=chosen.interests or "", state=state)
    reddit = None if args.sample_feeds is not None else RedditReader(credentials_from_env(os.environ))
    pictures = Pictures(fetcher, state, time.monotonic) if isinstance(fetcher, PageFetcher) else None
    x = None if args.sample_feeds is not None else XReader(os.environ.get(TOKEN_VARIABLE), config, state, now)
    feed = run_refresh(config, fetcher, now, judging=judging, reddit=reddit, pictures=pictures, x=x)
    if chosen.fallback:
        feed["status"]["config_note"] = FALLBACK_NOTE
    try:
        write_feed(feed, args.out)
    except OSError as error:
        return _refuse(f"Cannot write the feed file {args.out}: {error.strerror or error}")
    if chosen.keep is not None:
        state.last_good_config = LastGoodConfig(now, *chosen.keep)
    try:
        save_state(state, state_path)
    except OSError as error:
        reason = f"Cannot write the state file {state_path}: {error.strerror or error}"
        print(one_line(reason), file=sys.stderr)
    summary = {
        "path": str(args.out),
        "generated_at": feed["generated_at"],
        "item_count": feed["status"]["item_count"],
        "source_count": feed["status"]["source_count"],
        "sources_failing": [failing["id"] for failing in feed["status"]["sources_failing"]],
    }
    print(json.dumps(summary))
    return 0


def _append_output(path: Path, line: str) -> None:
    with path.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def _due(args: argparse.Namespace) -> int:
    try:
        now = _parse_now(args.now)
        due = is_due(args.event, now)
        if args.github_output is not None:
            _append_output(args.github_output, f"due={'true' if due else 'false'}")
    except (ValueError, OSError) as error:
        return _refuse(str(error))
    summary = {"due": due, "event": args.event, "eastern_time": eastern(now).isoformat()}
    print(json.dumps(summary))
    return 0


def _read_json(path: Path, what: str) -> Any:
    """Read a JSON file, or raise ValueError with a one-line reason naming `what`."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except OSError as error:
        raise ValueError(f"Cannot read the {what} {path}: {error.strerror or error}") from error
    except ValueError as error:
        raise ValueError(f"The {what} {path} is not JSON: {error}") from error


def _check_feed(args: argparse.Namespace) -> int:
    try:
        feed = _read_json(args.feed, "feed file")
        schema = _read_json(args.schema, "feed contract")
    except ValueError as error:
        return _refuse(str(error))
    problems = feed_problems(feed, schema)
    if problems:
        for problem in problems:
            print(one_line(problem), file=sys.stderr)
        return 1
    print(json.dumps({"path": str(args.feed), "valid": True, "item_count": len(feed["items"])}))
    return 0


def _check_state(args: argparse.Namespace) -> int:
    try:
        schema = _read_json(args.schema, "state contract")
    except ValueError as error:
        return _refuse(str(error))
    checked = check_memory(args.artifact, schema)
    if isinstance(checked, Refused):
        print(one_line(checked.message), file=sys.stderr)
        return 1
    try:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_bytes(checked)
    except OSError as error:
        return _refuse(f"Cannot write the working memory {args.out}: {error.strerror or error}")
    print(json.dumps({"path": str(args.out), "bytes": len(checked)}))
    return 0


def _check_config(args: argparse.Namespace) -> int:
    problems = config_problems(args.config)
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1
    summary = {
        "config": str(args.config),
        "interests": str(args.config.parent / INTERESTS_FILE),
        "source_count": len(load_config(args.config).sources),
        "valid": True,
    }
    print(json.dumps(summary))
    return 0


def _check_links(args: argparse.Namespace) -> int:
    try:
        config = load_config(args.config)
    except (ValueError, ConfigError) as error:
        return _refuse(str(error))
    fetcher: Fetcher = (
        LinkFetcher(httpx.Client()) if args.sample_feeds is None else SampleFeedFetcher(args.sample_feeds)
    )
    report = check_links(config, fetcher)
    if args.summary is not None:
        try:
            with args.summary.open("a", encoding="utf-8") as handle:
                handle.write(report_markdown(report))
        except OSError as error:
            return _refuse(f"Cannot write the summary file {args.summary}: {error.strerror or error}")
    summary = {
        "checked": report.checked,
        "working": list(report.working),
        "failing": [{"id": failure.id, "reason": failure.reason} for failure in report.failing],
        "skipped": list(report.skipped),
    }
    print(json.dumps(summary))
    return 1 if report.failing else 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "refresh":
        return _refresh(args)
    if args.command == "due":
        return _due(args)
    if args.command == "check-feed":
        return _check_feed(args)
    if args.command == "check-state":
        return _check_state(args)
    if args.command == "check-config":
        return _check_config(args)
    if args.command == "check-links":
        return _check_links(args)
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
