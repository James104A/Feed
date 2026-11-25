// Unseen items first, seen items below, each group in feed order (FR-03, ADR-0009). An unseen item
// is marked new when this phone first showed it after the previous visit began (FR-04). A pure
// function: it reads no storage and no clock.
import type { FeedItem } from "@/features/feed/feed"
import type { SeenSnapshot } from "./storage"

export interface OrderedFeed {
  unseen: { item: FeedItem; isNew: boolean }[]
  seen: FeedItem[]
}

export function orderFeed(items: readonly FeedItem[], snapshot: SeenSnapshot): OrderedFeed {
  const { seenIds, firstShownAt, previousVisitAt } = snapshot
  const ordered: OrderedFeed = { unseen: [], seen: [] }
  for (const item of items) {
    if (seenIds.has(item.id)) {
      ordered.seen.push(item)
      continue
    }
    const firstShown = firstShownAt.get(item.id)
    const isNew =
      previousVisitAt !== null && firstShown !== undefined && firstShown > previousVisitAt
    ordered.unseen.push({ item, isNew })
  }
  return ordered
}
