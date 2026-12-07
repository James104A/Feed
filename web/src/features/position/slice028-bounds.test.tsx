import { screen } from "@testing-library/react"
import { createSeenStore } from "@/features/seen/storage"
import { fakeLayout } from "@/test/fakeLayout"
import { makeFeed, makeItem } from "@/test/feedFixture"
import { renderFeed } from "@/test/renderFeed"
import { feedSchemaErrors } from "@/test/schema"
import { createPositionStore } from "./storage"

// A remembered time later than now (a phone clock that was changed) opens at the top (FR-01, INV-01).

const KEY = "feed:v1"

// Times are built from local components so the test passes in any time zone.
const NOW = new Date(2026, 11, 7, 10, 0, 0)

const FIRST_TITLE = "First story"
const itemF = makeItem({ title: "Story F" })
const feed = makeFeed({
  generated_at: new Date(2026, 11, 7, 9, 55, 0).toISOString(),
  items: [
    makeItem({ title: FIRST_TITLE }),
    makeItem({ title: "Second story" }),
    makeItem({ title: "Third story" }),
    itemF,
    makeItem({ title: "Fifth story" }),
    makeItem({ title: "Sixth story" }),
  ],
})

beforeEach(() => {
  localStorage.clear()
})

afterEach(() => {
  vi.restoreAllMocks()
})

describe("SLICE-028 a remembered time later than now opens at the top", () => {
  test.each([
    ["1 minute after now", new Date(NOW.getTime() + 60 * 1000).toISOString()],
    ["in the year 2099", "2099-01-01T00:00:00.000Z"],
  ])("FR-01 INV-01 a position recorded %s is not returned to", async (_name, at) => {
    const layout = fakeLayout()
    const consoleError = vi.spyOn(console, "error")
    localStorage.setItem(KEY, JSON.stringify({ scroll: { anchorId: itemF.id, offset: -30, at } }))
    const before = localStorage.getItem(KEY)

    renderFeed({
      feed,
      now: NOW,
      positionStore: createPositionStore(localStorage),
      seenStore: createSeenStore(null),
      scrolling: layout.scrolling,
      visitId: "visit-1",
    })

    await screen.findByText(FIRST_TITLE)

    for (const [top] of layout.scrolling.scrollTo.mock.calls) expect(top).toBe(0)
    expect(layout.scrolling.scrollY()).toBe(0)
    expect(screen.queryByRole("alert")).toBeNull()
    expect(consoleError).not.toHaveBeenCalled()
    // The stored position is left as it was.
    const scroll = (JSON.parse(localStorage.getItem(KEY) ?? "{}") as { scroll?: unknown }).scroll
    expect(scroll).toEqual((JSON.parse(before ?? "{}") as { scroll?: unknown }).scroll)
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("FR-01 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
