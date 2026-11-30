import { act, render, screen } from "@testing-library/react"
import App from "@/App"
import { FakeIntersectionObserver, manualScheduler, waitUntilWatched } from "@/test/fakeViewing"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { createSeenStore } from "./storage"

// AC-01 Viewing a card marks it seen, on this phone only (FR-01, INV-01).

const KEY = "feed:v1"

// The device clock is fixed at 10:00am local on 25 Nov 2026; times are built from local
// components so the test passes in any time zone.
const NOW = new Date(2026, 10, 25, 10, 0, 0)

const first = makeItem({ title: "First story" })
const second = makeItem({ title: "Second story" })
const third = makeItem({ title: "Third story" })
const feed: FixtureFeed = makeFeed({
  generated_at: new Date(2026, 10, 25, 9, 55, 0).toISOString(),
  items: [first, second, third],
})

function storedSeen(): Record<string, { at: string; opened: boolean }> {
  const stored = JSON.parse(localStorage.getItem(KEY) ?? "{}") as {
    seen?: Record<string, { at: string; opened: boolean }>
  }
  return stored.seen ?? {}
}

/** Shows a card on screen at `ratio`, whichever of its elements the page observes. */
function show(card: HTMLElement, ratio: number): void {
  for (const observer of FakeIntersectionObserver.instances) {
    for (const element of observer.observed) {
      if (card.contains(element)) observer.show(element, ratio)
    }
  }
}

beforeEach(() => {
  localStorage.clear()
  FakeIntersectionObserver.reset()
})

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
  Reflect.deleteProperty(navigator, "sendBeacon")
})

describe("AC-01 viewing a card marks it seen, on this phone only", () => {
  test("AC-01 half of the first card on screen for 1 second is remembered as seen, on this phone only", async () => {
    // Given a card is on screen
    const setItem = vi.spyOn(Storage.prototype, "setItem")
    const fetchSpy = vi.fn()
    vi.stubGlobal("fetch", fetchSpy)
    const sendBeacon = vi.fn()
    Object.defineProperty(navigator, "sendBeacon", {
      value: sendBeacon,
      configurable: true,
      writable: true,
    })
    const clock = manualScheduler()
    const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))
    render(
      <App
        fetchFeedFile={fetchFeedFile}
        isOnline={() => true}
        now={() => NOW}
        seenStore={createSeenStore(localStorage)}
        viewing={{ IntersectionObserver: FakeIntersectionObserver, schedule: clock.schedule }}
        visitId="visit-1"
      />,
    )
    const card = (await screen.findByText(first.title)).closest("li")
    expect(card).not.toBeNull()
    if (card === null) return
    expect(storedSeen()).toEqual({})
    // AC-05: wait until the page is watching the card before showing it.
    await waitUntilWatched(card)

    // When at least half of it stays visible for 1 second
    act(() => {
      show(card, 0.5)
      clock.advance(1000)
    })

    // Then the item is remembered as seen on this phone only
    expect(storedSeen()).toEqual({ [first.id]: { at: NOW.toISOString(), opened: false } })
    expect(storedSeen()[second.id]).toBeUndefined()
    expect(storedSeen()[third.id]).toBeUndefined()

    // INV-01: the only request is the one for the feed, nothing is sent, and only feed:v1 is written.
    expect(fetchFeedFile).toHaveBeenCalledTimes(1)
    const [path] = fetchFeedFile.mock.calls[0] as unknown as [string]
    expect(path).toBe("data/feed.json")
    expect(fetchSpy).not.toHaveBeenCalled()
    expect(sendBeacon).not.toHaveBeenCalled()
    expect(setItem).toHaveBeenCalled()
    expect(setItem.mock.calls.every(([key]) => key === KEY)).toBe(true)
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-01 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
