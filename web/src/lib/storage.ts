// The one place that knows the single versioned key `feed:v1` on the phone (ADR-0003, INV-01). Each
// feature keeps its own field inside that key and writes the others back as they were. Every access is
// guarded: a phone that allows no storage, or holds something unusable, just gives nothing back.

export const FEED_KEY = "feed:v1"
/** Memory (a saved position, a seen mark, a topic choice) is forgotten 72 hours after it was recorded. */
export const FORGET_AFTER_MS = 72 * 60 * 60 * 1000

/** The longest time string read back from storage; an ISO time is 24 characters. */
const MAX_TIME_LENGTH = 40

export function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value)
}

/** A readable time string of at most 40 characters. */
export function isTime(value: unknown): value is string {
  return typeof value === "string" && value.length <= MAX_TIME_LENGTH && !Number.isNaN(Date.parse(value))
}

/**
 * The whole `feed:v1` object (null when there is none) and whether the storage could be used.
 * `readable` is false when the storage cannot be read or holds something that is not an object.
 * Never throws.
 */
export function readStored(storage: Storage): { stored: Record<string, unknown> | null; readable: boolean } {
  try {
    const text = storage.getItem(FEED_KEY)
    const value: unknown = text === null ? null : JSON.parse(text)
    const stored = isRecord(value) ? value : null
    return { stored, readable: text === null || stored !== null }
  } catch {
    return { stored: null, readable: false }
  }
}

/** Writes the whole `feed:v1` object. True when it was stored; false in private mode or with a full storage. */
export function writeStored(storage: Storage, stored: Record<string, unknown>): boolean {
  try {
    storage.setItem(FEED_KEY, JSON.stringify(stored))
    return true
  } catch {
    return false
  }
}

export function keepRecent<T>(entries: Record<string, T>, timeOf: (entry: T) => string, now: Date) {
  const kept: Record<string, T> = {}
  for (const [id, entry] of Object.entries(entries)) {
    if (now.getTime() - Date.parse(timeOf(entry)) < FORGET_AFTER_MS) kept[id] = entry
  }
  return kept
}

/** The phone's local storage, or null when the phone does not let Feed read it. */
export function browserStorage(): Storage | null {
  try {
    return window.localStorage
  } catch {
    return null
  }
}
