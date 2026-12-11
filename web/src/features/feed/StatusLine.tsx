import { useId } from "react"
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible"
import { failingSources } from "@/features/status/failingSources"
import { FailingSourcesList } from "@/features/status/FailingSourcesList"
import { StaleBanner } from "@/features/status/StaleBanner"
import type { Feed } from "./feed"
import { formatClock } from "./format"

const LINE_CLASS = "text-muted-foreground mt-2 text-sm"
const MAX_NOTE_CHARS = 200

/**
 * The stale banner, then "Updated 2:04pm · 42 items · 27 sources", plus " · 2 failing" when any source
 * failed, and last the refresh's `config_note` (at most 200 characters, as text) when it has one. With
 * failing sources the whole line is a button that opens the list of them.
 */
export function StatusLine({ feed, now }: { feed: Feed; now: () => Date }) {
  const listId = useId()
  const { item_count, source_count, sources_failing, config_note } = feed.status
  const failing = sources_failing.length > 0 ? ` · ${sources_failing.length} failing` : ""
  const fallback = config_note ? ` · ${config_note.slice(0, MAX_NOTE_CHARS)}` : ""
  const text = `Updated ${formatClock(new Date(feed.generated_at))} · ${item_count} items · ${source_count} sources${failing}${fallback}`
  const listed = failingSources(sources_failing)

  return (
    <>
      <StaleBanner generatedAt={feed.generated_at} now={now()} />
      {listed.length === 0 ? (
        <p className={LINE_CLASS}>{text}</p>
      ) : (
        <Collapsible>
          <p className={LINE_CLASS}>
            <CollapsibleTrigger
              type="button"
              className="cursor-pointer text-left underline decoration-dotted underline-offset-4"
            >
              {text}
            </CollapsibleTrigger>
          </p>
          <CollapsibleContent>
            <FailingSourcesList id={listId} sources={listed} />
          </CollapsibleContent>
        </Collapsible>
      )}
    </>
  )
}
