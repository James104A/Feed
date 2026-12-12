import { act, render, screen, within } from "@testing-library/react"
import App from "@/App"
import { FakeIntersectionObserver, isWatched, manualScheduler, waitUntilWatched } from "@/test/fakeViewing"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { createSeenStore } from "./storage"

// Decision matrix of SLICE-008, rules R1 to R3 (FR-01, FR-03, FR-04).
// The rows below are the cases of decision_matrix.cases in spec.json, with their case IDs.

const KEY = "feed:v1"

// The device clock is fixed at 10:00am local on 25 Nov 2026; times are built from local
// components so the test passes in any time zone.
const NOW = new Date(2026, 10, 25, 10, 0, 0)
const PREVIOUS_VISIT = new Date(2026, 10, 25, 9, 0, 0)
const SEEN_AT = new Date(2026, 10, 25, 9, 15, 0)

const itemX = makeItem({ title: "Story under test" })
const itemY = makeItem({ title: "Story that is always unseen" })
const feed: FixtureFeed = makeFeed({
  generated_at: new Date(2026, 10, 25, 9, 55, 0).toISOString(),
  items: [itemX, itemY],
})

interface MatrixCase {
  id: string
  rule: "R1" | "R2" | "R3"
  seenBefore: boolean
  appearedSince: boolean
}

const cases: MatrixCase[] = [
  { id: "R1-1", rule: "R1", seenBefore: true, appearedSince: true },
  { id: "R1-2", rule: "R1", seenBefore: true, appearedSince: false },
  { id: "R2-1", rule: "R2", seenBefore: false, appearedSince: true },
  { id: "R3-1", rule: "R3", seenBefore: false, appearedSince: false },
]

function seenEntry(id: string): unknown {
  const stored = JSON.parse(localStorage.getItem(KEY) ?? "{}") as { seen?: Record<string, unknown> }
  return stored.seen?.[id]
}

/** Shows a card on screen at `ratio`, whichever of its elements the page observes. */
function show(card: HTMLElement, ratio: number): void {
  for (const observer of FakeIntersectionObserver.instances) {
    for (const element of observer.observed) {
      if (card.contains(element)) observer.show(element, ratio)
    }
  }
}

function dividers(container: HTMLElement): HTMLElement[] {
  return within(container).queryAllByText(/^Seen · \d+$/)
}

function isAfter(earlier: HTMLElement, later: HTMLElement): boolean {
  return Boolean(earlier.compareDocumentPosition(later) & Node.DOCUMENT_POSITION_FOLLOWING)
}

beforeEach(() => {
  localStorage.clear()
  FakeIntersectionObserver.reset()
})

describe("decision matrix R1 to R3", () => {
  test.each(cases)("$id: $rule", async (c) => {
    const seenStore = createSeenStore(localStorage)
    seenStore.beginVisit("visit-1", c.appearedSince ? [itemY.id] : [itemX.id, itemY.id], PREVIOUS_VISIT)
    if (c.seenBefore) seenStore.markSeen(itemX.id, SEEN_AT)
    const clock = manualScheduler()
    const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))

    const { container } = render(
      <App
        fetchFeedFile={fetchFeedFile}
        isOnline={() => true}
        now={() => NOW}
        seenStore={seenStore}
        viewing={{ IntersectionObserver: FakeIntersectionObserver, schedule: clock.schedule }}
        visitId="visit-2"
      />,
    )

    const card = (await screen.findByText(itemX.title)).closest("li")
    expect(card).not.toBeNull()
    if (card === null) return

    if (c.rule === "R1") {
      // FR-03: shown dimmed below the divider "Seen · 1"; no marker; nothing changes when viewed.
      const divider = screen.getByText("Seen · 1")
      expect(isAfter(divider, card)).toBe(true)
      expect(card).toHaveAttribute("data-seen", "true")
      expect(card).toHaveClass("feed-seen")
      expect(card).not.toHaveClass("opacity-60")
      expect(within(card).queryByText("New")).toBeNull()

      const before = JSON.stringify(seenEntry(itemX.id))
      // AC-02: an already-seen card is shown without waiting for the page to watch it.
      expect(isWatched(card)).toBe(false)
      act(() => {
        show(card, 1)
        clock.advance(1000)
      })
      expect(JSON.stringify(seenEntry(itemX.id))).toBe(before)
      return
    }

    // FR-03: shown above any divider, not dimmed; FR-04: a "New" marker only when it appeared since.
    for (const divider of dividers(container)) expect(isAfter(card, divider)).toBe(true)
    expect(card).not.toHaveClass("feed-seen")
    expect(card).not.toHaveAttribute("data-seen", "true")
    if (c.rule === "R2") {
      expect(within(card).getByText("New")).toBeInTheDocument()
    } else {
      expect(within(card).queryByText("New")).toBeNull()
    }

    // FR-01: remembered as seen once half of it has been on screen for 1 second.
    expect(seenEntry(itemX.id)).toBeUndefined()
    // AC-01: wait until the page is watching the card before showing it.
    await waitUntilWatched(card)
    act(() => {
      show(card, 0.5)
      clock.advance(1000)
    })
    expect(seenEntry(itemX.id)).toEqual({ at: NOW.toISOString(), opened: false })
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("FR-03 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
