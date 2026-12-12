import { blockedStorage } from "@/test/blockedStorage"

import { createExpandedStore } from "./storage"

const KEY = "feed:v1"
const HOUR = 60 * 60 * 1000

// Dates are built from local components so these tests pass in any time zone.
const now = new Date(2026, 10, 25, 10, 0)
const hoursBefore = (hours: number) => new Date(now.getTime() - hours * HOUR)

function storedValue(): Record<string, unknown> {
  return JSON.parse(localStorage.getItem(KEY) ?? "null") as Record<string, unknown>
}

function storedExpanded(): Record<string, string> {
  return storedValue().expanded as Record<string, string>
}

function seed(value: unknown) {
  localStorage.setItem(KEY, JSON.stringify(value))
}

const sorted = (ids: Iterable<string>) => [...ids].sort()

beforeEach(() => {
  localStorage.clear()
})

afterEach(() => {
  vi.restoreAllMocks()
})

describe("remember records an expanded post on this phone (INV-03)", () => {
  test("INV-03 writes the time into feed:v1.expanded", () => {
    const at = new Date(2026, 10, 25, 9, 15)
    createExpandedStore(localStorage).remember("post-a", at)
    expect(storedExpanded()).toEqual({ "post-a": at.toISOString() })
  })

  test("INV-03 keeps every other field of feed:v1 as it was", () => {
    const others = {
      seen: { "item-a": { at: "2026-11-25T08:00:00.000Z", opened: true } },
      topicChoice: { topic: "steelers", at: "2026-11-25T08:00:00.000Z" },
      savedFeed: { feed: { items: [] }, savedAt: "2026-11-25T08:00:00.000Z" },
    }
    seed(others)
    createExpandedStore(localStorage).remember("post-a", hoursBefore(1))
    expect(storedValue()).toMatchObject(others)
    expect(storedExpanded()["post-a"]).toBeDefined()
  })

  test("INV-03 remembering an id that is already there keeps the first time", () => {
    const store = createExpandedStore(localStorage)
    const first = new Date(2026, 10, 25, 9, 15)
    store.remember("post-a", first)
    store.remember("post-a", new Date(2026, 10, 25, 9, 45))
    expect(storedExpanded()).toEqual({ "post-a": first.toISOString() })
  })

  test("INV-03 a remembered post is reported by another store over the same storage", () => {
    createExpandedStore(localStorage).remember("post-a", hoursBefore(1))
    expect(sorted(createExpandedStore(localStorage).remembered(now))).toEqual(["post-a"])
  })

  test("INV-03 also drops entries 72 hours old or more", () => {
    seed({ expanded: { old: hoursBefore(72).toISOString(), recent: hoursBefore(1).toISOString() } })
    createExpandedStore(localStorage).remember("fresh", now)
    expect(Object.keys(storedExpanded()).sort()).toEqual(["fresh", "recent"])
  })

  test("INV-03 every write goes to feed:v1 and no other key is created", () => {
    const setItem = vi.spyOn(Storage.prototype, "setItem")
    createExpandedStore(localStorage).remember("post-a", now)
    expect(setItem).toHaveBeenCalled()
    expect(setItem.mock.calls.every(([key]) => key === KEY)).toBe(true)
    expect(localStorage.length).toBe(1)
  })
})

describe("remembered returns the posts recorded less than 72 hours ago (INV-03)", () => {
  test("INV-03 an entry 71 hours 59 minutes old is remembered", () => {
    const at = new Date(now.getTime() - (71 * 60 + 59) * 60 * 1000)
    seed({ expanded: { "almost-72h": at.toISOString() } })
    expect(sorted(createExpandedStore(localStorage).remembered(now))).toEqual(["almost-72h"])
  })

  test("INV-03 an entry exactly 72 hours old is forgotten", () => {
    seed({
      expanded: {
        "exactly-72h": hoursBefore(72).toISOString(),
        "older-than-72h": hoursBefore(73).toISOString(),
      },
    })
    expect(sorted(createExpandedStore(localStorage).remembered(now))).toEqual([])
  })

  test("INV-03 reading never writes", () => {
    seed({ expanded: { old: hoursBefore(73).toISOString(), recent: hoursBefore(1).toISOString() } })
    const before = localStorage.getItem(KEY)
    const setItem = vi.spyOn(Storage.prototype, "setItem")
    createExpandedStore(localStorage).remembered(now)
    expect(setItem).not.toHaveBeenCalled()
    expect(localStorage.getItem(KEY)).toBe(before)
  })
})

describe("forgetOld removes what has lapsed (INV-03)", () => {
  test("INV-03 removes entries 72 hours old or more from storage and keeps the rest", () => {
    seed({
      expanded: {
        "exactly-72h": hoursBefore(72).toISOString(),
        "older-than-72h": hoursBefore(100).toISOString(),
        recent: hoursBefore(71).toISOString(),
      },
    })
    createExpandedStore(localStorage).forgetOld(now)
    expect(Object.keys(storedExpanded())).toEqual(["recent"])
  })

  test("INV-03 keeps every other field of feed:v1 as it was", () => {
    const others = { seen: { "item-a": { at: "2026-11-25T08:00:00.000Z", opened: false } } }
    seed({ ...others, expanded: { old: hoursBefore(80).toISOString() } })
    createExpandedStore(localStorage).forgetOld(now)
    expect(storedValue()).toMatchObject(others)
    expect(storedExpanded()).toEqual({})
  })

  test("INV-03 writes nothing when nothing is that old", () => {
    seed({ expanded: { recent: hoursBefore(1).toISOString() } })
    const before = localStorage.getItem(KEY)
    const setItem = vi.spyOn(Storage.prototype, "setItem")
    createExpandedStore(localStorage).forgetOld(now)
    expect(setItem).not.toHaveBeenCalled()
    expect(localStorage.getItem(KEY)).toBe(before)
  })

  test("INV-03 writes nothing when there is no memory at all", () => {
    const setItem = vi.spyOn(Storage.prototype, "setItem")
    createExpandedStore(localStorage).forgetOld(now)
    expect(setItem).not.toHaveBeenCalled()
    expect(localStorage.getItem(KEY)).toBeNull()
  })
})

describe("a phone that remembers nothing never breaks the page (FR-05)", () => {
  const recent = hoursBefore(1).toISOString()

  test.each([
    ["there is no feed:v1 key", null],
    ["feed:v1 is an array", [1, 2]],
    ["feed:v1 is a number", 5],
    ["expanded is a string", { expanded: "post-a" }],
    ["expanded is an array", { expanded: ["post-a"] }],
    ["an entry's time is unreadable", { expanded: { "post-a": "not a time" } }],
    ["an entry's time is not a string", { expanded: { "post-a": 5 } }],
    ["an entry's time is over 40 characters", { expanded: { "post-a": `${recent}${" ".repeat(17)}` } }],
    ["an id is over 64 characters", { expanded: { ["x".repeat(65)]: recent } }],
  ])("FR-05 %s: nothing is remembered and nothing throws", (_name, stored) => {
    if (stored !== null) seed(stored)
    const store = createExpandedStore(localStorage)
    expect(sorted(store.remembered(now))).toEqual([])
    expect(() => store.forgetOld(now)).not.toThrow()
    expect(() => store.remember("post-b", now)).not.toThrow()
  })

  test("FR-05 a feed:v1 value that is not JSON is read as nothing remembered", () => {
    localStorage.setItem(KEY, "{not json")
    const store = createExpandedStore(localStorage)
    expect(sorted(store.remembered(now))).toEqual([])
    expect(() => store.remember("post-a", now)).not.toThrow()
  })

  test("FR-05 an id of exactly 64 characters is remembered", () => {
    const id = "x".repeat(64)
    seed({ expanded: { [id]: recent } })
    expect(sorted(createExpandedStore(localStorage).remembered(now))).toEqual([id])
  })

  test.each([
    ["no storage at all", () => null],
    ["a storage whose getItem and setItem throw", () => blockedStorage()],
  ])("FR-05 with %s every method returns nothing and never throws", (_name, makeStorage) => {
    const store = createExpandedStore(makeStorage())
    expect(() => store.remember("post-a", now)).not.toThrow()
    expect(() => store.forgetOld(now)).not.toThrow()
    expect(sorted(store.remembered(now))).toEqual([])
  })
})

describe("what is read from storage is bounded (INV-03, FR-05)", () => {
  /** 5,000 recent entries, post-0 the newest (one second before now) down to post-4999. */
  function seedFiveThousand() {
    const expanded: Record<string, string> = {}
    for (let i = 0; i < 5000; i += 1) {
      expanded[`post-${i}`] = new Date(now.getTime() - (i + 1) * 1000).toISOString()
    }
    seed({ expanded })
  }

  test("INV-03 with 5,000 recent entries stored, remembered returns at most 200 ids", () => {
    seedFiveThousand()
    const ids = [...createExpandedStore(localStorage).remembered(now)]
    expect(ids.length).toBeGreaterThan(0)
    expect(ids.length).toBeLessThanOrEqual(200)
  })

  test("INV-03 after one remember, the stored map holds exactly the newest 200, including the new id", () => {
    seedFiveThousand()
    createExpandedStore(localStorage).remember("fresh", now)
    const expected = ["fresh", ...Array.from({ length: 199 }, (_unused, i) => `post-${i}`)]
    expect(Object.keys(storedExpanded()).sort()).toEqual(expected.sort())
  })
})
