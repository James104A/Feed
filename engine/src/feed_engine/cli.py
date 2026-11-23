"""Command-line entry point: `feed-engine <command>`."""

from __future__ import annotations

import argparse
import sys

from feed_engine import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="feed-engine", description="Build Feed's feed.json from your sources."
    )
    parser.add_argument("--version", action="version", version=f"feed-engine {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    parser.parse_args(argv)
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
