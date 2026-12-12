import { createPositionStore } from "./storage"

const KEY = "feed:v1"
const HOUR = 60 * 60 * 1000

// Dates are built from local components so these tests pass in any time zone.
const now = new Date(2026, 10, 25, 10, 0)
const hoursBefore = (hours: number) => new Date(now.getTime() - hours * HOUR)
const minutesBefore = (minutes: number) => new Date(now.getTime() - minutes * 60 * 1000)

function storedValue(): Record<string, unknown> {
  return JSON.parse(localStorage.getItem(KEY) ?? "null") as Record<string, unknown>
}

/** A storage whose reads and writes both throw, as when the phone allows no storage. */
function blockedStorage(): Storage {
  const blocked = () => {
    throw new DOMException("The operation is insecure.", "SecurityError")
  }
  return { getItem: blocked, setItem: blocked } as unknown as Storage
}

/** The fields other features keep in feed:v1, which this store must never disturb. */
const others = {
  savedFeed: { feed: { items: [] }, savedAt: "2026-11-25T08:00:00.000Z" },
  seen: { "item-a": { at: "2026-11-25T09:00:00.000Z", opened: false } },
  shown: { "item-a": "2026-11-25T09:00:00.000Z" },
  visit: { id: "visit-1", at: "2026-11-25T09:00:00.000Z", previousAt: null },
}

beforeEach(() => {
  localStorage.clear()
})

afterEach(() => {
  vi.restoreAllMocks()
})

describe("remember keeps one position on the phone and recall returns it (FR-01)", () => {
  test("FR-01 remember stores the item, offset and time in the scroll field of feed:v1", () => {
    const at = new Date(2026, 10, 25, 9, 15)
    createPositionStore(localStorage).remember({ itemId: "item-d", offset: -30 }, at)
    expect(storedValue().scroll).toEqual({ anchorId: "item-d", offset: -30, at: at.toISOString() })
  })

  test("FR-01 a second remember replaces the first", () => {
    const store = createPositionStore(localStorage)
    store.remember({ itemId: "item-d", offset: -30 }, new Date(2026, 10, 25, 9, 15))
    const later = new Date(2026, 10, 25, 9, 45)
    store.remember({ itemId: "item-f", offset: 12 }, later)
    expect(storedValue().scroll).toEqual({ anchorId: "item-f", offset: 12, at: later.toISOString() })
    expect(store.recall(now)).toEqual({ itemId: "item-f", offset: 12 })
  })

  test("FR-01 recall returns a position recorded 10 minutes before", () => {
    const store = createPositionStore(localStorage)
    store.remember({ itemId: "item-d", offset: -30 }, minutesBefore(10))
    expect(store.recall(now)).toEqual({ itemId: "item-d", offset: -30 })
  })

  test("FR-01 a position is remembered across stores over the same storage", () => {
    createPositionStore(localStorage).remember({ itemId: "item-d", offset: -30 }, minutesBefore(10))
    expect(createPositionStore(localStorage).recall(now)).toEqual({ itemId: "item-d", offset: -30 })
  })

  test.each([[-250.5], [-30], [0], [80], [1234.25]])("FR-01 the offset %s round-trips exactly", (offset) => {
    const store = createPositionStore(localStorage)
    store.remember({ itemId: "item-d", offset }, minutesBefore(10))
    expect(store.recall(now)).toEqual({ itemId: "item-d", offset })
  })
})

describe("a position is forgotten 72 hours after it was recorded (INV-02)", () => {
  test.each([[72], [73]])(
    "INV-02 a position recorded %s hours before is not returned and is removed, keeping the other fields",
    (hours) => {
      localStorage.setItem(KEY, JSON.stringify(others))
      const store = createPositionStore(localStorage)
      store.remember({ itemId: "item-d", offset: -30 }, hoursBefore(hours))
      expect(store.recall(now)).toBeNull()
      const after = storedValue()
      expect("scroll" in after).toBe(false)
      expect(after).toEqual(others)
    },
  )

  test("INV-02 a position recorded 71 hours 59 minutes before is kept on the phone but not returned", () => {
    const store = createPositionStore(localStorage)
    const at = new Date(now.getTime() - (71 * 60 + 59) * 60 * 1000)
    store.remember({ itemId: "item-d", offset: -30 }, at)
    expect(store.recall(now)).toBeNull()
    expect(storedValue().scroll).toEqual({ anchorId: "item-d", offset: -30, at: at.toISOString() })
  })
})

describe("recall with nothing remembered writes nothing (INV-01, FR-01)", () => {
  test("FR-01 with no scroll field recall returns null and never writes", () => {
    localStorage.setItem(KEY, JSON.stringify(others))
    const setItem = vi.spyOn(Storage.prototype, "setItem")
    expect(createPositionStore(localStorage).recall(now)).toBeNull()
    expect(setItem).not.toHaveBeenCalled()
    expect(storedValue()).toEqual(others)
  })

  test("FR-01 with an empty storage recall returns null and the storage stays empty", () => {
    const setItem = vi.spyOn(Storage.prototype, "setItem")
    expect(createPositionStore(localStorage).recall(now)).toBeNull()
    expect(setItem).not.toHaveBeenCalled()
    expect(localStorage.length).toBe(0)
  })
})

describe("everything stays on this phone under the single key feed:v1 (INV-01)", () => {
  test("INV-01 every write goes to feed:v1 and no other key is created", () => {
    const setItem = vi.spyOn(Storage.prototype, "setItem")
    const store = createPositionStore(localStorage)
    store.remember({ itemId: "item-d", offset: -30 }, hoursBefore(80))
    store.recall(now)
    store.remember({ itemId: "item-f", offset: 5 }, hoursBefore(1))
    expect(setItem).toHaveBeenCalled()
    expect(setItem.mock.calls.every(([key]) => key === KEY)).toBe(true)
    expect(localStorage.length).toBe(1)
  })

  test("INV-01 savedFeed, seen, shown and visit are kept byte for byte", () => {
    localStorage.setItem(KEY, JSON.stringify(others))
    const store = createPositionStore(localStorage)
    store.remember({ itemId: "item-d", offset: -30 }, hoursBefore(1))
    store.remember({ itemId: "item-f", offset: 5 }, hoursBefore(1))
    store.recall(now)
    const after = storedValue()
    for (const [field, value] of Object.entries(others)) {
      expect(JSON.stringify(after[field])).toBe(JSON.stringify(value))
    }
  })
})

describe("a phone that remembers nothing opens at the top without errors (FR-04)", () => {
  function expectSilentAndEmpty(store: ReturnType<typeof createPositionStore>) {
    expect(() => store.remember({ itemId: "item-d", offset: -30 }, hoursBefore(1))).not.toThrow()
    let anchor: ReturnType<typeof store.recall> | undefined
    expect(() => {
      anchor = store.recall(now)
    }).not.toThrow()
    expect(anchor).toBeNull()
  }

  test("FR-04 with no storage at all", () => {
    expectSilentAndEmpty(createPositionStore(null))
  })

  test("FR-04 with a storage whose getItem and setItem throw a SecurityError", () => {
    expectSilentAndEmpty(createPositionStore(blockedStorage()))
  })

  test("FR-04 with a feed:v1 value that is not JSON", () => {
    localStorage.setItem(KEY, "{not json")
    const store = createPositionStore(localStorage)
    expect(store.recall(now)).toBeNull()
    expect(() => store.remember({ itemId: "item-d", offset: -30 }, hoursBefore(1))).not.toThrow()
  })

  test.each([
    ["anchorId is missing", { offset: -30, at: "2026-11-25T09:00:00.000Z" }],
    ["anchorId is empty", { anchorId: "", offset: -30, at: "2026-11-25T09:00:00.000Z" }],
    ["anchorId is a number", { anchorId: 5, offset: -30, at: "2026-11-25T09:00:00.000Z" }],
    ["offset is missing", { anchorId: "item-d", at: "2026-11-25T09:00:00.000Z" }],
    ["offset is a string", { anchorId: "item-d", offset: "-30", at: "2026-11-25T09:00:00.000Z" }],
    ["offset is not finite", { anchorId: "item-d", offset: null, at: "2026-11-25T09:00:00.000Z" }],
    ["at is missing", { anchorId: "item-d", offset: -30 }],
    ["at cannot be parsed", { anchorId: "item-d", offset: -30, at: "not a time" }],
    ["scroll is a string", "item-d"],
    ["scroll is an array", ["item-d", -30]],
  ])("FR-04 a scroll field of the wrong shape: %s", (_name, scroll) => {
    localStorage.setItem(KEY, JSON.stringify({ ...others, scroll }))
    const store = createPositionStore(localStorage)
    let anchor: ReturnType<typeof store.recall> | undefined
    expect(() => {
      anchor = store.recall(now)
    }).not.toThrow()
    expect(anchor).toBeNull()
  })
})
