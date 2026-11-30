import { act, fireEvent, render, screen } from "@testing-library/react"
import App from "@/App"
import { FakeIntersectionObserver, manualScheduler, waitUntilWatched } from "@/test/fakeViewing"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { createSeenStore, type SeenStore } from "./storage"

// AC-05 No memory allowed still works (FR-05).

// Times are built from local components so the test passes in any time zone.
const FIRST_VISIT = new Date(2026, 10, 25, 9, 0, 0)
const SECOND_VISIT = new Date(2026, 10, 25, 9, 30, 0)

const itemA = makeItem({ title: "Story A" })
const itemB = makeItem({ title: "Story B" })
const itemC = makeItem({ title: "Story C" })
const feed: FixtureFeed = makeFeed({
  generated_at: new Date(2026, 10, 25, 8, 55, 0).toISOString(),
  items: [itemA, itemB, itemC],
})
const titles = [itemA.title, itemB.title, itemC.title]

/** A storage whose reads and writes both throw, as when the phone blocks Feed from storing anything. */
function blockedStorage(): Storage {
  const blocked = () => {
    throw new DOMException("The operation is insecure.", "SecurityError")
  }
  return { getItem: blocked, setItem: blocked } as unknown as Storage
}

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

function visit(seenStore: SeenStore, visitId: string, now: Date) {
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

/** The first visit: card A is viewed for a second and, when asked, card B is clicked. */
async function firstVisit(seenStore: SeenStore, options: { click: boolean }) {
  const { clock, unmount } = visit(seenStore, "visit-1", FIRST_VISIT)
  await screen.findByText(itemA.title)
  // AC-04: wait until the page is watching card A before showing it.
  await waitUntilWatched(cardOf(itemA.title))
  act(() => {
    show(cardOf(itemA.title), 1)
    clock.advance(1000)
  })
  if (options.click) {
    const link = screen.getByText(itemB.title).closest("a")
    expect(link).not.toBeNull()
    if (link !== null) fireEvent.click(link)
  }
  unmount()
}

// The click must not try to open a window in jsdom; the handler still runs.
const keepPageStill = (event: Event) => event.preventDefault()

beforeEach(() => {
  localStorage.clear()
  FakeIntersectionObserver.reset()
  document.addEventListener("click", keepPageStill)
})

afterEach(() => {
  document.removeEventListener("click", keepPageStill)
  vi.restoreAllMocks()
})

describe("AC-05 no memory allowed still works", () => {
  test("FR-05 control: with a working storage the second visit shows the viewed card below Seen · 1", async () => {
    const seenStore = createSeenStore(localStorage)
    await firstVisit(seenStore, { click: false })
    const { container } = visit(seenStore, "visit-2", SECOND_VISIT)
    await screen.findByText(itemB.title)
    expect(rows(container)).toEqual([itemB.title, itemC.title, "Seen · 1", itemA.title])
  })

  test.each([
    ["a storage whose getItem and setItem throw a SecurityError", () => createSeenStore(blockedStorage())],
    ["no storage at all", () => createSeenStore(null)],
  ])("AC-05 with %s, both visits show every card as unseen and nothing errors", async (_name, makeStore) => {
    // Given the phone blocks Feed from remembering anything
    const consoleError = vi.spyOn(console, "error").mockImplementation(() => {})
    const seenStore = makeStore()

    // When the reader opens Feed (twice), viewing and clicking cards in the first visit
    await firstVisit(seenStore, { click: true })
    const { container } = visit(seenStore, "visit-2", SECOND_VISIT)
    await screen.findByText(itemA.title)

    // Then all items show as unseen and the page works
    expect(rows(container)).toEqual(titles)
    for (const title of titles) {
      const card = cardOf(title)
      expect(card).not.toHaveClass("opacity-60")
      expect(card).not.toHaveAttribute("data-seen", "true")
    }
    expect(screen.queryByText(/^Seen · /)).toBeNull()
    expect(screen.queryByText("New")).toBeNull()
    expect(consoleError).not.toHaveBeenCalled()
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-05 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
