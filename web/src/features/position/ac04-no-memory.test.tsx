import { render, screen } from "@testing-library/react"
import App from "@/App"
import { createSeenStore } from "@/features/seen/storage"
import { fakeLayout } from "@/test/fakeLayout"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { trackHiding } from "@/test/hiding"
import { feedSchemaErrors } from "@/test/schema"
import { createPositionStore, type PositionStore } from "./storage"

// AC-04 No memory allowed still works (FR-04).

// Times are built from local components so the test passes in any time zone.
const FIRST_OPEN = new Date(2026, 10, 27, 10, 0, 0)
const SECOND_OPEN = new Date(2026, 10, 27, 10, 30, 0)

const itemA = makeItem({ title: "Story A" })
const itemD = makeItem({ title: "Story D" })
const items = [
  itemA,
  makeItem({ title: "Story B" }),
  makeItem({ title: "Story C" }),
  itemD,
  makeItem({ title: "Story E" }),
  makeItem({ title: "Story F" }),
]
const feed: FixtureFeed = makeFeed({
  generated_at: new Date(2026, 10, 27, 9, 55, 0).toISOString(),
  items,
})

/** A storage whose reads and writes both throw, as when the phone blocks Feed from storing anything. */
function blockedStorage(): Storage {
  const blocked = () => {
    throw new DOMException("The operation is insecure.", "SecurityError")
  }
  return { getItem: blocked, setItem: blocked } as unknown as Storage
}

function open(positionStore: PositionStore, now: Date, layout: ReturnType<typeof fakeLayout>) {
  const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))
  return render(
    <App
      fetchFeedFile={fetchFeedFile}
      isOnline={() => true}
      now={() => now}
      positionStore={positionStore}
      scrolling={layout.scrolling}
      seenStore={createSeenStore(null)}
      visitId={`visit-${now.getTime()}`}
    />,
  )
}

beforeEach(() => {
  localStorage.clear()
})

afterEach(() => {
  Reflect.deleteProperty(document, "visibilityState")
  vi.restoreAllMocks()
})

describe("AC-04 no memory allowed still works", () => {
  test.each([
    [
      "a storage whose getItem and setItem throw a SecurityError",
      () => createPositionStore(blockedStorage()),
    ],
    ["no storage at all", () => createPositionStore(null)],
  ])(
    "AC-04 FR-04 with %s, the second open shows the list at the top and nothing errors",
    async (_name, makeStore) => {
      // Given the phone does not allow Feed to remember anything
      const consoleError = vi.spyOn(console, "error").mockImplementation(() => {})
      const positionStore = makeStore()

      // When the reader scrolls, Feed is hidden (both ways) and reloaded
      // AC-03: wait until the page is listening before Feed is hidden (INV-04: no check changes).
      const hiding = trackHiding()
      const first = fakeLayout()
      const firstPage = open(positionStore, FIRST_OPEN, first)
      await screen.findByText(itemD.title)
      await hiding.waitUntilListening()
      first.scrollItemToTop(itemD.id, -30)
      expect(() => {
        window.dispatchEvent(new Event("pagehide"))
        Object.defineProperty(document, "visibilityState", { configurable: true, get: () => "hidden" })
        document.dispatchEvent(new Event("visibilitychange"))
      }).not.toThrow()
      firstPage.unmount()
      Reflect.deleteProperty(document, "visibilityState")
      vi.mocked(HTMLElement.prototype.getBoundingClientRect).mockRestore()
      const second = fakeLayout()
      open(positionStore, SECOND_OPEN, second)

      // Then the whole list is shown at the top, with no error
      await screen.findByText(itemA.title)
      for (const item of items) expect(screen.getByText(item.title)).toBeInTheDocument()
      expect(second.scrolling.scrollY()).toBe(0)
      for (const [top] of second.scrolling.scrollTo.mock.calls) expect(top).toBe(0)
      expect(screen.queryByRole("alert")).toBeNull()
      expect(screen.queryByText(/couldn't|error/i)).toBeNull()
      expect(consoleError).not.toHaveBeenCalled()
    },
  )
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-04 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
