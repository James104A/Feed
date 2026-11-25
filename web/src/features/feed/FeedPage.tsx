import { useEffect, useState } from "react"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { openFeed } from "@/features/offline/openFeed"
import type { FeedStore } from "@/features/offline/storage"
import type { Feed, FetchFeedFile } from "./feed"
import { FeedCard } from "./FeedCard"
import { FeedEnd } from "./FeedEnd"
import { formatClock } from "./format"
import { StatusLine } from "./StatusLine"

interface FeedPageProps {
  fetchFeedFile: FetchFeedFile
  now: () => Date
  isOnline: () => boolean
  store: FeedStore
}

type LoadState =
  | { phase: "loading" }
  | { phase: "failed" }
  | { phase: "offline-empty" }
  | { phase: "loaded"; feed: Feed; saved: boolean }

function nextRefreshText(feed: Feed): string | null {
  return feed.next_refresh_at === null ? null : `Next refresh ~${formatClock(new Date(feed.next_refresh_at))}`
}

export function FeedPage({ fetchFeedFile, now, isOnline, store }: FeedPageProps) {
  const [state, setState] = useState<LoadState>({ phase: "loading" })

  useEffect(() => {
    let cancelled = false
    void openFeed({ fetchFeedFile, store, isOnline, now }).then((result) => {
      if (cancelled) return
      if (result.kind === "failed") setState({ phase: "failed" })
      else if (result.kind === "offline-empty") setState({ phase: "offline-empty" })
      else setState({ phase: "loaded", feed: result.feed, saved: result.kind === "saved" })
    })
    return () => {
      cancelled = true
    }
  }, [fetchFeedFile, store, isOnline, now])

  if (state.phase === "loading") {
    return <p className="text-muted-foreground mt-4">Loading your feed…</p>
  }

  if (state.phase === "failed") {
    return (
      <Alert variant="destructive" className="mt-4">
        <AlertDescription>Couldn't load your feed. Pull down or reopen Feed to try again.</AlertDescription>
      </Alert>
    )
  }

  if (state.phase === "offline-empty") {
    return (
      <Alert className="mt-4">
        <AlertDescription>
          You're offline and Feed hasn't been saved yet. Connect once to save it.
        </AlertDescription>
      </Alert>
    )
  }

  const { feed } = state
  const nextRefresh = nextRefreshText(feed)
  const savedNote = state.saved ? (
    <p role="status" className="text-muted-foreground mt-1 text-sm">
      Showing saved copy
    </p>
  ) : null

  if (feed.items.length === 0) {
    return (
      <>
        <StatusLine feed={feed} />
        {savedNote}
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
      {savedNote}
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
