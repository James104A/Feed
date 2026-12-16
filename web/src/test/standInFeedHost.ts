import type { FetchLike } from "@/relay/relay"

export interface AskedRequest {
  url: string
  method: string
  headers: Headers
}

export interface StandInHost {
  fetch: FetchLike
  asked: AskedRequest[]
}

export type HostAnswer = (url: string, init: RequestInit) => Response

const CHUNK_BYTES = 64 * 1024

function addressOf(input: Parameters<FetchLike>[0]): string {
  if (typeof input === "string") return input
  return input instanceof URL ? input.href : input.url
}

/** A feed host that records each call in `asked`, then answers with `answer`. Nothing reaches a network. */
export function standInHost(answer: HostAnswer): StandInHost {
  const asked: AskedRequest[] = []
  const standIn: FetchLike = async (input, init = {}) => {
    const url = addressOf(input)
    asked.push({ url, method: init.method ?? "GET", headers: new Headers(init.headers) })
    return answer(url, init)
  }
  return { fetch: standIn, asked }
}

/** A host that no connection can be made to: every call rejects as a refused connection (ECONNREFUSED). */
export function unreachableHost(): StandInHost {
  const asked: AskedRequest[] = []
  const standIn: FetchLike = async (input, init = {}) => {
    asked.push({ url: addressOf(input), method: init.method ?? "GET", headers: new Headers(init.headers) })
    throw new TypeError("fetch failed", {
      cause: Object.assign(new Error("connect ECONNREFUSED"), { code: "ECONNREFUSED" }),
    })
  }
  return { fetch: standIn, asked }
}

/** A request to the relay: "https://feed.example.com/api/relay" followed by `query` (with its "?"). */
export function relayRequest(query: string, init?: RequestInit): Request {
  return new Request(`https://feed.example.com/api/relay${query}`, init)
}

/** The query that asks the relay for `link`: "?url=" and the link, encoded. */
export function relayQuery(link: string): string {
  return `?url=${encodeURIComponent(link)}`
}

/** A request to the relay for `link`. */
export function relayRequestFor(link: string, init?: RequestInit): Request {
  return relayRequest(relayQuery(link), init)
}

/** A body of `count` bytes, sent as Uint8Array chunks of 64 KB (the last one shorter). */
export function bodyOfBytes(count: number): ReadableStream<Uint8Array> {
  let sent = 0
  return new ReadableStream<Uint8Array>({
    pull(controller) {
      const size = Math.min(CHUNK_BYTES, count - sent)
      if (size <= 0) {
        controller.close()
        return
      }
      controller.enqueue(new Uint8Array(size).fill(0x61))
      sent += size
    },
  })
}

/** A body that sends one byte every `everyMs` (on setTimeout, so fake timers control it) until `totalMs`. */
export function tricklingBody(everyMs: number, totalMs: number): ReadableStream<Uint8Array> {
  let timer: ReturnType<typeof setTimeout> | undefined
  return new ReadableStream<Uint8Array>({
    start(controller) {
      let elapsed = 0
      const tick = (): void => {
        elapsed += everyMs
        controller.enqueue(new Uint8Array([0x61]))
        if (elapsed >= totalMs) {
          controller.close()
          return
        }
        timer = setTimeout(tick, everyMs)
      }
      timer = setTimeout(tick, everyMs)
    },
    cancel() {
      clearTimeout(timer)
    },
  })
}
