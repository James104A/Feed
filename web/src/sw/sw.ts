// Feed's service worker (hand-written, ADR-0002). It saves the app shell so the page opens offline.
// It does not call clients.claim(): a new worker takes over at the next open, never in the middle
// of a visit. data/feed.json is never answered here, so it always goes to the network.
import { requestKind, SHELL_CACHE, shellUrls, staleUrls } from "./logic"

declare const self: ServiceWorkerGlobalScope

const scopeUrl = self.registration.scope

async function installShell(): Promise<void> {
  const page = await fetch(scopeUrl, { cache: "reload" })
  if (!page.ok) throw new Error(`Could not fetch the page to save (${page.status})`)
  const html = await page.clone().text()
  const cache = await caches.open(SHELL_CACHE)
  await cache.put(scopeUrl, page)
  const files = shellUrls(html, scopeUrl).filter((url) => url !== scopeUrl)
  await cache.addAll(files.map((url) => new Request(url, { cache: "reload" })))
  await self.skipWaiting()
}

async function deleteOtherCaches(): Promise<void> {
  const names = await caches.keys()
  await Promise.all(names.filter((name) => name !== SHELL_CACHE).map((name) => caches.delete(name)))
}

/** Stores a fresh page under the scope URL and drops cached files its new page no longer uses. */
async function savePage(cache: Cache, page: Response): Promise<void> {
  const html = await page.clone().text()
  await cache.put(scopeUrl, page)
  const cached = (await cache.keys()).map((request) => request.url)
  await Promise.all(staleUrls(cached, shellUrls(html, scopeUrl)).map((url) => cache.delete(url)))
}

/** Network-first: a fresh page is saved; offline, the saved page is answered. */
async function answerNavigation(event: FetchEvent): Promise<Response> {
  const cache = await caches.open(SHELL_CACHE)
  try {
    const page = await fetch(event.request)
    if (page.ok) event.waitUntil(savePage(cache, page.clone()))
    return page
  } catch (error) {
    const saved = await cache.match(scopeUrl)
    if (saved) return saved
    throw error
  }
}

/** Cache-first: a shell file comes from the cache, or from the network and is then saved. */
async function answerAsset(event: FetchEvent): Promise<Response> {
  const cache = await caches.open(SHELL_CACHE)
  const saved = await cache.match(event.request.url)
  if (saved) return saved
  const response = await fetch(event.request)
  if (response.ok) event.waitUntil(cache.put(event.request.url, response.clone()))
  return response
}

self.addEventListener("install", (event) => {
  event.waitUntil(installShell())
})

self.addEventListener("activate", (event) => {
  event.waitUntil(deleteOtherCaches())
})

self.addEventListener("fetch", (event) => {
  const kind = requestKind(event.request, scopeUrl)
  if (kind === "navigation") event.respondWith(answerNavigation(event))
  else if (kind === "asset") event.respondWith(answerAsset(event))
})
