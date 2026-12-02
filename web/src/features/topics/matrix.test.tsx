import { fireEvent, render, screen } from "@testing-library/react"
import App from "@/App"
import { createSeenStore } from "@/features/seen/storage"
import { FakeIntersectionObserver, manualScheduler } from "@/test/fakeViewing"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { createTopicStore } from "./storage"

// Decision matrix of SLICE-010, rules R1 to R3 (FR-01, FR-02, FR-03, INV-01, INV-02).
// The rows below are the cases of decision_matrix.cases in spec.json, with their case IDs.

const KEY = "feed:v1"
const END_MESSAGE = "That's everything worth your time right now"

// The device clock is fixed at 10:00am local on 25 Nov 2026; times are built from local
// components so the test passes in any time zone.
const NOW = new Date(2026, 10, 25, 10, 0, 0)

const topics = [
  { id: "nfl", label: "NFL" },
  { id: "ai", label: "AI" },
  { id: "wheel-of-time", label: "Wheel of Time" },
]

interface MatrixCase {
  id: string
  rule: "R1" | "R2" | "R3"
  chipTapped: "All" | "Topic"
  topicHasItems: "Yes" | "No"
}

const cases: MatrixCase[] = [
  { id: "R1-1", rule: "R1", chipTapped: "All", topicHasItems: "Yes" },
  { id: "R1-2", rule: "R1", chipTapped: "All", topicHasItems: "No" },
  { id: "R2-1", rule: "R2", chipTapped: "Topic", topicHasItems: "Yes" },
  { id: "R3-1", rule: "R3", chipTapped: "Topic", topicHasItems: "No" },
]

/** 2 NFL and 1 AI item, and 1 Wheel of Time item when that topic has items. */
function buildFeed(topicHasItems: boolean): FixtureFeed {
  const items = [
    makeItem({ topic: "nfl", title: "NFL story one" }),
    makeItem({ topic: "ai", title: "AI story one" }),
    makeItem({ topic: "nfl", title: "NFL story two" }),
    ...(topicHasItems ? [makeItem({ topic: "wheel-of-time", title: "Wheel of Time story" })] : []),
  ]
  return makeFeed({ generated_at: new Date(2026, 10, 25, 9, 55, 0).toISOString(), topics, items })
}

function topicChoice(): { id: string | null } | undefined {
  const stored = JSON.parse(localStorage.getItem(KEY) ?? "{}") as { topicChoice?: { id: string | null } }
  return stored.topicChoice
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

function isAfter(earlier: Element, later: Element): boolean {
  return Boolean(earlier.compareDocumentPosition(later) & Node.DOCUMENT_POSITION_FOLLOWING)
}

beforeEach(() => {
  localStorage.clear()
  FakeIntersectionObserver.reset()
})

describe("decision matrix R1 to R3", () => {
  test.each(cases)("$id: $rule", async (c) => {
    const feed = buildFeed(c.topicHasItems === "Yes")
    expect(feedSchemaErrors(feed)).toEqual([])
    const feedIds = feed.items.map((item) => item.id)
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

    if (c.rule === "R1") {
      // FR-03: "NFL 2" is tapped first so that "All" is a real change, then "All" is tapped.
      fireEvent.click(screen.getByRole("radio", { name: "NFL 2" }))
      expect(shownIds(container)).toEqual([feedIds[0], feedIds[2]])
      fireEvent.click(screen.getByRole("radio", { name: "All" }))

      // Every item is shown in feed order, "All" is remembered and is the one chosen chip.
      expect(shownIds(container)).toEqual(feedIds)
      expect(topicChoice()?.id).toBeNull()
      expect(chosenChips()).toEqual(["All"])
      return
    }

    if (c.rule === "R2") {
      // FR-01, FR-02: only that topic's item is shown, the end message follows it.
      fireEvent.click(screen.getByRole("radio", { name: "Wheel of Time 1" }))
      expect(shownIds(container)).toEqual([feedIds[3]])
      const card = container.querySelector("li[data-item-id]")
      expect(card).not.toBeNull()
      if (card === null) return
      expect(isAfter(card, screen.getByText(END_MESSAGE))).toBe(true)

      // The topic choice is remembered and that chip is the one chosen.
      expect(topicChoice()?.id).toBe("wheel-of-time")
      expect(chosenChips()).toEqual(["Wheel of Time 1"])
      return
    }

    // R3 (INV-01): a topic with no items has no chip, so it cannot be tapped.
    expect(screen.queryByRole("radio", { name: /Wheel of Time/ })).toBeNull()
    expect(chosenChips()).toEqual(["All"])
    expect(shownIds(container)).toEqual(feedIds)
    // Side effects: none; what is stored on the phone is what it was before.
    expect(topicChoice()).toBeUndefined()
    const before = localStorage.getItem(KEY)
    expect(screen.queryByRole("radio", { name: /Wheel of Time/ })).toBeNull()
    expect(localStorage.getItem(KEY)).toBe(before)
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("INV-01 the fixture feeds validate against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(buildFeed(true))).toEqual([])
    expect(feedSchemaErrors(buildFeed(false))).toEqual([])
  })
})
