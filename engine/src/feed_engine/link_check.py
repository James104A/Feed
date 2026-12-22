"""The live check of every feed link in the source list (SLICE-014, FR-04).

A link works when it gives a readable RSS or Atom feed through the refresh's own reader, within the
refresh's 5 MB cap and 15 seconds for the whole answer. Reddit and X sources have no feed link (they are
read through an API, ADR-0008 and ADR-0014), so they are listed as skipped. Everything a server sends back is
untrusted (ADR-0006): reasons are put on one line, cut, and escaped before they go into the Markdown report.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass

import httpx

from feed_engine.config import Config, Source
from feed_engine.fetch import TIMEOUT_SECONDS, Fetcher, FetchError, read_source_feed
from feed_engine.normalize import SourceUnreadable, normalize_source
from feed_engine.text import one_line

MAX_LINKS = 200
MAX_REASON_CHARS = 300
NOT_CHECKED = f"Not checked: only the first {MAX_LINKS} links are checked"
_MARKDOWN_SPECIAL = "\\`*_[]<>|"


@dataclass(frozen=True)
class LinkFailure:
    """A source whose link did not give a readable feed, with a one-line reason."""

    id: str
    reason: str


@dataclass(frozen=True)
class LinkReport:
    """The ids of the working links, the failing links with their reasons and the skipped sources, which are
    read through an API; `skipped_x` holds those of `skipped` that are X sources."""

    working: tuple[str, ...]
    failing: tuple[LinkFailure, ...]
    skipped: tuple[str, ...]
    skipped_x: tuple[str, ...] = ()

    @property
    def checked(self) -> int:
        return len(self.working) + len(self.failing)


class LinkFetcher:
    """Fetches a source's link, giving the whole answer at most 15 seconds on `clock`."""

    def __init__(self, client: httpx.Client, clock: Callable[[], float] = time.monotonic) -> None:
        self._client = client
        self._clock = clock

    def fetch(self, source: Source) -> bytes:
        return read_source_feed(self._client, source, total_seconds=TIMEOUT_SECONDS, clock=self._clock)


def _reason(text: str) -> str:
    return one_line(text)[:MAX_REASON_CHARS]


def check_links(config: Config, fetcher: Fetcher) -> LinkReport:
    """Fetch each feed link once, in source-list order, up to `MAX_LINKS`, and report which work."""
    working: list[str] = []
    failing: list[LinkFailure] = []
    skipped: list[str] = []
    for source in config.sources:
        if source.kind in ("reddit", "x"):
            skipped.append(source.id)
        elif len(working) + len(failing) >= MAX_LINKS:
            failing.append(LinkFailure(source.id, NOT_CHECKED))
        else:
            try:
                normalize_source(source, fetcher.fetch(source))
            except (FetchError, SourceUnreadable) as error:
                failing.append(LinkFailure(source.id, _reason(str(error))))
            else:
                working.append(source.id)
    skipped_x = tuple(source.id for source in config.sources if source.kind == "x")
    return LinkReport(tuple(working), tuple(failing), tuple(skipped), skipped_x)


def _escaped(text: str) -> str:
    return "".join(f"\\{char}" if char in _MARKDOWN_SPECIAL else char for char in one_line(text))


def report_markdown(report: LinkReport) -> str:
    """The Markdown report of `report`, as `contracts/cli/feed-engine-check-links.schema.json` `x-report`."""
    parts = [
        "## Feed link check",
        f"{len(report.working)} working, {len(report.failing)} failing, of {report.checked} links",
    ]
    skipped_reddit = len(report.skipped) - len(report.skipped_x)
    if skipped_reddit:
        parts.append(f"{skipped_reddit} Reddit sources not checked (read through Reddit's API)")
    if report.skipped_x:
        parts.append(f"{len(report.skipped_x)} X sources not checked (read through X's API)")
    if report.failing:
        rows = [f"| {_escaped(failure.id)} | {_escaped(failure.reason)} |" for failure in report.failing]
        parts.append("### Failing")
        parts.append("\n".join(["| Source | Reason |", "|---|---|", *rows]))
    if report.working:
        parts.append("### Working")
        parts.append("\n".join(f"- {_escaped(name)}" for name in report.working))
    return "\n\n".join(parts) + "\n"
