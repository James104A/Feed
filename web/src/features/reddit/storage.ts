// The text posts the reader has expanded, kept on the phone only (ADR-0003, INV-03). They live in the
// `expanded` field of the single versioned key `feed:v1`: a map from item id to the time the post was
// expanded. The other fields of that key belong to other features and are kept as they are. A record
// is forgotten 72 hours after it was made, and at most 200 are kept (a feed holds at most 200 items).
// Every storage access is guarded: a phone that allows no storage just remembers nothing (FR-05).
import { isRecord, isTime, keepRecent, readStored, writeStored } from "@/lib/storage"

/** The most expanded posts remembered, read or written. */
export const MAX_REMEMBERED = 200
/** The longest item id read back from storage. */
export const MAX_ID_LENGTH = 64

export interface ExpandedStore {
  /** The ids of the posts expanded less than 72 hours before `now`. Never writes, never throws. */
  remembered(now: Date): ReadonlySet<string>
  /** Remembers a post as expanded. The first time is kept. Never throws. */
  remember(itemId: string, at: Date): void
  /** Removes the records 72 hours old or more from storage; writes nothing when there are none. Never throws. */
  forgetOld(now: Date): void
}

/** The first 200 stored records; none at all when one of them is unusable. */
function readExpanded(value: unknown): Record<string, string> {
  if (!isRecord(value)) return {}
  const expanded: Record<string, string> = {}
  let count = 0
  for (const id of Object.keys(value)) {
    if (count === MAX_REMEMBERED) break
    const at = value[id]
    if (id.length > MAX_ID_LENGTH || !isTime(at)) return {}
    expanded[id] = at
    count += 1
  }
  return expanded
}

export function createExpandedStore(storage: Storage | null): ExpandedStore {
  return {
    remembered(now) {
      if (storage === null) return new Set()
      const { stored } = readStored(storage)
      return new Set(Object.keys(keepRecent(readExpanded(stored?.expanded), (at) => at, now)))
    },
    remember(itemId, at) {
      if (storage === null || itemId.length > MAX_ID_LENGTH) return
      const { stored } = readStored(storage)
      const expanded = keepRecent(readExpanded(stored?.expanded), (time) => time, at)
      expanded[itemId] ??= at.toISOString()
      const newest = Object.entries(expanded)
        .sort(([, first], [, second]) => Date.parse(second) - Date.parse(first))
        .slice(0, MAX_REMEMBERED)
      writeStored(storage, { ...stored, expanded: Object.fromEntries(newest) })
    },
    forgetOld(now) {
      if (storage === null) return
      const { stored } = readStored(storage)
      const expanded = readExpanded(stored?.expanded)
      const kept = keepRecent(expanded, (at) => at, now)
      if (Object.keys(kept).length === Object.keys(expanded).length) return
      writeStored(storage, { ...stored, expanded: kept })
    },
  }
}
