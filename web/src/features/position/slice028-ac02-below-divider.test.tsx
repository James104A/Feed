import { act, screen } from "@testing-library/react"
import { createSeenStore } from "@/features/seen/storage"
import { fakeLayout } from "@/test/fakeLayout"
import { FakeIntersectionObserver, manualScheduler, waitUntilWatched } from "@/test/fakeViewing"
import { makeFeed, makeItem } from "@/test/feedFixture"
import { trackHiding } from "@/test/hiding"
import { listRows } from "@/test/listRows"
import { renderFeed } from "@/test/renderFeed"
import { feedSchemaErrors } from "@/test/schema"
import { createPositionStore } from "./storage"

// SLICE-028 AC-02 A card that sank below the Seen divider is still found (FR-01). It reproduces what the
// LOCAL-009 verifier explored: the card at the top of the screen is marked seen while the reader looks
// at it, then Feed is reopened.

const KEY = "feed:v1"

// Times are built from local components so the test passes in any time zone.
const EARLIER_VISIT = new Date(2026, 11, 7, 8, 0, 0)
const EARLIER_SEEN_AT = new Date(2026, 11, 7, 8, 30, 0)
const LEFT_AT = new Date(2026, 11, 7, 10, 0, 0)
const BACK_AT = new Date(2026, 11, 7, 10, 25, 0)

const itemA = makeItem({ title: "Story A" })
const itemB = makeItem({ title: "Story B" })
const itemC = makeItem({ title: "Story C" })
const itemD = makeItem({ title: "Story D" })
const itemE = makeItem({ title: "Story E" })
const itemF = makeItem({ title: "Story F" })
const items = [itemA, itemB, itemC, itemD, itemE, itemF]
const feed = makeFeed({ generated_at: new Date(2026, 11, 7, 9, 55, 0).toISOString(), items })

function storedValue(): { scroll?: unknown; seen?: Record<string, unknown> } {
  return JSON.parse(localStorage.getItem(KEY) ?? "{}") as { scroll?: unknown; seen?: Record<string, unknown> }
}

function cardOf(title: string): HTMLElement {
  const card = screen.getByText(title).closest("li")
  if (card === null) throw new Error(`no card for ${title}`)
  return card
}

beforeEach(() => {
  localStorage.clear()
  FakeIntersectionObserver.reset()
  // Given an earlier visit at 08:00 that leaves the first two cards seen
  const seenStore = createSeenStore(localStorage)
  seenStore.beginVisit(
    "visit-0",
    items.map((item) => item.id),
    EARLIER_VISIT,
  )
  for (const item of [itemA, itemB]) seenStore.markSeen(item.id, EARLIER_SEEN_AT)
})

afterEach(() => {
  Reflect.deleteProperty(document, "visibilityState")
  vi.restoreAllMocks()
})

describe("SLICE-028 AC-02 a card that sank below the Seen divider is still found", () => {
  test("AC-02 FR-01 F is marked seen at the top of the screen, left at 10:00, opened at 10:25: F below the divider is at the top", async () => {
    // Given the reader opens Feed at 10:00 and scrolls card F, still unseen, to the top of the screen
    const hiding = trackHiding()
    const clock = manualScheduler()
    const first = fakeLayout()
    const firstPage = renderFeed({
      feed,
      now: LEFT_AT,
      positionStore: createPositionStore(localStorage),
      seenStore: createSeenStore(localStorage),
      scrolling: first.scrolling,
      visitId: "visit-1",
      viewing: { IntersectionObserver: FakeIntersectionObserver, schedule: clock.schedule },
    })
    await screen.findByText(itemF.title)
    expect(listRows(firstPage.container, items)).toEqual([
      itemC.title,
      itemD.title,
      itemE.title,
      itemF.title,
      "Seen · 2",
      itemA.title,
      itemB.title,
    ])
    await hiding.waitUntilListening()
    await waitUntilWatched(cardOf(itemF.title))
    first.scrollItemToTop(itemF.id, -30)

    // and F is half on screen for a second, so it is marked seen
    act(() => {
      for (const observer of FakeIntersectionObserver.instances) {
        for (const element of observer.observed) {
          if (cardOf(itemF.title).contains(element)) observer.show(element, 0.5)
        }
      }
      clock.advance(1000)
    })
    expect(storedValue().seen?.[itemF.id]).toEqual({ at: LEFT_AT.toISOString(), opened: false })

    // and Feed is hidden at 10:00, which stores card F
    window.dispatchEvent(new Event("pagehide"))
    expect(storedValue().scroll).toEqual({ anchorId: itemF.id, offset: -30, at: LEFT_AT.toISOString() })

    // When a new page opens at 10:25 over the same storage
    firstPage.unmount()
    vi.mocked(HTMLElement.prototype.getBoundingClientRect).mockRestore()
    const second = fakeLayout()
    const secondPage = renderFeed({
      feed,
      now: BACK_AT,
      positionStore: createPositionStore(localStorage),
      seenStore: createSeenStore(localStorage),
      scrolling: second.scrolling,
      visitId: "visit-2",
    })
    await screen.findByText(itemF.title)

    // Then unseen cards come first, then the divider, then the seen cards with F among them
    expect(listRows(secondPage.container, items)).toEqual([
      itemC.title,
      itemD.title,
      itemE.title,
      "Seen · 3",
      itemA.title,
      itemB.title,
      itemF.title,
    ])
    expect(cardOf(itemF.title)).toHaveAttribute("data-seen", "true")
    // and F, below the divider, is at the top of the screen at its remembered offset
    expect(second.topOf(itemF.id)).toBe(-30)
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-02 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
