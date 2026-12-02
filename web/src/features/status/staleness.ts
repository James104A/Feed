const TIME_ZONE = "America/New_York"
const STALE_AFTER_MS = 3 * 60 * 60 * 1000
/** The banner may show from this Eastern hour (inclusive) until midnight. */
const DAY_STARTS_AT_HOUR = 6

const hourOfDay = new Intl.DateTimeFormat("en-US", {
  timeZone: TIME_ZONE,
  hour: "numeric",
  hourCycle: "h23",
})

const clock = new Intl.DateTimeFormat("en-US", {
  timeZone: TIME_ZONE,
  hour: "numeric",
  minute: "2-digit",
  hour12: true,
})

function easternHour(date: Date): number {
  const hour = hourOfDay.formatToParts(date).find((part) => part.type === "hour")
  return Number(hour?.value)
}

/** "9:05am": Eastern time, no leading zero on the hour, lowercase am/pm with no space. */
function easternClock(date: Date): string {
  const parts = clock.formatToParts(date)
  const pick = (type: string) => parts.find((part) => part.type === type)?.value ?? ""
  return `${pick("hour")}:${pick("minute")}${pick("dayPeriod").toLowerCase()}`
}

/**
 * "Feed hasn't updated since 9:00am" when the feed was built more than 3 hours
 * ago and it is between 6am and midnight Eastern; otherwise null.
 */
export function staleBannerText(generatedAt: string, now: Date): string | null {
  const built = new Date(generatedAt)
  const age = now.getTime() - built.getTime()
  if (Number.isNaN(age) || age <= STALE_AFTER_MS) return null
  if (easternHour(now) < DAY_STARTS_AT_HOUR) return null
  return `Feed hasn't updated since ${easternClock(built)}`
}
