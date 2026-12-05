import { render, screen } from "@testing-library/react"
import App from "@/App"
import { createVisitStore } from "@/features/visits/storage"
import { FEED_KEY } from "@/lib/storage"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"

// Visit records over every limit, sent through App (FR-04, INV-01). A phone's storage is not trusted
// to hold a sane number of records, a sane time string or a sane length.
// Times are built from local date parts, so the tests pass in any time zone.

/** Thursday 3 December 2026, 10:00 local. */
const NOW = new Date(2026, 11, 3, 10, 0, 0)
const MINUTE = 60 * 1000

const feed: FixtureFeed = makeFeed({
  generated_at: new Date(2026, 11, 3, 9, 55, 0).toISOString(),
  items: [makeItem({ title: "First story" }), makeItem({ title: "Second story" })],
})

beforeEach(() => {
  localStorage.clear()
})

async function openFeedAtNow() {
  const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))
  render(
    <App
      fetchFeedFile={fetchFeedFile}
      isOnline={() => true}
      now={() => NOW}
      visitStore={createVisitStore(localStorage)}
    />,
  )
  // The cards are shown: the refresh completed whatever was stored.
  await screen.findByText("First story")
  expect(screen.getByText("Second story")).toBeInTheDocument()
}

describe("FR-04 INV-01 visit records over every limit", () => {
  test("FR-04 INV-01 5,000 stored entries, a 1e308 length, a 100,000-character time and a future visit still open Feed", async () => {
    const todayAt = (hour: number, minute: number) => new Date(2026, 11, 3, hour, minute, 0).toISOString()
    const eight = todayAt(8, 0)
    const visits: unknown[] = Array.from({ length: 4997 }, () => ({ at: eight, ms: MINUTE }))
    visits.push({ at: todayAt(8, 30), ms: 1e308 })
    visits.push({ at: eight.padEnd(100_000, " "), ms: MINUTE })
    visits.push({ at: new Date(2026, 11, 4, 8, 0, 0).toISOString(), ms: MINUTE })
    expect(visits).toHaveLength(5000)
    localStorage.setItem(FEED_KEY, JSON.stringify({ visits }))

    await openFeedAtNow()

    // Only the last 1,000 entries are looked at: 997 finished visits and the 1e308 one count (the
    // padded and the future records are dropped), plus this visit; the 1e308 length is not averaged.
    expect(screen.getByRole("contentinfo").textContent).toBe("999 visits today · 999 this week · avg 1 min")
    const stored = JSON.parse(localStorage.getItem(FEED_KEY) ?? "{}") as { visits: { at: string }[] }
    expect(stored.visits).toHaveLength(999)
    expect(stored.visits.length).toBeLessThanOrEqual(1000)
    for (const visit of stored.visits) expect(visit.at.length).toBeLessThanOrEqual(40)
  })

  test("FR-04 INV-01 a 2,000,000-character string where the visits array should be still opens Feed", async () => {
    localStorage.setItem(FEED_KEY, JSON.stringify({ visits: "x".repeat(2_000_000) }))

    await openFeedAtNow()

    expect(screen.getByRole("contentinfo").textContent).toBe("1 visits today · 1 this week · avg 0 min")
    const stored = JSON.parse(localStorage.getItem(FEED_KEY) ?? "{}") as { visits: unknown[] }
    expect(stored.visits).toEqual([{ at: NOW.toISOString(), ms: null }])
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("FR-04 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
