import { act, render, screen } from "@testing-library/react"
import App from "@/App"
import { createVisitStore } from "@/features/visits/storage"
import { FEED_KEY } from "@/lib/storage"
import { blockedStorage } from "@/test/blockedStorage"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"

// AC-03 No memory hides the stats (FR-05).
// Times are built from local date parts, so the tests pass in any time zone.

/** Thursday 3 December 2026, 10:00 local. */
const NOW = new Date(2026, 11, 3, 10, 0, 0)

const feed: FixtureFeed = makeFeed({
  generated_at: new Date(2026, 11, 3, 9, 55, 0).toISOString(),
  items: [makeItem({ title: "First story" }), makeItem({ title: "Second story" })],
})

/** The phone's storage reads fine but refuses every write, as a full storage does. */
function fullStorage(): Storage {
  vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => {
    throw new DOMException("The quota has been exceeded.", "QuotaExceededError")
  })
  return localStorage
}

let clock: Date
let visibility: DocumentVisibilityState
let consoleError: ReturnType<typeof vi.spyOn>

beforeEach(() => {
  localStorage.clear()
  clock = NOW
  visibility = "visible"
  Object.defineProperty(document, "visibilityState", { configurable: true, get: () => visibility })
  consoleError = vi.spyOn(console, "error").mockImplementation(() => {})
})

afterEach(() => {
  // Removes the stub so the document's own visibilityState is back for other tests.
  Reflect.deleteProperty(document, "visibilityState")
  vi.restoreAllMocks()
})

function expectNoStats(): void {
  expect(screen.queryByRole("contentinfo")).toBeNull()
  expect(screen.queryByText(/visits today/)).toBeNull()
  // No message about memory is shown either.
  expect(screen.queryByRole("alert")).toBeNull()
  expect(screen.queryByText(/memory|storage|private mode/i)).toBeNull()
}

describe("AC-03 no memory hides the stats", () => {
  test.each([
    ["no storage at all", () => createVisitStore(null)],
    ["a storage whose getItem and setItem throw a SecurityError", () => createVisitStore(blockedStorage())],
    ["a storage whose setItem throws a QuotaExceededError", () => createVisitStore(fullStorage())],
  ])("AC-03 FR-05 with %s, the cards show and the stats are hidden", async (_name, makeStore) => {
    // Given the phone lets Feed remember nothing
    const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))

    // When the reader opens Feed
    render(
      <App fetchFeedFile={fetchFeedFile} isOnline={() => true} now={() => clock} visitStore={makeStore()} />,
    )

    // Then the feed works, the stats are hidden, and the visit store wrote nothing
    expect(await screen.findByText("First story")).toBeInTheDocument()
    expect(screen.getByText("Second story")).toBeInTheDocument()
    expectNoStats()
    const stored = JSON.parse(localStorage.getItem(FEED_KEY) ?? "{}") as Record<string, unknown>
    expect(stored.visits).toBeUndefined()

    // And hiding and showing the page again still shows no stats and throws nothing
    for (const [state, time] of [
      ["hidden", new Date(2026, 11, 3, 10, 3, 0)],
      ["visible", new Date(2026, 11, 3, 10, 5, 0)],
    ] as const) {
      clock = time
      visibility = state
      await act(async () => {
        document.dispatchEvent(new Event("visibilitychange"))
      })
      expectNoStats()
    }
    await act(async () => {
      window.dispatchEvent(new Event("pagehide"))
    })
    expectNoStats()
    expect(screen.getByText("First story")).toBeInTheDocument()
    expect(consoleError).not.toHaveBeenCalled()
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-03 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
