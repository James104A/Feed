import { createPositionStore } from "./storage"

const KEY = "feed:v1"
const MINUTE = 60 * 1000
const HOUR = 60 * MINUTE

// Dates are built from local components so these tests pass in any time zone.
const now = new Date(2026, 11, 7, 10, 0)
const before = (ms: number) => new Date(now.getTime() - ms)

/** The fields other features keep in feed:v1, which this store must never disturb. */
const others = {
  savedFeed: { feed: { items: [] }, savedAt: "2026-12-07T08:00:00.000Z" },
  seen: { "item-a": { at: "2026-12-07T09:00:00.000Z", opened: false } },
  shown: { "item-a": "2026-12-07T09:00:00.000Z" },
  visit: { id: "visit-1", at: "2026-12-07T09:00:00.000Z", previousAt: null },
}

function storedValue(): Record<string, unknown> {
  return JSON.parse(localStorage.getItem(KEY) ?? "null") as Record<string, unknown>
}

/** Remembers card F at the given time over feed:v1 that already holds the other features' fields. */
function rememberedAt(at: Date) {
  localStorage.setItem(KEY, JSON.stringify(others))
  const store = createPositionStore(localStorage)
  store.remember({ itemId: "item-f", offset: -30 }, at)
  return store
}

beforeEach(() => {
  localStorage.clear()
})

afterEach(() => {
  vi.restoreAllMocks()
})

describe("SLICE-028 the position is returned to only within 30 minutes (FR-01)", () => {
  test.each([
    ["20 minutes", 20 * MINUTE],
    ["29 minutes 59.999 seconds", 30 * MINUTE - 1],
  ])("FR-01 a position recorded %s before is returned", (_name, ms) => {
    const store = rememberedAt(before(ms))
    expect(store.recall(now)).toEqual({ itemId: "item-f", offset: -30 })
  })
})

describe("SLICE-028 a position left 30 minutes or more ago is not returned and stays (FR-02, INV-01)", () => {
  test.each([
    ["exactly 30 minutes", 30 * MINUTE],
    ["31 minutes", 31 * MINUTE],
    ["71 hours 59 minutes", 71 * HOUR + 59 * MINUTE],
  ])(
    "FR-02 INV-01 a position recorded %s before is not returned and the scroll field is untouched",
    (_name, ms) => {
      const store = rememberedAt(before(ms))
      const raw = localStorage.getItem(KEY)
      const setItem = vi.spyOn(Storage.prototype, "setItem")
      expect(store.recall(now)).toBeNull()
      expect(setItem).not.toHaveBeenCalled()
      expect(localStorage.getItem(KEY)).toBe(raw)
    },
  )
})

describe("SLICE-028 a position 72 hours old or more is still forgotten (FR-02)", () => {
  test.each([
    ["72 hours", 72 * HOUR],
    ["73 hours", 73 * HOUR],
  ])(
    "FR-02 a position recorded %s before is not returned and is removed, keeping the other fields",
    (_name, ms) => {
      const store = rememberedAt(before(ms))
      expect(store.recall(now)).toBeNull()
      const after = storedValue()
      expect("scroll" in after).toBe(false)
      expect(after).toEqual(others)
    },
  )
})

describe("SLICE-028 a remembered time later than now is not returned to (FR-01, INV-01)", () => {
  test.each([
    ["1 millisecond", new Date(now.getTime() + 1)],
    ["1 minute", new Date(now.getTime() + MINUTE)],
    ["the year 2099", new Date("2099-01-01T00:00:00.000Z")],
  ])(
    "FR-01 INV-01 a position recorded %s after now is not returned, does not throw and is left as it was",
    (_name, at) => {
      const store = rememberedAt(at)
      const raw = localStorage.getItem(KEY)
      const setItem = vi.spyOn(Storage.prototype, "setItem")
      let anchor: ReturnType<typeof store.recall> | undefined
      expect(() => {
        anchor = store.recall(now)
      }).not.toThrow()
      expect(anchor).toBeNull()
      expect(setItem).not.toHaveBeenCalled()
      expect(localStorage.getItem(KEY)).toBe(raw)
    },
  )
})
