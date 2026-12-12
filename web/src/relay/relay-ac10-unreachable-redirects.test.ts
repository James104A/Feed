// @vitest-environment node
import { describe, expect, it } from "vitest"
import { ALLOWED_FEEDS, FAILURE_HEADER, MAX_REDIRECTS, relay, type FetchLike } from "@/relay/relay"
import { relayRequest, standInHost, unreachableHost } from "@/test/standInFeedHost"

/**
 * Scenario AC-10: the relay reports a host it cannot reach and a host that redirects too often.
 * Covers FR-09 (a host that accepts no connection: the caller is told it could not connect), FR-10 (any
 * other failed read, including more than 5 redirects: the caller is told the read failed otherwise) and
 * INV-11 (at most 5 redirects followed from an allowed link, so a host is asked at most 6 times in all).
 */
const DOWN = "https://bengretch.substack.com/feed"
const LOOP = "https://cloudedjudgement.substack.com/feed"

function query(link: string): string {
  return `?url=${encodeURIComponent(link)}`
}

describe("AC-10 the relay reports a host it cannot reach and a host that redirects too often", () => {
  it("AC-10 tells the caller it could not connect for the first and that the read failed otherwise for the second (FR-09, FR-10, INV-11)", async () => {
    expect(ALLOWED_FEEDS).toContain(DOWN)
    expect(ALLOWED_FEEDS).toContain(LOOP)
    const down = unreachableHost()
    const looping = standInHost((url) => {
      const hop = Number(new URL(url).searchParams.get("hop") ?? "0") + 1
      return new Response(null, { status: 302, headers: { Location: `${LOOP}?hop=${hop}` } })
    })
    const hosts: FetchLike = async (input, init) =>
      String(input).startsWith(DOWN) ? down.fetch(input, init) : looping.fetch(input, init)

    const unreachable = await relay(relayRequest(query(DOWN)), { fetch: hosts })
    expect(unreachable.status).toBe(502)
    expect(unreachable.headers.get(FAILURE_HEADER)).toBe("unreachable")
    expect(unreachable.headers.get("Cache-Control")).toBe("no-store")
    expect(down.asked).toHaveLength(1)

    const redirected = await relay(relayRequest(query(LOOP)), { fetch: hosts })
    expect(redirected.status).toBe(502)
    expect(redirected.headers.get(FAILURE_HEADER)).toBe("failed")
    expect(redirected.headers.get("Cache-Control")).toBe("no-store")
    expect(MAX_REDIRECTS).toBe(5)
    expect(looping.asked.length).toBeGreaterThan(1)
    expect(looping.asked.length).toBeLessThanOrEqual(6)
    expect(looping.asked.every((asked) => asked.url.startsWith(LOOP))).toBe(true)
  })
})
