import { render, screen } from "@testing-library/react"
import App from "@/App"
import { createSeenStore } from "@/features/seen/storage"
import { fakeLayout } from "@/test/fakeLayout"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { createPositionStore } from "./storage"

// AC-02 A vanished item opens at the top (FR-03).

// Times are built from local components so the test passes in any time zone.
const REMEMBERED_AT = new Date(2026, 10, 27, 9, 0, 0)
const NOW = new Date(2026, 10, 27, 10, 0, 0)

const itemF = makeItem({ title: "Story F" })
const refreshed: FixtureFeed = makeFeed({
  generated_at: new Date(2026, 10, 27, 9, 55, 0).toISOString(),
  items: ["A", "B", "C", "D", "E"].map((letter) => makeItem({ title: `Story ${letter}` })),
})

beforeEach(() => {
  localStorage.clear()
})

afterEach(() => {
  vi.restoreAllMocks()
})

describe("AC-02 a vanished item opens at the top", () => {
  test("AC-02 FR-03 the remembered item is gone from the refreshed feed, so the list opens at the top", async () => {
    // Given the position of item F was remembered and the refreshed feed no longer holds F
    const positionStore = createPositionStore(localStorage)
    positionStore.remember({ itemId: itemF.id, offset: -30 }, REMEMBERED_AT)
    const layout = fakeLayout()
    const consoleError = vi.spyOn(console, "error")
    const fetchFeedFile = vi.fn(() =>
      Promise.resolve(new Response(JSON.stringify(refreshed), { status: 200 })),
    )

    // When the reader opens Feed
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

    // Then the list is shown at the top, with no error
    await screen.findByText("Story A")
    expect(screen.getByText("Story E")).toBeInTheDocument()
    expect(layout.scrolling.scrollY()).toBe(0)
    for (const [top] of layout.scrolling.scrollTo.mock.calls) expect(top).toBe(0)
    expect(screen.queryByRole("alert")).toBeNull()
    expect(screen.queryByText(/couldn't|error/i)).toBeNull()
    expect(consoleError).not.toHaveBeenCalled()
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-02 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(refreshed)).toEqual([])
  })
})
