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

// SLICE-028 AC-03 Back after 30 minutes opens at the top (FR-02, INV-01). The setup is that of AC-02:
// F sank below the Seen divider, and Feed was left at 10:00.

const KEY = "feed:v1"

// Times are built from local components so the test passes in any time zone.
const EARLIER_VISIT = new Date(2026, 11, 7, 8, 0, 0)
const EARLIER_SEEN_AT = new Date(2026, 11, 7, 8, 30, 0)
const LEFT_AT = new Date(2026, 11, 7, 10, 0, 0)
const BACK_AT = new Date(2026, 11, 7, 10, 30, 0)

const itemA = makeItem({ title: "Story A" })
const itemB = makeItem({ title: "Story B" })
const itemC = makeItem({ title: "Story C" })
const itemD = makeItem({ title: "Story D" })
const itemE = makeItem({ title: "Story E" })
const itemF = makeItem({ title: "Story F" })
const items = [itemA, itemB, itemC, itemD, itemE, itemF]
const feed = makeFeed({ generated_at: new Date(2026, 11, 7, 9, 55, 0).toISOString(), items })

function storedScroll(): unknown {
  return (JSON.parse(localStorage.getItem(KEY) ?? "{}") as { scroll?: unknown }).scroll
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
  vi.restoreAllMocks()
})

describe("SLICE-028 AC-03 back after 30 minutes opens at the top", () => {
  test("AC-03 FR-02 INV-01 F below the divider, left at 10:00, opened at exactly 10:30: Feed opens at the top", async () => {
    // Given the reader scrolled card F to the top of the screen, F was marked seen, and Feed was left at 10:00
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
    await hiding.waitUntilListening()
    await waitUntilWatched(cardOf(itemF.title))
    first.scrollItemToTop(itemF.id, -30)
    act(() => {
      for (const observer of FakeIntersectionObserver.instances) {
        for (const element of observer.observed) {
          if (cardOf(itemF.title).contains(element)) observer.show(element, 0.5)
        }
      }
      clock.advance(1000)
    })
    window.dispatchEvent(new Event("pagehide"))
    expect(storedScroll()).toEqual({ anchorId: itemF.id, offset: -30, at: LEFT_AT.toISOString() })

    // When a new page opens at exactly 10:30 over the same storage
    firstPage.unmount()
    vi.mocked(HTMLElement.prototype.getBoundingClientRect).mockRestore()
    const second = fakeLayout()
    const consoleError = vi.spyOn(console, "error")
    const secondPage = renderFeed({
      feed,
      now: BACK_AT,
      positionStore: createPositionStore(localStorage),
      seenStore: createSeenStore(localStorage),
      scrolling: second.scrolling,
      visitId: "visit-2",
    })
    await screen.findByText(itemF.title)

    // Then Feed opens at the top, with the rows still unseen cards, the divider, then seen cards
    for (const [top] of second.scrolling.scrollTo.mock.calls) expect(top).toBe(0)
    expect(second.scrolling.scrollY()).toBe(0)
    expect(listRows(secondPage.container, items)).toEqual([
      itemC.title,
      itemD.title,
      itemE.title,
      "Seen · 3",
      itemA.title,
      itemB.title,
      itemF.title,
    ])
    expect(screen.queryByRole("alert")).toBeNull()
    expect(consoleError).not.toHaveBeenCalled()
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-03 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
