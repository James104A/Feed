// @vitest-environment node
import { describe, expect, it } from "vitest"
import { relay } from "@/relay/relay"
import { relayRequest, standInHost } from "@/test/standInFeedHost"

/**
 * Scenario AC-03: the relay refuses everything not on its list and asks no host.
 * Covers FR-05 (refuse with the exact message and ask no feed host), INV-01 (only a listed link, matched
 * character for character), INV-02 (the list is the relay's own: a request cannot add to it) and INV-10 (a
 * link over 2,048 characters is refused).
 */
const LISTED = "https://bengretch.substack.com/feed"
const REFUSAL = "This feed is not on the relay's list."

function asked(link: string): string {
  return `?url=${encodeURIComponent(link)}`
}

describe("AC-03 the relay refuses everything not on its list and asks no host", () => {
  it("AC-03 refuses each request with the exact message and asks no host (FR-05, INV-01, INV-02, INV-10)", async () => {
    const host = standInHost(() => new Response("<rss></rss>", { status: 200 }))
    const longLink = `https://bengretch.substack.com/${"a".repeat(3000 - "https://bengretch.substack.com/".length)}`
    expect(longLink).toHaveLength(3000)

    const requests: Record<string, Request> = {
      "a link that is not listed": relayRequest(asked("https://elsewhere.example.com/feed")),
      "a listed link with a query added": relayRequest(asked(`${LISTED}?page=2`)),
      "a listed link in capital letters": relayRequest(asked("HTTPS://bengretch.substack.com/feed")),
      "no link": relayRequest(""),
      "the listed link twice": relayRequest(`${asked(LISTED)}&url=${encodeURIComponent(LISTED)}`),
      "the listed link and a list of other links": relayRequest(
        `${asked(LISTED)}&url=${encodeURIComponent("https://one.example.com/feed")}&url=${encodeURIComponent("https://two.example.com/feed")}`,
      ),
      "the listed link and an extra setting": relayRequest(
        `${asked(LISTED)}&allow=${encodeURIComponent("https://elsewhere.example.com/feed")}`,
      ),
      "a request that sends data in the query": relayRequest(asked(LISTED), {
        method: "POST",
        body: "url=x",
      }),
      "a request that sends data in its body": relayRequest("", {
        method: "POST",
        body: `url=${encodeURIComponent(LISTED)}`,
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
      }),
      "a link of 3,000 characters": relayRequest(asked(longLink)),
    }

    for (const [name, request] of Object.entries(requests)) {
      const response = await relay(request, { fetch: host.fetch })
      expect(await response.text(), name).toBe(REFUSAL)
      expect(response.status, name).toBe(403)
      expect(response.headers.get("X-Feed-Relay-Failure"), name).toBe("not-allowed")
      expect(host.asked, `${name}: no host was asked anything`).toEqual([])
    }
  })
})
