import { readFileSync } from "node:fs"
import { join } from "node:path"
import { expect, test } from "@playwright/test"

// SLICE-003 in a real phone browser, against the built site (ADR-0004).

// AC-01, FR-01, INV-01: the phone reads how Feed describes itself.
test("AC-01 FR-01 INV-01: the site serves a standalone manifest and both icons as PNG", async ({
  request,
}) => {
  const manifestResponse = await request.get("manifest.webmanifest")
  expect(manifestResponse.status()).toBe(200)
  const manifest = (await manifestResponse.json()) as {
    name: string
    display: string
    theme_color: string
    icons: { src: string; sizes: string }[]
  }
  expect(manifest.name).toBe("Feed")
  expect(manifest.display).toBe("standalone")
  expect(manifest.theme_color).toMatch(/^#[0-9a-fA-F]{6}$/)

  for (const sizes of ["192x192", "512x512"]) {
    const icon = manifest.icons.find((candidate) => candidate.sizes === sizes)
    expect(icon, `manifest icon declared at ${sizes}`).toBeDefined()
    const response = await request.get(icon!.src)
    expect(response.status()).toBe(200)
    expect(response.headers()["content-type"]).toContain("image/png")
  }
})

// AC-02, FR-02, FR-03: the reader opened Feed once online and saw 12 items; opening it again
// with no connection shows the same 12 items with the saved-copy note.
test("AC-02 FR-02 FR-03: after one online visit, the same 12 cards load offline with the saved-copy note", async ({
  page,
  context,
}) => {
  const fixture = readFileSync(join(process.cwd(), "e2e", "fixtures", "feed-ac02.json"), "utf8")
  await page.route("**/data/feed.json", (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: fixture }),
  )

  // First visit, online: 12 cards, no saved-copy note.
  await page.goto("./")
  const cards = page.getByRole("link")
  await expect(cards).toHaveCount(12)
  await expect(page.getByText("Showing saved copy")).toHaveCount(0)

  // The service worker has saved the page and its files.
  await page.evaluate(async () => {
    await navigator.serviceWorker.ready
  })

  // Second visit, with no connection.
  await context.setOffline(true)
  await page.reload()

  // The same 12 items, in any order: cards that were on screen for a second during the first
  // visit now sit below the Seen divider (SLICE-008).
  await expect(cards).toHaveCount(12)
  for (let number = 1; number <= 12; number++) {
    await expect(cards.filter({ hasText: `Offline story number ${number}:` })).toHaveCount(1)
  }
  await expect(page.getByText("Showing saved copy")).toBeVisible()
})
