// Draws Feed's two home-screen icons (a white block letter "F" on a dark square) and writes them
// as PNG files under public/icons/. Uses only Node built-ins, so no image tool is needed.
// Run it with `npm run icons` and commit the result; it is not shipped in the page.
import { mkdirSync, writeFileSync } from "node:fs"
import { dirname, join } from "node:path"
import { fileURLToPath } from "node:url"
import { deflateSync } from "node:zlib"

const outDir = join(dirname(fileURLToPath(import.meta.url)), "..", "public", "icons")

const DARK = 0x11
const LIGHT = 0xff

// The letter, as rectangles in fractions of the icon's side: [left, top, right, bottom].
// All of it sits inside the central 80% safe zone, so a phone may crop the icon to a circle.
const LETTER_F = [
  [0.32, 0.26, 0.43, 0.74], // stem
  [0.32, 0.26, 0.68, 0.37], // top bar
  [0.32, 0.45, 0.6, 0.55], // middle bar
]

function crc32(bytes) {
  let crc = 0xffffffff
  for (const byte of bytes) {
    crc ^= byte
    for (let bit = 0; bit < 8; bit++) crc = crc & 1 ? (crc >>> 1) ^ 0xedb88320 : crc >>> 1
  }
  return (crc ^ 0xffffffff) >>> 0
}

function chunk(type, data) {
  const body = Buffer.concat([Buffer.from(type, "ascii"), data])
  const head = Buffer.alloc(4)
  head.writeUInt32BE(data.length)
  const tail = Buffer.alloc(4)
  tail.writeUInt32BE(crc32(body))
  return Buffer.concat([head, body, tail])
}

function isLetter(x, y, size) {
  return LETTER_F.some(
    ([left, top, right, bottom]) =>
      x >= left * size && x < right * size && y >= top * size && y < bottom * size,
  )
}

/** Returns an 8-bit greyscale PNG of the given side length. */
function drawIcon(size) {
  const rows = []
  for (let y = 0; y < size; y++) {
    const row = Buffer.alloc(size + 1) // first byte is the row's filter type: 0, none
    for (let x = 0; x < size; x++) row[x + 1] = isLetter(x, y, size) ? LIGHT : DARK
    rows.push(row)
  }
  const header = Buffer.alloc(13)
  header.writeUInt32BE(size, 0) // width
  header.writeUInt32BE(size, 4) // height
  header[8] = 8 // bit depth
  header[9] = 0 // colour type: greyscale
  return Buffer.concat([
    Buffer.from("89504e470d0a1a0a", "hex"),
    chunk("IHDR", header),
    chunk("IDAT", deflateSync(Buffer.concat(rows), { level: 9 })),
    chunk("IEND", Buffer.alloc(0)),
  ])
}

mkdirSync(outDir, { recursive: true })
for (const size of [192, 512]) {
  const file = join(outDir, `icon-${size}.png`)
  writeFileSync(file, drawIcon(size))
  console.log(`wrote ${file}`)
}
