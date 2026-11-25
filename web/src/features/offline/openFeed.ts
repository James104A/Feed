// Opening Feed: the newest feed when the phone is online, the saved copy when it is not.
// "Offline" means the browser reports no connection (`isOnline`), not a failed fetch: a feed that
// cannot be loaded while the browser says it is online keeps SLICE-002's load-error message.
import { loadFeed, type Feed, type FetchFeedFile } from "@/features/feed/feed"
import type { FeedStore } from "./storage"

export type OpenResult =
  /** Online and loaded; the newest feed, now also the saved copy. */
  | { kind: "fresh"; feed: Feed }
  /** Offline with a saved copy. */
  | { kind: "saved"; feed: Feed }
  /** Offline and nothing saved. */
  | { kind: "offline-empty" }
  /** Online, but the feed file could not be loaded or read. */
  | { kind: "failed" }

export interface OpenFeedOptions {
  fetchFeedFile: FetchFeedFile
  store: FeedStore
  isOnline: () => boolean
  now: () => Date
}

export async function openFeed({
  fetchFeedFile,
  store,
  isOnline,
  now,
}: OpenFeedOptions): Promise<OpenResult> {
  if (!isOnline()) {
    const saved = store.readSavedFeed()
    return saved === null ? { kind: "offline-empty" } : { kind: "saved", feed: saved.feed }
  }
  const feed = await loadFeed(fetchFeedFile)
  if (feed === null) return { kind: "failed" }
  store.saveFeed(feed, now())
  return { kind: "fresh", feed }
}
