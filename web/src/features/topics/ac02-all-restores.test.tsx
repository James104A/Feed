import { fireEvent, render, screen } from "@testing-library/react"
import App from "@/App"
import { createSeenStore } from "@/features/seen/storage"
import { FakeIntersectionObserver, manualScheduler } from "@/test/fakeViewing"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { createTopicStore } from "./storage"

// AC-02 All restores everything (FR-03).

// The device clock is fixed at 10:00am local on 25 Nov 2026; times are built from local
// components so the test passes in any time zone.
const NOW = new Date(2026, 10, 25, 10, 0, 0)

const topics = [
  { id: "nfl", label: "NFL" },
  { id: "ai", label: "AI" },
]

// Given a feed with 5 NFL items and 3 AI items, interleaved.
const feed: FixtureFeed = makeFeed({
  generated_at: new Date(2026, 10, 25, 9, 55, 0).toISOString(),
  topics,
  items: [
    makeItem({ topic: "nfl", title: "NFL story 1" }),
    makeItem({ topic: "ai", title: "AI story 1" }),
    makeItem({ topic: "nfl", title: "NFL story 2" }),
    makeItem({ topic: "nfl", title: "NFL story 3" }),
    makeItem({ topic: "ai", title: "AI story 2" }),
    makeItem({ topic: "nfl", title: "NFL story 4" }),
    makeItem({ topic: "ai", title: "AI story 3" }),
    makeItem({ topic: "nfl", title: "NFL story 5" }),
  ],
})
const feedIds = feed.items.map((item) => item.id)

function shownIds(container: HTMLElement): string[] {
  return [...container.querySelectorAll("li[data-item-id]")].map(
    (row) => row.getAttribute("data-item-id") ?? "",
  )
}

function chosenChips(): string[] {
  return screen
    .getAllByRole("radio")
    .filter((chip) => chip.getAttribute("aria-checked") === "true")
    .map((chip) => chip.textContent ?? "")
}

beforeEach(() => {
  localStorage.clear()
  FakeIntersectionObserver.reset()
})

describe("AC-02 All restores everything", () => {
  test("AC-02 tapping All after NFL 5 shows all 8 items in feed order, with All chosen", async () => {
    const clock = manualScheduler()
    const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))
    const { container } = render(
      <App
        fetchFeedFile={fetchFeedFile}
        isOnline={() => true}
        now={() => NOW}
        seenStore={createSeenStore(localStorage)}
        topicStore={createTopicStore(localStorage)}
        viewing={{ IntersectionObserver: FakeIntersectionObserver, schedule: clock.schedule }}
        visitId="visit-1"
      />,
    )
    await screen.findByRole("radio", { name: "All" })

    // Given the reader tapped "NFL 5" and only the 5 NFL items show
    fireEvent.click(screen.getByRole("radio", { name: "NFL 5" }))
    expect(shownIds(container)).toHaveLength(5)
    expect(chosenChips()).toEqual(["NFL 5"])

    // When the reader taps "All"
    fireEvent.click(screen.getByRole("radio", { name: "All" }))

    // Then every item shows, in feed order, and "All" is the one chosen chip
    expect(shownIds(container)).toEqual(feedIds)
    expect(shownIds(container)).toHaveLength(8)
    expect(chosenChips()).toEqual(["All"])
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-02 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
