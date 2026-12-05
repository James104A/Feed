import type { Locator } from "@playwright/test"

// Colour checks for the phone-browser specs (ADR-0004). Chromium reports the design tokens as
// `oklch()` colours, which cannot be compared as text, so each colour is resolved to sRGB by painting
// it on a 1x1 canvas and reading the pixel back. Contrast is the WCAG ratio of the colours the reader
// actually sees: the text over the nearest opaque background, faded by any opacity on the way up.

/** A colour as red, green and blue from 0 to 255. */
export type Rgb = readonly [number, number, number]

interface ColourFacts {
  /** The element's text colour, with its alpha from 0 to 1. */
  text: [number, number, number, number]
  /** The nearest opaque background at or above the element. */
  background: Rgb
  /** The page's own background, which any faded element shows through to. */
  page: Rgb
  /** The element's opacity multiplied by that of every ancestor. */
  opacity: number
}

async function colourFacts(locator: Locator): Promise<ColourFacts> {
  return locator.evaluate((element): ColourFacts => {
    const canvas = document.createElement("canvas")
    canvas.width = 1
    canvas.height = 1
    const context = canvas.getContext("2d", { willReadFrequently: true })
    if (context === null) throw new Error("no 2d canvas to resolve colours with")
    const resolve = (css: string): [number, number, number, number] => {
      context.clearRect(0, 0, 1, 1)
      context.fillStyle = css
      context.fillRect(0, 0, 1, 1)
      const [red = 0, green = 0, blue = 0, alpha = 0] = context.getImageData(0, 0, 1, 1).data
      return [red, green, blue, alpha / 255]
    }
    const opaqueBackgroundFrom = (start: Element | null): Rgb => {
      for (let node = start; node !== null; node = node.parentElement) {
        const [red, green, blue, alpha] = resolve(getComputedStyle(node).backgroundColor)
        if (alpha === 1) return [red, green, blue]
      }
      return [255, 255, 255]
    }
    let opacity = 1
    for (let node: Element | null = element; node !== null; node = node.parentElement) {
      opacity *= Number(getComputedStyle(node).opacity)
    }
    return {
      text: resolve(getComputedStyle(element).color),
      background: opaqueBackgroundFrom(element),
      page: opaqueBackgroundFrom(document.body),
      opacity,
    }
  })
}

/** `top` laid over `bottom` at the given opacity. */
function blend(top: Rgb, bottom: Rgb, alpha: number): Rgb {
  const mix = (above: number, below: number) => above * alpha + below * (1 - alpha)
  return [mix(top[0], bottom[0]), mix(top[1], bottom[1]), mix(top[2], bottom[2])]
}

function linear(channel: number): number {
  const value = channel / 255
  return value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4
}

/** WCAG relative luminance, from 0 (black) to 1 (white). */
export function luminanceOf(colour: Rgb): number {
  return 0.2126 * linear(colour[0]) + 0.7152 * linear(colour[1]) + 0.0722 * linear(colour[2])
}

/** The nearest opaque background at or above the element, as the reader sees it. */
export async function backgroundOf(locator: Locator): Promise<Rgb> {
  return (await colourFacts(locator)).background
}

/** `#rrggbb`, as a theme-color tag writes it. */
export function hexOf(colour: Rgb): string {
  const hex = (channel: number) => Math.round(channel).toString(16).padStart(2, "0")
  return `#${hex(colour[0])}${hex(colour[1])}${hex(colour[2])}`
}

/** The WCAG contrast ratio of the element's text against what is behind it, from 1 to 21. */
export async function contrastOf(locator: Locator): Promise<number> {
  const { text, background, page, opacity } = await colourFacts(locator)
  const textOnBackground = blend([text[0], text[1], text[2]], background, text[3])
  const seenText = blend(textOnBackground, page, opacity)
  const seenBackground = blend(background, page, opacity)
  const first = luminanceOf(seenText)
  const second = luminanceOf(seenBackground)
  return (Math.max(first, second) + 0.05) / (Math.min(first, second) + 0.05)
}
