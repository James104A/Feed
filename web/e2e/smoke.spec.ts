import { expect, test } from "@playwright/test"

test("the app opens on a phone without horizontal scrolling", async ({ page }) => {
  await page.goto("./")
  await expect(page.getByRole("heading", { name: "Feed" })).toBeVisible()
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)
  expect(overflow).toBe(false)
})
