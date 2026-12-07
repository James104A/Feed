// Where the reader was in the feed, kept on the phone only (ADR-0003, INV-01). It lives in the
// `scroll` field of the single versioned key `feed:v1`; the other fields of that key (`savedFeed`,
// `seen`, `shown`, `visit`) belong to other features and are written back as they are. The position
// is forgotten 72 hours after it was recorded (INV-02). Every storage access is guarded: a phone
// that allows no storage just remembers nothing and Feed opens at the top (FR-04).
import { FORGET_AFTER_MS, isRecord, isTime, readStored, writeStored } from "@/lib/storage"

export interface Anchor {
  itemId: string
  /** Signed distance in pixels from the top of the screen to the top of the item's card. */
  offset: number
}

export interface PositionStore {
  /** Remembers the item at the top of the screen, replacing any earlier position. Never throws. */
  remember(anchor: Anchor, at: Date): void
  /**
   * The remembered position, only when it was recorded less than 30 minutes before `now`; otherwise
   * null, and the stored position is left alone. A position 72 hours old or more, or of the wrong
   * shape, is removed. Never throws.
   */
  recall(now: Date): Anchor | null
}

/** Feed returns to the remembered card only when the reader is back within this long (SLICE-028). */
export const RETURN_WITHIN_MS = 30 * 60 * 1000

/** The recorded position and when it was recorded, or null when `scroll` has the wrong shape. */
function readScroll(value: unknown): { anchor: Anchor; at: number } | null {
  if (!isRecord(value)) return null
  const { anchorId, offset, at } = value
  if (typeof anchorId !== "string" || anchorId === "") return null
  if (typeof offset !== "number" || !Number.isFinite(offset)) return null
  if (!isTime(at)) return null
  return { anchor: { itemId: anchorId, offset }, at: Date.parse(at) }
}

export function createPositionStore(storage: Storage | null): PositionStore {
  return {
    remember(anchor, at) {
      if (storage === null) return
      const scroll = { anchorId: anchor.itemId, offset: anchor.offset, at: at.toISOString() }
      // Private mode or a full storage: nothing is remembered.
      writeStored(storage, { ...readStored(storage).stored, scroll })
    },
    recall(now) {
      if (storage === null) return null
      const { stored } = readStored(storage)
      if (stored === null || !("scroll" in stored)) return null
      const scroll = readScroll(stored.scroll)
      if (scroll !== null) {
        const elapsed = now.getTime() - scroll.at
        // Back soon: return to it. A time later than now (a changed phone clock) is not trusted.
        if (elapsed >= 0 && elapsed < RETURN_WITHIN_MS) return scroll.anchor
        // Between 30 minutes and 72 hours: not returned to, but kept on the phone as it is.
        if (elapsed < FORGET_AFTER_MS) return null
      }
      // 72 hours old or more, or of a shape nobody can trust: forget it, keeping every other field.
      const rest = { ...stored }
      delete rest.scroll
      writeStored(storage, rest)
      return null
    },
  }
}
