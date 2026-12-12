import { render, screen } from "@testing-library/react"
import App from "@/App"
import { FakeIntersectionObserver, manualScheduler } from "@/test/fakeViewing"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { createSeenStore } from "./storage"

// AC-04 Old memory is forgotten (INV-02).

const KEY = "feed:v1"
const HOUR = 60 * 60 * 1000

// Times are built from local components so the test passes in any time zone.
const NOW = new Date(2026, 10, 25, 10, 0, 0)
const hoursBefore = (hours: number) => new Date(NOW.getTime() - hours * HOUR)

const itemP = makeItem({ title: "Story P" })
const itemQ = makeItem({ title: "Story Q" })
const feed: FixtureFeed = makeFeed({
  generated_at: new Date(2026, 10, 25, 9, 55, 0).toISOString(),
  items: [itemP, itemQ],
})

function stored(): { seen?: Record<string, unknown>; shown?: Record<string, string> } {
  return JSON.parse(localStorage.getItem(KEY) ?? "{}") as {
    seen?: Record<string, unknown>
    shown?: Record<string, string>
  }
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

describe("AC-04 old memory is forgotten", () => {
  test("AC-04 a seen record 73 hours old is gone after opening Feed, one 71 hours old is kept", async () => {
    // Given an item was seen 73 hours ago and another 71 hours ago
    const seenStore = createSeenStore(localStorage)
    seenStore.beginVisit("visit-0", [itemP.id, itemQ.id], hoursBefore(73))
    seenStore.markSeen(itemP.id, hoursBefore(73))
    seenStore.markSeen(itemQ.id, hoursBefore(71))
    expect(stored().seen?.[itemP.id]).toBeDefined()
    expect(stored().shown?.[itemP.id]).toBe(hoursBefore(73).toISOString())

    // When the reader opens Feed
    const clock = manualScheduler()
    const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))
    render(
      <App
        fetchFeedFile={fetchFeedFile}
        isOnline={() => true}
        now={() => NOW}
        seenStore={seenStore}
        viewing={{ IntersectionObserver: FakeIntersectionObserver, schedule: clock.schedule }}
        visitId="visit-1"
      />,
    )
    await screen.findByText(itemP.title)

    // Then the old seen record is gone: nothing of the 73 hour old memory stays on the phone
    expect(stored().seen?.[itemP.id]).toBeUndefined()
    expect(stored().shown?.[itemP.id]).not.toBe(hoursBefore(73).toISOString())
    expect(stored().seen?.[itemQ.id]).toBeDefined()

    // P is shown as unseen above the divider; Q, seen 71 hours ago, is dimmed below "Seen · 1".
    const cardP = cardOf(itemP.title)
    expect(cardP).not.toHaveClass("feed-seen")
    expect(cardP).not.toHaveAttribute("data-seen", "true")
    const cardQ = cardOf(itemQ.title)
    expect(cardQ).toHaveAttribute("data-seen", "true")
    expect(cardQ).toHaveClass("feed-seen")
    expect(cardQ).not.toHaveClass("opacity-60")
    const divider = screen.getByText("Seen · 1")
    expect(divider.compareDocumentPosition(cardP) & Node.DOCUMENT_POSITION_PRECEDING).toBeTruthy()
    expect(divider.compareDocumentPosition(cardQ) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-04 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
