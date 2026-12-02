"""The refresh timetable: decide whether a run that has started should refresh (SLICE-004)."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

EASTERN = ZoneInfo("America/New_York")
WINDOW_START_HOUR = 6
"""A scheduled run is due from 06:00 Eastern up to, but not including, midnight (INV-01)."""

EVENTS = ("schedule", "workflow_dispatch")


def eastern(now: datetime) -> datetime:
    """Return `now` as America/New_York local time, through daylight saving changes."""
    return now.astimezone(EASTERN)


def is_due(event: str, now: datetime) -> bool:
    """Whether a run started by `event` at `now` refreshes (FR-01, FR-02, INV-01).

    A run the reader starts by hand is always due; a scheduled run only from 06:00 to 24:00 Eastern.
    """
    if event == "workflow_dispatch":
        return True
    if event == "schedule":
        return eastern(now).hour >= WINDOW_START_HOUR
    raise ValueError(f"--event must be one of {', '.join(EVENTS)}, not {event!r}")
