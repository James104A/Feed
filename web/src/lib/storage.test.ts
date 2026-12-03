import {
  FEED_KEY,
  FORGET_AFTER_MS,
  browserStorage,
  isRecord,
  isTime,
  readStored,
  writeStored,
} from "@/lib/storage"
import { blockedStorage } from "@/test/blockedStorage"

// INV-01: the one shared module that owns the `feed:v1` key, which stays on the phone.

/** A storage that reads normally but whose writes fail as a full storage does. */
function fullStorage(): Storage {
  return {
    getItem: () => null,
    setItem: () => {
      throw new DOMException("The quota has been exceeded.", "QuotaExceededError")
    },
  } as unknown as Storage
}

beforeEach(() => {
  localStorage.clear()
})

afterEach(() => {
  vi.restoreAllMocks()
})

describe("INV-01 the shared feed:v1 constants", () => {
  test("INV-01 the key is feed:v1 and memory is forgotten after 72 hours", () => {
    expect(FEED_KEY).toBe("feed:v1")
    expect(FORGET_AFTER_MS).toBe(72 * 60 * 60 * 1000)
  })
})

describe("INV-01 readStored", () => {
  test("INV-01 gives no object and readable when nothing is stored", () => {
    expect(readStored(localStorage)).toEqual({ stored: null, readable: true })
  })

  test("INV-01 gives the stored object and readable", () => {
    localStorage.setItem(FEED_KEY, JSON.stringify({ seen: {}, scroll: 4 }))
    expect(readStored(localStorage)).toEqual({ stored: { seen: {}, scroll: 4 }, readable: true })
  })

  test.each([
    ["text that is not JSON", () => localStorage.setItem(FEED_KEY, "{not json")],
    ["a JSON array", () => localStorage.setItem(FEED_KEY, "[1, 2]")],
    ["a JSON number", () => localStorage.setItem(FEED_KEY, "42")],
  ])("INV-01 gives no object and unreadable for %s", (_name, seed) => {
    seed()
    expect(readStored(localStorage)).toEqual({ stored: null, readable: false })
  })

  test("INV-01 gives no object and unreadable for a storage that throws, and never throws", () => {
    expect(readStored(blockedStorage())).toEqual({ stored: null, readable: false })
  })
})

describe("INV-01 writeStored", () => {
  test("INV-01 writes the whole object under feed:v1 and returns true", () => {
    const stored = { visits: [], seen: { a: 1 } }
    expect(writeStored(localStorage, stored)).toBe(true)
    expect(JSON.parse(localStorage.getItem(FEED_KEY) ?? "null")).toEqual(stored)
  })

  test.each([
    ["a blocked storage", () => blockedStorage()],
    ["a full storage", () => fullStorage()],
  ])("INV-01 returns false without throwing for %s", (_name, makeStorage) => {
    expect(writeStored(makeStorage(), { visits: [] })).toBe(false)
  })
})

describe("INV-01 isRecord", () => {
  test("INV-01 accepts only plain objects", () => {
    expect(isRecord({})).toBe(true)
    expect(isRecord({ a: 1 })).toBe(true)
    expect(isRecord([])).toBe(false)
    expect(isRecord(null)).toBe(false)
    expect(isRecord("text")).toBe(false)
    expect(isRecord(3)).toBe(false)
  })
})

describe("INV-01 isTime", () => {
  test("INV-01 accepts an ISO time string", () => {
    expect(isTime(new Date(2026, 11, 3, 10, 0, 0).toISOString())).toBe(true)
  })

  test("INV-01 refuses a string Date.parse cannot read and a number", () => {
    expect(isTime("not a time")).toBe(false)
    expect(isTime(1764756000000)).toBe(false)
  })

  test("INV-01 bounds the string at 40 characters: a valid time padded to 41 or more is refused", () => {
    // Extra zeros in the fraction keep the time readable at any length.
    const padded = (length: number) => `2026-12-03T10:00:00.${"0".repeat(length - 21)}Z`
    expect(Number.isNaN(Date.parse(padded(41)))).toBe(false)
    expect(isTime(padded(40))).toBe(true)
    expect(isTime(padded(41))).toBe(false)
    expect(isTime(padded(100_000))).toBe(false)
  })
})

describe("INV-01 browserStorage", () => {
  test("INV-01 returns window.localStorage", () => {
    expect(browserStorage()).toBe(window.localStorage)
  })

  test("INV-01 returns null when reading window.localStorage throws", () => {
    vi.spyOn(window, "localStorage", "get").mockImplementation(() => {
      throw new DOMException("The operation is insecure.", "SecurityError")
    })
    expect(browserStorage()).toBeNull()
  })
})
