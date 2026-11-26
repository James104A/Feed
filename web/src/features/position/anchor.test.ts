import { findRow, pickAnchor, restoreTarget } from "./anchor"

// Rows are the card rows in page order, measured in pixels from the top of the screen.
const row = (id: string, top: number, bottom: number) => ({ id, top, bottom })

describe("pickAnchor names the item at the top of the screen (FR-01)", () => {
  test("FR-01 with the page at the top the first card is the anchor, at its own offset", () => {
    const rows = [row("a", 80, 280), row("b", 280, 480)]
    expect(pickAnchor(rows)).toEqual({ itemId: "a", offset: 80 })
  })

  test("FR-01 a card scrolled fully past is skipped and the card cut by the top edge is the anchor", () => {
    const rows = [row("a", -230, -30), row("b", -30, 170), row("c", 170, 370)]
    expect(pickAnchor(rows)).toEqual({ itemId: "b", offset: -30 })
  })

  test("FR-01 a card whose bottom is exactly at the top of the screen is skipped", () => {
    const rows = [row("a", -200, 0), row("b", 0, 200)]
    expect(pickAnchor(rows)).toEqual({ itemId: "b", offset: 0 })
  })

  test("FR-01 with no cards there is no anchor", () => {
    expect(pickAnchor([])).toBeNull()
  })

  test("FR-01 with every card above the screen there is no anchor", () => {
    expect(pickAnchor([row("a", -400, -200), row("b", -200, 0)])).toBeNull()
  })
})

describe("restoreTarget says where to scroll so the anchor is back where it was (FR-02)", () => {
  test("FR-02 from the top, an item now at 1100 that was at -30 needs a scroll of 1130", () => {
    expect(restoreTarget(0, 1100, -30)).toBe(1130)
  })

  test("FR-02 an item already at its remembered offset needs no scroll", () => {
    expect(restoreTarget(0, 80, 80)).toBe(0)
  })

  test("FR-02 the target is relative to the current scroll position", () => {
    expect(restoreTarget(500, 600, 100)).toBe(1000)
  })

  test("FR-02 the target is never negative", () => {
    expect(restoreTarget(0, 20, 300)).toBe(0)
    expect(restoreTarget(50, 10, 400)).toBe(0)
  })
})

describe("findRow finds the remembered item in the feed (FR-03)", () => {
  const rows = [row("a", 0, 200), row("b", 200, 400)]

  test("FR-03 returns the row with that id", () => {
    expect(findRow(rows, "b")).toEqual(row("b", 200, 400))
  })

  test("FR-03 returns undefined when the item is no longer in the feed", () => {
    expect(findRow(rows, "gone-item")).toBeUndefined()
  })
})
