// What the reader has seen and opened, and when each visit began, kept on the phone only (ADR-0003,
// INV-01). It lives in the `seen`, `shown` and `visit` fields of the single versioned key `feed:v1`;
// the other fields of that key (such as `savedFeed`) belong to other features and are kept as they
// are. Memory is forgotten 72 hours after it was recorded (INV-02). Every storage access is guarded:
// a phone that allows no storage just remembers nothing (FR-05).
const KEY = "feed:v1"
const FORGET_AFTER_MS = 72 * 60 * 60 * 1000

interface SeenEntry {
  at: string
  opened: boolean
}

interface VisitRecord {
  id: string
  at: string
  previousAt: string | null
}

interface Memory {
  seen: Record<string, SeenEntry>
  shown: Record<string, string>
  visit: VisitRecord | null
}

export interface SeenSnapshot {
  seenIds: ReadonlySet<string>
  firstShownAt: ReadonlyMap<string, Date>
  previousVisitAt: Date | null
}

export interface SeenStore {
  /**
   * Starts (or, with the same visit id, continues) a visit: forgets memory 72 hours old or more,
   * records the first time each item was shown, and returns what is remembered. Never throws.
   */
  beginVisit(visitId: string, itemIds: readonly string[], now: Date): SeenSnapshot
  /** Remembers an item as seen, and as opened when asked. The first time is kept. Never throws. */
  markSeen(itemId: string, at: Date, options?: { opened?: boolean }): void
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value)
}

function isTime(value: unknown): value is string {
  return typeof value === "string" && !Number.isNaN(Date.parse(value))
}

function readSeen(value: unknown): Record<string, SeenEntry> {
  if (!isRecord(value)) return {}
  const seen: Record<string, SeenEntry> = {}
  for (const [id, entry] of Object.entries(value)) {
    if (!isRecord(entry) || !isTime(entry.at) || typeof entry.opened !== "boolean") return {}
    seen[id] = { at: entry.at, opened: entry.opened }
  }
  return seen
}

function readShown(value: unknown): Record<string, string> {
  if (!isRecord(value)) return {}
  const shown: Record<string, string> = {}
  for (const [id, at] of Object.entries(value)) {
    if (!isTime(at)) return {}
    shown[id] = at
  }
  return shown
}

function readVisit(value: unknown): VisitRecord | null {
  if (!isRecord(value)) return null
  const { id, at, previousAt } = value
  if (typeof id !== "string" || !isTime(at)) return null
  if (previousAt !== null && !isTime(previousAt)) return null
  return { id, at, previousAt }
}

/**
 * The whole `feed:v1` object (null when there is none) and the memory inside it. `readable` is false
 * when the storage cannot be read or holds something that is not an object: that counts as no memory.
 */
function readStored(storage: Storage): {
  stored: Record<string, unknown> | null
  memory: Memory
  readable: boolean
} {
  let stored: Record<string, unknown> | null = null
  let readable = true
  try {
    const text = storage.getItem(KEY)
    const value: unknown = text === null ? null : JSON.parse(text)
    stored = isRecord(value) ? value : null
    readable = text === null || stored !== null
  } catch {
    readable = false
  }
  return {
    stored,
    readable,
    memory: {
      seen: readSeen(stored?.seen),
      shown: readShown(stored?.shown),
      visit: readVisit(stored?.visit),
    },
  }
}

/** True when the memory was stored; false in private mode or with a full storage. */
function write(storage: Storage, stored: Record<string, unknown> | null, memory: Memory): boolean {
  try {
    storage.setItem(KEY, JSON.stringify({ ...stored, ...memory }))
    return true
  } catch {
    return false
  }
}

function keepRecent<T>(entries: Record<string, T>, timeOf: (entry: T) => string, now: Date) {
  const kept: Record<string, T> = {}
  for (const [id, entry] of Object.entries(entries)) {
    if (now.getTime() - Date.parse(timeOf(entry)) < FORGET_AFTER_MS) kept[id] = entry
  }
  return kept
}

export function createSeenStore(storage: Storage | null): SeenStore {
  return {
    beginVisit(visitId, itemIds, now) {
      const nothing: SeenSnapshot = {
        seenIds: new Set(),
        firstShownAt: new Map(),
        previousVisitAt: null,
      }
      if (storage === null) return nothing
      const { stored, memory, readable } = readStored(storage)
      const seen = keepRecent(memory.seen, (entry) => entry.at, now)
      const shown = keepRecent(memory.shown, (at) => at, now)
      for (const id of itemIds) shown[id] ??= now.toISOString()
      const earlier = memory.visit
      const visit: VisitRecord =
        earlier === null
          ? { id: visitId, at: now.toISOString(), previousAt: null }
          : earlier.id === visitId
            ? earlier
            : { id: visitId, at: now.toISOString(), previousAt: earlier.at }
      // Memory that cannot be read or kept shows every item as unseen (FR-05).
      if (!write(storage, stored, { seen, shown, visit }) || !readable) return nothing
      return {
        seenIds: new Set(Object.keys(seen)),
        firstShownAt: new Map(Object.entries(shown).map(([id, at]) => [id, new Date(at)])),
        previousVisitAt: visit.previousAt === null ? null : new Date(visit.previousAt),
      }
    },
    markSeen(itemId, at, options) {
      if (storage === null) return
      const { stored, memory } = readStored(storage)
      const first = memory.seen[itemId]
      memory.seen[itemId] = {
        at: first?.at ?? at.toISOString(),
        opened: (first?.opened ?? false) || options?.opened === true,
      }
      write(storage, stored, memory)
    },
  }
}
