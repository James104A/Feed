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

// AC-04, INV-02: a card the reader has seen stays dimmed next to unseen cards, but every word on it can
// still be read, in light and in dark.
for (const colorScheme of ["light", "dark"] as const) {
  test(`AC-04 INV-02: in ${colorScheme} mode a seen card is dimmed but still readable`, async ({ page }) => {
    const fixture = readFileSync(join(process.cwd(), "e2e", "fixtures", "feed-ac02.json"), "utf8")
    await page.route("**/data/feed.json", (route) =>
      route.fulfill({ status: 200, contentType: "application/json", body: fixture }),
    )

    // Given the first card was seen one hour before the clock
    const firstId = (JSON.parse(fixture) as { items: { id: string }[] }).items[0]?.id ?? ""
    expect(firstId).not.toBe("")
    const seenAt = new Date(START.getTime() - 60 * 60 * 1000).toISOString()
    await page.addInitScript(({ key, value }) => localStorage.setItem(key, value), {
      key: "feed:v1",
      value: JSON.stringify({ seen: { [firstId]: { at: seenAt, opened: false } } }),
    })

    // When the reader opens Feed
    await page.emulateMedia({ colorScheme })
    await page.clock.install({ time: START })
    await page.goto("./")
    await expect(page.locator("li[data-item-id]")).toHaveCount(12)

    // Then that card is below the "Seen · 1" divider
    const divider = page.getByText("Seen · 1")
    await expect(divider).toBeVisible()
    const seenRow = page.locator(`li[data-item-id="${firstId}"]`)
    await expect(seenRow).toHaveAttribute("data-seen", "true")
    const below = await seenRow.evaluate((row) => {
      const label = Array.from(document.querySelectorAll("li[data-seen-divider]")).at(0)
      return (
        label !== undefined && (label.compareDocumentPosition(row) & Node.DOCUMENT_POSITION_FOLLOWING) !== 0
      )
    })
    expect(below).toBe(true)

    // And it is dimmed without fading: its row and every ancestor up to body are fully opaque
    const opacities = await seenRow.evaluate((row) => {
      const found: number[] = []
      for (let node: Element | null = row; node !== null; node = node.parentElement) {
        found.push(Number(getComputedStyle(node).opacity))
        if (node === document.body) break
      }
      return found
    })
    expect(
      opacities.every((opacity) => opacity === 1),
      `opacities up to body: ${opacities.join(", ")}`,
    ).toBe(true)

    // And all its text, the divider label and the footer can still be read
    const seenTitle = await contrastOf(seenRow.locator("h2"))
    expect(await contrastOf(seenRow.locator("p").last()), "seen summary contrast").toBeGreaterThanOrEqual(
      READABLE,
    )
    expect(seenTitle, "seen title contrast").toBeGreaterThanOrEqual(READABLE)
    expect(await contrastOf(divider), "divider label contrast").toBeGreaterThanOrEqual(READABLE)
    expect(await contrastOf(page.locator("footer")), "footer contrast").toBeGreaterThanOrEqual(READABLE)

    // And its title is visibly dimmer than an unseen card's title
    const unseenTitle = await contrastOf(
      page.locator("li[data-item-id]:not([data-seen])").first().locator("h2"),
    )
    expect(unseenTitle - seenTitle, "unseen title contrast minus seen title contrast").toBeGreaterThanOrEqual(
      1.5,
    )
  })
}
