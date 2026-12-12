import { readFileSync } from "node:fs"
import { join } from "node:path"
import { expect, test } from "@playwright/test"

// SLICE-009 in a real phone browser, against the built site (ADR-0004), with no installed clock:
// the position the reader left at is kept on the phone and found again after a real reload.

const KEY = "feed:v1"

interface Probe {
  firstFrameScrollY: number | null
}

// AC-01, FR-01, FR-02, INV-01: the reader scrolls so a card is at the top of the screen, the page is
// reloaded (a real pagehide), and the card is at the top again, without the list showing at the top first.
test("AC-01 FR-01 FR-02 INV-01: a reload brings the reader back to the card they were at", async ({
  page,
}) => {
  const fixture = readFileSync(join(process.cwd(), "e2e", "fixtures", "feed-ac02.json"), "utf8")
  await page.route("**/data/feed.json", (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: fixture }),
  )
  const requests: { method: string; url: string; body: string | null }[] = []
  page.on("request", (request) =>
    requests.push({ method: request.method(), url: request.url(), body: request.postData() }),
  )

  // On every load, record window.scrollY in the first frame in which a card exists, before it is painted.
  await page.addInitScript(() => {
    const probe: Probe = { firstFrameScrollY: null }
    Object.assign(window, { __probe: probe })
    const tick = () => {
      if (document.querySelector("li[data-item-id]")) probe.firstFrameScrollY = window.scrollY
      else requestAnimationFrame(tick)
    }
    requestAnimationFrame(tick)
  })

  // Given the reader scrolled so the 6th card is at the top of the screen, then 30 px further.
  await page.goto("./")
  const cards = page.locator("li[data-item-id]")
  await expect(cards).toHaveCount(12)
  const cardId = await cards.nth(5).getAttribute("data-item-id")
  expect(cardId).not.toBeNull()
  const card = page.locator(`li[data-item-id="${cardId}"]`)
  await card.evaluate((element) => {
    element.scrollIntoView({ block: "start" })
    window.scrollBy(0, 30)
  })
  const topBefore = await card.evaluate((element) => element.getBoundingClientRect().top)

  // When the phone reloads Feed.
  await page.reload()
  await expect(page.locator("li[data-item-id]")).toHaveCount(12)

  // Then the card is at the top of the screen again, wherever SLICE-008's order put it.
  const restored = page.locator(`li[data-item-id="${cardId}"]`)
  const topAfter = await restored.evaluate((element) => element.getBoundingClientRect().top)
  expect(Math.abs(topAfter - topBefore)).toBeLessThanOrEqual(1)

  // The list was never shown at the top first: the first frame already had the final scroll position.
  await expect
    .poll(() => page.evaluate(() => (window as unknown as { __probe: Probe }).__probe.firstFrameScrollY))
    .not.toBeNull()
  const firstFrameScrollY = await page.evaluate(
    () => (window as unknown as { __probe: Probe }).__probe.firstFrameScrollY,
  )
  const finalScrollY = await page.evaluate(() => window.scrollY)
  expect(Math.abs((firstFrameScrollY ?? Number.NaN) - finalScrollY)).toBeLessThanOrEqual(1)

  // FR-01: what was remembered on the phone is that card.
  const anchorId = await page.evaluate((key) => {
    const stored = JSON.parse(localStorage.getItem(key) ?? "{}") as { scroll?: { anchorId?: string } }
    return stored.scroll?.anchorId
  }, KEY)
  expect(anchorId).toBe(cardId)

  // INV-01: nothing was sent anywhere; every request was a GET to Feed's own site and none held the id.
  const origin = new URL(page.url()).origin
  const sent = requests.filter((request) => !request.url.startsWith("data:"))
  expect(sent.filter((request) => request.method !== "GET")).toEqual([])
  expect(sent.filter((request) => !request.url.startsWith(origin))).toEqual([])
  expect(
    sent.filter((request) => request.url.includes(cardId ?? "") || request.body?.includes(cardId ?? "")),
  ).toEqual([])
})
