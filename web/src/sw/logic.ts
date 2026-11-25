// The service worker's rules, as pure functions so Vitest can test them without a browser.
// The worker saves only the app shell (the page, its manifest, icons, scripts and styles) so Feed
// opens offline. The feed file is never answered by the worker: the page decides about saved copies.

/** The one cache that holds the app shell. Bump the number to start a new cache. */
export const SHELL_CACHE = "feed-shell-v1"

const SHELL_FILES = ["manifest.webmanifest", "icons/icon-192.png", "icons/icon-512.png"]

/** `./assets/…` references in a built index.html, such as its hashed scripts and stylesheets. */
const ASSET_REFERENCE = /\b(?:src|href)\s*=\s*["'](\.\/assets\/[^"']+)["']/gi

export type RequestKind = "navigation" | "asset" | "passthrough"

/** The URLs that make up the app shell for the page `html`, resolved against the scope, without duplicates. */
export function shellUrls(html: string, scopeUrl: string): string[] {
  const references = Array.from(html.matchAll(ASSET_REFERENCE), (match) => match[1] ?? "")
  const urls = [scopeUrl, ...SHELL_FILES, ...references].map((reference) => new URL(reference, scopeUrl).href)
  return [...new Set(urls)]
}

/** What the worker does with a request: answer the page, answer a shell file, or leave it to the network. */
export function requestKind(
  request: Pick<Request, "url" | "method" | "mode">,
  scopeUrl: string,
): RequestKind {
  if (request.method !== "GET") return "passthrough"
  const url = new URL(request.url)
  const scope = new URL(scopeUrl)
  if (url.origin !== scope.origin || !url.pathname.startsWith(scope.pathname)) return "passthrough"

  const path = url.pathname.slice(scope.pathname.length)
  if (request.mode === "navigate") {
    return path === "" || path === "index.html" ? "navigation" : "passthrough"
  }
  return path.startsWith("assets/") || SHELL_FILES.includes(path) ? "asset" : "passthrough"
}

/** The cached URLs that are no longer wanted. */
export function staleUrls(cachedUrls: string[], keepUrls: string[]): string[] {
  const keep = new Set(keepUrls)
  return cachedUrls.filter((url) => !keep.has(url))
}
