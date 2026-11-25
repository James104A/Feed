import { requestKind, SHELL_CACHE, shellUrls, staleUrls } from "./logic"

// The service worker's rules as pure functions (FR-02, FR-03). The worker saves the app shell
// (the page, its manifest, icons, scripts and styles) so Feed opens offline; the feed itself
// is never answered by the worker, so the page can tell a saved copy from a fresh feed.

const SCOPE = "https://example.github.io/feed/"
const ROOT_SCOPE = "http://localhost:4173/"

// A built index.html as Vite writes it for base "./": hashed names under ./assets/.
const BUILT_HTML = `<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <link rel="manifest" href="manifest.webmanifest" />
    <link rel="apple-touch-icon" href="icons/icon-192.png" />
    <title>Feed</title>
    <script type="module" crossorigin src="./assets/index-AbC123.js"></script>
    <link rel="stylesheet" crossorigin href="./assets/index-XyZ789.css" />
    <link rel="stylesheet" href="https://fonts.example.org/font.css" />
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="./assets/index-AbC123.js"></script>
  </body>
</html>`

function expectSameUrls(actual: string[], expected: string[]) {
  expect(actual).toHaveLength(new Set(actual).size)
  expect([...actual].sort()).toEqual([...expected].sort())
}

describe("SHELL_CACHE (FR-02)", () => {
  test("FR-02 names one versioned cache", () => {
    expect(SHELL_CACHE).toMatch(/^feed-shell-v\d+$/)
  })
})

describe("shellUrls (FR-02, FR-03)", () => {
  test("FR-02 lists the scope, the manifest, both icons and the built scripts and styles", () => {
    expectSameUrls(shellUrls(BUILT_HTML, SCOPE), [
      SCOPE,
      `${SCOPE}manifest.webmanifest`,
      `${SCOPE}icons/icon-192.png`,
      `${SCOPE}icons/icon-512.png`,
      `${SCOPE}assets/index-AbC123.js`,
      `${SCOPE}assets/index-XyZ789.css`,
    ])
  })

  test("FR-02 resolves against the scope it is given, whatever path the site is served from", () => {
    expectSameUrls(shellUrls(BUILT_HTML, ROOT_SCOPE), [
      ROOT_SCOPE,
      `${ROOT_SCOPE}manifest.webmanifest`,
      `${ROOT_SCOPE}icons/icon-192.png`,
      `${ROOT_SCOPE}icons/icon-512.png`,
      `${ROOT_SCOPE}assets/index-AbC123.js`,
      `${ROOT_SCOPE}assets/index-XyZ789.css`,
    ])
  })

  test("FR-03 a page that references no assets still lists the scope, manifest and icons", () => {
    expectSameUrls(shellUrls("<!doctype html><title>Feed</title>", SCOPE), [
      SCOPE,
      `${SCOPE}manifest.webmanifest`,
      `${SCOPE}icons/icon-192.png`,
      `${SCOPE}icons/icon-512.png`,
    ])
  })
})

describe("requestKind (FR-02, FR-03)", () => {
  const get = (url: string, mode: RequestMode = "no-cors") => ({ url, method: "GET", mode })

  test.each([
    ["the scope page", SCOPE],
    ["the scope page with a query", `${SCOPE}?source=homescreen`],
  ])("FR-02 a same-origin navigation to %s is a navigation", (_name, url) => {
    expect(requestKind(get(url, "navigate"), SCOPE)).toBe("navigation")
  })

  test.each([
    ["a hashed script", `${SCOPE}assets/index-AbC123.js`],
    ["a hashed stylesheet", `${SCOPE}assets/index-XyZ789.css`],
    ["anything deeper under assets/", `${SCOPE}assets/fonts/inter.woff2`],
    ["the manifest", `${SCOPE}manifest.webmanifest`],
    ["the 192 pixel icon", `${SCOPE}icons/icon-192.png`],
    ["the 512 pixel icon", `${SCOPE}icons/icon-512.png`],
  ])("FR-02 a same-origin GET of %s is an asset", (_name, url) => {
    expect(requestKind(get(url, "cors"), SCOPE)).toBe("asset")
  })

  test.each([
    ["the feed file", `${SCOPE}data/feed.json`],
    ["the feed file with a query", `${SCOPE}data/feed.json?cache=1`],
    ["any other path", `${SCOPE}something-else.json`],
    ["the worker itself", `${SCOPE}sw.js`],
  ])("FR-03 a GET of %s is passed through to the network", (_name, url) => {
    expect(requestKind(get(url, "cors"), SCOPE)).toBe("passthrough")
  })

  test("FR-03 the feed file is never an asset or a navigation, even if asked for as a navigation", () => {
    expect(requestKind(get(`${SCOPE}data/feed.json`, "navigate"), SCOPE)).toBe("passthrough")
  })

  test.each(["POST", "PUT", "DELETE"])("FR-03 a %s request is passed through", (method) => {
    expect(requestKind({ url: `${SCOPE}assets/index-AbC123.js`, method, mode: "cors" }, SCOPE)).toBe(
      "passthrough",
    )
    expect(requestKind({ url: SCOPE, method, mode: "navigate" }, SCOPE)).toBe("passthrough")
  })

  test.each([
    ["an asset on another origin", "https://cdn.example.org/feed/assets/index-AbC123.js"],
    ["a navigation on another origin", "https://other.example.org/feed/"],
    ["an asset on the same origin outside the scope", "https://example.github.io/assets/index-AbC123.js"],
    ["a navigation on the same origin outside the scope", "https://example.github.io/other/"],
  ])("FR-03 %s is passed through", (_name, url) => {
    const mode = url.endsWith("/") ? "navigate" : "cors"
    expect(requestKind(get(url, mode), SCOPE)).toBe("passthrough")
  })
})

describe("staleUrls (FR-02)", () => {
  test("FR-02 returns the cached URLs that are not in the keep list", () => {
    const cached = [`${SCOPE}assets/old-111.js`, `${SCOPE}assets/index-AbC123.js`, `${SCOPE}`]
    const keep = [`${SCOPE}assets/index-AbC123.js`, `${SCOPE}`]
    expect(staleUrls(cached, keep)).toEqual([`${SCOPE}assets/old-111.js`])
  })

  test("FR-02 returns nothing when everything cached is still wanted", () => {
    const urls = [`${SCOPE}assets/index-AbC123.js`, `${SCOPE}`]
    expect(staleUrls(urls, urls)).toEqual([])
  })

  test("FR-02 returns everything cached when nothing is wanted", () => {
    const cached = [`${SCOPE}assets/old-111.js`, `${SCOPE}assets/old-222.css`]
    expect(staleUrls(cached, [])).toEqual(cached)
  })
})
