import { readFileSync } from "node:fs"
import { join } from "node:path"
import { expect, test } from "@playwright/test"

// SLICE-010 in a real phone browser, against the built site (ADR-0004): the topic chips narrow the
// feed, the row scrolls sideways without the page scrolling sideways, and the choice is remembered.

interface FixtureFeed {
  topics: { id: string; label: string }[]
  items: { id: string; topic: string }[]
}

// The page's clock starts at a fixed moment, after the 19:00 UTC feed in the fixture.
const START = new Date("2026-11-24T19:04:00Z")

// AC-01, AC-03, FR-01, FR-02, FR-04: the chip row reads "All" then each topic with its count; tapping
// a topic leaves only its cards, followed by the end message; reopening remembers the choice.
test("AC-01 AC-03 FR-01 FR-02 FR-04: a topic chip narrows the feed and is remembered on the next open", async ({
  page,
}) => {
  const fixture = readFileSync(join(process.cwd(), "e2e", "fixtures", "feed-ac02.json"), "utf8")
  const feed = JSON.parse(fixture) as FixtureFeed
  await page.route("**/data/feed.json", (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: fixture }),
  )

  const first = feed.topics[0]
  expect(first).toBeDefined()
  if (first === undefined) return
  const expectedIds = feed.items.filter((item) => item.topic === first.id).map((item) => item.id)
  const chipName = `${first.label} ${expectedIds.length}`

  await page.clock.install({ time: START })
  await page.goto("./")
  const cards = page.locator("li[data-item-id]")
  await expect(cards).toHaveCount(feed.items.length)

  // FR-01: "All" first, then one chip per topic with its count.
  const expectedChips = [
    "All",
    ...feed.topics.map((topic) => {
      const count = feed.items.filter((item) => item.topic === topic.id).length
      return `${topic.label} ${count}`
    }),
  ]
  await expect(page.getByRole("radio")).toHaveText(expectedChips)
  await expect(page.getByRole("radio", { name: "All" })).toHaveAttribute("aria-checked", "true")

  // FR-01: the chip row scrolls sideways on its own; the page does not.
  const viewportWidth = page.viewportSize()?.width ?? 0
  expect(viewportWidth).toBeGreaterThan(0)
  const pageWidth = await page.evaluate(() => document.documentElement.scrollWidth)
  expect(pageWidth).toBeLessThanOrEqual(viewportWidth)
  const overflowX = await page
    .getByRole("group", { name: "Topics" })
    .evaluate((element) => getComputedStyle(element).overflowX)
  expect(overflowX).toBe("auto")

  // AC-01, FR-02: tapping the first topic's chip leaves exactly its cards, then the end message.
  await page.getByRole("radio", { name: chipName }).click()
  await expect(cards).toHaveCount(expectedIds.length)
  expect(await cards.evaluateAll((rows) => rows.map((row) => row.getAttribute("data-item-id")))).toEqual(
    expectedIds,
  )
  await expect(page.getByText("That's everything worth your time right now")).toBeVisible()
  const endAfterCards = await page.evaluate(() => {
    const rows = Array.from(document.querySelectorAll("li[data-item-id]"))
    const end = Array.from(document.querySelectorAll("p")).find((p) =>
      (p.textContent ?? "").startsWith("That's everything worth your time"),
    )
    const last = rows[rows.length - 1]
    return (
      end !== undefined &&
      last !== undefined &&
      Boolean(last.compareDocumentPosition(end) & Node.DOCUMENT_POSITION_FOLLOWING)
    )
  })
  expect(endAfterCards).toBe(true)

  // AC-03, FR-04: reopening the page opens on the same chip with the same cards.
  await page.reload()
  await expect(page.getByRole("radio", { name: chipName })).toHaveAttribute("aria-checked", "true")
  await expect(cards).toHaveCount(expectedIds.length)
  expect(await cards.evaluateAll((rows) => rows.map((row) => row.getAttribute("data-item-id")))).toEqual(
    expectedIds,
  )
})
