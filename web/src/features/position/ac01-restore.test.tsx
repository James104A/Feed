import { render, screen } from "@testing-library/react"
import App from "@/App"
import { createSeenStore } from "@/features/seen/storage"
import { fakeLayout } from "@/test/fakeLayout"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { trackHiding } from "@/test/hiding"
import { feedSchemaErrors } from "@/test/schema"
import { createPositionStore } from "./storage"

// AC-01 Coming back after reading restores the position (FR-01, FR-02, INV-01), with the order of
// SLICE-008 kept: only the scroll position is restored.

const KEY = "feed:v1"

// Times are built from local components so the test passes in any time zone.
const PREVIOUS_VISIT = new Date(2026, 10, 27, 8, 0, 0)
const SEEN_AT = new Date(2026, 10, 27, 8, 30, 0)
const FIRST_VISIT = new Date(2026, 10, 27, 10, 0, 0)
const RELOAD = new Date(2026, 10, 27, 10, 30, 0)

const itemA = makeItem({ title: "Story A" })
const itemB = makeItem({ title: "Story B" })
const itemC = makeItem({ title: "Story C" })
const itemD = makeItem({ title: "Story D" })
const itemE = makeItem({ title: "Story E" })
const itemF = makeItem({ title: "Story F" })
const items = [itemA, itemB, itemC, itemD, itemE, itemF]
const feed: FixtureFeed = makeFeed({
  generated_at: new Date(2026, 10, 27, 9, 55, 0).toISOString(),
  items,
})
const expectedRows = [
  itemA.title,
  itemB.title,
  itemC.title,
  "Seen · 3",
  itemD.title,
  itemE.title,
  itemF.title,
]

/** What each list row is, top to bottom: a story title or the divider text. */
function rows(container: HTMLElement): string[] {
  return Array.from(container.querySelectorAll("li")).map((row) => {
    const text = row.textContent ?? ""
    return items.find((item) => text.includes(item.title))?.title ?? text
  })
}

const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))
let sendBeacon: ReturnType<typeof vi.fn>
let fetchSpy: ReturnType<typeof vi.fn>

/** Opens Feed over the phone's storage, with new stores, as a fresh page load does. */
function openFeed(visitId: string, now: Date, layout: ReturnType<typeof fakeLayout>) {
  return render(
    <App
      fetchFeedFile={fetchFeedFile}
      isOnline={() => true}
      now={() => now}
      positionStore={createPositionStore(localStorage)}
      scrolling={layout.scrolling}
      seenStore={createSeenStore(localStorage)}
      visitId={visitId}
    />,
  )
}

beforeEach(() => {
  localStorage.clear()
  fetchFeedFile.mockClear()
  sendBeacon = vi.fn()
  fetchSpy = vi.fn()
  vi.stubGlobal("fetch", fetchSpy)
  Object.defineProperty(navigator, "sendBeacon", { configurable: true, writable: true, value: sendBeacon })
  // Given an earlier visit, in which D, E and F were seen.
  const seenStore = createSeenStore(localStorage)
  seenStore.beginVisit(
    "visit-0",
    items.map((item) => item.id),
    PREVIOUS_VISIT,
  )
  for (const item of [itemD, itemE, itemF]) seenStore.markSeen(item.id, SEEN_AT)
})

afterEach(() => {
  Reflect.deleteProperty(document, "visibilityState")
  Reflect.deleteProperty(navigator, "sendBeacon")
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

function storedScroll(): unknown {
  return (JSON.parse(localStorage.getItem(KEY) ?? "{}") as { scroll?: unknown }).scroll
}

/** The reader scrolls so F is at the top of the screen, Feed is hidden by `hide`, and the phone reloads it. */
async function readAndReturn(hide: () => void) {
  const setItem = vi.spyOn(Storage.prototype, "setItem")

  // AC-02: wait until the page is listening before Feed is hidden (INV-04: no check below changes).
  // AC-05: with this wait, the position folder passes 30 runs and the full web suite 20 runs in a row (the stability runs are the evidence).
  const hiding = trackHiding()
  const first = fakeLayout()
  const firstPage = openFeed("visit-1", FIRST_VISIT, first)
  await screen.findByText(itemF.title)
  await hiding.waitUntilListening()
  first.scrollItemToTop(itemF.id, -30)

  hide()
  expect(storedScroll()).toEqual({ anchorId: itemF.id, offset: -30, at: FIRST_VISIT.toISOString() })

  // When the phone reloads Feed: the page goes away and a new one opens at scroll 0.
  firstPage.unmount()
  vi.mocked(HTMLElement.prototype.getBoundingClientRect).mockRestore()
  const second = fakeLayout()
  const secondPage = openFeed("visit-2", RELOAD, second)
  await screen.findByText(itemF.title)

  // Then F is at the top of the screen again, and the order of SLICE-008 is kept.
  expect(second.topOf(itemF.id)).toBe(-30)
  expect(rows(secondPage.container)).toEqual(expectedRows)

  // INV-01: nothing about the position was sent anywhere, and only feed:v1 was written.
  for (const [path] of fetchFeedFile.mock.calls as unknown as [string][]) expect(path).toBe("data/feed.json")
  expect(fetchSpy).not.toHaveBeenCalled()
  expect(sendBeacon).not.toHaveBeenCalled()
  expect(setItem).toHaveBeenCalled()
  expect(setItem.mock.calls.every(([key]) => key === KEY)).toBe(true)
}

describe("AC-01 coming back after reading restores the position", () => {
  test("AC-01 FR-01 FR-02 hidden by pagehide, the reload shows F at the top of the screen again", async () => {
    await readAndReturn(() => window.dispatchEvent(new Event("pagehide")))
  })

  test("AC-01 FR-01 FR-02 hidden by visibilitychange, the reload shows F at the top of the screen again", async () => {
    await readAndReturn(() => {
      Object.defineProperty(document, "visibilityState", { configurable: true, get: () => "hidden" })
      document.dispatchEvent(new Event("visibilitychange"))
    })
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-01 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
