// The one saved copy of the feed, kept on the phone so Feed can open offline (ADR-0003).
// It lives in the `savedFeed` field of the single versioned key `feed:v1`; the other fields of
// that key belong to other features and are kept as they are. The stored text is re-checked with
// `readFeed` and is only ever rendered as plain text (ADR-0006).
import { readFeed, type Feed } from "@/features/feed/feed"

const KEY = "feed:v1"

export interface SavedFeed {
  feed: Feed
  savedAt: string
}

export interface FeedStore {
  /** The saved feed and the time it was saved; null when there is none or it cannot be read. */
  readSavedFeed(): SavedFeed | null
  /** Replaces the saved copy. Never throws: a full or unavailable storage just keeps no copy. */
  saveFeed(feed: Feed, savedAt: Date): void
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value)
}

function readStored(storage: Storage): Record<string, unknown> | null {
  const text = storage.getItem(KEY)
  if (text === null) return null
  const value: unknown = JSON.parse(text)
  return isRecord(value) ? value : null
}

export function createFeedStore(storage: Storage | null): FeedStore {
  return {
    readSavedFeed() {
      if (storage === null) return null
      try {
        const saved = readStored(storage)?.savedFeed
        if (!isRecord(saved) || typeof saved.savedAt !== "string") return null
        const feed = readFeed(saved.feed)
        return feed === null ? null : { feed, savedAt: saved.savedAt }
      } catch {
        return null
      }
    },
    saveFeed(feed, savedAt) {
      if (storage === null) return
      try {
        let stored: Record<string, unknown> | null = null
        try {
          stored = readStored(storage)
        } catch {
          // Unreadable text under feed:v1 is replaced by the new copy.
        }
        const savedFeed: SavedFeed = { feed, savedAt: savedAt.toISOString() }
        storage.setItem(KEY, JSON.stringify({ ...stored, savedFeed }))
      } catch {
        // Private mode or a full storage: the reader still sees the feed, it just is not saved.
      }
    },
  }
}
