// @vitest-environment node
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"
import { ALLOWED_FEEDS, FAILURE_HEADER, relay } from "@/relay/relay"
import { relayRequest, standInHost, tricklingBody } from "@/test/standInFeedHost"

/**
 * Scenario AC-07: the relay stops at 5 MB and at 15 seconds.
 * Covers FR-07 (a host over 5,000,000 bytes: the caller is told it was over 5 MB), FR-08 (a host that does
 * not finish within 15 seconds: the caller is told it was too slow) and INV-03 (at most 5,000,000 bytes read
 * and 15 seconds spent on one request to a host). Time is Vitest's fake timers.
 */
const BIG = "https://bengretch.substack.com/feed"
const SLOW = "https://cloudedjudgement.substack.com/feed"
const CHUNK = 1000

function query(link: string): string {
  return `?url=${encodeURIComponent(link)}`
}

/** A body of `total` bytes in 1,000-byte chunks, pulled only when read, counting the bytes handed over. */
function countedBody(total: number): { body: ReadableStream<Uint8Array>; sent: () => number } {
  let sent = 0
  const body = new ReadableStream<Uint8Array>(
    {
      pull(controller) {
        if (sent >= total) {
          controller.close()
          return
        }
        controller.enqueue(new Uint8Array(CHUNK).fill(0x61))
        sent += CHUNK
      },
    },
    { highWaterMark: 0 },
  )
  return { body, sent: () => sent }
}

describe("AC-07 the relay stops at 5 MB and at 15 seconds", () => {
  beforeEach(() => {
    vi.useFakeTimers()
  })
  afterEach(() => {
    vi.useRealTimers()
  })

  it("AC-07 stops reading at 5,000,000 bytes and gives up within 15 seconds, passing back no feed text (FR-07, FR-08, INV-03)", async () => {
    expect(ALLOWED_FEEDS).toContain(BIG)
    expect(ALLOWED_FEEDS).toContain(SLOW)
    const counted = countedBody(6_000_000)
    const host = standInHost((url) => {
      if (url === BIG)
        return new Response(counted.body, { status: 200, headers: { "Content-Type": "application/rss+xml" } })
      return new Response(tricklingBody(2000, 60_000), {
        status: 200,
        headers: { "Content-Type": "application/rss+xml" },
      })
    })

    // The first host sends 6,000,000 bytes.
    const big = await relay(relayRequest(query(BIG)), { fetch: host.fetch })
    expect(big.status).toBe(502)
    expect(big.headers.get(FAILURE_HEADER)).toBe("too-large")
    expect(await big.text()).not.toMatch(/a{2,}/)
    // At most 5,000,000 bytes were read: the stop came within one chunk of the limit, far short of 6,000,000.
    expect(counted.sent()).toBeLessThanOrEqual(5_000_000 + CHUNK)

    // The second host sends one byte every 2 seconds for 60 seconds.
    const started = Date.now()
    let settled = false
    const pending = relay(relayRequest(query(SLOW)), { fetch: host.fetch }).then((response) => {
      settled = true
      return response
    })
    await vi.advanceTimersByTimeAsync(15_000)
    expect(settled).toBe(true)
    const slow = await pending
    expect(Date.now() - started).toBeLessThanOrEqual(15_000)
    expect(slow.status).toBe(504)
    expect(slow.headers.get(FAILURE_HEADER)).toBe("too-slow")
    expect(await slow.text()).not.toMatch(/a{2,}/)

    // Each host was asked once.
    expect(host.asked.map((asked) => asked.url)).toEqual([BIG, SLOW])
  })
})
