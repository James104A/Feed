// Types for the fields of contracts/feed.schema.json this page reads (ADR-0010), a structural
// check of them, and the loader. The engine validates its output against the schema before
// publishing, so the page only checks the shape it depends on.

export interface FeedItem {
  id: string
  title: string
  url: string
  source: { name: string }
  topic: string
  published_at: string
  summary: string
  why?: string | null
  paywalled: boolean
  also_covered_by?: string[]
  image?: string | null
}

export interface Feed {
  generated_at: string
  next_refresh_at: string | null
  status: {
    item_count: number
    source_count: number
    sources_failing: unknown[]
    config_note?: string | null
  }
  topics: { id: string; label: string }[]
  items: FeedItem[]
}

export type FetchFeedFile = (path: string, init?: RequestInit) => Promise<Response>

export const FEED_PATH = "data/feed.json"

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value)
}

function isText(value: unknown): value is string {
  return typeof value === "string"
}

function isCount(value: unknown): value is number {
  return typeof value === "number" && Number.isInteger(value) && value >= 0
}

function isTopic(value: unknown): boolean {
  return isRecord(value) && isText(value.id) && isText(value.label)
}

function isItem(value: unknown): boolean {
  return (
    isRecord(value) &&
    isText(value.id) &&
    isText(value.title) &&
    isText(value.url) &&
    isRecord(value.source) &&
    isText(value.source.name) &&
    isText(value.topic) &&
    isText(value.published_at) &&
    isText(value.summary) &&
    (value.why === undefined || value.why === null || isText(value.why)) &&
    typeof value.paywalled === "boolean"
  )
}

/** How many other sources covered the item; a value that is not an array of text counts as none. */
export function otherSourceCount(item: FeedItem): number {
  const names: unknown = item.also_covered_by
  return Array.isArray(names) && names.every(isText) ? names.length : 0
}

/** The feed when `json` has the shape this page needs, or null for anything unreadable. */
export function readFeed(json: unknown): Feed | null {
  if (!isRecord(json) || !isRecord(json.status)) return null
  const status = json.status
  const nextRefresh = json.next_refresh_at ?? null
  if (
    !isText(json.generated_at) ||
    !(nextRefresh === null || isText(nextRefresh)) ||
    !isCount(status.item_count) ||
    !isCount(status.source_count) ||
    !Array.isArray(status.sources_failing) ||
    !Array.isArray(json.topics) ||
    !json.topics.every(isTopic) ||
    !Array.isArray(json.items) ||
    !json.items.every(isItem)
  ) {
    return null
  }
  return { ...json, next_refresh_at: nextRefresh } as unknown as Feed
}

/** Fetches and reads the feed file; null when it cannot be loaded or read. */
export async function loadFeed(fetchFeedFile: FetchFeedFile): Promise<Feed | null> {
  try {
    const response = await fetchFeedFile(FEED_PATH, { cache: "no-cache" })
    if (!response.ok) return null
    return readFeed(await response.json())
  } catch {
    return null
  }
}
