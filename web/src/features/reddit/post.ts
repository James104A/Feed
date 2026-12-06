import type { FeedItem } from "@/features/feed/feed"
import { safeHref } from "@/features/feed/links"

/** The fields of feed.json an item carries beyond what the card always reads (contracts/feed.schema.json). */
type PostFields = FeedItem & { kind?: unknown; body?: unknown; thread_url?: unknown }

export interface TextPostContent {
  /** The post's own text, or null when the item carries none. */
  body: string | null
  /** The thread on old Reddit to link to, or null when the item has no normal web address for it. */
  threadHref: string | null
}

/** What a Reddit text post shows when it is expanded; null for every other item. */
export function readTextPost(item: FeedItem): TextPostContent | null {
  const { kind, body, thread_url: threadUrl } = item as PostFields
  if (kind !== "text") return null
  return {
    body: typeof body === "string" ? body : null,
    threadHref: safeHref(typeof threadUrl === "string" ? threadUrl : item.url),
  }
}
