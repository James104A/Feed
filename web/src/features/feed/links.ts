/**
 * The URL to link to, or null when it must not be linked. Only absolute http(s) URLs pass;
 * every reddit.com host goes to the same path on old.reddit.com so it opens in the browser,
 * never the Reddit app.
 */
export function safeHref(url: string): string | null {
  let parsed: URL
  try {
    parsed = new URL(url)
  } catch {
    return null
  }
  if (parsed.protocol !== "http:" && parsed.protocol !== "https:") return null
  const host = parsed.hostname.replace(/\.$/, "")
  if (host === "reddit.com" || host.endsWith(".reddit.com")) {
    return `https://old.reddit.com${parsed.pathname}${parsed.search}${parsed.hash}`
  }
  return url
}
