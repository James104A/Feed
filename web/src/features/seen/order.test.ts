import { readFeed, type FeedItem } from "@/features/feed/feed"
import { makeFeed, makeItem } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { orderFeed } from "./order"
import type { SeenSnapshot } from "./storage"

// Dates are built from local components so these tests pass in any time zone.
const previousVisit = new Date(2026, 10, 25, 9, 0)
const before = new Date(2026, 10, 25, 8, 30)
const after = new Date(2026, 10, 25, 9, 30)

const feed = makeFeed({
  items: ["a", "b", "c", "d", "e"].map((title) => makeItem({ title: `Story ${title}` })),
})
const parsed = readFeed(feed)
if (parsed === null) throw new Error("the fixture feed must be readable")
const items: FeedItem[] = parsed.items
const [a, b, c, d, e] = items as [FeedItem, FeedItem, FeedItem, FeedItem, FeedItem]

function snapshot(
  seen: FeedItem[],
  previousVisitAt: Date | null,
  firstShown: [FeedItem, Date][] = [],
): SeenSnapshot {
  return {
    seenIds: new Set(seen.map((item) => item.id)),
    firstShownAt: new Map(firstShown.map(([item, at]) => [item.id, at])),
    previousVisitAt,
  }
}

describe("the fixture is a valid feed.json file (ADR-0011)", () => {
  test("the fixture feed passes the schema", () => {
    expect(feedSchemaErrors(feed)).toEqual([])
  })
})

describe("unseen items come first and seen items below, each in feed order (FR-03)", () => {
  test("FR-03 all unseen keeps the feed order unchanged", () => {
    const ordered = orderFeed(items, snapshot([], null))
    expect(ordered.unseen.map((entry) => entry.item)).toEqual(items)
    expect(ordered.seen).toEqual([])
  })

  test("FR-03 all seen puts every item in seen, in feed order", () => {
    const ordered = orderFeed(items, snapshot(items, null))
    expect(ordered.unseen).toEqual([])
    expect(ordered.seen).toEqual(items)
  })

  test("FR-03 a mix of 5 items with 2 seen", () => {
    const ordered = orderFeed(items, snapshot([b, d], null))
    expect(ordered.unseen.map((entry) => entry.item)).toEqual([a, c, e])
    expect(ordered.seen).toEqual([b, d])
  })

  test("FR-03 an empty list gives empty groups", () => {
    expect(orderFeed([], snapshot([], null))).toEqual({ unseen: [], seen: [] })
  })

  test("FR-03 the order does not depend on the order items were seen", () => {
    const ordered = orderFeed(items, snapshot([e, a], null))
    expect(ordered.seen).toEqual([a, e])
  })
})

describe("an item that first appeared after the previous visit is new (FR-04)", () => {
  test("FR-04 first shown before the previous visit is not new", () => {
    const ordered = orderFeed([a], snapshot([], previousVisit, [[a, before]]))
    expect(ordered.unseen).toEqual([{ item: a, isNew: false }])
  })

  test("FR-04 first shown at the moment of the previous visit is not new", () => {
    const ordered = orderFeed([a], snapshot([], previousVisit, [[a, previousVisit]]))
    expect(ordered.unseen).toEqual([{ item: a, isNew: false }])
  })

  test("FR-04 first shown after the previous visit is new", () => {
    const ordered = orderFeed([a], snapshot([], previousVisit, [[a, after]]))
    expect(ordered.unseen).toEqual([{ item: a, isNew: true }])
  })

  test("FR-04 with no previous visit no item is new", () => {
    const ordered = orderFeed(
      items,
      snapshot([], null, [
        [a, after],
        [b, before],
      ]),
    )
    expect(ordered.unseen.map((entry) => entry.isNew)).toEqual([false, false, false, false, false])
  })

  test("FR-04 an item with no recorded first-shown time is not new", () => {
    const ordered = orderFeed([a], snapshot([], previousVisit))
    expect(ordered.unseen).toEqual([{ item: a, isNew: false }])
  })

  test("FR-04 new items are told apart from old ones in a mix", () => {
    const ordered = orderFeed(
      items,
      snapshot([c], previousVisit, [
        [a, before],
        [b, after],
        [c, after],
        [d, previousVisit],
        [e, after],
      ]),
    )
    expect(ordered.unseen.map((entry) => [entry.item, entry.isNew])).toEqual([
      [a, false],
      [b, true],
      [d, false],
      [e, true],
    ])
    expect(ordered.seen).toEqual([c])
  })
})
