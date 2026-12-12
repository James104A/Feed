import { readFileSync } from "node:fs"
import path from "node:path"
import { fileURLToPath } from "node:url"

// The web root is three folders above this file: web/src/features/install/.
const webRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../..")

function readText(relativePath: string): string {
  return readFileSync(path.join(webRoot, relativePath), "utf8")
}

interface ManifestIcon {
  src: string
  sizes: string
  type?: string
}

interface Manifest {
  name: string
  short_name: string
  display: string
  start_url: string
  scope: string
  theme_color: string
  background_color: string
  icons: ManifestIcon[]
}

const manifest = JSON.parse(readText("public/manifest.webmanifest")) as Manifest
const html = readText("index.html")

const PNG_SIGNATURE = "89504e470d0a1a0a"

/** Reads the pixel size from a PNG's IHDR chunk (width and height, big-endian, after the signature). */
function pngSize(file: Buffer): { signature: string; width: number; height: number } {
  return {
    signature: file.subarray(0, 8).toString("hex"),
    width: file.readUInt32BE(16),
    height: file.readUInt32BE(20),
  }
}

/**
 * Finds the one tag of the given kind whose attribute has the given value (and, when `media` is given,
 * whose `media` attribute is that), and returns the tag text.
 */
function findTag(tagName: string, attribute: string, value: string, media?: string): string {
  const tags = html.match(new RegExp(`<${tagName}\\b[^>]*>`, "gi")) ?? []
  const matches = tags.filter(
    (tag) =>
      new RegExp(`\\b${attribute}\\s*=\\s*["']${value}["']`, "i").test(tag) &&
      (media === undefined || attributeOf(tag, "media") === media),
  )
  const described = media === undefined ? "" : ` media="${media}"`
  expect(matches, `<${tagName} ${attribute}="${value}"${described}> in index.html`).toHaveLength(1)
  return matches[0] as string
}

function attributeOf(tag: string, attribute: string): string | undefined {
  return new RegExp(`\\b${attribute}\\s*=\\s*["']([^"']*)["']`, "i").exec(tag)?.[1]
}

function iconFile(size: string): ManifestIcon {
  const icon = manifest.icons.find((candidate) => candidate.sizes === size)
  expect(icon, `manifest icon declared at ${size}`).toBeDefined()
  return icon as ManifestIcon
}

describe("the web manifest describes Feed to the phone (FR-01, AC-01)", () => {
  test("FR-01 names the app Feed", () => {
    expect(manifest.name).toBe("Feed")
    expect(manifest.short_name).toBe("Feed")
  })

  test("FR-01, INV-01 asks for the full-screen standalone display", () => {
    expect(manifest.display).toBe("standalone")
  })

  test("FR-01 starts and scopes at the site's own folder so any GitHub Pages path works", () => {
    expect(manifest.start_url).toBe("./")
    expect(manifest.scope).toBe("./")
  })

  test("FR-01 gives a theme colour and a background colour as #rrggbb", () => {
    expect(manifest.theme_color).toMatch(/^#[0-9a-fA-F]{6}$/)
    expect(manifest.background_color).toMatch(/^#[0-9a-fA-F]{6}$/)
  })

  test.each([
    ["192x192", 192],
    ["512x512", 512],
  ])("FR-01 declares a PNG icon at %s whose file really is that size", (sizes, pixels) => {
    const icon = iconFile(sizes)
    expect(icon.type).toBe("image/png")
    expect(icon.src.startsWith("/")).toBe(false)

    const file = readFileSync(path.join(webRoot, "public", icon.src))
    expect(pngSize(file)).toEqual({ signature: PNG_SIGNATURE, width: pixels, height: pixels })
  })
})

describe("the page links the manifest and opens without browser bars (INV-01, AC-01)", () => {
  test("FR-01 links the manifest", () => {
    const link = findTag("link", "rel", "manifest")
    expect(attributeOf(link, "href")).toBe("manifest.webmanifest")
  })

  test("FR-01 sets the theme-color meta tag to the manifest's theme colour", () => {
    const meta = findTag("meta", "name", "theme-color", "(prefers-color-scheme: light)")
    expect(attributeOf(meta, "content")).toBe(manifest.theme_color)
  })

  test("FR-01 links the apple-touch-icon to the 192 pixel icon", () => {
    const link = findTag("link", "rel", "apple-touch-icon")
    expect(attributeOf(link, "href")).toBe(iconFile("192x192").src)
  })

  test.each([
    ["apple-mobile-web-app-capable", "yes"],
    ["mobile-web-app-capable", "yes"],
    ["apple-mobile-web-app-title", "Feed"],
  ])("INV-01 sets the %s meta tag to %s so iOS and Android open it full screen", (name, content) => {
    expect(attributeOf(findTag("meta", "name", name), "content")).toBe(content)
  })
})
