import type { FeedItem } from "./feed"

/** The longest picture link the page will use, as in contracts/data/engine-state.schema.json. */
export const MAX_PICTURE_CHARS = 2048

/**
 * The item's picture link when it is one the page may load: a string of at most 2048 characters
 * that is an absolute http or https URL (ADR-0006). Anything else is no picture. This is not
 * `safeHref`, which rewrites Reddit hosts for links and would break a picture's source.
 */
export function pictureOf(item: FeedItem): string | null {
  const image: unknown = (item as { image?: unknown }).image
  if (typeof image !== "string" || image.length > MAX_PICTURE_CHARS) return null
  try {
    const { protocol } = new URL(image)
    return protocol === "http:" || protocol === "https:" ? image : null
  } catch {
    return null
  }
}
