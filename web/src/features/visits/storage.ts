// When the reader opened Feed and for how long, kept on the phone only (ADR-0003, INV-01). It lives in
// the `visits` field of the single versioned key `feed:v1`; the other fields of that key belong to other
// features and are kept as they are. Visit records are the one memory kept longer than 72 hours, by the
// owner's recorded exception to ADR-0003: they are kept for the current week only, from Monday 00:00 in
// the phone's time zone, and every begin and finish drops older ones, so a record lives 8 days at most.
// Every storage access is guarded: a phone that allows no storage shows no stats (FR-05).
import { isRecord, isTime, readStored, writeStored } from "@/lib/storage"

/** Only this many stored entries are looked at, and this many written back (the newest). */
const MAX_VISITS = 1000
/** A visit longer than this is recorded as this long; a stored length over it is not believed. */
const MAX_VISIT_MS = 24 * 60 * 60 * 1000
const MINUTE_MS = 60 * 1000

interface Visit {
  /** The ISO time the visit started. */
  at: string
  /** The length in milliseconds; null while the visit is open or when its length is not known. */
  ms: number | null
}

export interface VisitStats {
  today: number
  week: number
  averageMinutes: number
}

export interface VisitStore {
  /**
   * Records the start of a visit (once per store while that visit is open) and returns the counts, or
   * null when the phone gives Feed no storage. Never throws.
   */
  begin(now: Date): VisitStats | null
  /** Records the length of the visit this store began, if it is still open. Never throws. */
  finish(now: Date): void
}

export function formatVisitStats({ today, week, averageMinutes }: VisitStats): string {
  return `${today} visits today · ${week} this week · avg ${averageMinutes} min`
}

/** The newest stored entries that have a readable start time; a length nobody can trust is not known. */
function readVisits(value: unknown): Visit[] {
  if (!Array.isArray(value)) return []
  const visits: Visit[] = []
  for (const entry of value.slice(-MAX_VISITS) as unknown[]) {
    if (!isRecord(entry) || !isTime(entry.at)) continue
    const { at, ms } = entry
    const known = typeof ms === "number" && Number.isFinite(ms) && ms >= 0 && ms <= MAX_VISIT_MS
    visits.push({ at, ms: known ? ms : null })
  }
  return visits
}

function startOfDay(now: Date): Date {
  return new Date(now.getFullYear(), now.getMonth(), now.getDate())
}

/** The latest Monday 00:00 in the phone's time zone. */
function startOfWeek(now: Date): Date {
  return new Date(now.getFullYear(), now.getMonth(), now.getDate() - ((now.getDay() + 6) % 7))
}

function sinceStartOfWeek(visits: Visit[], now: Date): Visit[] {
  const from = startOfWeek(now).getTime()
  return visits.filter((visit) => Date.parse(visit.at) >= from)
}

function statsOf(visits: Visit[], now: Date): VisitStats {
  const midnight = startOfDay(now).getTime()
  const lengths = visits.flatMap((visit) => (visit.ms === null ? [] : [visit.ms]))
  const total = lengths.reduce((sum, ms) => sum + ms, 0)
  return {
    today: visits.filter((visit) => Date.parse(visit.at) >= midnight).length,
    week: visits.length,
    averageMinutes: lengths.length === 0 ? 0 : Math.round(total / lengths.length / MINUTE_MS),
  }
}

export function createVisitStore(storage: Storage | null): VisitStore {
  // The start time of the visit this store began; it is open while a record with it has no length.
  let startedAt: string | null = null

  return {
    begin(now) {
      if (storage === null) return null
      const { stored } = readStored(storage)
      const visits = sinceStartOfWeek(readVisits(stored?.visits), now).filter(
        (visit) => Date.parse(visit.at) <= now.getTime(),
      )
      const isOpen = visits.some((visit) => visit.at === startedAt && visit.ms === null)
      if (!isOpen) {
        startedAt = now.toISOString()
        visits.push({ at: startedAt, ms: null })
      }
      const kept = visits.slice(-MAX_VISITS)
      if (!writeStored(storage, { ...stored, visits: kept })) return null
      return statsOf(kept, now)
    },
    finish(now) {
      if (storage === null || startedAt === null) return
      const began = startedAt
      startedAt = null
      const { stored } = readStored(storage)
      const visits = sinceStartOfWeek(readVisits(stored?.visits), now)
      const open = visits.find((visit) => visit.at === began && visit.ms === null)
      if (open !== undefined) {
        open.ms = Math.min(MAX_VISIT_MS, Math.max(0, now.getTime() - Date.parse(began)))
      }
      writeStored(storage, { ...stored, visits })
    },
  }
}
