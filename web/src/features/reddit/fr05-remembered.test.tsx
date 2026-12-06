import { fireEvent, render, screen } from "@testing-library/react"
import App from "@/App"
import { FEED_PATH, type FetchFeedFile } from "@/features/feed/feed"
import { feedSchemaErrors } from "@/test/schema"
import fixture from "../../../e2e/fixtures/feed-slice013.json"

// FR-05 (INV-03): an expanded post stays expanded for 72 hours, remembered on this phone only.

const KEY = "feed:v1"
const HOUR = 60 * 60 * 1000
const NOW = new Date(2026, 10, 24, 14, 0, 0)
const hoursBefore = (hours: number) => new Date(NOW.getTime() - hours * HOUR)

const TEXT_POST_ID = "bbbbbbbbbbbbbbb1"
const TITLE = "Film room: the second half"
const SECOND_PARAGRAPH = "Pittsburgh's third-down calls changed after the break."

function fetchFixture() {
  return vi.fn<FetchFeedFile>(() => Promise.resolve(new Response(JSON.stringify(fixture), { status: 200 })))
}

function seedExpanded(at: Date) {
  localStorage.setItem(KEY, JSON.stringify({ expanded: { [TEXT_POST_ID]: at.toISOString() } }))
}

function storedExpanded(): Record<string, string> {
  const stored = JSON.parse(localStorage.getItem(KEY) ?? "{}") as { expanded?: Record<string, string> }
  return stored.expanded ?? {}
}

beforeEach(() => {
  localStorage.clear()
})

afterEach(() => {
  vi.restoreAllMocks()
})

describe("FR-05 an expanded post is remembered for 72 hours, on this phone only", () => {
  test("FR-05 the fixture validates against contracts/feed.schema.json (ADR-0011)", () => {
    expect(feedSchemaErrors(fixture)).toEqual([])
  })

  test("FR-05 a post recorded 71 hours 59 minutes ago opens expanded with no tap", async () => {
    seedExpanded(new Date(NOW.getTime() - (71 * 60 + 59) * 60 * 1000))
    render(<App fetchFeedFile={fetchFixture()} isOnline={() => true} now={() => NOW} />)

    const thread = await screen.findByRole("link", { name: "View thread" })
    expect(thread.getAttribute("href")).toMatch(/^https:\/\/old\.reddit\.com\//)
    expect(document.body).toHaveTextContent(SECOND_PARAGRAPH)
    expect(screen.queryByRole("button", { name: TITLE })).toBeNull()
  })

  test("FR-05 a post recorded exactly 72 hours ago opens collapsed, and a fresh open removes its record", async () => {
    seedExpanded(hoursBefore(72))
    render(<App fetchFeedFile={fetchFixture()} isOnline={() => true} now={() => NOW} />)

    expect(await screen.findByRole("button", { name: TITLE })).toHaveAttribute("aria-expanded", "false")
    expect(document.body).not.toHaveTextContent(SECOND_PARAGRAPH)
    expect(screen.queryByRole("link", { name: "View thread" })).toBeNull()
    expect(storedExpanded()[TEXT_POST_ID]).toBeUndefined()
  })

  test("FR-05 INV-03 opening the saved copy offline shows the remembered post expanded and writes nothing", async () => {
    const stored = JSON.stringify({
      savedFeed: { feed: fixture, savedAt: hoursBefore(2).toISOString() },
      expanded: {
        [TEXT_POST_ID]: hoursBefore(1).toISOString(),
        "an-old-post": hoursBefore(80).toISOString(),
      },
    })
    localStorage.setItem(KEY, stored)
    const fetchFeedFile = fetchFixture()
    render(<App fetchFeedFile={fetchFeedFile} isOnline={() => false} now={() => NOW} />)

    expect(await screen.findByRole("link", { name: "View thread" })).toBeInTheDocument()
    expect(screen.getByText("Showing saved copy")).toBeInTheDocument()
    expect(screen.queryByRole("button", { name: TITLE })).toBeNull()
    // The saved copy and the expanded-post memory are untouched; SLICE-016 records the open as a visit,
    // which is its own behaviour, so the visits field is left out of this comparison.
    const after = JSON.parse(localStorage.getItem(KEY) ?? "{}") as Record<string, unknown>
    delete after.visits
    expect(after).toEqual(JSON.parse(stored))
  })

  test("FR-05 when the phone allows no storage the page still renders and a tap still expands the post", async () => {
    const blocked = () => {
      throw new DOMException("The operation is insecure.", "SecurityError")
    }
    vi.spyOn(Storage.prototype, "getItem").mockImplementation(blocked)
    vi.spyOn(Storage.prototype, "setItem").mockImplementation(blocked)
    render(<App fetchFeedFile={fetchFixture()} isOnline={() => true} now={() => NOW} />)

    fireEvent.click(await screen.findByRole("button", { name: TITLE }))

    expect(screen.getByRole("link", { name: "View thread" })).toBeInTheDocument()
    expect(document.body).toHaveTextContent(SECOND_PARAGRAPH)
  })

  test("INV-03 the memory is sent nowhere: the feed file is the only thing fetched, and no request names a post", async () => {
    seedExpanded(hoursBefore(1))
    const fetchFeedFile = fetchFixture()
    render(<App fetchFeedFile={fetchFeedFile} isOnline={() => true} now={() => NOW} />)
    await screen.findByRole("link", { name: "View thread" })

    expect(fetchFeedFile).toHaveBeenCalled()
    expect(fetchFeedFile.mock.calls.every(([path]) => path === FEED_PATH)).toBe(true)
    expect(JSON.stringify(fetchFeedFile.mock.calls)).not.toContain(TEXT_POST_ID)
  })
})
