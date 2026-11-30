// The topic chips of the feed and the narrowing they cause, as small pure functions: they read no
// storage and no clock. "All" is null, never a string, so it cannot collide with a topic id.
import type { Feed } from "@/features/feed/feed"
import type { OrderedFeed } from "@/features/seen/order"

export interface TopicChip {
  id: string
  label: string
  count: number
}

/**
 * One chip per topic that has at least one item (INV-01), in the order of `feed.topics`, then one per
 * topic missing from it, labelled with its id as the cards are (FR-01). Each count is the number of
 * items of that topic in the feed.
 */
export function topicChips(feed: Feed): TopicChip[] {
  const counts = new Map<string, number>()
  for (const { topic } of feed.items) counts.set(topic, (counts.get(topic) ?? 0) + 1)
  const listed = feed.topics.map((topic) => topic.id)
  const unlisted = [...counts.keys()].filter((id) => !listed.includes(id))
  const labels = new Map(feed.topics.map((topic) => [topic.id, topic.label]))
  return [...listed, ...unlisted]
    .filter((id) => counts.has(id))
    .map((id) => ({ id, label: labels.get(id) ?? id, count: counts.get(id) ?? 0 }))
}

/** The remembered topic while it still has a chip, otherwise "All" (null) (FR-04, FR-05). */
export function chooseTopic(remembered: string | null, chips: readonly TopicChip[]): string | null {
  return chips.some((chip) => chip.id === remembered) ? remembered : null
}

/** Only the chosen topic's items, in the order and with the markers already given (FR-02, FR-03). */
export function narrowFeed(ordered: OrderedFeed, topic: string | null): OrderedFeed {
  if (topic === null) return ordered
  return {
    unseen: ordered.unseen.filter((entry) => entry.item.topic === topic),
    seen: ordered.seen.filter((item) => item.topic === topic),
  }
}
