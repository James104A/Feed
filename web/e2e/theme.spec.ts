import { readFileSync } from "node:fs"
import { join } from "node:path"
import { expect, test } from "@playwright/test"
import { backgroundOf, contrastOf, hexOf, luminanceOf } from "./colours"

// SLICE-016 in a real phone browser, against the built site (ADR-0004): Chromium shows which theme the
// phone is in and what colours the reader really sees.

// The page's clock starts at a fixed moment, after the 19:00 UTC feed in the fixture.
const START = new Date("2026-11-24T19:04:00Z")

const READABLE = 4.5

// AC-01, FR-01, INV-02: with the phone in dark mode Feed is dark, the browser's colour matches the
// page, and every kind of text can still be read.
test("AC-01 FR-01 INV-02: in dark mode the page is dark, the theme colour matches it and the text is readable", async ({
  page,
}) => {
  const fixture = readFileSync(join(process.cwd(), "e2e", "fixtures", "feed-ac02.json"), "utf8")
  await page.route("**/data/feed.json", (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: fixture }),
  )

  await page.emulateMedia({ colorScheme: "dark" })
  await page.clock.install({ time: START })
  await page.goto("./")
  const cards = page.locator("li[data-item-id]")
  await expect(cards).toHaveCount(12)

  // The page itself is dark.
  const pageBackground = await backgroundOf(page.locator("body"))
  expect(luminanceOf(pageBackground)).toBeLessThan(0.02)

  // The dark theme-color tag is there and is the colour the page is painted.
  const darkTag = page.locator('meta[name="theme-color"][media="(prefers-color-scheme: dark)"]')
  await expect(darkTag).toHaveCount(1)
  await expect(darkTag).toHaveAttribute("content", hexOf(pageBackground))

  // INV-02: the heading, the status line, a card's title and summary and the footer are readable.
  const firstCard = cards.first()
  const readable = {
    heading: page.getByRole("heading", { name: "Feed", level: 1 }),
    "status line": page.getByText(/^Updated .* items · .* sources/),
    "card title": firstCard.locator("h2"),
    "card summary": firstCard.locator("p").last(),
    // A footer inside <main> is not a contentinfo landmark in a real browser, so it is found by its tag.
    "visit-stats footer": page.locator("footer"),
  }
  for (const [name, locator] of Object.entries(readable)) {
    expect(await contrastOf(locator), `${name} contrast`).toBeGreaterThanOrEqual(READABLE)
  }
})
