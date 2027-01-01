// The server function behind pull down to refresh, served at /api/refresh. It starts the refresh workflow on
// GitHub for a reader who knows the passcode (ADR-0013). Its two stored values are handed in by
// .github/vercel/refresh-handler.cjs and never appear in an answer.
import { isPasscodeHash, passcodeMatches } from "./passcode"

const WORKFLOW = "https://api.github.com/repos/James104A/Feed/actions/workflows/refresh.yml"
const BRANCH = "main"
const GITHUB_SECONDS = 8
const MINUTE_MS = 60_000
const DAY_MS = 24 * 60 * MINUTE_MS
/** A run older than this that has not finished is stuck, and no longer stands for a refresh under way. */
const STUCK_AFTER_MS = 60 * MINUTE_MS
export const MIN_MINUTES_BETWEEN = 5
/** Each refresh is one Vercel publish. The free plan allows 100 a day and the timetable uses up to 36. */
export const MAX_REFRESHES_PER_DAY = 40
export const MAX_WRONG_TRIES_PER_MINUTE = 20

const STATUSES = {
  started: 202,
  running: 202,
  passcode: 401,
  "wrong-method": 405,
  "too-soon": 429,
  "too-many-today": 429,
  "too-many-tries": 429,
  "github-failed": 502,
  "github-refused": 502,
  "not-set-up": 503,
} as const
export type RefreshState = keyof typeof STATUSES

export interface RefreshSettings {
  passcodeHash: string | undefined
  githubToken: string | undefined
}

export interface RefreshDeps {
  fetch: typeof fetch
  now: () => number
}

interface Run {
  status: string
  createdAt: number
}

class GitHubRefused extends Error {}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null
}

async function askGitHub(path: string, token: string, deps: RefreshDeps, body?: object): Promise<Response> {
  const answer = await deps.fetch(`${WORKFLOW}/${path}`, {
    method: body === undefined ? "GET" : "POST",
    headers: {
      Accept: "application/vnd.github+json",
      Authorization: `Bearer ${token}`,
      "User-Agent": "feed-refresh",
      "X-GitHub-Api-Version": "2022-11-28",
    },
    body: body === undefined ? undefined : JSON.stringify(body),
    signal: AbortSignal.timeout(GITHUB_SECONDS * 1000),
  })
  // GitHub answers 404 when the token may not see the workflow.
  if ([401, 403, 404].includes(answer.status)) throw new GitHubRefused()
  if (!answer.ok) throw new Error("GitHub could not answer")
  return answer
}

/** The newest few runs that match `query`, and how many match in all. Throws on an answer it cannot read. */
async function readRuns(query: string, token: string, deps: RefreshDeps) {
  const json: unknown = await (await askGitHub(`runs?${query}`, token, deps)).json()
  if (!isRecord(json) || typeof json.total_count !== "number" || !Array.isArray(json.workflow_runs)) {
    throw new Error("GitHub's list of runs could not be read")
  }
  const runs = json.workflow_runs.map((run: unknown): Run => {
    const createdAt = isRecord(run) ? Date.parse(String(run.created_at)) : NaN
    if (!isRecord(run) || Number.isNaN(createdAt)) throw new Error("A run could not be read")
    return { status: String(run.status), createdAt }
  })
  return { total: json.total_count, runs }
}

async function startRefresh(token: string, deps: RefreshDeps): Promise<RefreshState> {
  const now = deps.now()
  const dayAgo = new Date(now - DAY_MS).toISOString()
  const [latest, byHand] = await Promise.all([
    readRuns("per_page=5", token, deps),
    readRuns(`event=workflow_dispatch&per_page=1&created=${encodeURIComponent(`>=${dayAgo}`)}`, token, deps),
  ])
  if (latest.runs.some((run) => run.status !== "completed" && now - run.createdAt < STUCK_AFTER_MS)) {
    return "running"
  }
  if (byHand.runs.some((run) => now - run.createdAt < MIN_MINUTES_BETWEEN * MINUTE_MS)) return "too-soon"
  if (byHand.total >= MAX_REFRESHES_PER_DAY) return "too-many-today"
  await askGitHub("dispatches", token, deps, { ref: BRANCH })
  return "started"
}

// Wrong tries in the current minute. Each running copy of the function counts its own, which slows a
// guesser down; what keeps them out is the length of the passcode.
let wrongTries = { since: 0, count: 0 }

async function decide(request: Request, settings: RefreshSettings, deps: RefreshDeps): Promise<RefreshState> {
  if (request.method !== "POST") return "wrong-method"
  const { passcodeHash, githubToken } = settings
  if (!passcodeHash || !isPasscodeHash(passcodeHash) || !githubToken) return "not-set-up"
  const typed = /^Bearer (.+)$/.exec(request.headers.get("Authorization") ?? "")?.[1]
  if (typed === undefined) return "passcode"
  const now = deps.now()
  if (now - wrongTries.since >= MINUTE_MS) wrongTries = { since: now, count: 0 }
  if (wrongTries.count >= MAX_WRONG_TRIES_PER_MINUTE) return "too-many-tries"
  if (!(await passcodeMatches(typed, passcodeHash))) {
    wrongTries.count += 1
    return "passcode"
  }
  try {
    return await startRefresh(githubToken, deps)
  } catch (error) {
    return error instanceof GitHubRefused ? "github-refused" : "github-failed"
  }
}

/** Answer one request with `{"state": …}`; always resolves. */
export async function refresh(
  request: Request,
  settings: RefreshSettings,
  deps: RefreshDeps = { fetch: (input, init) => globalThis.fetch(input, init), now: Date.now },
): Promise<Response> {
  const state = await decide(request, settings, deps)
  return Response.json(
    { state },
    {
      status: STATUSES[state],
      headers: { "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff" },
    },
  )
}
