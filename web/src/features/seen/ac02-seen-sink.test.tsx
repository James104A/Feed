import { act, fireEvent, render, screen } from "@testing-library/react"
import App from "@/App"
import { FakeIntersectionObserver, manualScheduler, waitUntilWatched } from "@/test/fakeViewing"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { createSeenStore } from "./storage"

// AC-02 Seen items sink on the next visit (FR-02, FR-03).

const KEY = "feed:v1"

// Times are built from local components so the test passes in any time zone.
const FIRST_VISIT = new Date(2026, 10, 25, 9, 0, 0)
const SECOND_VISIT = new Date(2026, 10, 25, 9, 30, 0)

const itemA = makeItem({ title: "Story A" })
const itemB = makeItem({ title: "Story B" })
const itemC = makeItem({ title: "Story C" })
const itemD = makeItem({ title: "Story D" })
const feed: FixtureFeed = makeFeed({
  generated_at: new Date(2026, 10, 25, 8, 55, 0).toISOString(),
  items: [itemA, itemB, itemC, itemD],
})
const titles = [itemA, itemB, itemC, itemD].map((item) => item.title)

/** Shows a card on screen at `ratio`, whichever of its elements the page observes. */
function show(card: HTMLElement, ratio: number): void {
  for (const observer of FakeIntersectionObserver.instances) {
    for (const element of observer.observed) {
      if (card.contains(element)) observer.show(element, ratio)
    }
  }
}

function cardOf(title: string): HTMLElement {
  const card = screen.getByText(title).closest("li")
  if (card === null) throw new Error(`no card for ${title}`)
  return card
}

/** What each list row is, top to bottom: a story title or the divider text. */
function rows(container: HTMLElement): string[] {
  return Array.from(container.querySelectorAll("li")).map((row) => {
    const text = row.textContent ?? ""
    return titles.find((title) => text.includes(title)) ?? text
  })
}

function visit(seenStore: ReturnType<typeof createSeenStore>, visitId: string, now: Date) {
  const clock = manualScheduler()
  const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))
  return {
    clock,
    ...render(
      <App
        fetchFeedFile={fetchFeedFile}
        isOnline={() => true}
        now={() => now}
        seenStore={seenStore}
        viewing={{ IntersectionObserver: FakeIntersectionObserver, schedule: clock.schedule }}
        visitId={visitId}
      />,
    ),
  }
}

beforeEach(() => {
  localStorage.clear()
  FakeIntersectionObserver.reset()
})

describe("AC-02 seen items sink on the next visit", () => {
  test("AC-02 items seen or opened on the last visit sit below the Seen divider, dimmed, in feed order", async () => {
    const seenStore = createSeenStore(localStorage)

    // Given the reader saw items A and B and opened C on the last visit, and D is unseen
    const first = visit(seenStore, "visit-1", FIRST_VISIT)
    await screen.findByText(itemA.title)
    // AC-03: wait until the page is watching cards A and B before showing them.
    await waitUntilWatched(cardOf(itemA.title))
    await waitUntilWatched(cardOf(itemB.title))
    act(() => {
      show(cardOf(itemA.title), 1)
      show(cardOf(itemB.title), 1)
      first.clock.advance(1000)
    })
    const link = screen.getByText(itemC.title).closest("a")
    expect(link).not.toBeNull()
    if (link !== null) fireEvent.click(link)
    first.unmount()
    const stored = JSON.parse(localStorage.getItem(KEY) ?? "{}") as {
      seen?: Record<string, { opened: boolean }>
    }
    expect(stored.seen?.[itemC.id]?.opened).toBe(true)

    // When the reader opens Feed again
    const { container } = visit(seenStore, "visit-2", SECOND_VISIT)
    await screen.findByText(itemD.title)

    // Then D appears first, then "Seen · 3", then A, B and C dimmed
    expect(rows(container)).toEqual([itemD.title, "Seen · 3", itemA.title, itemB.title, itemC.title])
    for (const item of [itemA, itemB, itemC]) {
      const card = cardOf(item.title)
      expect(card).toHaveAttribute("data-seen", "true")
      expect(card).toHaveClass("feed-seen")
      expect(card).not.toHaveClass("opacity-60")
    }
    const unseen = cardOf(itemD.title)
    expect(unseen).not.toHaveClass("feed-seen")
    expect(unseen).not.toHaveAttribute("data-seen", "true")
    expect(screen.queryByText("New")).toBeNull()
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-02 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
