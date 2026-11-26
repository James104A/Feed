import { readFeed, type Feed, type FeedItem } from "@/features/feed/feed"
import { orderFeed } from "@/features/seen/order"
import type { SeenSnapshot } from "@/features/seen/storage"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { chooseTopic, narrowFeed, topicChips } from "./chips"

const topics = [
  { id: "nfl", label: "NFL" },
  { id: "ai", label: "AI" },
  { id: "wheel-of-time", label: "Wheel of Time" },
]

function parse(fixture: FixtureFeed): Feed {
  expect(feedSchemaErrors(fixture)).toEqual([])
  const parsed = readFeed(fixture)
  if (parsed === null) throw new Error("the fixture feed must be readable")
  return parsed
}

function snapshot(seen: FeedItem[], newIds: FeedItem[] = []): SeenSnapshot {
  const previousVisitAt = new Date(2026, 10, 25, 9, 0)
  const shownAfter = new Date(2026, 10, 25, 9, 30)
  return {
    seenIds: new Set(seen.map((item) => item.id)),
    firstShownAt: new Map(newIds.map((item) => [item.id, shownAfter])),
    previousVisitAt,
  }
}

describe("topicChips makes one chip per topic that has items (FR-01, INV-01)", () => {
  test("FR-01 a chip per topic with its item count, in the order of feed.topics", () => {
    const feed = parse(
      makeFeed({
        topics,
        items: [
          makeItem({ topic: "ai" }),
          makeItem({ topic: "nfl" }),
          makeItem({ topic: "ai" }),
          makeItem({ topic: "nfl" }),
          makeItem({ topic: "nfl" }),
          makeItem({ topic: "ai" }),
        ],
      }),
    )
    expect(topicChips(feed)).toEqual([
      { id: "nfl", label: "NFL", count: 3 },
      { id: "ai", label: "AI", count: 3 },
    ])
  })

  test("INV-01 a topic in feed.topics with no items has no chip", () => {
    const feed = parse(
      makeFeed({
        topics,
        items: [makeItem({ topic: "nfl" }), makeItem({ topic: "nfl" }), makeItem({ topic: "ai" })],
      }),
    )
    const chips = topicChips(feed)
    expect(chips.map((chip) => chip.id)).toEqual(["nfl", "ai"])
    expect(chips.find((chip) => chip.id === "wheel-of-time")).toBeUndefined()
  })

  test("FR-01 an item whose topic is not in feed.topics still gets a chip, after the listed ones, labelled with its id", () => {
    const feed = parse(
      makeFeed({
        topics,
        items: [
          makeItem({ topic: "cooking" }),
          makeItem({ topic: "ai" }),
          makeItem({ topic: "cooking" }),
          makeItem({ topic: "nfl" }),
        ],
      }),
    )
    expect(topicChips(feed)).toEqual([
      { id: "nfl", label: "NFL", count: 1 },
      { id: "ai", label: "AI", count: 1 },
      { id: "cooking", label: "cooking", count: 2 },
    ])
  })

  test("FR-01 an empty feed gives no chips", () => {
    expect(topicChips(parse(makeFeed({ topics, items: [] })))).toEqual([])
  })
})

describe("chooseTopic keeps a remembered topic only while it has a chip (FR-04, FR-05)", () => {
  const chips = [
    { id: "nfl", label: "NFL", count: 5 },
    { id: "ai", label: "AI", count: 3 },
  ]

  test("FR-04 a remembered topic with a chip is chosen", () => {
    expect(chooseTopic("ai", chips)).toBe("ai")
    expect(chooseTopic("nfl", chips)).toBe("nfl")
  })

  test("FR-04 nothing remembered chooses All", () => {
    expect(chooseTopic(null, chips)).toBeNull()
  })

  test("FR-05 a remembered topic with no chip falls back to All", () => {
    expect(chooseTopic("wheel-of-time", chips)).toBeNull()
  })

  test("FR-05 with no chips at all, All is chosen", () => {
    expect(chooseTopic("nfl", [])).toBeNull()
  })
})

describe("narrowFeed keeps only the chosen topic's items from the ordered feed (FR-02, FR-03)", () => {
  const feed = parse(
    makeFeed({
      topics,
      items: [
        makeItem({ topic: "nfl", title: "NFL one" }),
        makeItem({ topic: "ai", title: "AI one" }),
        makeItem({ topic: "nfl", title: "NFL two" }),
        makeItem({ topic: "ai", title: "AI two" }),
        makeItem({ topic: "nfl", title: "NFL three" }),
      ],
    }),
  )
  const [nfl1, ai1, nfl2, ai2, nfl3] = feed.items as [FeedItem, FeedItem, FeedItem, FeedItem, FeedItem]

  test("FR-03 with no topic every item is returned unchanged", () => {
    const ordered = orderFeed(feed.items, snapshot([nfl1, ai1], [nfl2, ai2]))
    expect(narrowFeed(ordered, null)).toEqual(ordered)
  })

  test("FR-02 a topic keeps only its items, in unseen and in seen, each in its original order", () => {
    const ordered = orderFeed(feed.items, snapshot([nfl1, ai1]))
    const narrowed = narrowFeed(ordered, "nfl")
    expect(narrowed.unseen.map((entry) => entry.item)).toEqual([nfl2, nfl3])
    expect(narrowed.seen).toEqual([nfl1])
  })

  test("FR-02 a topic with seen items keeps the order seen items had", () => {
    const ordered = orderFeed(feed.items, snapshot([nfl3, ai1, nfl1]))
    expect(narrowFeed(ordered, "nfl").seen).toEqual([nfl1, nfl3])
    expect(narrowFeed(ordered, "ai").seen).toEqual([ai1])
  })

  test("FR-02 each unseen item keeps its isNew marker (ADR-0009)", () => {
    const ordered = orderFeed(feed.items, snapshot([], [nfl2, ai2]))
    const narrowed = narrowFeed(ordered, "nfl")
    expect(narrowed.unseen.map((entry) => [entry.item.id, entry.isNew])).toEqual([
      [nfl1.id, false],
      [nfl2.id, true],
      [nfl3.id, false],
    ])
  })

  test("FR-02 with 1 of each topic seen, narrowing to the first topic leaves 1 seen item, so the divider reads Seen · 1", () => {
    const ordered = orderFeed(feed.items, snapshot([nfl1, ai1]))
    expect(ordered.seen).toHaveLength(2)
    const narrowed = narrowFeed(ordered, "nfl")
    expect(narrowed.seen).toHaveLength(1)
    expect(narrowed.unseen).toHaveLength(2)
  })

  test("FR-02 a topic whose items are all unseen leaves no seen items", () => {
    const ordered = orderFeed(feed.items, snapshot([ai1, ai2]))
    expect(narrowFeed(ordered, "nfl").seen).toEqual([])
  })
})
