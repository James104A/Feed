import { act, render, screen } from "@testing-library/react"
import App from "@/App"
import { FEED_PATH } from "@/features/feed/feed"
import { createVisitStore } from "@/features/visits/storage"
import { FEED_KEY } from "@/lib/storage"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"

// AC-02 Visit stats count up (FR-02, FR-03, FR-04), and INV-01 nothing leaves the phone.
// Times are built from local date parts, so the tests pass in any time zone.

/** Thursday 3 December 2026, 10:00 local. This week began on Monday 30 November, 00:00 local. */
const NOW = new Date(2026, 11, 3, 10, 0, 0)
const MINUTE = 60 * 1000

function local(month: number, day: number, hour: number, minute = 0): Date {
  return new Date(2026, month, day, hour, minute, 0)
}

const feed: FixtureFeed = makeFeed({
  generated_at: local(11, 3, 9, 55).toISOString(),
  items: [makeItem({ title: "First story" }), makeItem({ title: "Second story" })],
})

/** Today's two finished visits (4 and 6 minutes) and three earlier this week (5 minutes each). */
function seedEarlierVisits(): void {
  const finished = (at: Date, minutes: number) => ({ at: at.toISOString(), ms: minutes * MINUTE })
  const visits = [
    finished(local(10, 30, 20), 5),
    finished(local(11, 1, 20), 5),
    finished(local(11, 2, 20), 5),
    finished(local(11, 3, 8), 4),
    finished(local(11, 3, 9), 6),
  ]
  localStorage.setItem(FEED_KEY, JSON.stringify({ visits }))
}

function storedVisits(): { at: string; ms: number | null }[] {
  const stored = JSON.parse(localStorage.getItem(FEED_KEY) ?? "{}") as {
    visits: { at: string; ms: number | null }[]
  }
  return stored.visits
}

let clock: Date
let visibility: DocumentVisibilityState
let fetchFeedFile: ReturnType<typeof vi.fn<(path: string, init?: RequestInit) => Promise<Response>>>
let fetchSpy: ReturnType<typeof vi.fn>
let openSpy: ReturnType<typeof vi.spyOn>
let beaconSpy: ReturnType<typeof vi.fn>

beforeEach(() => {
  localStorage.clear()
  clock = NOW
  visibility = "visible"
  fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))
  Object.defineProperty(document, "visibilityState", { configurable: true, get: () => visibility })
  // INV-01: watch every way a page could send something out.
  fetchSpy = vi.fn()
  vi.stubGlobal("fetch", fetchSpy)
  openSpy = vi.spyOn(XMLHttpRequest.prototype, "open")
  beaconSpy = vi.fn()
  Object.defineProperty(navigator, "sendBeacon", { configurable: true, value: beaconSpy })
})

afterEach(() => {
  // Removes the stubs so the document's and navigator's own properties are back for other tests.
  Reflect.deleteProperty(document, "visibilityState")
  Reflect.deleteProperty(navigator, "sendBeacon")
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

/** The reader opens Feed at `NOW` with the visit store over the phone's storage. */
async function openFeed() {
  render(
    <App
      fetchFeedFile={fetchFeedFile}
      isOnline={() => true}
      now={() => clock}
      visitStore={createVisitStore(localStorage)}
    />,
  )
  await screen.findByText("First story")
}

function footerText(): string | null {
  return screen.getByRole("contentinfo").textContent
}

/** The page is hidden or shown again at `time`. */
async function changeVisibility(state: DocumentVisibilityState, time: Date) {
  clock = time
  visibility = state
  await act(async () => {
    document.dispatchEvent(new Event("visibilitychange"))
  })
}

/** The phone closes Feed at `time`. */
async function closeFeed(time: Date) {
  clock = time
  await act(async () => {
    window.dispatchEvent(new Event("pagehide"))
  })
}

describe("AC-02 visit stats count up", () => {
  test("AC-02 FR-02 FR-04 opening Feed at 10:00 shows the counts and records a visit start", async () => {
    // Given today's two finished visits and three earlier this week
    seedEarlierVisits()

    // When the reader opens Feed at 10:00
    await openFeed()

    // Then the footer shows the counts including this visit, and the visit start is recorded
    expect(footerText()).toBe("3 visits today · 6 this week · avg 5 min")
    expect(storedVisits().at(-1)).toEqual({ at: NOW.toISOString(), ms: null })
  })

  test("AC-02 FR-03 FR-04 hiding Feed records the length, coming back starts a visit, closing records it", async () => {
    seedEarlierVisits()
    await openFeed()

    // When Feed is hidden at 10:07, the visit's length is recorded
    await changeVisibility("hidden", local(11, 3, 10, 7))
    expect(storedVisits().at(-1)).toEqual({ at: NOW.toISOString(), ms: 420000 })

    // When the reader comes back at 10:20, a new visit starts and the footer counts it
    await changeVisibility("visible", local(11, 3, 10, 20))
    expect(footerText()).toBe("4 visits today · 7 this week · avg 5 min")
    expect(storedVisits().at(-1)).toEqual({ at: local(11, 3, 10, 20).toISOString(), ms: null })

    // When the phone closes Feed at 10:23, that visit's 3 minutes are recorded
    await closeFeed(local(11, 3, 10, 23))
    expect(storedVisits().at(-1)).toEqual({ at: local(11, 3, 10, 20).toISOString(), ms: 180000 })
  })

  test("INV-01 nothing leaves the phone: only the feed file is fetched, and nothing is beaconed or sent", async () => {
    seedEarlierVisits()
    await openFeed()
    await changeVisibility("hidden", local(11, 3, 10, 7))
    await changeVisibility("visible", local(11, 3, 10, 20))
    await closeFeed(local(11, 3, 10, 23))

    expect(fetchFeedFile.mock.calls.length).toBeGreaterThan(0)
    for (const [path] of fetchFeedFile.mock.calls) expect(path).toBe(FEED_PATH)
    expect(fetchSpy).not.toHaveBeenCalled()
    expect(openSpy).not.toHaveBeenCalled()
    expect(beaconSpy).not.toHaveBeenCalled()
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-02 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
