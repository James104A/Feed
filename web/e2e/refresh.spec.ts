import { readFileSync } from "node:fs"
import { join } from "node:path"
import { expect, test, type Page } from "@playwright/test"

/** Drags a real finger down the page by `distance` pixels and lets go. */
async function pullDown(page: Page, distance = 200) {
  const phone = await page.context().newCDPSession(page)
  const finger = (y: number) => ({ touchPoints: [{ x: 180, y: 60 + y }] })
  await phone.send("Input.dispatchTouchEvent", { type: "touchStart", ...finger(0) })
  for (let y = 10; y <= distance; y += 10) {
    await phone.send("Input.dispatchTouchEvent", { type: "touchMove", ...finger(y) })
  }
  await expect(page.getByText("Let go to refresh")).toBeVisible()
  await phone.send("Input.dispatchTouchEvent", { type: "touchEnd", touchPoints: [] })
}

// Pull down to refresh in a real phone browser, against the built site (ADR-0004).
test("the passcode is entered once, then the refreshed feed appears without reopening Feed", async ({
  page,
}) => {
  const fixture = readFileSync(join(process.cwd(), "e2e", "fixtures", "feed-ac02.json"), "utf8")
  const feed = JSON.parse(fixture) as { generated_at: string; items: { id: string; title: string }[] }
  let published = feed
  await page.route("**/data/feed.json", (route) => route.fulfill({ json: published }))
  await page.route("**/api/refresh", (route) =>
    route.request().headers().authorization === undefined
      ? route.fulfill({ status: 401, json: { state: "passcode" } })
      : route.fulfill({ status: 202, json: { state: "started" } }),
  )

  await page.clock.install({ time: new Date("2026-11-24T19:04:00Z") })
  await page.goto("./")
  await expect(page.locator("li[data-item-id]").first()).toBeVisible()
  await pullDown(page)
  await page.getByLabel("Passcode", { exact: true }).fill("01234-56789-abcde-fghjk-mnpqr")
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)
  expect(overflow).toBe(false)
  await page.getByRole("button", { name: "Continue" }).click()
  await expect(page.getByText("Getting new stories.")).toBeVisible()

  const [first, ...rest] = feed.items
  if (first === undefined) throw new Error("the fixture has no items")
  const fresh = { ...first, id: "f".repeat(16), title: "Just published" }
  published = { ...feed, generated_at: "2026-11-24T19:06:00Z", items: [fresh, first, ...rest] }
  await page.clock.runFor(16_000)
  await expect(page.getByText("Just published")).toBeVisible()
  await expect(page.getByText("1 new story")).toBeVisible()

  await pullDown(page)
  await expect(page.getByText("Getting new stories.")).toBeVisible()
})
