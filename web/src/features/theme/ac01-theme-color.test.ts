import { readFileSync } from "node:fs"
import path from "node:path"
import { fileURLToPath } from "node:url"

// AC-01 Dark mode follows the phone (FR-01): the phone's browser and status bar take the colour of
// the theme the phone is in, so the page and the bar around it match.

// The web root is three folders above this file: web/src/features/theme/.
const webRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../../..")

const html = readFileSync(path.join(webRoot, "index.html"), "utf8")
const css = readFileSync(path.join(webRoot, "src", "index.css"), "utf8")

function themeColorTags(): string[] {
  const tags = html.match(/<meta\b[^>]*>/gi) ?? []
  return tags.filter((tag) => /\bname\s*=\s*["']theme-color["']/i.test(tag))
}

function attributeOf(tag: string, attribute: string): string | undefined {
  return new RegExp(`\\b${attribute}\\s*=\\s*["']([^"']*)["']`, "i").exec(tag)?.[1]
}

/** The `#rrggbb` an achromatic `oklch(L 0 0)` lightness is painted as in sRGB. */
function hexOfGrey(lightness: number): string {
  const linear = lightness ** 3
  const encoded = linear <= 0.0031308 ? 12.92 * linear : 1.055 * linear ** (1 / 2.4) - 0.055
  const channel = Math.round(encoded * 255)
    .toString(16)
    .padStart(2, "0")
  return `#${channel}${channel}${channel}`
}

describe("AC-01 the browser's theme colour follows the phone's theme", () => {
  test("AC-01 FR-01 index.html has exactly two theme-color tags, one for light and one for dark", () => {
    const tags = themeColorTags()
    expect(tags).toHaveLength(2)
    const byMedia = new Map(tags.map((tag) => [attributeOf(tag, "media"), attributeOf(tag, "content")]))
    expect(byMedia.get("(prefers-color-scheme: light)")).toBe("#ffffff")
    expect(byMedia.get("(prefers-color-scheme: dark)")).toBe("#0a0a0a")
  })

  test("AC-01 FR-01 the dark theme colour is the dark page background of index.css", () => {
    const darkBlock = /@media \(prefers-color-scheme: dark\)\s*\{\s*:root\s*\{([^}]*)\}/.exec(css)?.[1]
    expect(darkBlock, "the dark :root block of index.css").toBeDefined()
    const background = /--background:\s*oklch\(\s*([\d.]+) 0 0\s*\)/.exec(darkBlock ?? "")
    expect(background?.[1]).toBe("0.145")
    expect(hexOfGrey(Number(background?.[1]))).toBe("#0a0a0a")
  })
})
