import { readFileSync } from "node:fs"
import { join } from "node:path"
import { expect, test } from "@playwright/test"

// SLICE-013 in a real phone browser, against the built site (ADR-0004): an expanded Reddit text post
// is remembered on this phone and is still expanded after the reader has been away and Feed reloads.

const KEY = "feed:v1"
const TEXT_POST_ID = "bbbbbbbbbbbbbbb1"
const TITLE = "Film room: the second half"
const SECOND_PARAGRAPH = "Pittsburgh's third-down calls changed after the break."
const ARTICLE = "https://example.com/trade"

// AC-04, FR-05, INV-03: the reader expands the text post, opens the link post in a new tab and closes
// it; after a reload the text post is still expanded, and nothing about it was sent anywhere.
test("AC-04 FR-05 INV-03: an expanded text post is still expanded after leaving and reloading", async ({
  page,
}) => {
  const fixture = readFileSync(join(process.cwd(), "e2e", "fixtures", "feed-slice013.json"), "utf8")
  await page.route("**/data/feed.json", (route) =>
    route.fulfill({ status: 200, contentType: "application/json", body: fixture }),
  )
  // The article is a small page served at the context level, so the new tab never reaches the network.
  await page.context().route("https://example.com/**", (route) =>
    route.fulfill({
      status: 200,
      contentType: "text/html",
      body: "<!doctype html><title>Article</title><p>Article</p>",
    }),
  )
  const requests: { method: string; url: string; body: string | null }[] = []
  page
    .context()
    .on("request", (request) =>
      requests.push({ method: request.method(), url: request.url(), body: request.postData() }),
    )

  // Given the reader taps the text post, and its body's second paragraph shows
  await page.goto("./")
  await page.getByRole("button", { name: TITLE }).click()
  await expect(page.getByText(SECOND_PARAGRAPH)).toBeVisible()
  await expect(page.getByRole("link", { name: "View thread" })).toHaveAttribute(
    "href",
    /^https:\/\/old\.reddit\.com\//,
  )

  // And then taps the link post, which opens the article in a new tab, and closes that tab
  const [article] = await Promise.all([
    page.context().waitForEvent("page"),
    page.getByRole("link", { name: /Steelers trade rumour/ }).click(),
  ])
  await article.waitForLoadState()
  expect(article.url()).toBe(ARTICLE)
  await article.close()

  // When the page is reloaded
  await page.reload()

  // Then the text post shows its body and "View thread" without a tap
  await expect(page.getByText(SECOND_PARAGRAPH)).toBeVisible()
  await expect(page.getByRole("link", { name: "View thread" })).toBeVisible()
  await expect(page.getByRole("button", { name: TITLE })).toHaveCount(0)

  // And the phone remembers it
  const expandedIds = await page.evaluate((key) => {
    const stored = JSON.parse(localStorage.getItem(key) ?? "{}") as { expanded?: Record<string, string> }
    return Object.keys(stored.expanded ?? {})
  }, KEY)
  expect(expandedIds).toContain(TEXT_POST_ID)

  // INV-03: every request went to Feed's own site or the fulfilled article, and none carried the id.
  const origin = new URL(page.url()).origin
  const sent = requests.filter((request) => !request.url.startsWith("data:"))
  expect(sent.length).toBeGreaterThan(0)
  expect(
    sent.filter((request) => !request.url.startsWith(origin) && !request.url.startsWith(ARTICLE)),
  ).toEqual([])
  expect(
    sent.filter((request) => request.url.includes(TEXT_POST_ID) || request.body?.includes(TEXT_POST_ID)),
  ).toEqual([])
})
