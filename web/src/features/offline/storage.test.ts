import { feedSchemaErrors } from "@/test/schema"
import { makeFeed, makeItem } from "@/test/feedFixture"
import { createFeedStore } from "./storage"

const KEY = "feed:v1"

// Dates are built from local components so these tests pass in any time zone.
const firstSavedAt = new Date(2026, 10, 24, 9, 0)
const secondSavedAt = new Date(2026, 10, 24, 9, 30)

const olderFeed = makeFeed({
  generated_at: "2026-11-24T09:00:00.000Z",
  items: [makeItem({ title: "Older story" })],
})
const newerFeed = makeFeed({
  generated_at: "2026-11-24T09:30:00.000Z",
  items: [makeItem({ title: "Newer story" }), makeItem({ title: "Another story" })],
})

function storedValue(): Record<string, unknown> {
  return JSON.parse(localStorage.getItem(KEY) ?? "null") as Record<string, unknown>
}

/** A storage whose reads or writes throw, as in private mode or when the quota is full. */
function brokenStorage(broken: "getItem" | "setItem"): Storage {
  const real = window.localStorage
  return {
    getItem: (key: string) => {
      if (broken === "getItem") throw new Error("storage is unavailable")
      return real.getItem(key)
    },
    setItem: (key: string, value: string) => {
      if (broken === "setItem") throw new Error("storage is full")
      real.setItem(key, value)
    },
  } as unknown as Storage
}

beforeEach(() => {
  localStorage.clear()
})

describe("the fixtures are valid feed.json files (ADR-0011)", () => {
  test("every fixture feed in this file passes the schema", () => {
    expect(feedSchemaErrors(olderFeed)).toEqual([])
    expect(feedSchemaErrors(newerFeed)).toEqual([])
  })
})

describe("the feed store keeps one saved copy of the feed (FR-02, FR-05, INV-02)", () => {
  test("FR-05 reads as no saved copy when nothing is saved", () => {
    expect(createFeedStore(localStorage).readSavedFeed()).toBeNull()
  })

  test("FR-02 reads back the feed and the time it was saved", () => {
    const store = createFeedStore(localStorage)
    store.saveFeed(olderFeed, firstSavedAt)
    expect(store.readSavedFeed()).toEqual({ feed: olderFeed, savedAt: firstSavedAt.toISOString() })
  })

  test("FR-02 a copy saved by one store is read by another over the same storage", () => {
    createFeedStore(localStorage).saveFeed(olderFeed, firstSavedAt)
    expect(createFeedStore(localStorage).readSavedFeed()?.feed).toEqual(olderFeed)
  })

  test("INV-02 a second save replaces the first", () => {
    const store = createFeedStore(localStorage)
    store.saveFeed(olderFeed, firstSavedAt)
    store.saveFeed(newerFeed, secondSavedAt)
    expect(store.readSavedFeed()).toEqual({ feed: newerFeed, savedAt: secondSavedAt.toISOString() })
  })

  test("FR-02 keeps the copy under the single key feed:v1, in a savedFeed field", () => {
    createFeedStore(localStorage).saveFeed(olderFeed, firstSavedAt)
    expect(localStorage.length).toBe(1)
    expect(storedValue()).toEqual({
      savedFeed: { feed: olderFeed, savedAt: firstSavedAt.toISOString() },
    })
  })

  test("FR-02 keeps the other fields already in feed:v1 untouched", () => {
    const others = { seen: { abc: "2026-11-24T08:00:00.000Z" }, opened: { def: 1 } }
    localStorage.setItem(KEY, JSON.stringify(others))
    const store = createFeedStore(localStorage)
    store.saveFeed(olderFeed, firstSavedAt)
    store.saveFeed(newerFeed, secondSavedAt)
    expect(storedValue()).toMatchObject(others)
    expect(storedValue().savedFeed).toEqual({
      feed: newerFeed,
      savedAt: secondSavedAt.toISOString(),
    })
  })
})

describe("a saved copy that cannot be used reads as no saved copy (FR-05)", () => {
  test("FR-05 a feed:v1 value that is not JSON", () => {
    localStorage.setItem(KEY, "{not json")
    expect(createFeedStore(localStorage).readSavedFeed()).toBeNull()
  })

  test("FR-05 a saved feed that readFeed rejects", () => {
    localStorage.setItem(
      KEY,
      JSON.stringify({ savedFeed: { feed: { items: "nope" }, savedAt: firstSavedAt.toISOString() } }),
    )
    expect(createFeedStore(localStorage).readSavedFeed()).toBeNull()
  })

  test("FR-05 a storage whose getItem throws", () => {
    localStorage.setItem(KEY, JSON.stringify({ savedFeed: { feed: olderFeed, savedAt: "x" } }))
    expect(createFeedStore(brokenStorage("getItem")).readSavedFeed()).toBeNull()
  })

  test("FR-05 a storage whose setItem throws: nothing is read back and saveFeed does not throw", () => {
    const store = createFeedStore(brokenStorage("setItem"))
    expect(() => store.saveFeed(olderFeed, firstSavedAt)).not.toThrow()
    expect(store.readSavedFeed()).toBeNull()
  })

  test("FR-05 no storage at all: nothing is read back and saveFeed does not throw", () => {
    const store = createFeedStore(null)
    expect(() => store.saveFeed(olderFeed, firstSavedAt)).not.toThrow()
    expect(store.readSavedFeed()).toBeNull()
  })
})
