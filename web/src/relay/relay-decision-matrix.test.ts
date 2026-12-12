// @vitest-environment node
import { readFileSync } from "node:fs"
import path from "node:path"
import { fileURLToPath } from "node:url"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"
import { FEED_ACCEPT, FAILURE_HEADER, READER_IDENTITY, RELAY_REFUSAL, relay } from "@/relay/relay"
import {
  bodyOfBytes,
  relayRequest,
  standInHost,
  tricklingBody,
  unreachableHost,
  type StandInHost,
} from "@/test/standInFeedHost"

/**
 * The decision matrix of SLICE-039, rules R11 to R13 (the relay's side); R1 to R10 are in pytest.
 * The cases are read from engine/tests/fixtures/slice039_matrix_cases.json, a copy of the cell's
 * matrix-cases.json holding all 112 cases; nothing is retyped here. Each case becomes one request to the
 * real `relay` on a stand-in host, with time under Vitest's fake timers, so nothing reaches a network.
 * Covers FR-04, FR-05, FR-07, FR-08, FR-09, FR-10, INV-01, INV-03, INV-04, INV-05, INV-06, INV-10, INV-11.
 */
interface MatrixCase {
  id: string
  rule: string
  conditions: Record<string, string>
  expected_outcome: string
  message: string
  side_effects: string
  covers: string[]
}

const cellFile = path.resolve(
  path.dirname(fileURLToPath(import.meta.url)),
  "../../../engine/tests/fixtures/slice039_matrix_cases.json",
)
const CASES = JSON.parse(readFileSync(cellFile, "utf8")) as MatrixCase[]
const RELAY_CASES = CASES.filter((matrixCase) => ["R11", "R12", "R13"].includes(matrixCase.rule))

const LISTED = "https://bengretch.substack.com/feed"
const NOT_LISTED = "https://unlisted.example.com/feed"
const FEED_TEXT = '<?xml version="1.0"?><rss version="2.0"><channel><title>Signals</title></channel></rss>'
const PAGE_TEXT = "<html><body>This page is not a feed.</body></html>"
const FEED_TYPE = "application/rss+xml; charset=utf-8"
const FAILURE_KINDS: Record<string, { status: number; kind: string }> = {
  "Over 5 MB": { status: 502, kind: "too-large" },
  "Too slow": { status: 504, kind: "too-slow" },
  Unreachable: { status: 502, kind: "unreachable" },
  "Other failure": { status: 502, kind: "failed" },
}

/** The stand-in feed host, answering as the case's "Feed host answer" says. */
function hostFor(answer: string): StandInHost {
  if (answer === "Unreachable") return unreachableHost()
  return standInHost(() => {
    switch (answer) {
      case "Feed":
        return new Response(FEED_TEXT, {
          status: 200,
          headers: { "Content-Type": FEED_TYPE, "Set-Cookie": "session=host", "X-Host-Detail": "kept" },
        })
      case "Refused":
        return new Response("forbidden", {
          status: 403,
          headers: { "Content-Type": "text/html", "Set-Cookie": "session=host" },
        })
      case "Not a feed":
        return new Response(PAGE_TEXT, { status: 200, headers: { "Content-Type": "text/html" } })
      case "Over 5 MB":
        return new Response(bodyOfBytes(5_000_001), { status: 200, headers: { "Content-Type": FEED_TYPE } })
      case "Too slow":
        return new Response(tricklingBody(2000, 60_000), {
          status: 200,
          headers: { "Content-Type": FEED_TYPE },
        })
      default:
        throw new TypeError("fetch failed", { cause: new Error("something unexpected") })
    }
  })
}

/** Turns a case into a call of the relay: the request for the link the case names, with the caller's sign-in. */
async function callRelay(matrixCase: MatrixCase, host: StandInHost): Promise<Response> {
  const onList = matrixCase.conditions["Link on the relay's list"] === "Yes"
  const link = onList ? LISTED : NOT_LISTED
  const request = relayRequest(`?url=${encodeURIComponent(link)}`, {
    headers: {
      Cookie: "session=caller",
      Authorization: "Bearer caller-secret",
      "User-Agent": "caller-agent",
    },
  })
  const pending = relay(request, { fetch: host.fetch })
  await vi.advanceTimersByTimeAsync(16_000)
  return pending
}

describe("the decision matrix, rules R11 to R13", () => {
  beforeEach(() => {
    vi.useFakeTimers()
  })
  afterEach(() => {
    vi.useRealTimers()
  })

  it("holds the matrix's 56 relay cases, each once", () => {
    expect(CASES).toHaveLength(112)
    expect(RELAY_CASES.map((matrixCase) => matrixCase.id)).toEqual([
      ...Array.from({ length: 28 }, (_, index) => `R11-${index + 1}`),
      ...Array.from({ length: 12 }, (_, index) => `R12-${index + 1}`),
      ...Array.from({ length: 16 }, (_, index) => `R13-${index + 1}`),
    ])
  })

  it.each(RELAY_CASES.map((matrixCase) => [matrixCase.id, matrixCase] as const))(
    "%s gives the matrix's outcome, its exact message and its side effects",
    async (_id, matrixCase) => {
      const answer = matrixCase.conditions["Feed host answer"] ?? ""
      const host = hostFor(answer)

      const response = await callRelay(matrixCase, host)
      const text = await response.text()

      expect(response.headers.get("Cache-Control")).toBe("no-store") // INV-06
      if (matrixCase.rule === "R11") {
        // FR-05, INV-01, INV-10: refused with the exact message, no feed host asked, nothing else changed.
        expect(matrixCase.message).toBe(RELAY_REFUSAL)
        expect(response.status).toBe(403)
        expect(response.headers.get(FAILURE_HEADER)).toBe("not-allowed")
        expect(text).toBe(matrixCase.message)
        expect(host.asked).toEqual([])
      } else if (matrixCase.rule === "R12") {
        // FR-04, INV-04, INV-05, INV-06: the host is asked once with the reader identity and feed formats and
        // nothing from the caller; its outcome, text and kind of text come back, with nothing else it sent.
        expect(READER_IDENTITY).not.toBe("")
        expect(FEED_ACCEPT).not.toBe("")
        expect(host.asked).toHaveLength(1)
        const asked = host.asked[0]
        expect(asked?.url).toBe(LISTED)
        expect(asked?.method).toBe("GET")
        expect(asked?.headers.get("user-agent")).toBe(READER_IDENTITY)
        expect(asked?.headers.get("accept")).toBe(FEED_ACCEPT)
        expect(asked?.headers.get("cookie")).toBeNull()
        expect(asked?.headers.get("authorization")).toBeNull()
        const expected = {
          Feed: { status: 200, body: FEED_TEXT, type: FEED_TYPE },
          Refused: { status: 403, body: "forbidden", type: "text/html" },
          "Not a feed": { status: 200, body: PAGE_TEXT, type: "text/html" },
        }[answer as "Feed" | "Refused" | "Not a feed"]
        expect(response.status).toBe(expected.status)
        expect(text).toBe(expected.body)
        expect(response.headers.get("Content-Type")).toBe(expected.type)
        expect(response.headers.get(FAILURE_HEADER)).toBeNull()
        expect(response.headers.get("Set-Cookie")).toBeNull()
        expect(response.headers.get("X-Host-Detail")).toBeNull()
      } else {
        // R13 (FR-07, FR-08, FR-09, FR-10, INV-03, INV-11): the failure's kind comes back, with no feed text.
        const expected = FAILURE_KINDS[answer]
        expect(expected).toBeDefined()
        expect(response.status).toBe(expected?.status)
        expect(response.headers.get(FAILURE_HEADER)).toBe(expected?.kind)
        expect(text).not.toContain("<rss")
        expect(text).not.toMatch(/a{2,}/)
        expect(host.asked.length).toBeGreaterThanOrEqual(1)
        expect(host.asked.every((asked) => asked.url === LISTED)).toBe(true)
      }
    },
  )
})
