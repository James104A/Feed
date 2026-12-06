import { screen } from "@testing-library/react"
import { createSeenStore } from "@/features/seen/storage"
import { fakeLayout } from "@/test/fakeLayout"
import { makeFeed, makeItem } from "@/test/feedFixture"
import { renderFeed } from "@/test/renderFeed"
import { feedSchemaErrors } from "@/test/schema"
import { createPositionStore } from "./storage"

// SLICE-028 AC-05 A position older than 72 hours is still forgotten (FR-02).

const KEY = "feed:v1"
const HOUR = 60 * 60 * 1000

// Times are built from local components so the test passes in any time zone.
const NOW = new Date(2026, 11, 7, 10, 0, 0)

const itemA = makeItem({ title: "Story A" })
const itemF = makeItem({ title: "Story F" })
const items = [itemA, ...["B", "C", "D", "E"].map((letter) => makeItem({ title: `Story ${letter}` })), itemF]
const feed = makeFeed({ generated_at: new Date(2026, 11, 7, 9, 55, 0).toISOString(), items })

/** The fields other features keep in feed:v1. The saved feed is what Feed saves again when it opens. */
const others = {
  savedFeed: { feed, savedAt: NOW.toISOString() },
  seen: { [itemA.id]: { at: new Date(2026, 11, 7, 9, 0, 0).toISOString(), opened: false } },
  shown: { [itemA.id]: new Date(2026, 11, 7, 9, 0, 0).toISOString() },
  visit: { id: "visit-0", at: new Date(2026, 11, 7, 9, 0, 0).toISOString(), previousAt: null },
}

function storedValue(): Record<string, unknown> {
  return JSON.parse(localStorage.getItem(KEY) ?? "{}") as Record<string, unknown>
}

beforeEach(() => {
  localStorage.clear()
})

afterEach(() => {
  vi.restoreAllMocks()
})

describe("SLICE-028 AC-05 a position older than 72 hours is still forgotten", () => {
  test("AC-05 FR-02 F remembered 73 hours ago and still in the feed: Feed opens at the top and the position is gone", async () => {
    // Given the other features' fields and the position of F, remembered 73 hours ago
    localStorage.setItem(KEY, JSON.stringify(others))
    const positionStore = createPositionStore(localStorage)
    positionStore.remember({ itemId: itemF.id, offset: -30 }, new Date(NOW.getTime() - 73 * HOUR))
    const layout = fakeLayout()
    const consoleError = vi.spyOn(console, "error")

    // When the reader opens Feed
    renderFeed({
      feed,
      now: NOW,
      positionStore,
      seenStore: createSeenStore(null),
      scrolling: layout.scrolling,
      visitId: "visit-1",
    })
    await screen.findByText(itemF.title)

    // Then Feed opens at the top
    for (const [top] of layout.scrolling.scrollTo.mock.calls) expect(top).toBe(0)
    expect(layout.scrolling.scrollY()).toBe(0)
    expect(screen.queryByRole("alert")).toBeNull()
    expect(consoleError).not.toHaveBeenCalled()

    // and the old position is no longer remembered, while the other fields are as they were
    const after = storedValue()
    expect("scroll" in after).toBe(false)
    for (const [field, value] of Object.entries(others)) expect(after[field]).toEqual(value)
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-05 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
