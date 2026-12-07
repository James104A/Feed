import { screen } from "@testing-library/react"
import { createSeenStore } from "@/features/seen/storage"
import { fakeLayout } from "@/test/fakeLayout"
import { makeFeed, makeItem } from "@/test/feedFixture"
import { trackHiding } from "@/test/hiding"
import { renderFeed } from "@/test/renderFeed"
import { feedSchemaErrors } from "@/test/schema"
import { createPositionStore } from "./storage"

// SLICE-028 AC-01 Back within 30 minutes returns to the card (FR-01).

const KEY = "feed:v1"

// Times are built from local components so the test passes in any time zone.
const LEFT_AT = new Date(2026, 11, 7, 10, 0, 0)
const BACK_AT = new Date(2026, 11, 7, 10, 20, 0)

const itemF = makeItem({ title: "Story F" })
const items = [
  makeItem({ title: "Story A" }),
  makeItem({ title: "Story B" }),
  makeItem({ title: "Story C" }),
  makeItem({ title: "Story D" }),
  makeItem({ title: "Story E" }),
  itemF,
]
const feed = makeFeed({ generated_at: new Date(2026, 11, 7, 9, 55, 0).toISOString(), items })

/** Opens Feed over the phone's storage, with new stores, as a fresh page load does. */
function openFeed(visitId: string, now: Date, layout: ReturnType<typeof fakeLayout>) {
  return renderFeed({
    feed,
    now,
    positionStore: createPositionStore(localStorage),
    seenStore: createSeenStore(localStorage),
    scrolling: layout.scrolling,
    visitId,
  })
}

beforeEach(() => {
  localStorage.clear()
})

afterEach(() => {
  vi.restoreAllMocks()
})

describe("SLICE-028 AC-01 back within 30 minutes returns to the card", () => {
  test("AC-01 FR-01 left at 10:00 with F at the top, opened again at 10:20, F is at the top at its offset", async () => {
    // Given the reader opened Feed at 10:00 and scrolled card F to the top of the screen
    const hiding = trackHiding()
    const first = fakeLayout()
    const firstPage = openFeed("visit-1", LEFT_AT, first)
    await screen.findByText(itemF.title)
    await hiding.waitUntilListening()
    first.scrollItemToTop(itemF.id, -30)

    // and left Feed, which stores card F at 10:00
    window.dispatchEvent(new Event("pagehide"))
    const stored = (JSON.parse(localStorage.getItem(KEY) ?? "{}") as { scroll?: unknown }).scroll
    expect(stored).toEqual({ anchorId: itemF.id, offset: -30, at: LEFT_AT.toISOString() })

    // When a new page opens at 10:20 over the same storage
    firstPage.unmount()
    vi.mocked(HTMLElement.prototype.getBoundingClientRect).mockRestore()
    const second = fakeLayout()
    openFeed("visit-2", BACK_AT, second)
    await screen.findByText(itemF.title)

    // Then card F is at the top of the screen at its remembered offset
    expect(second.topOf(itemF.id)).toBe(-30)
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-01 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
