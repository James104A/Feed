// @vitest-environment node
import { beforeAll, describe, expect, it, vi } from "vitest"
import { hashPasscode, makePasscode, passcodeMatches, readPasscode } from "./passcode"
import {
  MAX_REFRESHES_PER_DAY,
  MAX_WRONG_TRIES_PER_MINUTE,
  refresh,
  type RefreshDeps,
  type RefreshSettings,
} from "./refresh"

const PASSCODE = makePasscode()
const TOKEN = "stand-in-token"
// Each test has its own day, so one test's wrong tries never count in another.
let now = Date.parse("2027-01-01T12:00:00Z")
let settings: RefreshSettings

beforeAll(async () => {
  settings = { passcodeHash: await hashPasscode(PASSCODE), githubToken: TOKEN }
})
beforeEach(() => {
  now += 86_400_000
})

const run = (minutesAgo: number, status = "completed") => ({
  status,
  created_at: new Date(now - minutesAgo * 60_000).toISOString(),
})

interface Stand {
  latest?: unknown[]
  byHand?: unknown[]
  total?: unknown
  status?: number
}

/** GitHub's part: answers the two lists of runs and records what it was sent. */
function gitHub({ latest = [], byHand = [], total = byHand.length, status = 200 }: Stand = {}) {
  const fetch = vi.fn<RefreshDeps["fetch"]>(async (input, init) => {
    if (init?.method === "POST") return new Response(null, { status: 204 })
    const hand = String(input).includes("event=workflow_dispatch")
    return Response.json({ total_count: total, workflow_runs: hand ? byHand : latest }, { status })
  })
  const started = () => fetch.mock.calls.filter(([, init]) => init?.method === "POST")
  return { fetch, started }
}

async function ask(
  host: { fetch: RefreshDeps["fetch"] },
  passcode: string | null = PASSCODE,
  using = settings,
) {
  const headers: HeadersInit = passcode === null ? {} : { Authorization: `Bearer ${passcode}` }
  const request = new Request("https://feed.example.com/api/refresh", { method: "POST", headers })
  const answer = await refresh(request, using, { fetch: host.fetch, now: () => now })
  const text = await answer.text()
  expect(text).not.toContain(TOKEN)
  return { status: answer.status, state: (JSON.parse(text) as { state: string }).state }
}

describe("the passcode", () => {
  it("is read however it is typed, and only the right one matches", async () => {
    const hash = await hashPasscode("01234-56789-abcde-fghjk-mnpqr")
    expect(await passcodeMatches(" OI234 56789 ABCDE\u2014FGHJK-MNPQR ", hash)).toBe(true)
    expect(await passcodeMatches("01234-56789-abcde-fghjk-mnpqs", hash)).toBe(false)
    expect(await passcodeMatches("01234-56789-abcde-fghjk-mnpqr", "not a hash")).toBe(false)
  })

  it("is 25 random characters and nothing longer is read", () => {
    expect(PASSCODE).toMatch(/^([0-9a-z]{5}-){4}[0-9a-z]{5}$/)
    expect(makePasscode()).not.toBe(PASSCODE)
    expect(readPasscode("a".repeat(100_000))).toBeNull()
    expect(readPasscode("")).toBeNull()
  })
})

describe("/api/refresh", () => {
  it("starts the refresh workflow on main for the right passcode", async () => {
    const host = gitHub({ latest: [run(90)], byHand: [run(90)] })
    expect(await ask(host)).toEqual({ status: 202, state: "started" })
    const [[address, init] = []] = host.started()
    expect(address).toBe(
      "https://api.github.com/repos/James104A/Feed/actions/workflows/refresh.yml/dispatches",
    )
    expect(init?.body).toBe('{"ref":"main"}')
    expect(new Headers(init?.headers).get("Authorization")).toBe(`Bearer ${TOKEN}`)
  })

  it("asks GitHub nothing without the right passcode", async () => {
    const host = gitHub()
    for (const passcode of [null, makePasscode(), "x".repeat(5000)]) {
      expect(await ask(host, passcode)).toEqual({ status: 401, state: "passcode" })
    }
    expect(host.fetch).not.toHaveBeenCalled()
  })

  it("is not set up until both stored values are there and readable", async () => {
    const host = gitHub()
    const notSetUp = { status: 503, state: "not-set-up" }
    expect(await ask(host, PASSCODE, { ...settings, passcodeHash: undefined })).toEqual(notSetUp)
    expect(await ask(host, PASSCODE, { ...settings, passcodeHash: PASSCODE })).toEqual(notSetUp)
    expect(await ask(host, PASSCODE, { ...settings, githubToken: "" })).toEqual(notSetUp)
    expect(host.fetch).not.toHaveBeenCalled()
  })

  it("refuses any method but POST, so opening its address starts nothing", async () => {
    const host = gitHub()
    const request = new Request("https://feed.example.com/api/refresh", {
      headers: { Authorization: `Bearer ${PASSCODE}` },
    })
    expect((await refresh(request, settings, { fetch: host.fetch, now: () => now })).status).toBe(405)
    expect(host.fetch).not.toHaveBeenCalled()
  })

  it("stops listening after too many wrong passcodes, for a minute", async () => {
    const host = gitHub()
    for (let tries = 0; tries < MAX_WRONG_TRIES_PER_MINUTE; tries++) await ask(host, "wrong")
    expect(await ask(host)).toEqual({ status: 429, state: "too-many-tries" })
    now += 60_000
    expect((await ask(host)).state).toBe("started")
  })

  it("joins a refresh that is under way, but not one that is stuck", async () => {
    const underWay = gitHub({ latest: [run(2, "in_progress")] })
    expect(await ask(underWay)).toEqual({ status: 202, state: "running" })
    expect(underWay.started()).toEqual([])
    expect((await ask(gitHub({ latest: [run(61, "in_progress")] }))).state).toBe("started")
  })

  it("leaves 5 minutes between refreshes by hand and allows a limited number a day", async () => {
    const soon = gitHub({ byHand: [run(4)] })
    expect(await ask(soon)).toEqual({ status: 429, state: "too-soon" })
    const many = gitHub({ byHand: [run(6)], total: MAX_REFRESHES_PER_DAY })
    expect(await ask(many)).toEqual({ status: 429, state: "too-many-today" })
    expect([...soon.started(), ...many.started()]).toEqual([])
    expect((await ask(gitHub({ byHand: [run(6)], total: MAX_REFRESHES_PER_DAY - 1 }))).state).toBe("started")
  })

  it("says when GitHub refuses the token, fails, or answers something unreadable, and starts nothing", async () => {
    const cases: [Stand, string][] = [
      [{ status: 401 }, "github-refused"],
      [{ status: 403 }, "github-refused"],
      [{ status: 500 }, "github-failed"],
      [{ total: "many" }, "github-failed"],
      [{ latest: [{ status: "completed" }] }, "github-failed"],
    ]
    for (const [stand, state] of cases) {
      const host = gitHub(stand)
      expect(await ask(host)).toEqual({ status: 502, state })
      expect(host.started()).toEqual([])
    }
    const unreachable = vi.fn(() => Promise.reject(new TypeError("fetch failed")))
    expect((await ask({ fetch: unreachable })).state).toBe("github-failed")
  })
})
