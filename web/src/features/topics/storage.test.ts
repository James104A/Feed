import { createTopicStore } from "./storage"

const KEY = "feed:v1"
const HOUR = 60 * 60 * 1000
const MINUTE = 60 * 1000

// Dates are built from local components so these tests pass in any time zone.
const at = new Date(2026, 10, 25, 10, 0)
const after = (ms: number, from: Date = at) => new Date(from.getTime() + ms)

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

beforeEach(() => {
  localStorage.clear()
})

afterEach(() => {
  vi.restoreAllMocks()
})

describe("the topic store remembers one choice (FR-04)", () => {
  test("FR-04 with nothing stored, nothing is remembered, which means All", () => {
    expect(createTopicStore(localStorage).remembered(at)).toBeNull()
  })

  test("FR-04 a remembered topic is returned on the next visit", () => {
    const store = createTopicStore(localStorage)
    store.remember("nfl", at)
    expect(store.remembered(after(HOUR))).toBe("nfl")
  })

  test("FR-04 the choice is stored as topicChoice with the topic id and the time", () => {
    createTopicStore(localStorage).remember("nfl", at)
    expect(storedValue().topicChoice).toEqual({ id: "nfl", at: at.toISOString() })
  })

  test("FR-04 choosing All stores a null id and is remembered as All", () => {
    const store = createTopicStore(localStorage)
    store.remember(null, at)
    expect(storedValue().topicChoice).toEqual({ id: null, at: at.toISOString() })
    expect(store.remembered(after(HOUR))).toBeNull()
  })

  test("FR-04 a later choice replaces the earlier one", () => {
    const store = createTopicStore(localStorage)
    store.remember("nfl", at)
    store.remember("ai", after(HOUR))
    expect(store.remembered(after(2 * HOUR))).toBe("ai")
    store.remember(null, after(3 * HOUR))
    expect(store.remembered(after(4 * HOUR))).toBeNull()
  })

  test("FR-04 a choice is read by a store made later over the same storage", () => {
    createTopicStore(localStorage).remember("ai", at)
    expect(createTopicStore(localStorage).remembered(after(HOUR))).toBe("ai")
  })
})

describe("a choice is forgotten after 72 hours (ADR-0003, FR-04)", () => {
  test("FR-04 a choice 72 hours old is not remembered", () => {
    const store = createTopicStore(localStorage)
    store.remember("nfl", at)
    expect(store.remembered(after(72 * HOUR))).toBeNull()
  })

  test("FR-04 a choice older than 72 hours is not remembered", () => {
    const store = createTopicStore(localStorage)
    store.remember("nfl", at)
    expect(store.remembered(after(73 * HOUR))).toBeNull()
  })

  test("FR-04 a choice 71 hours 59 minutes old is remembered", () => {
    const store = createTopicStore(localStorage)
    store.remember("nfl", at)
    expect(store.remembered(after(72 * HOUR - MINUTE))).toBe("nfl")
  })

  test("FR-04 remembering the same topic again later renews the choice", () => {
    const store = createTopicStore(localStorage)
    store.remember("nfl", at)
    const renewed = after(60 * HOUR)
    store.remember("nfl", renewed)
    expect(store.remembered(after(100 * HOUR))).toBe("nfl")
    expect(storedValue().topicChoice).toEqual({ id: "nfl", at: renewed.toISOString() })
  })
})

describe("the choice shares the single key feed:v1 (ADR-0003, FR-04)", () => {
  test("FR-04 every write goes to the key feed:v1 and no other", () => {
    const setItem = vi.spyOn(Storage.prototype, "setItem")
    const store = createTopicStore(localStorage)
    store.remember("nfl", at)
    store.remember(null, after(HOUR))
    expect(setItem).toHaveBeenCalledTimes(2)
    expect(setItem.mock.calls.map(([key]) => key)).toEqual([KEY, KEY])
  })

  test("FR-04 the other fields in feed:v1 are kept byte for byte", () => {
    const others = {
      savedFeed: { savedAt: at.toISOString(), feed: { items: [{ id: "a", title: "A é ☃" }] } },
      seen: { "item-a": { at: at.toISOString(), opened: true } },
      shown: { "item-a": at.toISOString() },
      visit: { id: "visit-1", at: at.toISOString(), previousAt: null },
    }
    localStorage.setItem(KEY, JSON.stringify(others))
    createTopicStore(localStorage).remember("nfl", at)
    const stored = storedValue()
    const { topicChoice, ...rest } = stored
    expect(topicChoice).toEqual({ id: "nfl", at: at.toISOString() })
    expect(JSON.stringify(rest)).toBe(JSON.stringify(others))
  })

  test("FR-04 reading a choice writes nothing", () => {
    localStorage.setItem(KEY, JSON.stringify({ topicChoice: { id: "nfl", at: at.toISOString() } }))
    const setItem = vi.spyOn(Storage.prototype, "setItem")
    expect(createTopicStore(localStorage).remembered(after(HOUR))).toBe("nfl")
    expect(setItem).not.toHaveBeenCalled()
  })
})

describe("nothing usable remembered means All, and nothing throws (FR-05)", () => {
  test("FR-05 with no storage at all, remembered is All and remember does not throw", () => {
    const store = createTopicStore(null)
    expect(() => store.remember("nfl", at)).not.toThrow()
    expect(store.remembered(after(HOUR))).toBeNull()
  })

  test("FR-05 with a storage that throws SecurityError, nothing throws and All is returned", () => {
    const store = createTopicStore(blockedStorage())
    expect(() => store.remember("nfl", at)).not.toThrow()
    expect(store.remembered(after(HOUR))).toBeNull()
  })

  test("FR-05 a feed:v1 value that is not JSON gives All and remember does not throw", () => {
    localStorage.setItem(KEY, "{not json")
    const store = createTopicStore(localStorage)
    expect(store.remembered(at)).toBeNull()
    expect(() => store.remember("nfl", at)).not.toThrow()
  })

  test.each([
    ["an id that is a number", { id: 7, at: at.toISOString() }],
    ["an id that is an object", { id: { name: "nfl" }, at: at.toISOString() }],
    ["a missing id", { at: at.toISOString() }],
    ["a time that is not a time", { id: "nfl", at: "not a time" }],
    ["a time that is a number", { id: "nfl", at: 12345 }],
    ["a missing time", { id: "nfl" }],
    ["a choice that is a string", "nfl"],
    ["a choice that is null", null],
  ])("FR-05 a topicChoice with %s is ignored", (_name, topicChoice) => {
    localStorage.setItem(KEY, JSON.stringify({ topicChoice }))
    expect(createTopicStore(localStorage).remembered(after(HOUR))).toBeNull()
  })
})
