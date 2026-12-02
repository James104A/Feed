import { staleBannerText } from "./staleness"

// Every instant carries an explicit Eastern offset, so these tests give the
// same answer in any host time zone.
const MINUTE = 60_000
const HOUR = 60 * MINUTE

function at(iso: string): Date {
  return new Date(iso)
}

function hoursBefore(now: Date, hours: number): string {
  return new Date(now.getTime() - hours * HOUR).toISOString()
}

describe("staleBannerText", () => {
  // AC-01: built 9:00am, now 1:00pm Eastern, the banner reads "since 9:00am".
  test("FR-01: a feed built at 9:00am and opened at 1:00pm Eastern shows the banner", () => {
    expect(staleBannerText("2026-11-30T09:00:00-05:00", at("2026-11-30T13:00:00-05:00"))).toBe(
      "Feed hasn't updated since 9:00am",
    )
  })

  test("FR-01: more than 3 hours is strict", () => {
    const now = at("2026-11-30T13:00:00-05:00")
    expect(staleBannerText(hoursBefore(now, 3), now)).toBeNull()
    expect(staleBannerText(new Date(now.getTime() - 3 * HOUR - MINUTE).toISOString(), now)).toBe(
      "Feed hasn't updated since 9:59am",
    )
  })

  test.each([
    ["5:59am is still night", "2026-11-30T05:59:00-05:00", false],
    ["6:00am is day", "2026-11-30T06:00:00-05:00", true],
    ["11:59pm is day", "2026-11-30T23:59:00-05:00", true],
    ["12:00am (midnight) is night", "2026-12-01T00:00:00-05:00", false],
  ])("INV-01: the Eastern window, %s", (_name, nowIso, shows) => {
    const now = at(nowIso)
    const text = staleBannerText(hoursBefore(now, 10), now)
    if (shows) {
      expect(text).toMatch(/^Feed hasn't updated since /)
    } else {
      expect(text).toBeNull()
    }
  })

  // AC-02: built 11:30pm, now 4:00am Eastern, no banner shows.
  test("INV-01: no banner at 4:00am for a feed built at 11:30pm", () => {
    expect(staleBannerText("2026-11-29T23:30:00-05:00", at("2026-11-30T04:00:00-05:00"))).toBeNull()
  })

  test("FR-01: the window and the shown time follow daylight saving", () => {
    expect(staleBannerText("2026-07-15T09:05:00-04:00", at("2026-07-15T14:00:00-04:00"))).toBe(
      "Feed hasn't updated since 9:05am",
    )
    // 2026-07-15T05:30 Eastern is night, even though the UTC hour is 9.
    expect(staleBannerText("2026-07-14T20:00:00-04:00", at("2026-07-15T05:30:00-04:00"))).toBeNull()
  })

  test("INV-01: the window is Eastern even when UTC is already past midnight", () => {
    expect(staleBannerText("2026-11-30T15:00:00-05:00", at("2026-12-01T01:00:00Z"))).toBe(
      "Feed hasn't updated since 3:00pm",
    )
  })

  test.each([
    ["just after midnight", "2026-11-30T00:30:00-05:00", "Feed hasn't updated since 12:30am"],
    ["just after noon", "2026-11-30T12:05:00-05:00", "Feed hasn't updated since 12:05pm"],
  ])("FR-01: time format, %s", (_name, built, expected) => {
    expect(staleBannerText(built, at("2026-11-30T20:00:00-05:00"))).toBe(expected)
  })

  test("FR-01: a time that cannot be read, or lies in the future, shows no banner", () => {
    const now = at("2026-11-30T13:00:00-05:00")
    expect(staleBannerText("not a date", now)).toBeNull()
    expect(staleBannerText("", now)).toBeNull()
    expect(staleBannerText("2026-11-30T14:00:00-05:00", now)).toBeNull()
  })
})
