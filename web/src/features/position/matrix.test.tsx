import { render, screen } from "@testing-library/react"
import App from "@/App"
import { createSeenStore } from "@/features/seen/storage"
import { fakeLayout } from "@/test/fakeLayout"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { createPositionStore } from "./storage"

// Decision matrix of SLICE-009, rules R1 to R3 (FR-01, FR-02, FR-03, FR-04, INV-01).
// The rows below are the cases of decision_matrix.cases in spec.json, with their case IDs.

const KEY = "feed:v1"

// The device clock is fixed at 10:00am local on 27 Nov 2026; times are built from local
// components so the test passes in any time zone.
const NOW = new Date(2026, 10, 27, 10, 0, 0)
const REMEMBERED_AT = new Date(2026, 10, 27, 9, 40, 0)

const FIRST_TITLE = "First story"
const itemX = makeItem({ title: "Story under test" })
const items = [
  makeItem({ title: FIRST_TITLE }),
  makeItem({ title: "Second story" }),
  makeItem({ title: "Third story" }),
  itemX,
  makeItem({ title: "Fifth story" }),
  makeItem({ title: "Sixth story" }),
]
const otherItem = makeItem({ title: "Replacement story" })

function feedWith(feedItems: typeof items): FixtureFeed {
  return makeFeed({ generated_at: new Date(2026, 10, 27, 9, 55, 0).toISOString(), items: feedItems })
}

const feedWithX = feedWith(items)
const feedWithoutX = feedWith(items.map((item) => (item === itemX ? otherItem : item)))

interface MatrixCase {
  id: string
  rule: "R1" | "R2" | "R3"
  remembered: "none" | "gone-item" | "X"
  inFeed: boolean
}

const cases: MatrixCase[] = [
  { id: "R1-1", rule: "R1", remembered: "none", inFeed: true },
  { id: "R1-2", rule: "R1", remembered: "none", inFeed: false },
  { id: "R2-1", rule: "R2", remembered: "gone-item", inFeed: false },
  { id: "R3-1", rule: "R3", remembered: "X", inFeed: true },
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

describe("decision matrix R1 to R3", () => {
  test.each(cases)("$id: $rule", async (c) => {
    const layout = fakeLayout()
    const consoleError = vi.spyOn(console, "error")
    const positionStore = createPositionStore(localStorage)
    if (c.remembered === "gone-item")
      positionStore.remember({ itemId: "gone-item", offset: -30 }, REMEMBERED_AT)
    if (c.remembered === "X") positionStore.remember({ itemId: itemX.id, offset: -30 }, REMEMBERED_AT)
    const before = storedScroll()
    const served = c.inFeed ? feedWithX : feedWithoutX
    const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(served), { status: 200 })))

    render(
      <App
        fetchFeedFile={fetchFeedFile}
        isOnline={() => true}
        now={() => NOW}
        positionStore={positionStore}
        scrolling={layout.scrolling}
        seenStore={createSeenStore(null)}
        visitId="visit-1"
      />,
    )

    await screen.findByText(FIRST_TITLE)

    if (c.rule === "R3") {
      // FR-02: X is at the top of the screen at its remembered offset.
      expect(layout.scrolling.scrollTo).toHaveBeenCalledTimes(1)
      expect(layout.topOf(itemX.id)).toBe(-30)
      // INV-01: the only request is the feed file.
      expect(fetchFeedFile).toHaveBeenCalledTimes(1)
      expect(fetchFeedFile).toHaveBeenCalledWith("data/feed.json", expect.anything())
    } else {
      // FR-03, FR-04: Feed opens at the top, and no message is shown.
      for (const [top] of layout.scrolling.scrollTo.mock.calls) expect(top).toBe(0)
      expect(layout.scrolling.scrollY()).toBe(0)
    }
    expect(screen.queryByRole("alert")).toBeNull()
    expect(screen.queryByText(/couldn't|error/i)).toBeNull()
    expect(consoleError).not.toHaveBeenCalled()

    // Side effects: None. The remembered position is byte for byte what it was (absent for R1).
    expect(storedScroll()).toBe(before)
    if (c.rule === "R1") expect(before).toBeUndefined()
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("FR-02 the fixture feeds validate against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feedWithX)).toEqual([])
    expect(feedSchemaErrors(feedWithoutX)).toEqual([])
  })
})
