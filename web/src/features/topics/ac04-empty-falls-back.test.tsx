import { act, fireEvent, render, screen, waitFor } from "@testing-library/react"
import App from "@/App"
import { createSeenStore } from "@/features/seen/storage"
import { FakeIntersectionObserver, manualScheduler } from "@/test/fakeViewing"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { createTopicStore } from "./storage"

// AC-04 An empty remembered topic falls back to All (FR-05, INV-01, INV-02).

const HOUR = 60 * 60 * 1000

// Times are built from local components so the test passes in any time zone.
function at(hour: number, minute: number): Date {
  return new Date(2026, 10, 25, hour, minute, 0)
}

const topics = [
  { id: "nfl", label: "NFL" },
  { id: "ai", label: "AI" },
  { id: "wheel-of-time", label: "Wheel of Time" },
]

// A feed whose topics include Wheel of Time but whose items are all NFL or AI.
const feedWithoutWheel: FixtureFeed = makeFeed({
  generated_at: at(9, 55).toISOString(),
  topics,
  items: [
    makeItem({ topic: "nfl", title: "NFL story 1" }),
    makeItem({ topic: "ai", title: "AI story 1" }),
    makeItem({ topic: "nfl", title: "NFL story 2" }),
  ],
})

// The feed the reader opens on, with one Wheel of Time item, and a newer feed without any.
const feed9am: FixtureFeed = makeFeed({
  generated_at: at(9, 0).toISOString(),
  topics,
  items: [
    makeItem({ topic: "nfl", title: "Nine NFL story" }),
    makeItem({ topic: "ai", title: "Nine AI story" }),
    makeItem({ topic: "wheel-of-time", title: "Nine Wheel of Time story" }),
  ],
})
const feed930am: FixtureFeed = makeFeed({
  generated_at: at(9, 30).toISOString(),
  topics,
  items: [
    makeItem({ topic: "nfl", title: "Half past NFL story" }),
    makeItem({ topic: "ai", title: "Half past AI story" }),
  ],
})

let clock: Date
let visibility: DocumentVisibilityState
let served: FixtureFeed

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

function openApp() {
  const scheduler = manualScheduler()
  const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(served), { status: 200 })))
  return render(
    <App
      fetchFeedFile={fetchFeedFile}
      isOnline={() => true}
      now={() => clock}
      seenStore={createSeenStore(localStorage)}
      topicStore={createTopicStore(localStorage)}
      viewing={{ IntersectionObserver: FakeIntersectionObserver, schedule: scheduler.schedule }}
      visitId="visit-1"
    />,
  )
}

beforeEach(() => {
  localStorage.clear()
  FakeIntersectionObserver.reset()
  visibility = "visible"
  Object.defineProperty(document, "visibilityState", { configurable: true, get: () => visibility })
})

afterEach(() => {
  // Removes the stub so the document's own visibilityState is back for other tests.
  Reflect.deleteProperty(document, "visibilityState")
})

describe("AC-04 an empty remembered topic falls back to All", () => {
  test("AC-04 FR-05 a remembered topic with no items opens on All with every item shown", async () => {
    // Given the reader's remembered topic is Wheel of Time, which has no items now
    clock = at(10, 0)
    served = feedWithoutWheel
    createTopicStore(localStorage).remember("wheel-of-time", new Date(clock.getTime() - HOUR))

    // When the reader opens Feed
    const { container } = openApp()
    await screen.findByRole("radio", { name: "All" })

    // Then no Wheel of Time chip shows, "All" is the one chosen chip, and every item shows
    expect(screen.queryByRole("radio", { name: /Wheel of Time/ })).toBeNull()
    expect(chosenChips()).toEqual(["All"])
    expect(shownIds(container)).toEqual(feedWithoutWheel.items.map((item) => item.id))
  })

  test("AC-04 INV-01 INV-02 a newer feed without the viewed topic drops its chip and chooses All", async () => {
    // Given the reader is viewing "Wheel of Time 1"
    clock = at(9, 0)
    served = feed9am
    const { container } = openApp()
    await screen.findByRole("radio", { name: "Wheel of Time 1" })
    fireEvent.click(screen.getByRole("radio", { name: "Wheel of Time 1" }))
    expect(chosenChips()).toEqual(["Wheel of Time 1"])
    expect(shownIds(container)).toEqual([feed9am.items[2]?.id])

    // When the reader comes back after more than 10 minutes and a newer feed has no Wheel of Time item
    served = feed930am
    clock = at(9, 45)
    await act(async () => {
      document.dispatchEvent(new Event("visibilitychange"))
    })

    // Then the chip is gone, "All" is the one chosen chip, and every new item shows
    await waitFor(() => expect(screen.getByText("Half past NFL story")).toBeInTheDocument())
    expect(screen.queryByRole("radio", { name: /Wheel of Time/ })).toBeNull()
    expect(chosenChips()).toEqual(["All"])
    expect(shownIds(container)).toEqual(feed930am.items.map((item) => item.id))
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("AC-04 the fixture feeds validate against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(feedWithoutWheel)).toEqual([])
    expect(feedSchemaErrors(feed9am)).toEqual([])
    expect(feedSchemaErrors(feed930am)).toEqual([])
  })
})
