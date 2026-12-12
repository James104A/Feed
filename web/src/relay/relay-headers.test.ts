// @vitest-environment node
import { describe, expect, it } from "vitest"
import { relay } from "@/relay/relay"
import { relayRequest, standInHost, unreachableHost } from "@/test/standInFeedHost"

/**
 * The relay is served on Feed's own address, so a browser that opens it must never run what a feed host sent.
 * Covers INV-05 (only the host's outcome, text and kind of text come back; the relay adds its own fixed headers)
 * and FR-04 (the host's answer is passed back with them).
 */
const LISTED = "https://bengretch.substack.com/feed"
const NOSNIFF = "nosniff"
const SANDBOX = "sandbox; default-src 'none'"

function listedRequest(): Request {
  return relayRequest(`?url=${encodeURIComponent(LISTED)}`)
}

function expectSafetyHeaders(response: Response, name: string): void {
  expect(response.headers.get("X-Content-Type-Options"), `${name}: nosniff`).toBe(NOSNIFF)
  expect(response.headers.get("Content-Security-Policy"), `${name}: sandbox`).toBe(SANDBOX)
}

describe("the relay's answers cannot be run as a page", () => {
  it("INV-05 FR-04 passes a host's answer back with nosniff and a sandboxing policy, whatever it is", async () => {
    const answers: Record<string, () => Response> = {
      "a feed": () => new Response("<rss></rss>", { headers: { "Content-Type": "application/rss+xml" } }),
      "a page of HTML": () =>
        new Response("<script>alert(1)</script>", { headers: { "Content-Type": "text/html" } }),
      "a refusal by the host": () => new Response("no", { status: 403 }),
      "an answer with no body": () => new Response(null, { status: 204 }),
    }
    for (const [name, answer] of Object.entries(answers)) {
      const host = standInHost(answer)
      const response = await relay(listedRequest(), { fetch: host.fetch })
      expectSafetyHeaders(response, name)
    }
  })

  it("INV-05 FR-04 gives the relay's own answers the same two headers", async () => {
    const unlisted = relayRequest(`?url=${encodeURIComponent("https://elsewhere.example.com/feed")}`)
    const refused = await relay(unlisted, { fetch: standInHost(() => new Response("<rss></rss>")).fetch })
    expect(refused.status).toBe(403)
    expectSafetyHeaders(refused, "a refusal")

    const unreachable = await relay(listedRequest(), { fetch: unreachableHost().fetch })
    expect(unreachable.headers.get("X-Feed-Relay-Failure")).toBe("unreachable")
    expectSafetyHeaders(unreachable, "an unreachable host")

    const huge = standInHost(() => new Response("a", { headers: { "Content-Length": "5000001" } }))
    const tooLarge = await relay(listedRequest(), { fetch: huge.fetch })
    expect(tooLarge.headers.get("X-Feed-Relay-Failure")).toBe("too-large")
    expectSafetyHeaders(tooLarge, "a feed that is too large")
  })
})
