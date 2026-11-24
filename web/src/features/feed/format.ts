const MINUTE_MS = 60_000
const HOUR_MS = 60 * MINUTE_MS
const DAY_MS = 24 * HOUR_MS

/** Short relative age: "42m" below an hour, "3h" below a day, "2d" beyond. Never below "1m". */
export function formatAge(publishedAt: string, now: Date): string {
  const elapsed = now.getTime() - new Date(publishedAt).getTime()
  if (elapsed >= DAY_MS) return `${Math.floor(elapsed / DAY_MS)}d`
  if (elapsed >= HOUR_MS) return `${Math.floor(elapsed / HOUR_MS)}h`
  return `${Math.max(1, Math.floor(elapsed / MINUTE_MS))}m`
}

/** Local time as "2:04pm": no leading zero on the hour, lowercase am/pm, no space. */
export function formatClock(date: Date): string {
  const hours = date.getHours()
  const minutes = String(date.getMinutes()).padStart(2, "0")
  const suffix = hours < 12 ? "am" : "pm"
  return `${hours % 12 || 12}:${minutes}${suffix}`
}
