"""The timetable: the cron in `refresh.yml` covers 6am to midnight Eastern (SLICE-004: FR-01, INV-01).

GitHub cron is UTC only, so the cron is wider than the window in one season or the other and the guard
(`is_due`) trims it. This test walks every 30-minute UTC slot of four days, two of them daylight saving
change days, and checks the cron and the guard together.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from feed_engine.schedule import is_due
from refresh_workflow import load_workflow, triggers

EASTERN = ZoneInfo("America/New_York")
DAYS = [(2026, 7, 15), (2026, 1, 15), (2026, 3, 8), (2026, 11, 1)]
FIELD_RANGES = [(0, 59), (0, 23), (1, 31), (1, 12), (0, 6)]


def field_matches(field: str, value: int, low: int) -> bool:
    """One cron field against one value: the forms `*`, `*/n`, `a-b`, `n` and comma lists of them."""
    for part in field.split(","):
        if part == "*":
            return True
        if part.startswith("*/"):
            if (value - low) % int(part[2:]) == 0:
                return True
        elif "-" in part:
            first, last = part.split("-")
            if int(first) <= value <= int(last):
                return True
        elif int(part) == value:
            return True
    return False


def cron_matches(cron: str, moment: datetime) -> bool:
    """Whether the five-field `cron` (UTC) fires at `moment`; day of week is 0 for Sunday."""
    fields = cron.split()
    assert len(fields) == 5, cron
    utc = moment.astimezone(UTC)
    values = [utc.minute, utc.hour, utc.day, utc.month, (utc.weekday() + 1) % 7]
    return all(
        field_matches(field, value, low)
        for field, value, (low, _high) in zip(fields, values, FIELD_RANGES, strict=True)
    )


def slots(year: int, month: int, day: int) -> list[datetime]:
    start = datetime(year, month, day, tzinfo=UTC)
    return [start + timedelta(minutes=30 * index) for index in range(48)]


def refresh_cron() -> str:
    entries = triggers(load_workflow("refresh.yml"))["schedule"]
    assert len(entries) == 1
    cron = entries[0]["cron"]
    assert isinstance(cron, str)
    return cron


def test_the_matcher_tells_the_window_hours_apart() -> None:
    """FR-01: the matcher reads ranges, lists and steps, so the walk below can tell slots apart."""
    cron = "*/30 10-23,0-4 * * *"
    assert cron_matches(cron, datetime(2026, 7, 15, 10, 0, tzinfo=UTC))
    assert cron_matches(cron, datetime(2026, 7, 15, 4, 30, tzinfo=UTC))
    assert not cron_matches(cron, datetime(2026, 7, 15, 5, 0, tzinfo=UTC))
    assert not cron_matches(cron, datetime(2026, 7, 15, 10, 15, tzinfo=UTC))


@pytest.mark.parametrize(("year", "month", "day"), DAYS)
def test_every_slot_from_6am_to_11_30pm_eastern_is_scheduled_and_due(year: int, month: int, day: int) -> None:
    """FR-01: each 30-minute slot from 06:00 to 23:30 Eastern is matched by the cron and is due."""
    cron = refresh_cron()
    for slot in slots(year, month, day):
        local = slot.astimezone(EASTERN)
        if local.hour >= 6:
            assert cron_matches(cron, slot), f"{slot.isoformat()} ({local.isoformat()}) is not scheduled"
            assert is_due("schedule", slot), f"{slot.isoformat()} ({local.isoformat()}) is not due"


@pytest.mark.parametrize(("year", "month", "day"), DAYS)
def test_no_slot_from_midnight_to_6am_eastern_both_fires_and_is_due(year: int, month: int, day: int) -> None:
    """INV-01: no slot from 00:00 up to 06:00 Eastern is matched by the cron and also due."""
    cron = refresh_cron()
    for slot in slots(year, month, day):
        local = slot.astimezone(EASTERN)
        if local.hour < 6:
            started = cron_matches(cron, slot) and is_due("schedule", slot)
            assert not started, f"{slot.isoformat()} ({local.isoformat()}) would start a refresh"
