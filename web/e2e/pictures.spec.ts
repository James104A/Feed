import { readFileSync } from "node:fs"
import { join } from "node:path"
import { expect, test } from "@playwright/test"

// SLICE-015 AC-01 in a real phone browser, against the built site (ADR-0004). The pictures are
// served by the test; no request leaves the machine.

const FIXED_TIME = new Date("2026-11-24T19:04:00Z")

// A 1 x 1 pixel PNG, made here so the test needs no image file.
const PIXEL = Buffer.from(
  "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
  "base64",
)

test.use({ serviceWorkers: "block" })

interface ShiftRecord {
  __layoutShift: number
}

// FR-01, FR-03, INV-03, AC-01: a card's picture box keeps its size while the picture loads, a far
// card's picture waits until the card is near the screen, and a picture that fails leaves the
// topic placeholder in a box of the same size.
test("AC-01: picture boxes keep their size, far pictures wait and a failed picture shows the placeholder", async ({
  page,
}) => {
  const fixture = readFileSync(join(process.cwd(), "e2e", "fixtures", "feed-slice015.json"), "utf8")
  const requested: string[] = []
  let releaseFirst: () => void = () => undefined
  const firstMayLoad = new Promise<void>((resolve) => {
    releaseFirst = resolve
  })

  // Add up every layout shift the page records, from the start of the page.
  await page.addInitScript(() => {
    const record = window as unknown as ShiftRecord
    record.__layoutShift = 0
    new PerformanceObserver((list) => {
      for (const entry of list.getEntries()) {
        const shift = entry as unknown as { value: number; hadRecentInput: boolean }
        if (!shift.hadRecentInput) record.__layoutShift += shift.value
      }
    }).observe({ type: "layout-shift", buffered: true })
  })
  await page.route("**/data/feed.json", (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: fixture }),
  )
  await page.route("https://example.com/*.jpg", async (route) => {
    const name = new URL(route.request().url()).pathname
    requested.push(name)
    if (name === "/a.jpg") await firstMayLoad
    if (name === "/broken.jpg") return route.fulfill({ status: 404, body: "" })
    return route.fulfill({ status: 200, contentType: "image/png", body: PIXEL })
  })
  await page.clock.setFixedTime(FIXED_TIME)

  await page.goto("./")

  const cards = page.locator("li[data-item-id]")
  await expect(cards).toHaveCount(12)

  // INV-03: the first card's box is the same size before and after its picture loads.
  const first = cards.nth(0)
  const firstBox = first.locator(".aspect-video")
  await expect.poll(() => requested).toContain("/a.jpg")
  const before = await firstBox.boundingBox()
  expect(before).not.toBeNull()
  expect(before?.height).toBeGreaterThan(0)
  releaseFirst()
  const firstImage = first.locator("img")
  await expect
    .poll(() =>
      firstImage.evaluate((element: HTMLImageElement) => element.complete && element.naturalWidth > 0),
    )
    .toBe(true)
  expect(await firstBox.boundingBox()).toEqual(before)

  // FR-03: a picture that fails leaves its topic placeholder in a box of the same size.
  const failing = cards.nth(1)
  await expect.poll(() => requested).toContain("/broken.jpg")
  await expect(failing.locator('[data-topic="tech"]')).toBeVisible()
  await expect(failing.locator("img")).toHaveCount(0)
  const failedBox = await failing.locator(".aspect-video").boundingBox()
  expect(failedBox).toEqual(expect.objectContaining({ width: before?.width, height: before?.height }))

  // FR-01: the last card's picture is not requested until the card is scrolled near the screen.
  await page.waitForLoadState("networkidle")
  expect(requested).not.toContain("/z.jpg")
  await cards.last().scrollIntoViewIfNeeded()
  await expect.poll(() => requested).toContain("/z.jpg")

  // INV-03: the page recorded no layout shift at all.
  await page.evaluate(
    () => new Promise<void>((resolve) => requestAnimationFrame(() => requestAnimationFrame(() => resolve()))),
  )
  const shift = await page.evaluate(() => (window as unknown as ShiftRecord).__layoutShift)
  expect(shift).toBe(0)
})
