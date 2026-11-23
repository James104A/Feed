// Fails the build if shipped JS + CSS exceed the performance budget (NFR-1, ADR-0002).
import { readdirSync, readFileSync, statSync } from "node:fs"
import { join } from "node:path"
import { gzipSync } from "node:zlib"

const LIMIT_KB = 150
const dir = "dist/assets"
let total = 0
for (const name of readdirSync(dir)) {
  if (!/\.(js|css)$/.test(name)) continue
  const path = join(dir, name)
  if (!statSync(path).isFile()) continue
  total += gzipSync(readFileSync(path)).length
}
const kb = (total / 1024).toFixed(1)
console.log(`JS + CSS gzip: ${kb} KB (limit ${LIMIT_KB} KB)`)
if (total > LIMIT_KB * 1024) {
  console.error("Over the performance budget.")
  process.exit(1)
}
