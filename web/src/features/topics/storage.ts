// The one topic the reader narrowed the feed to, kept on the phone only (ADR-0003). It lives in the
// `topicChoice` field of the single versioned key `feed:v1`; the other fields of that key (such as
// `savedFeed`, `seen`, `shown` and `visit`) belong to other features and are kept as they are. A choice
// is forgotten 72 hours after it was recorded. Every storage access is guarded: a phone that allows no
// storage, or holds something unusable, just remembers nothing, which means "All" (FR-05).
import { FORGET_AFTER_MS, isRecord, isTime, readStored, writeStored } from "@/lib/storage"

interface TopicChoice {
  /** The topic id; null is "All". */
  id: string | null
  at: string
}

export interface TopicStore {
  /** The topic remembered from an earlier visit, or null ("All") when none is usable. Never throws. */
  remembered(now: Date): string | null
  /** Remembers a topic (null for "All") as chosen at the given time, replacing any earlier choice. Never throws. */
  remember(topicId: string | null, at: Date): void
}

function readChoice(value: unknown): TopicChoice | null {
  if (!isRecord(value)) return null
  const { id, at } = value
  if ((typeof id !== "string" && id !== null) || !isTime(at)) return null
  return { id, at }
}

export function createTopicStore(storage: Storage | null): TopicStore {
  return {
    remembered(now) {
      if (storage === null) return null
      const choice = readChoice(readStored(storage).stored?.topicChoice)
      if (choice === null || now.getTime() - Date.parse(choice.at) >= FORGET_AFTER_MS) return null
      return choice.id
    },
    remember(topicId, at) {
      if (storage === null) return
      // A phone that allows no storage remembers nothing (FR-05).
      const topicChoice: TopicChoice = { id: topicId, at: at.toISOString() }
      writeStored(storage, { ...readStored(storage).stored, topicChoice })
    },
  }
}
