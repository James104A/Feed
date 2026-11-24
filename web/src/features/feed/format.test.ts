import { formatAge, formatClock } from "./format"

// Dates are built from local components so these tests pass in any time zone.
const MINUTE = 60_000
const HOUR = 60 * MINUTE
const DAY = 24 * HOUR

const now = new Date(2026, 10, 24, 14, 4, 30)

function ago(ms: number): string {
  return new Date(now.getTime() - ms).toISOString()
}

describe("formatAge (FR-02)", () => {
  test.each([
    ["42 minutes", 42 * MINUTE, "42m"],
    ["42 minutes and 59 seconds floors", 42 * MINUTE + 59_000, "42m"],
    ["59 minutes 59 seconds stays in minutes", HOUR - 1000, "59m"],
    ["30 seconds is at least 1m", 30_000, "1m"],
    ["no time at all is at least 1m", 0, "1m"],
    ["a future timestamp is at least 1m", -5 * MINUTE, "1m"],
    ["exactly one hour", HOUR, "1h"],
    ["3 hours 59 minutes floors", 3 * HOUR + 59 * MINUTE, "3h"],
    ["23 hours 59 minutes stays in hours", DAY - MINUTE, "23h"],
    ["exactly one day", DAY, "1d"],
    ["2 days 23 hours floors", 2 * DAY + 23 * HOUR, "2d"],
  ])("%s", (_name, elapsed, expected) => {
    expect(formatAge(ago(elapsed), now)).toBe(expected)
  })
})

describe("formatClock (FR-05)", () => {
  test.each([
    ["afternoon", new Date(2026, 10, 24, 14, 4), "2:04pm"],
    ["morning on the hour", new Date(2026, 10, 24, 7, 0), "7:00am"],
    ["just after midnight", new Date(2026, 10, 24, 0, 15), "12:15am"],
    ["noon", new Date(2026, 10, 24, 12, 0), "12:00pm"],
    ["last minute of the day", new Date(2026, 10, 24, 23, 59), "11:59pm"],
  ])("%s", (_name, date, expected) => {
    expect(formatClock(date)).toBe(expected)
  })
})
