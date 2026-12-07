import { expect, test, type Page } from "@playwright/test"

// SLICE-028 in a real phone browser with a 40-card feed, the way the LOCAL-023 verifier drove it: the
// reader scrolls down the feed (so the cards they pass become seen), leaves by navigating to about:blank,
// and opens Feed again later in the same browser. Feed remembers the card at the top of the screen, the
// first card whose bottom edge is below the top (SLICE-009 FR-01), and returns to that card.

const KEY = "feed:v1"
const MINUTE = 60 * 1000
const START = new Date("2026-12-06T15:00:00Z")
const CARDS = 40
const F = 12

function cardId(n: number): string {
  return `cc${String(n).padStart(14, "0")}`
}

function makeFeed(skip: readonly number[] = []) {
  const items = []
  for (let n = 1; n <= CARDS; n++) {
    if (skip.includes(n)) continue
    items.push({
      id: cardId(n),
      title: `Synthetic card ${String(n).padStart(2, "0")}`,
      url: `https://example.com/s-${n}`,
      source: { id: "ex", name: "Example" },
      topic: n % 2 === 1 ? "nfl" : "tech",
      published_at: new Date(Date.UTC(2026, 11, 6, 14, 0) - n * 600_000).toISOString(),
      summary: `Summary for synthetic card ${n}. `.repeat(3),
      paywalled: false,
      kind: "link",
    })
  }
  return {
    version: 1,
    generated_at: "2026-12-06T14:00:00Z",
    next_refresh_at: "2026-12-07T12:00:00Z",
    status: { item_count: items.length, source_count: 1, sources_failing: [], ai: "off" },
    topics: [
      { id: "nfl", label: "NFL" },
      { id: "tech", label: "Tech" },
    ],
    items,
  }
}

function cardTop(page: Page, n: number): Promise<number> {
  return page
    .locator(`li[data-item-id="${cardId(n)}"]`)
    .evaluate((element) => element.getBoundingClientRect().top)
}

function seenIds(page: Page): Promise<string[]> {
  return page.evaluate((key) => {
    const stored = JSON.parse(localStorage.getItem(key) ?? "{}") as { seen?: Record<string, unknown> }
    return Object.keys(stored.seen ?? {})
  }, KEY)
}

/**
 * The reader opens Feed, scrolls steadily down to card F (each card they pass is looked at for over a
 * second, so Feed marks it seen), stops with F's top `offset` px below the top of the screen, and leaves by
 * navigating away (a real pagehide, which remembers the position). Returns the stored position and F's top.
 */
async function readDownToFThenLeave(page: Page, offset: number, refreshedFeed: () => unknown) {
  let served: unknown = makeFeed()
  await page.route("**/data/feed.json", (route) => route.fulfill({ status: 200, json: served }))
  await page.clock.install({ time: START })
  await page.goto("./")
  await expect(page.locator("li[data-item-id]")).toHaveCount(CARDS)

  const target = await page
    .locator(`li[data-item-id="${cardId(F)}"]`)
    .evaluate((element) => element.getBoundingClientRect().top + window.scrollY)
  for (let y = 0; y < target; y += 300) {
    await page.evaluate((top) => window.scrollTo(0, top), y)
    await page.clock.runFor(1100)
  }
  await page.evaluate((top) => window.scrollTo(0, top), target - offset)
  await expect
    .poll(async () => {
      await page.clock.runFor(1100)
      return seenIds(page)
    })
    .toContain(cardId(F))
  const topBefore = await cardTop(page, F)
  expect(Math.abs(topBefore - offset)).toBeLessThanOrEqual(1)

  await page.goto("about:blank")
  const { origins } = await page.context().storageState()
  const raw = origins.flatMap((origin) => origin.localStorage).find((entry) => entry.name === KEY)?.value
  const stored = JSON.parse(raw ?? "{}") as { scroll?: { anchorId?: string; offset?: number; at?: string } }
  const at = Date.parse(stored.scroll?.at ?? "")
  expect(Number.isNaN(at)).toBe(false)
  served = refreshedFeed()
  return {
    anchorId: stored.scroll?.anchorId ?? "",
    anchorOffset: stored.scroll?.offset ?? Number.NaN,
    at,
    topBefore,
  }
}

/** Unseen cards first, then the "Seen" divider, then the seen cards, with F among them. */
async function expectSunkBelowDivider(page: Page) {
  await expect(page.locator("li[data-item-id]")).toHaveCount(CARDS)
  await expect(page.getByText(/^Seen · [1-9]\d*$/)).toBeVisible()
  const order = await page.evaluate((id) => {
    const rows = Array.from(document.querySelectorAll("li"))
    return {
      divider: rows.findIndex((row) => /^Seen · [1-9]\d*$/.test(row.textContent?.trim() ?? "")),
      card: rows.findIndex((row) => row.getAttribute("data-item-id") === id),
    }
  }, cardId(F))
  expect(order.divider).toBeGreaterThan(0)
  expect(order.card).toBeGreaterThan(order.divider)
}

/** Where a card's top can be: its remembered offset, or lower when the page is too short to scroll further. */
async function expectAtOffsetWithinPageHeight(page: Page, n: number, offset: number) {
  const { top, scrollY, maxScroll } = await page.evaluate((id) => {
    const element = document.querySelector(`li[data-item-id="${id}"]`)
    return {
      top: element?.getBoundingClientRect().top ?? Number.NaN,
      scrollY: window.scrollY,
      maxScroll: document.documentElement.scrollHeight - window.innerHeight,
    }
  }, cardId(n))
  if (scrollY < maxScroll - 1) expect(Math.abs(top - offset)).toBeLessThanOrEqual(1)
  else expect(top).toBeGreaterThanOrEqual(offset - 1)
}

// AC-02, R1, FR-01: back 25 minutes after leaving, the card that sank below the divider is back at its offset.
test("AC-02 R1 FR-01: a 40-card feed, back at 25 minutes, the card below the Seen divider is at its offset", async ({
  page,
}) => {
  const { anchorId, anchorOffset, at } = await readDownToFThenLeave(page, -30, () => makeFeed())
  expect(anchorId).toBe(cardId(F))

  await page.clock.setSystemTime(new Date(at + 25 * MINUTE))
  await page.goto("./")

  await expectSunkBelowDivider(page)
  expect(await page.evaluate(() => window.scrollY)).toBeGreaterThan(0)
  await expectAtOffsetWithinPageHeight(page, F, anchorOffset)
})

// AC-04, R2, FR-03: the remembered card has left the feed, so Feed opens at the top with no message.
test("AC-04 R2 FR-03: a 40-card feed, the remembered card gone, back at 10 minutes, Feed opens at the top", async ({
  page,
}) => {
  const errors: string[] = []
  page.on("pageerror", (error) => errors.push(error.message))
  page.on("console", (message) => {
    if (message.type() === "error") errors.push(message.text())
  })
  const { anchorId, at } = await readDownToFThenLeave(page, -30, () => makeFeed([F]))
  expect(anchorId).toBe(cardId(F))

  await page.clock.setSystemTime(new Date(at + 10 * MINUTE))
  await page.goto("./")

  await expect(page.locator("li[data-item-id]")).toHaveCount(CARDS - 1)
  await expect(page.locator(`li[data-item-id="${cardId(F)}"]`)).toHaveCount(0)
  expect(await page.evaluate(() => window.scrollY)).toBe(0)
  await expect(page.getByRole("alert")).toHaveCount(0)
  expect(errors).toEqual([])
})

// AC-02, R1, FR-01: with F 70 px down the screen, the card at the top is the one above F, so that is the
// remembered card, and it is the one Feed brings back to its offset.
test("AC-02 R1 FR-01: F 70 px down the screen, the card above it is remembered and is back at its offset", async ({
  page,
}) => {
  const { anchorId, anchorOffset, at } = await readDownToFThenLeave(page, 70, () => makeFeed())
  expect(anchorId).toBe(cardId(F - 1))
  expect(anchorOffset).toBeLessThan(0)

  await page.clock.setSystemTime(new Date(at + 25 * MINUTE))
  await page.goto("./")

  await expectSunkBelowDivider(page)
  await expectAtOffsetWithinPageHeight(page, F - 1, anchorOffset)
})
