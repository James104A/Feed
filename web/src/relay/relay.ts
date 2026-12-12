import relayFeeds from "./relay-feeds.json"

export const RELAY_REFUSAL = "This feed is not on the relay's list."
export const FAILURE_HEADER = "X-Feed-Relay-Failure"
export type FailureKind = "not-allowed" | "too-large" | "too-slow" | "unreachable" | "failed"
export const MAX_LINK_CHARS = 2048
export const MAX_FEED_BYTES = 5_000_000
export const MAX_SECONDS = 15
export const MAX_REDIRECTS = 5
export const ALLOWED_FEEDS: readonly string[] = relayFeeds.allowedFeeds
export const READER_IDENTITY: string = relayFeeds.userAgent
export const FEED_ACCEPT: string = relayFeeds.accept
export type FetchLike = typeof fetch
export interface RelayDeps {
  fetch: FetchLike
}

const REDIRECT_STATUSES: readonly number[] = [301, 302, 303, 307, 308]
const CONNECT_CODES: ReadonlySet<string> = new Set([
  "ECONNREFUSED",
  "ENOTFOUND",
  "EAI_AGAIN",
  "EHOSTUNREACH",
  "ENETUNREACH",
  "ECONNRESET",
  "UND_ERR_CONNECT_TIMEOUT",
])
// The relay's own answers say what went wrong in fixed words, never in anything the host sent (INV-05).
const FAILURES: Readonly<Record<FailureKind, { status: number; text: string }>> = {
  "not-allowed": { status: 403, text: RELAY_REFUSAL },
  "too-large": { status: 502, text: "The feed is too large." },
  "too-slow": { status: 504, text: "The feed host was too slow." },
  unreachable: { status: 502, text: "The feed host could not be reached." },
  failed: { status: 502, text: "The feed could not be read." },
}

// The relay is served on Feed's own address: whatever a host sent is never run as a page there (INV-05).
const SAFETY_HEADERS: Readonly<Record<string, string>> = {
  "Cache-Control": "no-store",
  "X-Content-Type-Options": "nosniff",
  "Content-Security-Policy": "sandbox; default-src 'none'",
}

class RelayFailure extends Error {
  readonly kind: FailureKind

  constructor(kind: FailureKind) {
    super(kind)
    this.kind = kind
  }
}

/** The one allowed link a GET request asks for, or null when the request must be refused (FR-05, INV-10). */
export function requestedLink(request: Request): string | null {
  if (request.method !== "GET") return null
  let query: URLSearchParams
  try {
    query = new URL(request.url).searchParams
  } catch {
    return null
  }
  const names = [...query.keys()]
  if (names.length !== 1 || names[0] !== "url") return null
  const link = query.get("url")
  // INV-10: a link over the limit is refused before it is compared with the list.
  if (link === null || link.length > MAX_LINK_CHARS) return null
  // INV-01: character for character, with no normalising.
  return ALLOWED_FEEDS.includes(link) ? link : null
}

/** True for a fetch rejection that means no connection could be made (FR-09). */
export function isConnectFailure(error: unknown): boolean {
  let current: unknown = error
  for (let depth = 0; depth < 4 && typeof current === "object" && current !== null; depth++) {
    const { code, cause } = current as { code?: unknown; cause?: unknown }
    if (typeof code === "string" && CONNECT_CODES.has(code)) return true
    current = cause
  }
  return false
}

function failure(kind: FailureKind): Response {
  const { status, text } = FAILURES[kind]
  return new Response(text, {
    status,
    headers: {
      ...SAFETY_HEADERS,
      "Content-Type": "text/plain; charset=utf-8",
      [FAILURE_HEADER]: kind,
    },
  })
}

/** The address a redirect answer sends the relay to, null for any other answer (INV-11). */
function redirectTarget(answer: Response, from: string): string | null {
  if (!REDIRECT_STATUSES.includes(answer.status)) return null
  const location = answer.headers.get("Location")
  if (location === null) throw new RelayFailure("failed")
  let target: URL
  try {
    target = new URL(location, from)
  } catch {
    throw new RelayFailure("failed")
  }
  if (target.protocol !== "https:") throw new RelayFailure("failed")
  return target.href
}

/** Read the host's answer to the end within the byte limit and pass back its outcome, text and kind of text. */
async function passBack(answer: Response, expired: Promise<never>): Promise<Response> {
  const headers = new Headers(SAFETY_HEADERS)
  const kind = answer.headers.get("Content-Type")
  if (kind !== null) headers.set("Content-Type", kind)
  if (answer.body === null) return new Response(null, { status: answer.status, headers })
  const reader = answer.body.getReader()
  if (Number(answer.headers.get("Content-Length")) > MAX_FEED_BYTES) {
    void reader.cancel().catch(() => undefined)
    throw new RelayFailure("too-large")
  }
  const chunks: Uint8Array[] = []
  let total = 0
  try {
    for (;;) {
      const { done, value } = await Promise.race([reader.read(), expired])
      if (done) break
      total += value.byteLength
      if (total > MAX_FEED_BYTES) throw new RelayFailure("too-large")
      chunks.push(value)
    }
  } catch (error) {
    void reader.cancel().catch(() => undefined)
    throw error
  }
  const bytes = new Uint8Array(total)
  let offset = 0
  for (const chunk of chunks) {
    bytes.set(chunk, offset)
    offset += chunk.byteLength
  }
  return new Response(total === 0 ? null : bytes, { status: answer.status, headers })
}

/** Ask the link's host as a feed reader, following at most MAX_REDIRECTS redirects to https addresses. */
async function askHost(
  link: string,
  deps: RelayDeps,
  signal: AbortSignal,
  expired: Promise<never>,
): Promise<Response> {
  let target = link
  for (let hops = 0; hops <= MAX_REDIRECTS; hops++) {
    const init: RequestInit = {
      method: "GET",
      headers: { "User-Agent": READER_IDENTITY, Accept: FEED_ACCEPT },
      redirect: "manual",
      signal,
    }
    const answer = await Promise.race([deps.fetch(target, init), expired])
    const next = redirectTarget(answer, target)
    if (next === null) return passBack(answer, expired)
    void answer.body?.cancel().catch(() => undefined)
    target = next
  }
  throw new RelayFailure("failed")
}

/** Answer one request (FR-04, FR-05, FR-07 to FR-10, INV-01 to INV-06, INV-11); resolves to a Response.
 *  deps defaults to { fetch: globalThis.fetch }. */
export async function relay(
  request: Request,
  deps: RelayDeps = { fetch: (input, init) => globalThis.fetch(input, init) },
): Promise<Response> {
  const link = requestedLink(request)
  if (link === null) return failure("not-allowed")
  const controller = new AbortController()
  let timer: ReturnType<typeof setTimeout> | undefined
  // INV-03: one deadline from the first request to the last byte.
  const expired = new Promise<never>((_resolve, reject) => {
    timer = setTimeout(() => {
      controller.abort()
      reject(new RelayFailure("too-slow"))
    }, MAX_SECONDS * 1000)
  })
  expired.catch(() => undefined)
  try {
    return await askHost(link, deps, controller.signal, expired)
  } catch (error) {
    if (error instanceof RelayFailure) return failure(error.kind)
    if (controller.signal.aborted) return failure("too-slow")
    return failure(isConnectFailure(error) ? "unreachable" : "failed")
  } finally {
    clearTimeout(timer)
  }
}

const handler: { fetch: typeof relay } = { fetch: (request) => relay(request) }

export default handler
