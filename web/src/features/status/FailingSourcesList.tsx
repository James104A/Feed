import type { FailingSource } from "./failingSources"

/** The sources that failed on the last build, each with its feeds.yaml id and last error, as plain text. */
export function FailingSourcesList({ id, sources }: { id: string; sources: FailingSource[] }) {
  return (
    <ul id={id} className="text-muted-foreground mt-1 space-y-1 text-sm">
      {sources.map((source) => (
        <li key={source.id} className="flex flex-wrap gap-x-2">
          <span className="font-medium">{source.id}</span>
          <span>{source.error}</span>
        </li>
      ))}
    </ul>
  )
}
