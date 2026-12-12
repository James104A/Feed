import { readFileSync } from "node:fs"
import { join } from "node:path"
import { expect, test, type Page } from "@playwright/test"

// SLICE-028 in a real phone browser, against the built site, with Chromium's real IntersectionObserver
// (ADR-0004): Feed returns to a card that sank below the "Seen" divider only when the reader is back
// within 30 minutes, and otherwise opens at the top.

const KEY = "feed:v1"
const MINUTE = 60 * 1000

// The page's clock starts at a fixed moment, after the 19:00 UTC feed in the fixture.
const START = new Date("2026-11-24T19:04:00Z")

const DIVIDER = /^Seen · [1-9]\d*$/

/**
 * The reader opens Feed, scrolls the third card F to the top of the screen and 30 px further, looks at it
 * until Feed has marked it seen, and leaves by navigating away (a real pagehide, which remembers the
 * position). Returns F, where it was on the screen and when Feed remembered the position.
 */
async function readCardThenLeave(page: Page) {
  const fixture = readFileSync(join(process.cwd(), "e2e", "fixtures", "feed-ac02.json"), "utf8")
  await page.route("**/data/feed.json", (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: fixture }),
  )

  await page.clock.install({ time: START })
  await page.goto("./")
  const cards = page.locator("li[data-item-id]")
  await expect(cards).toHaveCount(12)
  const cardId = await cards.nth(2).getAttribute("data-item-id")
  expect(cardId).not.toBeNull()
  const card = page.locator(`li[data-item-id="${cardId}"]`)
  await card.evaluate((element) => {
    element.scrollIntoView({ block: "start" })
    window.scrollBy(0, 30)
  })
  const topBefore = await card.evaluate((element) => element.getBoundingClientRect().top)

  // The page clock runs in 1.1-second steps until F is remembered as seen.
  await expect
    .poll(async () => {
      await page.clock.runFor(1100)
      return page.evaluate((key) => {
        const stored = JSON.parse(localStorage.getItem(key) ?? "{}") as { seen?: Record<string, unknown> }
        return Object.keys(stored.seen ?? {})
      }, KEY)
    })
    .toContain(cardId)

  // The reader leaves: a real pagehide, not a reload, whose own pagehide would remember the position again.
  await page.goto("about:blank")
  const { origins } = await page.context().storageState()
  const raw = origins.flatMap((origin) => origin.localStorage).find((entry) => entry.name === KEY)?.value
  const stored = JSON.parse(raw ?? "{}") as { scroll?: { anchorId?: string; at?: string } }
  expect(stored.scroll?.anchorId).toBe(cardId)
  const at = Date.parse(stored.scroll?.at ?? "")
  expect(Number.isNaN(at)).toBe(false)
  return { cardId: cardId ?? "", topBefore, at }
}

/** Unseen cards still come first, then the divider, then the seen cards, with F among them. */
async function expectSunkBelowDivider(page: Page, cardId: string) {
  await expect(page.locator("li[data-item-id]")).toHaveCount(12)
  await expect(page.getByText(DIVIDER)).toBeVisible()
  const order = await page.evaluate(
    ({ id, divider }) => {
      const rows = Array.from(document.querySelectorAll("li"))
      return {
        divider: rows.findIndex((row) => new RegExp(divider).test(row.textContent ?? "")),
        card: rows.findIndex((row) => row.getAttribute("data-item-id") === id),
      }
    },
    { id: cardId, divider: DIVIDER.source },
  )
  expect(order.divider).toBeGreaterThan(0)
  expect(order.card).toBeGreaterThan(order.divider)
  await expect(page.locator(`li[data-item-id="${cardId}"]`)).toHaveAttribute("data-seen", "true")
  const first = page.locator("li").first()
  await expect(first).toHaveAttribute("data-item-id", /.+/)
  await expect(first).not.toHaveAttribute("data-seen", "true")
}

// AC-02, FR-01: back 25 minutes after leaving, the card that sank below the divider is at the top again.
test("AC-02 FR-01: back within 30 minutes, the card below the Seen divider is at the top of the screen again", async ({
  page,
}) => {
  const { cardId, topBefore, at } = await readCardThenLeave(page)

  await page.clock.setSystemTime(new Date(at + 25 * MINUTE))
  await page.goto("./")

  await expectSunkBelowDivider(page, cardId)
  const topAfter = await page
    .locator(`li[data-item-id="${cardId}"]`)
    .evaluate((element) => element.getBoundingClientRect().top)
  expect(Math.abs(topAfter - topBefore)).toBeLessThanOrEqual(1)
})

// AC-03, FR-02, INV-01: back exactly 30 minutes after leaving, Feed opens at the top.
test("AC-03 FR-02 INV-01: back 30 minutes after leaving, Feed opens at the top of the list", async ({
  page,
}) => {
  const { cardId, at } = await readCardThenLeave(page)

  await page.clock.setSystemTime(new Date(at + 30 * MINUTE))
  await page.goto("./")

  await expectSunkBelowDivider(page, cardId)
  expect(await page.evaluate(() => window.scrollY)).toBe(0)
})
