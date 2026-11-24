import { useEffect, useState } from "react"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { loadFeed, type Feed, type FetchFeedFile } from "./feed"
import { FeedCard } from "./FeedCard"
import { FeedEnd } from "./FeedEnd"
import { formatClock } from "./format"
import { StatusLine } from "./StatusLine"

interface FeedPageProps {
  fetchFeedFile: FetchFeedFile
  now: () => Date
}

type LoadState = { phase: "loading" } | { phase: "failed" } | { phase: "loaded"; feed: Feed }

function nextRefreshText(feed: Feed): string | null {
  return feed.next_refresh_at === null ? null : `Next refresh ~${formatClock(new Date(feed.next_refresh_at))}`
}

export function FeedPage({ fetchFeedFile, now }: FeedPageProps) {
  const [state, setState] = useState<LoadState>({ phase: "loading" })

  useEffect(() => {
    let cancelled = false
    void loadFeed(fetchFeedFile).then((feed) => {
      if (!cancelled) setState(feed === null ? { phase: "failed" } : { phase: "loaded", feed })
    })
    return () => {
      cancelled = true
    }
  }, [fetchFeedFile])

  if (state.phase === "loading") {
    return <p className="text-muted-foreground mt-4">Loading your feed…</p>
  }

  if (state.phase === "failed") {
    return (
      <Alert variant="destructive" className="mt-4">
        <AlertDescription>
          Couldn't load your feed. Pull down or reopen Feed to try again.
        </AlertDescription>
      </Alert>
    )
  }

  const { feed } = state
  const nextRefresh = nextRefreshText(feed)

  if (feed.items.length === 0) {
    return (
      <>
        <StatusLine feed={feed} />
        <div className="text-muted-foreground mt-4">
          <p>Nothing new worth your time right now</p>
          {nextRefresh === null ? null : <p>{nextRefresh}</p>}
        </div>
      </>
    )
  }

  const topicLabels = new Map(feed.topics.map((topic) => [topic.id, topic.label]))
  const reference = now()

  return (
    <>
      <StatusLine feed={feed} />
      <ul className="mt-4 flex min-w-0 flex-col gap-3">
        {feed.items.map((item) => (
          <li key={item.id} className="min-w-0">
            <FeedCard item={item} topicLabel={topicLabels.get(item.topic) ?? item.topic} now={reference} />
          </li>
        ))}
      </ul>
      <FeedEnd nextRefresh={nextRefresh} />
    </>
  )
}
