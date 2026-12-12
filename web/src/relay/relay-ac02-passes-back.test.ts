// @vitest-environment node
import { describe, expect, it } from "vitest"
import { ALLOWED_FEEDS, FEED_ACCEPT, READER_IDENTITY, relay } from "@/relay/relay"
import { relayRequest, standInHost } from "@/test/standInFeedHost"

/**
 * Scenario AC-02: the relay passes back an allowed feed unchanged and keeps nothing.
 * Covers FR-04 (ask the host once, pass its answer back unchanged), INV-04 (the reader identity and feed
 * formats, nothing from the caller), INV-05 (only outcome, feed text and kind come back, no cookie), INV-06
 * (every request is asked afresh, no kept copy) and INV-08 (no key or setting is given to the relay).
 */
const LINK = "https://bengretch.substack.com/feed"
const FEED_TEXT = '<?xml version="1.0"?><rss version="2.0"><channel><title>Signals</title></channel></rss>'
const KIND = "application/rss+xml; charset=utf-8"

describe("AC-02 the relay passes back an allowed feed unchanged and keeps nothing", () => {
  it("AC-02 passes the host's feed back twice, asking afresh with the reader identity (FR-04, INV-04, INV-05, INV-06, INV-08)", async () => {
    expect(ALLOWED_FEEDS).toContain(LINK)
    expect(READER_IDENTITY).not.toBe("")
    expect(FEED_ACCEPT).not.toBe("")

    // The host serves its feed only to the reader identity asking for the feed formats, and sets a cookie.
    const host = standInHost((_url, init) => {
      const headers = new Headers(init.headers)
      if (headers.get("user-agent") !== READER_IDENTITY || headers.get("accept") !== FEED_ACCEPT) {
        return new Response("turned away", { status: 403 })
      }
      return new Response(FEED_TEXT, {
        status: 200,
        headers: {
          "Content-Type": KIND,
          "Set-Cookie": "session=host-secret; Path=/",
          "X-Host-Detail": "kept-by-host",
        },
      })
    })

    for (let time = 1; time <= 2; time++) {
      // INV-08: the relay is given nothing but the stand-in host.
      const response = await relay(
        relayRequest(`?url=${encodeURIComponent(LINK)}`, {
          headers: {
            Cookie: "caller=cookie",
            Authorization: "Bearer caller-sign-in",
            "User-Agent": "caller-agent",
          },
        }),
        { fetch: host.fetch },
      )

      expect(response.status).toBe(200)
      expect(await response.text()).toBe(FEED_TEXT)
      expect(response.headers.get("content-type")).toBe(KIND)
      expect(response.headers.get("set-cookie")).toBeNull()
      expect(response.headers.get("x-host-detail")).toBeNull()
      // INV-06: no copy is kept or allowed to be kept.
      expect(response.headers.get("cache-control")).toBe("no-store")
      expect(host.asked).toHaveLength(time)
    }

    expect(host.asked.map((asked) => asked.url)).toEqual([LINK, LINK])
    for (const asked of host.asked) {
      expect(asked.method).toBe("GET")
      expect(asked.headers.get("user-agent")).toBe(READER_IDENTITY)
      expect(asked.headers.get("accept")).toBe(FEED_ACCEPT)
      expect(asked.headers.get("cookie")).toBeNull()
      expect(asked.headers.get("authorization")).toBeNull()
    }
  })
})
