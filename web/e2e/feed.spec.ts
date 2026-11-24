import { readFileSync } from "node:fs"
import { join } from "node:path"
import { expect, test } from "@playwright/test"

// The fixed moment is 2:04pm in New York, 42 minutes after the first item was published.
const FIXED_TIME = new Date("2026-11-24T19:04:00Z")

test.use({ timezoneId: "America/New_York" })

// FR-01, FR-02, INV-02, AC-01: the reader sees readable cards on a phone.
test("AC-01: 3 cards in feed order, first card complete, no sideways scroll at 390 px", async ({ page }) => {
  const fixture = readFileSync(join(process.cwd(), "e2e", "fixtures", "feed-ac01.json"), "utf8")
  await page.route("**/data/feed.json", (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: fixture }),
  )
  await page.clock.setFixedTime(FIXED_TIME)

  await page.goto("./")

  const cards = page.getByRole("link")
  await expect(cards).toHaveCount(3)

  // FR-01: one card per item, in the order of the feed file.
  await expect(cards.nth(0)).toContainText("Steelers sign a new kicker")
  await expect(cards.nth(1)).toContainText("A new phone chip promises a full day of battery")
  await expect(cards.nth(2)).toContainText("ABCDEFGHIJABCDEFGHIJ")

  // FR-02: title, source, topic, age and summary on the first card.
  const first = cards.nth(0)
  await expect(first).toContainText("Example Sports")
  await expect(first).toContainText("NFL")
  await expect(first).toContainText("42m")
  await expect(first).toContainText(
    "Pittsburgh added a kicker on a one-year deal after a rough month on special teams.",
  )

  // INV-02: the 300-character unbroken title must not widen the page.
  expect(page.viewportSize()?.width).toBe(390)
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)
  expect(overflow).toBe(true)
})
