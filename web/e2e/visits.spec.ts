import { readFileSync } from "node:fs"
import { join } from "node:path"
import { expect, test } from "@playwright/test"
import { backgroundOf, hexOf, luminanceOf } from "./colours"

// The decision matrix of SLICE-016, rules R1 to R3 (FR-01, FR-02, FR-04, FR-05, INV-01), in a real phone
// browser against the built site (ADR-0004). The rows below are the cases of decision_matrix.cases in
// spec.json, with their case IDs.

// The page's clock starts at a fixed moment, after the 19:00 UTC feed in the fixture.
const START = new Date("2026-11-24T19:04:00Z")

interface MatrixCase {
  id: string
  rule: "R1" | "R2" | "R3"
  /** "Phone in dark mode". */
  dark: boolean
  /** "Memory allowed". */
  memory: boolean
}

const cases: MatrixCase[] = [
  { id: "R1-1", rule: "R1", dark: true, memory: true },
  { id: "R2-1", rule: "R2", dark: false, memory: true },
  { id: "R3-1", rule: "R3", dark: true, memory: false },
  { id: "R3-2", rule: "R3", dark: false, memory: false },
]

for (const c of cases) {
  const scheme = c.dark ? "dark" : "light"
  test(`${c.id} ${c.rule}: phone in ${scheme} mode, memory ${c.memory ? "allowed" : "not allowed"}`, async ({
    page,
  }) => {
    const fixture = readFileSync(join(process.cwd(), "e2e", "fixtures", "feed-ac02.json"), "utf8")
    await page.route("**/data/feed.json", (route) =>
      route.fulfill({ status: 200, contentType: "application/json", body: fixture }),
    )
    const requests: { method: string; url: string }[] = []
    page.on("request", (request) => requests.push({ method: request.method(), url: request.url() }))
    const pageErrors: Error[] = []
    page.on("pageerror", (error) => pageErrors.push(error))

    // Given the phone is in dark or light mode, and lets Feed remember or not
    await page.emulateMedia({ colorScheme: scheme })
    if (!c.memory) {
      await page.addInitScript(() => {
        Object.defineProperty(window, "localStorage", {
          configurable: true,
          get() {
            throw new DOMException("The operation is insecure.", "SecurityError")
          },
        })
      })
    }
    await page.clock.install({ time: START })

    // When the reader opens Feed
    await page.goto("./")

    // Then the cards are shown
    await expect(page.locator("li[data-item-id]")).toHaveCount(12)

    // And the theme follows the phone: the page is dark or light, and so is the browser's theme colour
    const pageBackground = await backgroundOf(page.locator("body"))
    const luminance = luminanceOf(pageBackground)
    if (c.dark) expect(luminance).toBeLessThan(0.02)
    else expect(luminance).toBeGreaterThan(0.9)
    const themeTag = page.locator(`meta[name="theme-color"][media="(prefers-color-scheme: ${scheme})"]`)
    await expect(themeTag).toHaveCount(1)
    await expect(themeTag).toHaveAttribute("content", hexOf(pageBackground))

    // And the visit stats and the visit record follow the memory rule
    // A footer inside <main> is not a contentinfo landmark in a real browser, so it is found by its tag.
    const footer = page.locator("footer")
    if (c.memory) {
      // R1-1, R2-1: the stats are shown, and one open visit is recorded
      await expect(footer).toHaveText("1 visits today · 1 this week · avg 0 min")
      const visits = await page.evaluate(() => {
        const stored = JSON.parse(localStorage.getItem("feed:v1") ?? "{}") as {
          visits?: { at: string; ms: number | null }[]
        }
        return stored.visits ?? []
      })
      expect(visits).toHaveLength(1)
      expect(visits[0]?.ms).toBeNull()
      const startedAfter = new Date(visits[0]?.at ?? "").getTime() - START.getTime()
      expect(startedAfter).toBeGreaterThanOrEqual(0)
      expect(startedAfter).toBeLessThan(60_000)
    } else {
      // R3-1, R3-2: the phone gives Feed no memory, so no stats, no message, and nothing is recorded
      const blocked = await page.evaluate(() => {
        try {
          return window.localStorage === undefined
        } catch {
          return true
        }
      })
      expect(blocked).toBe(true)
      await expect(footer).toHaveCount(0)
      await expect(page.getByText(/visits today/)).toHaveCount(0)
      await expect(page.getByRole("alert")).toHaveCount(0)
      await expect(page.getByText(/memory|storage|private mode/i)).toHaveCount(0)
    }

    // And nothing broke, and nothing left Feed's own site (INV-01)
    expect(pageErrors).toEqual([])
    const origin = new URL(page.url()).origin
    const sent = requests.filter((request) => !request.url.startsWith("data:"))
    expect(sent.filter((request) => request.method !== "GET")).toEqual([])
    expect(sent.filter((request) => !request.url.startsWith(origin))).toEqual([])
  })
}
