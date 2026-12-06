import { render, screen } from "@testing-library/react"
import App from "@/App"
import { createSeenStore } from "@/features/seen/storage"
import { fakeLayout } from "@/test/fakeLayout"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { createPositionStore } from "./storage"

// AC-03 An old position is forgotten (INV-02).

const KEY = "feed:v1"
const HOUR = 60 * 60 * 1000

// Times are built from local components so the test passes in any time zone.
const NOW = new Date(2026, 10, 27, 10, 0, 0)
const hoursBefore = (hours: number) => new Date(NOW.getTime() - hours * HOUR)

const itemF = makeItem({ title: "Story F" })
const items = [...["A", "B", "C", "D", "E"].map((letter) => makeItem({ title: `Story ${letter}` })), itemF]
const feed: FixtureFeed = makeFeed({
  generated_at: new Date(2026, 10, 27, 9, 55, 0).toISOString(),
  items,
})

beforeEach(() => {
  localStorage.clear()
})

afterEach(() => {
  vi.restoreAllMocks()
})

/** Opens Feed at NOW over a position remembered `hours` before, with item F still in the feed. */
async function openAfter(hours: number) {
  const positionStore = createPositionStore(localStorage)
  positionStore.remember({ itemId: itemF.id, offset: -30 }, hoursBefore(hours))
  const layout = fakeLayout()
  const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))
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
  await screen.findByText(itemF.title)
  return layout
}

describe("AC-03 an old position is forgotten", () => {
  test("AC-03 INV-02 a position 73 hours old is forgotten: Feed opens at the top and the position is removed", async () => {
    // Given the position of item F, which is in the feed, was remembered 73 hours ago
    // When the reader opens Feed
    const layout = await openAfter(73)

    // Then Feed opens at the top and the old position is gone from the phone
    expect(layout.scrolling.scrollY()).toBe(0)
    for (const [top] of layout.scrolling.scrollTo.mock.calls) expect(top).toBe(0)
    const stored = JSON.parse(localStorage.getItem(KEY) ?? "{}") as Record<string, unknown>
    expect("scroll" in stored).toBe(false)
  })

  test("AC-03 INV-02 a position 71 hours old is not returned to but is still stored, so the limit is the 72 hours", async () => {
    const layout = await openAfter(71)
    expect(layout.scrolling.scrollY()).toBe(0)
    for (const [top] of layout.scrolling.scrollTo.mock.calls) expect(top).toBe(0)
    const stored = JSON.parse(localStorage.getItem(KEY) ?? "{}") as Record<string, unknown>
    expect("scroll" in stored).toBe(true)
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-03 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
