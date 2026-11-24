import type { Feed } from "./feed"
import { formatClock } from "./format"

/** "Updated 2:04pm · 42 items · 27 sources", plus " · 2 failing" when any source failed. */
export function StatusLine({ feed }: { feed: Feed }) {
  const { item_count, source_count, sources_failing } = feed.status
  const failing = sources_failing.length > 0 ? ` · ${sources_failing.length} failing` : ""
  return (
    <p className="text-muted-foreground mt-2 text-sm">
      {`Updated ${formatClock(new Date(feed.generated_at))} · ${item_count} items · ${source_count} sources${failing}`}
    </p>
  )
}
