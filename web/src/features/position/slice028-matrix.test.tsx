import { screen } from "@testing-library/react"
import { createSeenStore } from "@/features/seen/storage"
import { fakeLayout } from "@/test/fakeLayout"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { renderFeed } from "@/test/renderFeed"
import { feedSchemaErrors } from "@/test/schema"
import { createPositionStore } from "./storage"

// Decision matrix of SLICE-028, rules R1 to R3 (FR-01, FR-02, FR-03, INV-01).
// The rows below are the cases of decision_matrix.cases in spec.json, with their case IDs.

const KEY = "feed:v1"

// Times are built from local components so the test passes in any time zone.
const LEFT_AT = new Date(2026, 11, 7, 10, 0, 0)
const OPENED_SOON = new Date(2026, 11, 7, 10, 20, 0)
const OPENED_AT_30 = new Date(2026, 11, 7, 10, 30, 0)

const FIRST_TITLE = "First story"
const itemF = makeItem({ title: "Story F" })
const items = [
  makeItem({ title: FIRST_TITLE }),
  makeItem({ title: "Second story" }),
  makeItem({ title: "Third story" }),
  itemF,
  makeItem({ title: "Fifth story" }),
  makeItem({ title: "Sixth story" }),
]
const otherItem = makeItem({ title: "Replacement story" })

function feedWith(feedItems: typeof items): FixtureFeed {
  return makeFeed({ generated_at: new Date(2026, 11, 7, 9, 55, 0).toISOString(), items: feedItems })
}

const feedWithF = feedWith(items)
const feedWithoutF = feedWith(items.map((item) => (item === itemF ? otherItem : item)))

type YesNo = "Yes" | "No"

const cases: {
  id: string
  rule: "R1" | "R2" | "R3"
  conditions: { "Left less than 30 minutes ago": YesNo; "Remembered card still in feed": YesNo }
}[] = [
  {
    id: "R1-1",
    rule: "R1",
    conditions: { "Left less than 30 minutes ago": "Yes", "Remembered card still in feed": "Yes" },
  },
  {
    id: "R2-1",
    rule: "R2",
    conditions: { "Left less than 30 minutes ago": "Yes", "Remembered card still in feed": "No" },
  },
  {
    id: "R3-1",
    rule: "R3",
    conditions: { "Left less than 30 minutes ago": "No", "Remembered card still in feed": "Yes" },
  },
  {
    id: "R3-2",
    rule: "R3",
    conditions: { "Left less than 30 minutes ago": "No", "Remembered card still in feed": "No" },
  },
]

function storedScroll(): string | undefined {
  const stored = JSON.parse(localStorage.getItem(KEY) ?? "{}") as { scroll?: unknown }
  return stored.scroll === undefined ? undefined : JSON.stringify(stored.scroll)
}

beforeEach(() => {
  localStorage.clear()
})

afterEach(() => {
  vi.restoreAllMocks()
})

describe("SLICE-028 decision matrix R1 to R3", () => {
  test.each(cases)("$id: $rule", async ({ rule, conditions }) => {
    const layout = fakeLayout()
    const consoleError = vi.spyOn(console, "error")
    const positionStore = createPositionStore(localStorage)
    positionStore.remember({ itemId: itemF.id, offset: -30 }, LEFT_AT)
    const before = storedScroll()
    const leftSoon = conditions["Left less than 30 minutes ago"] === "Yes"
    const inFeed = conditions["Remembered card still in feed"] === "Yes"

    renderFeed({
      feed: inFeed ? feedWithF : feedWithoutF,
      now: leftSoon ? OPENED_SOON : OPENED_AT_30,
      positionStore,
      seenStore: createSeenStore(null),
      scrolling: layout.scrolling,
      visitId: "visit-1",
    })

    await screen.findByText(FIRST_TITLE)

    if (rule === "R1") {
      // FR-01: F is at the top of the screen at its remembered offset.
      expect(layout.scrolling.scrollTo).toHaveBeenCalledTimes(1)
      expect(layout.topOf(itemF.id)).toBe(-30)
    } else {
      // FR-02, FR-03, INV-01: Feed opens at the top.
      for (const [top] of layout.scrolling.scrollTo.mock.calls) expect(top).toBe(0)
      expect(layout.scrolling.scrollY()).toBe(0)
    }
    // No message shown.
    expect(screen.queryByRole("alert")).toBeNull()
    expect(screen.queryByText(/couldn't|error/i)).toBeNull()
    expect(consoleError).not.toHaveBeenCalled()

    // Side effects: None. The remembered position is byte for byte what it was.
    expect(storedScroll()).toBe(before)
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("FR-01 FR-02 FR-03 the fixture feeds validate against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feedWithF)).toEqual([])
    expect(feedSchemaErrors(feedWithoutF)).toEqual([])
  })
})
