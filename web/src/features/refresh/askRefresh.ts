// Asks Feed's server function to start a refresh. Only the known answers are acted on; anything else,
// such as a page from an address that has no such function, becomes one of the page's own problems.
import type { RefreshState } from "@/refresh/refresh"

export const REFRESH_PATH = "api/refresh"
const ASK_SECONDS = 20

export type AskRefresh = (path: string, init: RequestInit) => Promise<Response>
export type Answer = Exclude<RefreshState, "wrong-method"> | "not-here" | "no-answer"

const ANSWERS: readonly string[] = [
  "started",
  "running",
  "passcode",
  "too-soon",
  "too-many-today",
  "too-many-tries",
  "github-failed",
  "github-refused",
  "not-set-up",
] satisfies Answer[]

export async function requestRefresh(ask: AskRefresh, passcode: string | null): Promise<Answer> {
  try {
    const response = await ask(REFRESH_PATH, {
      method: "POST",
      headers: passcode === null ? {} : { Authorization: `Bearer ${passcode}` },
      signal: AbortSignal.timeout(ASK_SECONDS * 1000),
    })
    if (response.status === 404 || response.status === 405) return "not-here"
    const { state } = (await response.json()) as { state?: unknown }
    return typeof state === "string" && ANSWERS.includes(state) ? (state as Answer) : "no-answer"
  } catch {
    return "no-answer"
  }
}
