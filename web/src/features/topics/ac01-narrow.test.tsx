import { fireEvent, render, screen } from "@testing-library/react"
import App from "@/App"
import { createSeenStore, type SeenStore } from "@/features/seen/storage"
import { FakeIntersectionObserver, manualScheduler } from "@/test/fakeViewing"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { createTopicStore } from "./storage"

// AC-01 Tapping a chip narrows the feed (FR-01, FR-02).

const END_MESSAGE = "That's everything worth your time right now"

// Times are built from local components so the test passes in any time zone.
const FIRST_VISIT = new Date(2026, 10, 25, 9, 0, 0)
const SECOND_VISIT = new Date(2026, 10, 25, 9, 30, 0)

const topics = [
  { id: "nfl", label: "NFL" },
  { id: "ai", label: "AI" },
]

// Given a feed with 5 NFL items and 3 AI items, interleaved.
const nfl = [1, 2, 3, 4, 5].map((n) => makeItem({ topic: "nfl", title: `NFL story ${n}` }))
const ai = [1, 2, 3].map((n) => makeItem({ topic: "ai", title: `AI story ${n}` }))
const [nfl1, nfl2, nfl3, nfl4, nfl5] = nfl as [
  (typeof nfl)[number],
  (typeof nfl)[number],
  (typeof nfl)[number],
  (typeof nfl)[number],
  (typeof nfl)[number],
]
const [ai1, ai2, ai3] = ai as [(typeof ai)[number], (typeof ai)[number], (typeof ai)[number]]
const feed: FixtureFeed = makeFeed({
  generated_at: new Date(2026, 10, 25, 8, 55, 0).toISOString(),
  topics,
  items: [nfl1, ai1, nfl2, nfl3, ai2, nfl4, ai3, nfl5],
})
const titles = feed.items.map((item) => item.title)

/** What each list row is, top to bottom: a story title or the divider text. */
function rows(container: HTMLElement): string[] {
  return Array.from(container.querySelectorAll("li")).map((row) => {
    const text = row.textContent ?? ""
    return titles.find((title) => text.includes(title)) ?? text
  })
}

function isAfter(earlier: Element, later: Element): boolean {
  return Boolean(earlier.compareDocumentPosition(later) & Node.DOCUMENT_POSITION_FOLLOWING)
}

function openFeed(seenStore: SeenStore) {
  const clock = manualScheduler()
  const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))
  return render(
    <App
      fetchFeedFile={fetchFeedFile}
      isOnline={() => true}
      now={() => SECOND_VISIT}
      seenStore={seenStore}
      topicStore={createTopicStore(localStorage)}
      viewing={{ IntersectionObserver: FakeIntersectionObserver, schedule: clock.schedule }}
      visitId="visit-2"
    />,
  )
}

beforeEach(() => {
  localStorage.clear()
  FakeIntersectionObserver.reset()
})

describe("AC-01 tapping a chip narrows the feed", () => {
  test("AC-01 tapping NFL 5 shows only the 5 NFL items in feed order, then the end message", async () => {
    const { container } = openFeed(createSeenStore(localStorage))

    // Given the chip row reads "All", "NFL 5", "AI 3"
    await screen.findByRole("radio", { name: "All" })
    expect(screen.getAllByRole("radio").map((chip) => chip.textContent)).toEqual(["All", "NFL 5", "AI 3"])

    // When the reader taps "NFL 5"
    fireEvent.click(screen.getByRole("radio", { name: "NFL 5" }))

    // Then only the 5 NFL items show, in feed order, followed by the end message
    expect(container.querySelectorAll("li[data-item-id]")).toHaveLength(5)
    expect(rows(container)).toEqual(nfl.map((item) => item.title))
    expect(screen.queryByText(/^AI story/)).toBeNull()
    const lastCard = screen.getByText(nfl5.title).closest("li")
    expect(lastCard).not.toBeNull()
    if (lastCard === null) return
    expect(isAfter(lastCard, screen.getByText(END_MESSAGE))).toBe(true)
  })

  test("FR-02 narrowing keeps the seen divider, counting only the seen items now shown", async () => {
    // Given a previous visit marked one NFL item and one AI item as seen
    const seenStore = createSeenStore(localStorage)
    seenStore.beginVisit(
      "visit-1",
      feed.items.map((item) => item.id),
      FIRST_VISIT,
    )
    seenStore.markSeen(nfl2.id, FIRST_VISIT)
    seenStore.markSeen(ai1.id, FIRST_VISIT)
    const { container } = openFeed(seenStore)
    await screen.findByRole("radio", { name: "NFL 5" })

    // When the reader taps "NFL 5"
    fireEvent.click(screen.getByRole("radio", { name: "NFL 5" }))

    // Then the 4 unseen NFL cards come first, then "Seen · 1", then the dimmed seen NFL card
    expect(rows(container)).toEqual([nfl1.title, nfl3.title, nfl4.title, nfl5.title, "Seen · 1", nfl2.title])
    const seenCard = screen.getByText(nfl2.title).closest("li")
    expect(seenCard).toHaveAttribute("data-seen", "true")
    expect(seenCard).toHaveClass("feed-seen")
    expect(seenCard).not.toHaveClass("opacity-60")
    expect(screen.getByText("Seen · 1")).toBeInTheDocument()

    // and the end message follows, and no AI card is shown
    if (seenCard === null) return
    expect(isAfter(seenCard, screen.getByText(END_MESSAGE))).toBe(true)
    expect(screen.queryByText(/^AI story/)).toBeNull()
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-01 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
