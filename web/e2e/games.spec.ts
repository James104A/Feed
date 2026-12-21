import { readFileSync } from "node:fs"
import { join } from "node:path"
import { expect, test } from "@playwright/test"

// SLICE-044 in a real phone browser, against the built site (ADR-0004): the two game cards sit in the
// feed under their own "Games" chip, and the chip narrows the feed to them.

interface FixtureFeed {
  items: { id: string; topic: string; url: string }[]
}

// The page's clock starts at a fixed moment, after the 15:00 UTC feed in the fixture.
const START = new Date("2026-12-17T15:04:00Z")
const KRILLION = "https://krillion.io/"

// AC-05, FR-01, FR-06: a feed with the two game cards and 10 "Steelers" articles shows a "Games 2" chip;
// tapping it leaves only the two game cards; tapping the Krillion card opens "https://krillion.io/".
test("AC-05 FR-01 FR-06: the Games chip filters to the two game cards, and the Krillion card opens its link", async ({
  page,
}) => {
  const fixture = readFileSync(join(process.cwd(), "e2e", "fixtures", "feed-slice044.json"), "utf8")
  const feed = JSON.parse(fixture) as FixtureFeed
  const gameIds = feed.items.filter((item) => item.topic === "games").map((item) => item.id)
  expect(gameIds).toHaveLength(2)
  expect(feed.items.filter((item) => item.topic === "steelers")).toHaveLength(10)

  await page.route("**/data/feed.json", (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: fixture }),
  )
  // The game's site is a small page served at the context level, so the new tab never reaches the network.
  await page.context().route("https://krillion.io/**", (route) =>
    route.fulfill({
      status: 200,
      contentType: "text/html",
      body: "<!doctype html><title>Krillion</title><p>Krillion</p>",
    }),
  )

  // Given a published feed with the two game cards and 10 articles under "Steelers"
  await page.clock.install({ time: START })
  await page.goto("./")
  const cards = page.locator("li[data-item-id]")
  await expect(cards).toHaveCount(feed.items.length)

  // FR-01: the Games topic shows as a chip with its count of two.
  await expect(page.getByRole("radio", { name: "Games 2" })).toBeVisible()
  await expect(page.getByRole("radio", { name: "Steelers 10" })).toBeVisible()

  // When the reader taps the "Games" chip, then only the two game cards are shown
  await page.getByRole("radio", { name: "Games 2" }).click()
  await expect(cards).toHaveCount(2)
  expect(await cards.evaluateAll((rows) => rows.map((row) => row.getAttribute("data-item-id")))).toEqual(
    gameIds,
  )

  // And tapping the Krillion card opens "https://krillion.io/" in a new page (FR-06)
  const [game] = await Promise.all([
    page.context().waitForEvent("page"),
    page.getByRole("link", { name: /Krillion/ }).click(),
  ])
  await game.waitForLoadState()
  expect(game.url()).toBe(KRILLION)
  await game.close()
})
