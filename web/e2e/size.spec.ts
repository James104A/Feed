import { readdirSync, readFileSync } from "node:fs"
import { join } from "node:path"
import { gzipSync } from "node:zlib"
import { expect, test } from "@playwright/test"

const BUDGET_BYTES = 150 * 1024 // 153600

// INV-03, AC-09: the shipped JS and CSS stay within the 150 KB gzip budget.
// Reads the built files from Node; no page is needed.
test("INV-03 AC-09: gzipped JS and CSS in dist/assets total at most 150 KB", () => {
  const dir = join(process.cwd(), "dist", "assets")
  const names = readdirSync(dir).filter((name) => /\.(js|css)$/.test(name))
  expect(names.length).toBeGreaterThan(0)
  const total = names.reduce((sum, name) => sum + gzipSync(readFileSync(join(dir, name))).length, 0)
  expect(total).toBeLessThanOrEqual(BUDGET_BYTES)
})
