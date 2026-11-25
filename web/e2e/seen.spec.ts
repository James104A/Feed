import { readFileSync } from "node:fs"
import { join } from "node:path"
import { expect, test } from "@playwright/test"

// SLICE-008 in a real phone browser, against the built site, with Chromium's real
// IntersectionObserver (ADR-0004).

const KEY = "feed:v1"

// The page's clock starts at a fixed moment, after the 19:00 UTC feed in the fixture.
const START = new Date("2026-11-24T19:04:00Z")

// AC-01, AC-02, FR-01, FR-03, INV-01: a card on screen for a second is remembered as seen on this
// phone, and on the next visit it sinks below the "Seen · N" divider while an unseen card stays above.
test("AC-01 AC-02 FR-01 FR-03 INV-01: cards seen on screen sink below the Seen divider on the next visit", async ({
  page,
}) => {
  const fixture = readFileSync(join(process.cwd(), "e2e", "fixtures", "feed-ac02.json"), "utf8")
  await page.route("**/data/feed.json", (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: fixture }),
  )
  const requests: { method: string; url: string }[] = []
  page.on("request", (request) => requests.push({ method: request.method(), url: request.url() }))

  const readSeen = () =>
    page.evaluate((key) => {
      const stored = JSON.parse(localStorage.getItem(key) ?? "{}") as { seen?: Record<string, unknown> }
      return Object.keys(stored.seen ?? {})
    }, KEY)

  // First visit: the cards appear and the first one is on screen.
  await page.clock.install({ time: START })
  await page.goto("./")
  const cards = page.locator("li[data-item-id]")
  await expect(cards).toHaveCount(12)
  const firstId = await cards.first().getAttribute("data-item-id")
  const twelfthId = await cards.nth(11).getAttribute("data-item-id")
  expect(firstId).not.toBeNull()
  expect(twelfthId).not.toBeNull()

  // AC-01, FR-01: after 1 second the first card is remembered as seen; the twelfth, off screen, is not.
  await page.clock.runFor(1100)
  await expect
    .poll(async () => {
      await page.clock.runFor(1100)
      return readSeen()
    })
    .toContain(firstId)
  expect(await readSeen()).not.toContain(twelfthId)

  // AC-02, FR-03: on the next visit the twelfth card is above the divider, the first below it, dimmed.
  await page.reload()
  await expect(page.locator("li[data-item-id]")).toHaveCount(12)
  await expect(page.getByText(/^Seen · [1-9]\d*$/)).toBeVisible()
  const order = await page.evaluate(
    ({ first, twelfth }) => {
      const rows = Array.from(document.querySelectorAll("li"))
      return {
        divider: rows.findIndex((row) => /^Seen · [1-9]\d*$/.test(row.textContent ?? "")),
        first: rows.findIndex((row) => row.getAttribute("data-item-id") === first),
        twelfth: rows.findIndex((row) => row.getAttribute("data-item-id") === twelfth),
      }
    },
    { first: firstId, twelfth: twelfthId },
  )
  expect(order.twelfth).toBeGreaterThanOrEqual(0)
  expect(order.twelfth).toBeLessThan(order.divider)
  expect(order.divider).toBeLessThan(order.first)
  await expect(page.locator(`li[data-item-id="${firstId}"]`)).toHaveAttribute("data-seen", "true")

  // INV-01: nothing was sent anywhere; every request went to Feed's own site and none was a POST.
  const origin = new URL(page.url()).origin
  const sent = requests.filter((request) => !request.url.startsWith("data:"))
  expect(sent.filter((request) => request.method !== "GET")).toEqual([])
  expect(sent.filter((request) => !request.url.startsWith(origin))).toEqual([])
})
