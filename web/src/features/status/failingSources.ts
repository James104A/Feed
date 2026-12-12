export interface FailingSource {
  id: string
  error: string
}

/** The sources worth listing: entries of `status.sources_failing` with a text id and a text error. */
export function failingSources(list: unknown[]): FailingSource[] {
  const sources: FailingSource[] = []
  for (const entry of list) {
    if (typeof entry !== "object" || entry === null) continue
    const { id, error } = entry as Record<string, unknown>
    if (typeof id === "string" && typeof error === "string") sources.push({ id, error })
  }
  return sources
}
