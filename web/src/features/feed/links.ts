const REDDIT_HOSTS = new Set(["reddit.com", "www.reddit.com"])

/**
 * The URL to link to, or null when it must not be linked. Only absolute http(s) URLs pass;
 * Reddit links go to old.reddit.com so they open in the browser, not the Reddit app.
 */
export function safeHref(url: string): string | null {
  let parsed: URL
  try {
    parsed = new URL(url)
  } catch {
    return null
  }
  if (parsed.protocol !== "http:" && parsed.protocol !== "https:") return null
  if (REDDIT_HOSTS.has(parsed.hostname)) {
    parsed.hostname = "old.reddit.com"
    return parsed.href
  }
  return url
}
