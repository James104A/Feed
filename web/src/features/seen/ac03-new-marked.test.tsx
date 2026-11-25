import { render, screen, within } from "@testing-library/react"
import App from "@/App"
import { FakeIntersectionObserver, manualScheduler } from "@/test/fakeViewing"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { createSeenStore } from "./storage"

// AC-03 New items are marked (FR-04).

// Times are built from local components so the test passes in any time zone.
const NINE = new Date(2026, 10, 25, 9, 0, 0)
const TEN = new Date(2026, 10, 25, 10, 0, 0)

const itemX = makeItem({ title: "Story X" })
const itemE = makeItem({ title: "Story E" })
const feedAtNine: FixtureFeed = makeFeed({
  generated_at: new Date(2026, 10, 25, 8, 55, 0).toISOString(),
  items: [itemX],
})
const feedAtNineThirty: FixtureFeed = makeFeed({
  generated_at: new Date(2026, 10, 25, 9, 30, 0).toISOString(),
  items: [itemE, itemX],
})

function visit(
  seenStore: ReturnType<typeof createSeenStore>,
  visitId: string,
  now: Date,
  feed: FixtureFeed,
) {
  const clock = manualScheduler()
  const fetchFeedFile = vi.fn(() =>
    Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })),
  )
  return render(
    <App
      fetchFeedFile={fetchFeedFile}
      isOnline={() => true}
      now={() => now}
      seenStore={seenStore}
      viewing={{ IntersectionObserver: FakeIntersectionObserver, schedule: clock.schedule }}
      visitId={visitId}
    />,
  )
}

function cardOf(title: string): HTMLElement {
  const card = screen.getByText(title).closest("li")
  if (card === null) throw new Error(`no card for ${title}`)
  return card
}

beforeEach(() => {
  localStorage.clear()
  FakeIntersectionObserver.reset()
})

describe("AC-03 new items are marked", () => {
  test("AC-03 an item that first appeared after the last visit shows a New marker", async () => {
    const seenStore = createSeenStore(localStorage)

    // Given the last visit was at 9:00am and item E first appeared at 9:30am
    const lastVisit = visit(seenStore, "visit-1", NINE, feedAtNine)
    await screen.findByText(itemX.title)
    lastVisit.unmount()

    // When the reader opens Feed at 10:00am
    visit(seenStore, "visit-2", TEN, feedAtNineThirty)
    await screen.findByText(itemE.title)

    // Then E shows a "New" marker, X does not, and no divider is shown
    const marker = within(cardOf(itemE.title)).getByText("New")
    expect(marker).toHaveAttribute("data-slot", "badge")
    expect(within(cardOf(itemX.title)).queryByText("New")).toBeNull()
    expect(screen.queryByText(/^Seen · /)).toBeNull()
  })

  test("FR-04 on the first ever visit no card shows a New marker", async () => {
    visit(createSeenStore(localStorage), "visit-1", TEN, feedAtNineThirty)
    await screen.findByText(itemE.title)
    expect(screen.getAllByRole("listitem")).toHaveLength(2)
    expect(screen.queryByText("New")).toBeNull()
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-03 the fixture feeds validate against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feedAtNine)).toEqual([])
    expect(feedSchemaErrors(feedAtNineThirty)).toEqual([])
  })
})
