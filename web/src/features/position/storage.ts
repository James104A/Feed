// Where the reader was in the feed, kept on the phone only (ADR-0003, INV-01). It lives in the
// `scroll` field of the single versioned key `feed:v1`; the other fields of that key (`savedFeed`,
// `seen`, `shown`, `visit`) belong to other features and are written back as they are. The position
// is forgotten 72 hours after it was recorded (INV-02). Every storage access is guarded: a phone
// that allows no storage just remembers nothing and Feed opens at the top (FR-04).
const KEY = "feed:v1"
const FORGET_AFTER_MS = 72 * 60 * 60 * 1000

export interface Anchor {
  itemId: string
  /** Signed distance in pixels from the top of the screen to the top of the item's card. */
  offset: number
}

export interface PositionStore {
  /** Remembers the item at the top of the screen, replacing any earlier position. Never throws. */
  remember(anchor: Anchor, at: Date): void
  /** The remembered position, or null when there is none or it is 72 hours old or more. Never throws. */
  recall(now: Date): Anchor | null
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value)
}

/** The whole `feed:v1` object, or null when there is none, it cannot be read or is not an object. */
function readStored(storage: Storage): Record<string, unknown> | null {
  try {
    const text = storage.getItem(KEY)
    const value: unknown = text === null ? null : JSON.parse(text)
    return isRecord(value) ? value : null
  } catch {
    return null
  }
}

function write(storage: Storage, stored: Record<string, unknown>) {
  try {
    storage.setItem(KEY, JSON.stringify(stored))
  } catch {
    // Private mode or a full storage: nothing is remembered.
  }
}

/** The recorded position and when it was recorded, or null when `scroll` has the wrong shape. */
function readScroll(value: unknown): { anchor: Anchor; at: number } | null {
  if (!isRecord(value)) return null
  const { anchorId, offset, at } = value
  if (typeof anchorId !== "string" || anchorId === "") return null
  if (typeof offset !== "number" || !Number.isFinite(offset)) return null
  if (typeof at !== "string") return null
  const time = Date.parse(at)
  if (Number.isNaN(time)) return null
  return { anchor: { itemId: anchorId, offset }, at: time }
}

export function createPositionStore(storage: Storage | null): PositionStore {
  return {
    remember(anchor, at) {
      if (storage === null) return
      const scroll = { anchorId: anchor.itemId, offset: anchor.offset, at: at.toISOString() }
      write(storage, { ...readStored(storage), scroll })
    },
    recall(now) {
      if (storage === null) return null
      const stored = readStored(storage)
      if (stored === null || !("scroll" in stored)) return null
      const scroll = readScroll(stored.scroll)
      if (scroll !== null && now.getTime() - scroll.at < FORGET_AFTER_MS) return scroll.anchor
      // Too old, or of a shape nobody can trust: forget it, keeping every other field.
      const rest = { ...stored }
      delete rest.scroll
      write(storage, rest)
      return null
    },
  }
}
