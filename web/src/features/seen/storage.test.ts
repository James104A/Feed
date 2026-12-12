import { createSeenStore } from "./storage"

const KEY = "feed:v1"
const HOUR = 60 * 60 * 1000

// Dates are built from local components so these tests pass in any time zone.
const now = new Date(2026, 10, 25, 10, 0)
const hoursBefore = (hours: number, from: Date = now) => new Date(from.getTime() - hours * HOUR)

function storedValue(): Record<string, unknown> {
  return JSON.parse(localStorage.getItem(KEY) ?? "null") as Record<string, unknown>
}

function storedSeen(): Record<string, { at: string; opened: boolean }> {
  return storedValue().seen as Record<string, { at: string; opened: boolean }>
}

function storedShown(): Record<string, string> {
  return storedValue().shown as Record<string, string>
}

/** A storage whose reads and writes both throw, as when the phone allows no storage. */
function blockedStorage(): Storage {
  const blocked = () => {
    throw new DOMException("The operation is insecure.", "SecurityError")
  }
  return { getItem: blocked, setItem: blocked } as unknown as Storage
}

beforeEach(() => {
  localStorage.clear()
})

afterEach(() => {
  vi.restoreAllMocks()
})

describe("markSeen remembers what the reader has seen and opened (FR-01, FR-02)", () => {
  test("FR-01 records an item as seen and not opened", () => {
    const at = new Date(2026, 10, 25, 9, 15)
    createSeenStore(localStorage).markSeen("item-a", at)
    expect(storedSeen()).toEqual({ "item-a": { at: at.toISOString(), opened: false } })
  })

  test("FR-01 a second markSeen of the same item keeps the first time", () => {
    const store = createSeenStore(localStorage)
    const first = new Date(2026, 10, 25, 9, 15)
    store.markSeen("item-a", first)
    store.markSeen("item-a", new Date(2026, 10, 25, 9, 45))
    expect(storedSeen()["item-a"]).toEqual({ at: first.toISOString(), opened: false })
  })

  test("FR-02 opening an item not seen before records it as seen and opened", () => {
    const at = new Date(2026, 10, 25, 9, 15)
    createSeenStore(localStorage).markSeen("item-a", at, { opened: true })
    expect(storedSeen()).toEqual({ "item-a": { at: at.toISOString(), opened: true } })
  })

  test("FR-02 opening a seen item upgrades it to opened and keeps the first time", () => {
    const store = createSeenStore(localStorage)
    const first = new Date(2026, 10, 25, 9, 15)
    store.markSeen("item-a", first)
    store.markSeen("item-a", new Date(2026, 10, 25, 9, 45), { opened: true })
    expect(storedSeen()["item-a"]).toEqual({ at: first.toISOString(), opened: true })
  })

  test("FR-02 an item that was opened stays opened when it is seen again", () => {
    const store = createSeenStore(localStorage)
    const first = new Date(2026, 10, 25, 9, 15)
    store.markSeen("item-a", first, { opened: true })
    store.markSeen("item-a", new Date(2026, 10, 25, 9, 45))
    expect(storedSeen()["item-a"]).toEqual({ at: first.toISOString(), opened: true })
  })

  test("FR-01 a seen item is reported by the next visit", () => {
    const store = createSeenStore(localStorage)
    store.markSeen("item-a", hoursBefore(1))
    const snapshot = store.beginVisit("visit-2", ["item-a", "item-b"], now)
    expect([...snapshot.seenIds]).toEqual(["item-a"])
  })
})

describe("beginVisit tells apart the visits of this phone (FR-01)", () => {
  test("FR-01 the first ever visit has no previous visit", () => {
    const snapshot = createSeenStore(localStorage).beginVisit("visit-1", ["item-a"], now)
    expect(snapshot.previousVisitAt).toBeNull()
    expect(snapshot.seenIds.size).toBe(0)
  })

  test("FR-01 a later visit returns the time the earlier visit began", () => {
    const store = createSeenStore(localStorage)
    const firstVisit = new Date(2026, 10, 25, 9, 0)
    store.beginVisit("visit-1", ["item-a"], firstVisit)
    const snapshot = store.beginVisit("visit-2", ["item-a"], now)
    expect(snapshot.previousVisitAt).toEqual(firstVisit)
  })

  test("FR-01 a repeated call with the same visit id is one visit and returns the same previous visit", () => {
    const store = createSeenStore(localStorage)
    const firstVisit = new Date(2026, 10, 25, 9, 0)
    store.beginVisit("visit-1", ["item-a"], firstVisit)
    const first = store.beginVisit("visit-2", ["item-a"], now)
    const again = store.beginVisit("visit-2", ["item-a"], new Date(2026, 10, 25, 10, 20))
    expect(first.previousVisitAt).toEqual(firstVisit)
    expect(again.previousVisitAt).toEqual(firstVisit)
  })

  test("FR-01 a repeated first visit still has no previous visit", () => {
    const store = createSeenStore(localStorage)
    store.beginVisit("visit-1", ["item-a"], hoursBefore(1))
    expect(store.beginVisit("visit-1", ["item-a"], now).previousVisitAt).toBeNull()
  })

  test("FR-01 a visit is remembered across stores over the same storage", () => {
    const firstVisit = new Date(2026, 10, 25, 9, 0)
    createSeenStore(localStorage).beginVisit("visit-1", ["item-a"], firstVisit)
    const snapshot = createSeenStore(localStorage).beginVisit("visit-2", ["item-a"], now)
    expect(snapshot.previousVisitAt).toEqual(firstVisit)
  })

  test("FR-01 each item not already shown is recorded with the time of the visit", () => {
    const snapshot = createSeenStore(localStorage).beginVisit("visit-1", ["item-a", "item-b"], now)
    expect(storedShown()).toEqual({ "item-a": now.toISOString(), "item-b": now.toISOString() })
    expect(snapshot.firstShownAt.get("item-a")).toEqual(now)
    expect(snapshot.firstShownAt.get("item-b")).toEqual(now)
  })

  test("FR-01 the time an item was first shown is kept by later visits", () => {
    const store = createSeenStore(localStorage)
    const firstVisit = new Date(2026, 10, 25, 9, 0)
    store.beginVisit("visit-1", ["item-a"], firstVisit)
    const snapshot = store.beginVisit("visit-2", ["item-a", "item-b"], now)
    expect(storedShown()).toEqual({
      "item-a": firstVisit.toISOString(),
      "item-b": now.toISOString(),
    })
    expect(snapshot.firstShownAt.get("item-a")).toEqual(firstVisit)
    expect(snapshot.firstShownAt.get("item-b")).toEqual(now)
  })
})

describe("memory is forgotten 72 hours after it was recorded (INV-02)", () => {
  test("INV-02 seen entries 72 hours old or more are removed from storage and from the snapshot", () => {
    const store = createSeenStore(localStorage)
    store.markSeen("exactly-72h", hoursBefore(72))
    store.markSeen("older-than-72h", hoursBefore(73))
    const snapshot = store.beginVisit("visit-1", [], now)
    expect(storedSeen()).toEqual({})
    expect(snapshot.seenIds.has("exactly-72h")).toBe(false)
    expect(snapshot.seenIds.has("older-than-72h")).toBe(false)
  })

  test("INV-02 a seen entry 71 hours 59 minutes old is kept", () => {
    const store = createSeenStore(localStorage)
    const at = new Date(now.getTime() - (71 * 60 + 59) * 60 * 1000)
    store.markSeen("almost-72h", at)
    const snapshot = store.beginVisit("visit-1", [], now)
    expect(storedSeen()["almost-72h"]).toEqual({ at: at.toISOString(), opened: false })
    expect(snapshot.seenIds.has("almost-72h")).toBe(true)
  })

  test("INV-02 shown entries 72 hours old or more are removed from storage and from the snapshot", () => {
    const store = createSeenStore(localStorage)
    store.beginVisit("visit-1", ["old-a", "old-b"], hoursBefore(72))
    const snapshot = store.beginVisit("visit-2", [], now)
    expect(storedShown()).toEqual({})
    expect(snapshot.firstShownAt.size).toBe(0)
  })

  test("INV-02 a shown entry 71 hours 59 minutes old is kept", () => {
    const store = createSeenStore(localStorage)
    const at = new Date(now.getTime() - (71 * 60 + 59) * 60 * 1000)
    store.beginVisit("visit-1", ["recent"], at)
    const snapshot = store.beginVisit("visit-2", [], now)
    expect(storedShown()).toEqual({ recent: at.toISOString() })
    expect(snapshot.firstShownAt.get("recent")).toEqual(at)
  })

  test("INV-02 old and recent entries are told apart in one visit", () => {
    const store = createSeenStore(localStorage)
    store.markSeen("old", hoursBefore(73))
    store.markSeen("recent", hoursBefore(71))
    const snapshot = store.beginVisit("visit-1", [], now)
    expect(Object.keys(storedSeen())).toEqual(["recent"])
    expect([...snapshot.seenIds]).toEqual(["recent"])
  })
})

describe("everything stays on this phone under the single key feed:v1 (INV-01)", () => {
  test("INV-01 every write goes to feed:v1 and no other key is created", () => {
    const setItem = vi.spyOn(Storage.prototype, "setItem")
    const store = createSeenStore(localStorage)
    store.beginVisit("visit-1", ["item-a"], hoursBefore(1))
    store.markSeen("item-a", hoursBefore(1))
    store.markSeen("item-a", hoursBefore(1), { opened: true })
    store.beginVisit("visit-2", ["item-a", "item-b"], now)
    expect(setItem).toHaveBeenCalled()
    expect(setItem.mock.calls.every(([key]) => key === KEY)).toBe(true)
    expect(localStorage.length).toBe(1)
  })

  test("INV-01 keeps savedFeed and any other field already in feed:v1 untouched", () => {
    const others = {
      savedFeed: { feed: { items: [] }, savedAt: "2026-11-25T08:00:00.000Z" },
      somethingElse: { count: 3 },
    }
    localStorage.setItem(KEY, JSON.stringify(others))
    const store = createSeenStore(localStorage)
    store.beginVisit("visit-1", ["item-a"], hoursBefore(1))
    store.markSeen("item-a", hoursBefore(1), { opened: true })
    store.beginVisit("visit-2", ["item-a"], now)
    expect(storedValue()).toMatchObject(others)
    expect(storedSeen()["item-a"]).toBeDefined()
  })
})

describe("a phone that remembers nothing shows every item as unseen without errors (FR-05)", () => {
  const empty = { seenIds: new Set<string>(), firstShownAt: new Map<string, Date>(), previousVisitAt: null }

  function expectEmptyAndSilent(store: ReturnType<typeof createSeenStore>) {
    expect(() => store.markSeen("item-a", hoursBefore(1))).not.toThrow()
    expect(() => store.markSeen("item-a", hoursBefore(1), { opened: true })).not.toThrow()
    let snapshot: ReturnType<typeof store.beginVisit> | undefined
    expect(() => {
      snapshot = store.beginVisit("visit-1", ["item-a"], now)
    }).not.toThrow()
    expect(snapshot?.seenIds.size).toBe(empty.seenIds.size)
    expect(snapshot?.firstShownAt.size).toBe(empty.firstShownAt.size)
    expect(snapshot?.previousVisitAt).toBeNull()
  }

  test("FR-05 with no storage at all", () => {
    expectEmptyAndSilent(createSeenStore(null))
  })

  test("FR-05 with a storage whose getItem and setItem throw", () => {
    expectEmptyAndSilent(createSeenStore(blockedStorage()))
  })

  test("FR-05 with a feed:v1 value that is not JSON", () => {
    localStorage.setItem(KEY, "{not json")
    const snapshot = createSeenStore(localStorage).beginVisit("visit-1", ["item-a"], now)
    expect(snapshot.seenIds.size).toBe(0)
    expect(snapshot.firstShownAt.size).toBe(0)
    expect(snapshot.previousVisitAt).toBeNull()
    expect(() => createSeenStore(localStorage).markSeen("item-a", now)).not.toThrow()
  })

  test.each([
    ["seen is a string", { seen: "nope" }],
    ["seen entries are not records", { seen: { "item-a": "2026-11-25T09:00:00.000Z" } }],
    ["seen entry has an unreadable time", { seen: { "item-a": { at: "not a time", opened: false } } }],
    ["shown is an array", { shown: ["item-a"] }],
    ["shown holds a number", { shown: { "item-a": 5 } }],
    ["visit is a number", { visit: 5 }],
    ["visit has no id", { visit: { at: "2026-11-25T09:00:00.000Z", previousAt: null } }],
  ])("FR-05 a feed:v1 value whose memory has the wrong shape: %s", (_name, stored) => {
    localStorage.setItem(KEY, JSON.stringify(stored))
    const store = createSeenStore(localStorage)
    let snapshot: ReturnType<typeof store.beginVisit> | undefined
    expect(() => {
      snapshot = store.beginVisit("visit-1", ["item-b"], now)
    }).not.toThrow()
    expect(snapshot?.seenIds.size).toBe(0)
    expect(snapshot?.firstShownAt.get("item-a")).toBeUndefined()
    expect(snapshot?.previousVisitAt).toBeNull()
    expect(() => store.markSeen("item-b", now)).not.toThrow()
  })
})
