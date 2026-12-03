import { createVisitStore, formatVisitStats } from "@/features/visits/storage"
import { FEED_KEY } from "@/lib/storage"
import { blockedStorage } from "@/test/blockedStorage"

// The visit store: when the reader opened Feed and for how long, kept on the phone only (INV-01).
// Times are built from local date parts, so the tests pass in any time zone.

/** Thursday 3 December 2026, 10:00 local. This week began on Monday 30 November, 00:00 local. */
const NOW = new Date(2026, 11, 3, 10, 0, 0)
const MINUTE = 60 * 1000
const DAY_MS = 24 * 60 * 60 * 1000

/** A local time; `month` counts from 0, so November is 10 and December is 11. */
function local(month: number, day: number, hour = 0, minute = 0): Date {
  return new Date(2026, month, day, hour, minute, 0)
}

function finished(at: Date, minutes: number) {
  return { at: at.toISOString(), ms: minutes * MINUTE }
}

function open(at: Date) {
  return { at: at.toISOString(), ms: null }
}

/** Puts `visits` (and any other fields) under feed:v1, as an earlier visit would have left them. */
function seed(visits: unknown, others: Record<string, unknown> = {}): void {
  localStorage.setItem(FEED_KEY, JSON.stringify({ ...others, visits }))
}

function storedObject(): Record<string, unknown> {
  return JSON.parse(localStorage.getItem(FEED_KEY) ?? "{}") as Record<string, unknown>
}

function storedVisits(): { at: string; ms: number | null }[] {
  return storedObject().visits as { at: string; ms: number | null }[]
}

function storedTimes(): string[] {
  return storedVisits().map((visit) => visit.at)
}

beforeEach(() => {
  localStorage.clear()
})

afterEach(() => {
  vi.restoreAllMocks()
})

describe("FR-02 a visit starts when Feed opens", () => {
  test("FR-02 begin on an empty phone records one open visit and counts it", () => {
    const stats = createVisitStore(localStorage).begin(NOW)

    expect(stats).toEqual({ today: 1, week: 1, averageMinutes: 0 })
    expect(storedVisits()).toEqual([{ at: NOW.toISOString(), ms: null }])
  })

  test("FR-02 INV-01 begin keeps every other field of feed:v1 as it was", () => {
    const others = {
      savedFeed: { feed: { items: [] }, savedAt: "2026-12-03T09:00:00.000Z" },
      seen: { a: { at: "2026-12-02T09:00:00.000Z", opened: true } },
      scroll: { anchorId: "x", offset: 3, at: "2026-12-02T09:00:00.000Z" },
      topicChoice: { id: "ai", at: "2026-12-02T09:00:00.000Z" },
    }
    seed([], others)

    createVisitStore(localStorage).begin(NOW)

    const after = storedObject()
    expect(after.savedFeed).toEqual(others.savedFeed)
    expect(after.seen).toEqual(others.seen)
    expect(after.scroll).toEqual(others.scroll)
    expect(after.topicChoice).toEqual(others.topicChoice)
    expect(after.visits).toEqual([{ at: NOW.toISOString(), ms: null }])
  })

  test("FR-02 a second begin on the same store while its visit is open adds nothing", () => {
    const store = createVisitStore(localStorage)
    const first = store.begin(NOW)
    const second = store.begin(NOW)

    expect(storedVisits()).toHaveLength(1)
    expect(second).toEqual(first)
  })

  test("FR-02 when the stored visit is gone, the same store's begin records a new visit", () => {
    const store = createVisitStore(localStorage)
    store.begin(NOW)
    localStorage.clear()

    const later = new Date(NOW.getTime() + MINUTE)
    store.begin(later)

    expect(storedVisits()).toEqual([{ at: later.toISOString(), ms: null }])
  })
})

describe("FR-03 the length is recorded when Feed is hidden or closed", () => {
  test("FR-03 finish records the length of the visit that began", () => {
    const store = createVisitStore(localStorage)
    store.begin(NOW)
    store.finish(new Date(NOW.getTime() + 7 * MINUTE))

    expect(storedVisits()).toEqual([{ at: NOW.toISOString(), ms: 420000 }])
  })

  test("FR-03 a second finish changes nothing", () => {
    const store = createVisitStore(localStorage)
    store.begin(NOW)
    store.finish(new Date(NOW.getTime() + 7 * MINUTE))
    const after = localStorage.getItem(FEED_KEY)

    store.finish(new Date(NOW.getTime() + 9 * MINUTE))

    expect(localStorage.getItem(FEED_KEY)).toBe(after)
  })

  test("FR-03 finish with no open visit changes nothing", () => {
    // Another page load left an open visit; this store never began one.
    seed([open(local(11, 2, 9))], { scroll: { anchorId: "x" } })
    const before = localStorage.getItem(FEED_KEY)

    createVisitStore(localStorage).finish(NOW)

    expect(localStorage.getItem(FEED_KEY)).toBe(before)
  })

  test("FR-03 finish on an empty phone stores nothing", () => {
    createVisitStore(localStorage).finish(NOW)

    expect(localStorage.getItem(FEED_KEY)).toBeNull()
  })

  test("FR-03 a begin after finish records a new visit", () => {
    const store = createVisitStore(localStorage)
    store.begin(NOW)
    store.finish(new Date(NOW.getTime() + 7 * MINUTE))
    const back = new Date(NOW.getTime() + 10 * MINUTE)

    const stats = store.begin(back)

    expect(storedVisits()).toEqual([
      { at: NOW.toISOString(), ms: 420000 },
      { at: back.toISOString(), ms: null },
    ])
    expect(stats).toEqual({ today: 2, week: 2, averageMinutes: 7 })
  })

  test("FR-03 a visit finished 30 hours after it began stores the 24-hour cap", () => {
    const store = createVisitStore(localStorage)
    store.begin(NOW)
    store.finish(new Date(NOW.getTime() + 30 * 60 * MINUTE))

    expect(storedVisits()).toEqual([{ at: NOW.toISOString(), ms: DAY_MS }])
  })

  test("FR-03 a clock that went back stores a length of 0", () => {
    const store = createVisitStore(localStorage)
    store.begin(NOW)
    store.finish(new Date(NOW.getTime() - 5 * MINUTE))

    expect(storedVisits()).toEqual([{ at: NOW.toISOString(), ms: 0 }])
  })

  test("FR-03 FR-04 finishing in a new week drops the old week's records, the visit included", () => {
    const store = createVisitStore(localStorage)
    store.begin(local(11, 6, 23, 50))

    store.finish(local(11, 7, 0, 10))

    expect(storedVisits()).toEqual([])
  })
})

describe("FR-04 counting visits", () => {
  test("FR-04 today counts visits since local midnight and this week since Monday 00:00 local", () => {
    seed([
      finished(local(10, 30, 0, 0), 5), // Monday 00:00, this week
      finished(local(11, 2, 23, 59), 5), // Wednesday 23:59, this week but not today
      finished(local(11, 3, 0, 0), 5), // Thursday 00:00, today
      finished(local(11, 3, 9, 59), 5), // today
    ])

    const stats = createVisitStore(localStorage).begin(NOW)

    expect(stats).toEqual({ today: 3, week: 5, averageMinutes: 5 })
  })

  test("FR-04 INV-01 begin removes records from before Monday 00:00 and keeps Monday 00:00", () => {
    seed([finished(local(10, 29, 23, 59), 5), finished(local(10, 30, 0, 0), 5)])

    createVisitStore(localStorage).begin(NOW)

    expect(storedTimes()).toEqual([local(10, 30, 0, 0).toISOString(), NOW.toISOString()])
  })

  test("FR-04 INV-01 on Monday 00:30 every record of the week before is removed", () => {
    seed([
      finished(local(10, 30, 9, 0), 5),
      finished(local(11, 3, 9, 0), 5),
      finished(local(11, 6, 23, 59), 5),
    ])
    const monday = local(11, 7, 0, 30)

    const stats = createVisitStore(localStorage).begin(monday)

    expect(storedVisits()).toEqual([{ at: monday.toISOString(), ms: null }])
    expect(stats).toEqual({ today: 1, week: 1, averageMinutes: 0 })
  })

  test.each([
    ["4, 6, 5, 5 and 5 minutes", [4, 6, 5, 5, 5], 5],
    ["1 and 2 minutes, rounding 1.5 up", [1, 2], 2],
    ["no finished visit", [], 0],
  ])(
    "FR-04 the average over this week's finished visits of %s, in whole minutes",
    (_name, minutes, average) => {
      seed(minutes.map((length, index) => finished(local(10, 30 + index, 20, 0), length)))

      const stats = createVisitStore(localStorage).begin(NOW)

      expect(stats?.averageMinutes).toBe(average)
      expect(stats?.week).toBe(minutes.length + 1)
    },
  )

  test("FR-04 an open visit is counted but not averaged", () => {
    seed([finished(local(10, 30, 20, 0), 6), open(local(11, 1, 20, 0))])

    const stats = createVisitStore(localStorage).begin(NOW)

    expect(stats).toEqual({ today: 1, week: 3, averageMinutes: 6 })
  })

  test("FR-04 a visit finished on an earlier week is not averaged into this week", () => {
    seed([finished(local(10, 29, 23, 59), 50), finished(local(10, 30, 0, 0), 2)])

    const stats = createVisitStore(localStorage).begin(NOW)

    expect(stats?.averageMinutes).toBe(2)
  })

  test("FR-04 formatVisitStats gives the footer text exactly", () => {
    expect(formatVisitStats({ today: 3, week: 6, averageMinutes: 5 })).toBe(
      "3 visits today · 6 this week · avg 5 min",
    )
    expect(formatVisitStats({ today: 1, week: 1, averageMinutes: 0 })).toBe(
      "1 visits today · 1 this week · avg 0 min",
    )
  })
})

describe("INV-01 FR-04 limits on what is read back from storage", () => {
  test("FR-04 only the last 1,000 stored entries are looked at", () => {
    const early = Array.from({ length: 200 }, () => finished(local(11, 3, 8, 0), 1))
    const recent = Array.from({ length: 998 }, (_, index) => finished(local(10, 30, 0, index), 1))
    // Two records dated tomorrow are dropped, so 998 valid records are among the last 1,000.
    const future = [finished(local(11, 4, 8, 0), 1), finished(local(11, 4, 9, 0), 1)]
    seed([...early, ...recent, ...future])

    const stats = createVisitStore(localStorage).begin(NOW)

    expect(stats).toEqual({ today: 1, week: 999, averageMinutes: 1 })
    expect(storedVisits()).toHaveLength(999)
    expect(storedTimes()).not.toContain(local(11, 3, 8, 0).toISOString())
  })

  test("FR-04 at most 1,000 entries are written back, the newest", () => {
    seed(Array.from({ length: 1000 }, (_, index) => finished(local(10, 30, 0, index), 1)))

    createVisitStore(localStorage).begin(NOW)

    const times = storedTimes()
    expect(times).toHaveLength(1000)
    expect(times[0]).toBe(local(10, 30, 0, 1).toISOString())
    expect(times[999]).toBe(NOW.toISOString())
  })

  test("FR-04 a record whose time is not a time, is longer than 40 characters or is in the future is dropped", () => {
    const longTime = `2026-12-03T08:00:00.${"0".repeat(30)}Z`
    expect(longTime.length).toBeGreaterThan(40)
    expect(Number.isNaN(Date.parse(longTime))).toBe(false)
    seed([
      { at: "not a time", ms: 60000 },
      { at: longTime, ms: 60000 },
      { at: 12345, ms: 60000 },
      { at: null, ms: 60000 },
      finished(new Date(NOW.getTime() + MINUTE), 1),
      finished(local(11, 2, 8, 0), 3),
    ])

    const stats = createVisitStore(localStorage).begin(NOW)

    expect(stats).toEqual({ today: 1, week: 2, averageMinutes: 3 })
    expect(storedTimes()).toEqual([local(11, 2, 8, 0).toISOString(), NOW.toISOString()])
  })

  test("FR-04 a record whose length is unusable counts as a visit with no known length", () => {
    seed([
      finished(local(10, 30, 8, 0), 6),
      { at: local(10, 30, 9, 0).toISOString(), ms: "ninety" },
      { at: local(10, 30, 10, 0).toISOString(), ms: -1 },
      { at: local(10, 30, 11, 0).toISOString(), ms: DAY_MS + 1 },
      { at: local(10, 30, 12, 0).toISOString(), ms: 1e308 },
    ])

    const stats = createVisitStore(localStorage).begin(NOW)

    expect(stats).toEqual({ today: 1, week: 6, averageMinutes: 6 })
  })

  test("FR-04 a length of exactly 24 hours is kept and averaged", () => {
    seed([{ at: local(10, 30, 8, 0).toISOString(), ms: DAY_MS }])

    const stats = createVisitStore(localStorage).begin(NOW)

    expect(stats?.averageMinutes).toBe(24 * 60)
  })

  test.each([
    ["a very long string", "x".repeat(200_000)],
    ["an object", { at: NOW.toISOString(), ms: 1 }],
    ["a number", 7],
    ["null", null],
  ])("FR-04 a visits value that is %s counts as no visits", (_name, value) => {
    seed(value, { seen: { a: 1 } })

    const stats = createVisitStore(localStorage).begin(NOW)

    expect(stats).toEqual({ today: 1, week: 1, averageMinutes: 0 })
    expect(storedVisits()).toEqual([{ at: NOW.toISOString(), ms: null }])
    expect(storedObject().seen).toEqual({ a: 1 })
  })
})

describe("FR-05 a phone that remembers nothing", () => {
  /** A storage that reads fine but refuses every write, as a full storage does. */
  function fullStorage(): Storage {
    vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => {
      throw new DOMException("The quota has been exceeded.", "QuotaExceededError")
    })
    return localStorage
  }

  test.each([
    ["no storage at all", () => null],
    ["a storage whose getItem and setItem throw a SecurityError", () => blockedStorage()],
    ["a full storage whose setItem throws a QuotaExceededError", fullStorage],
  ])("FR-05 INV-01 with %s, begin gives no stats and begin and finish never throw", (_name, makeStorage) => {
    const store = createVisitStore(makeStorage())

    expect(store.begin(NOW)).toBeNull()
    expect(() => store.finish(new Date(NOW.getTime() + MINUTE))).not.toThrow()
    expect(store.begin(new Date(NOW.getTime() + 2 * MINUTE))).toBeNull()
  })
})
