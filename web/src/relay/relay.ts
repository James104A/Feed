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

/** The one allowed link a GET request asks for, or null when the request must be refused (FR-05, INV-10). */
export function requestedLink(request: Request): string | null {
  throw new Error(`not implemented: ${request.url}`)
}

/** True for a fetch rejection that means no connection could be made (FR-09). */
export function isConnectFailure(error: unknown): boolean {
  throw new Error(`not implemented: ${String(error)}`)
}

/** Answer one request (FR-04, FR-05, FR-07 to FR-10, INV-01 to INV-06, INV-11); resolves to a Response.
 *  deps defaults to { fetch: globalThis.fetch }. */
export async function relay(request: Request, deps?: RelayDeps): Promise<Response> {
  return new Response(`not implemented: ${request.method} ${deps === undefined ? "default" : "given"}`, {
    status: 500,
  })
}

const handler: { fetch: typeof relay } = { fetch: (request) => relay(request) }

export default handler
