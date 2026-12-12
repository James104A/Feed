// Schema-valid builders for feed.json fixtures (ADR-0010). Every fixture built here is
// checked against contracts/feed.schema.json by the tests that use it (ADR-0011).

export interface FixtureItem {
  id: string
  title: string
  url: string
  source: { id: string; name: string }
  topic: string
  published_at: string
  summary: string
  why?: string | null
  paywalled: boolean
  kind: "link" | "text"
  body?: string | null
  thread_url?: string | null
  also_covered_by?: string[]
}

export interface FixtureFeed {
  version: 1
  generated_at: string
  next_refresh_at: string | null
  status: {
    item_count: number
    source_count: number
    sources_failing: { id: string; error: string; since?: string | null }[]
    ai: "on" | "off"
    config_note?: string | null
  }
  topics: { id: string; label: string }[]
  items: FixtureItem[]
}

let itemCounter = 0

/** An ISO timestamp the given number of minutes before `now`. */
export function minutesBefore(now: Date, minutes: number): string {
  return new Date(now.getTime() - minutes * 60_000).toISOString()
}

export function makeItem(overrides: Partial<FixtureItem> = {}): FixtureItem {
  itemCounter += 1
  return {
    id: itemCounter.toString(16).padStart(16, "0"),
    title: "A story title",
    url: "https://example.com/story",
    source: { id: "example-source", name: "Example Source" },
    topic: "news",
    published_at: "2026-11-24T18:00:00.000Z",
    summary: "A short summary.",
    paywalled: false,
    kind: "link",
    ...overrides,
  }
}

export function makeFeed(overrides: Partial<FixtureFeed> = {}): FixtureFeed {
  const items = overrides.items ?? []
  return {
    version: 1,
    generated_at: "2026-11-24T19:00:00.000Z",
    next_refresh_at: null,
    status: { item_count: items.length, source_count: 1, sources_failing: [], ai: "off" },
    topics: [{ id: "news", label: "News" }],
    ...overrides,
    items,
  }
}
