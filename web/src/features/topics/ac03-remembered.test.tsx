import { fireEvent, render, screen } from "@testing-library/react"
import App from "@/App"
import { createSeenStore } from "@/features/seen/storage"
import { FakeIntersectionObserver, manualScheduler } from "@/test/fakeViewing"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { createTopicStore } from "./storage"

// AC-03 The choice is remembered (FR-04), within ADR-0003's 72-hour pruning.

const HOUR = 60 * 60 * 1000

// Times are built from local components so the test passes in any time zone.
const VISIT_ONE = new Date(2026, 10, 25, 10, 0, 0)
const VISIT_TWO = new Date(VISIT_ONE.getTime() + HOUR)

const topics = [
  { id: "nfl", label: "NFL" },
  { id: "ai", label: "AI" },
]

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
const aiIds = feed.items.filter((item) => item.topic === "ai").map((item) => item.id)

function open(now: Date, visitId: string) {
  const clock = manualScheduler()
  const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))
  return render(
    <App
      fetchFeedFile={fetchFeedFile}
      isOnline={() => true}
      now={() => now}
      seenStore={createSeenStore(localStorage)}
      topicStore={createTopicStore(localStorage)}
      viewing={{ IntersectionObserver: FakeIntersectionObserver, schedule: clock.schedule }}
      visitId={visitId}
    />,
  )
}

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

describe("AC-03 the choice is remembered", () => {
  test("AC-03 the next visit an hour later opens on the chip the reader chose, with only its items", async () => {
    // Given the reader tapped "AI 3" on the last visit
    const first = open(VISIT_ONE, "visit-1")
    await screen.findByRole("radio", { name: "AI 3" })
    fireEvent.click(screen.getByRole("radio", { name: "AI 3" }))
    first.unmount()

    // When the reader opens Feed again an hour later
    const { container } = open(VISIT_TWO, "visit-2")
    await screen.findByRole("radio", { name: "AI 3" })

    // Then "AI 3" is the one chosen chip, before any tap, and only the 3 AI items show
    expect(chosenChips()).toEqual(["AI 3"])
    expect(shownIds(container)).toEqual(aiIds)
  })

  test("AC-03 a choice remembered 73 hours earlier is forgotten, and Feed opens on All", async () => {
    // Given a choice remembered 73 hours before this visit
    createTopicStore(localStorage).remember("ai", new Date(VISIT_ONE.getTime() - 73 * HOUR))

    // When the reader opens Feed
    const { container } = open(VISIT_ONE, "visit-1")
    await screen.findByRole("radio", { name: "All" })

    // Then "All" is the one chosen chip and every item shows
    expect(chosenChips()).toEqual(["All"])
    expect(shownIds(container)).toEqual(feedIds)
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-03 the fixture feed validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})
