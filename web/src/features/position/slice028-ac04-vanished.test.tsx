import { screen } from "@testing-library/react"
import { createSeenStore } from "@/features/seen/storage"
import { fakeLayout } from "@/test/fakeLayout"
import { makeFeed, makeItem } from "@/test/feedFixture"
import { trackHiding } from "@/test/hiding"
import { renderFeed } from "@/test/renderFeed"
import { feedSchemaErrors } from "@/test/schema"
import { createPositionStore } from "./storage"

// SLICE-028 AC-04 A vanished card opens at the top (FR-03).

const KEY = "feed:v1"

// Times are built from local components so the test passes in any time zone.
const LEFT_AT = new Date(2026, 11, 7, 10, 0, 0)
const BACK_AT = new Date(2026, 11, 7, 10, 10, 0)

const itemF = makeItem({ title: "Story F" })
const kept = ["A", "B", "C", "D", "E"].map((letter) => makeItem({ title: `Story ${letter}` }))
const feed = makeFeed({
  generated_at: new Date(2026, 11, 7, 9, 55, 0).toISOString(),
  items: [...kept, itemF],
})
// The refreshed feed served to the next page no longer holds F.
const refreshed = makeFeed({
  generated_at: new Date(2026, 11, 7, 10, 5, 0).toISOString(),
  items: [...kept, makeItem({ title: "Story G" })],
})

beforeEach(() => {
  localStorage.clear()
})

afterEach(() => {
  vi.restoreAllMocks()
})

describe("SLICE-028 AC-04 a vanished card opens at the top", () => {
  test("AC-04 FR-03 F left the feed after a refresh, so Feed opens at the top without errors", async () => {
    // Given the reader left Feed at 10:00 with card F at the top of the screen
    const hiding = trackHiding()
    const first = fakeLayout()
    const firstPage = renderFeed({
      feed,
      now: LEFT_AT,
      positionStore: createPositionStore(localStorage),
      seenStore: createSeenStore(localStorage),
      scrolling: first.scrolling,
      visitId: "visit-1",
    })
    await screen.findByText(itemF.title)
    await hiding.waitUntilListening()
    first.scrollItemToTop(itemF.id, -30)
    window.dispatchEvent(new Event("pagehide"))
    const stored = (JSON.parse(localStorage.getItem(KEY) ?? "{}") as { scroll?: unknown }).scroll
    expect(stored).toEqual({ anchorId: itemF.id, offset: -30, at: LEFT_AT.toISOString() })

    // and card F has left the feed after a refresh
    // When the reader opens Feed again at 10:10
    firstPage.unmount()
    vi.mocked(HTMLElement.prototype.getBoundingClientRect).mockRestore()
    const second = fakeLayout()
    const consoleError = vi.spyOn(console, "error")
    renderFeed({
      feed: refreshed,
      now: BACK_AT,
      positionStore: createPositionStore(localStorage),
      seenStore: createSeenStore(localStorage),
      scrolling: second.scrolling,
      visitId: "visit-2",
    })
    await screen.findByText("Story A")

    // Then the list opens at the top, with every story of the refreshed feed, and no error
    for (const [top] of second.scrolling.scrollTo.mock.calls) expect(top).toBe(0)
    expect(second.scrolling.scrollY()).toBe(0)
    for (const item of refreshed.items) expect(screen.getByText(item.title)).toBeInTheDocument()
    expect(screen.queryByText(itemF.title)).toBeNull()
    expect(screen.queryByRole("alert")).toBeNull()
    expect(screen.queryByText(/couldn't|error/i)).toBeNull()
    expect(consoleError).not.toHaveBeenCalled()
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-04 the fixture feeds validate against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
    expect(feedSchemaErrors(refreshed)).toEqual([])
  })
})
