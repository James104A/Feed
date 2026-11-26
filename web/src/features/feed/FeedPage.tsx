import { useEffect, useRef, useState } from "react"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Separator } from "@/components/ui/separator"
import { openFeed } from "@/features/offline/openFeed"
import type { FeedStore } from "@/features/offline/storage"
import { orderFeed, type OrderedFeed } from "@/features/seen/order"
import type { SeenStore } from "@/features/seen/storage"
import { createViewTracker, type ViewTrackerDeps } from "@/features/seen/viewTracker"
import { cn } from "@/lib/utils"
import type { Feed, FeedItem, FetchFeedFile } from "./feed"
import { FeedCard } from "./FeedCard"
import { FeedEnd } from "./FeedEnd"
import { formatClock } from "./format"
import { StatusLine } from "./StatusLine"

interface FeedPageProps {
  fetchFeedFile: FetchFeedFile
  now: () => Date
  isOnline: () => boolean
  store: FeedStore
  seenStore: SeenStore
  visitId: string
  viewing: ViewTrackerDeps
}

type LoadState =
  | { phase: "loading" }
  | { phase: "failed" }
  | { phase: "offline-empty" }
  | { phase: "loaded"; feed: Feed; saved: boolean; ordered: OrderedFeed }

/** FR-04: a return checks for a newer feed only when the last load is more than 10 minutes old. */
const RECHECK_AFTER_MS = 10 * 60_000

function nextRefreshText(feed: Feed): string | null {
  return feed.next_refresh_at === null ? null : `Next refresh ~${formatClock(new Date(feed.next_refresh_at))}`
}

export function FeedPage({
  fetchFeedFile,
  now,
  isOnline,
  store,
  seenStore,
  visitId,
  viewing,
}: FeedPageProps) {
  const [state, setState] = useState<LoadState>({ phase: "loading" })
  const cardElements = useRef(new Map<string, HTMLElement>())

  useEffect(() => {
    let cancelled = false
    let lastLoad = now().getTime()
    let checking = false

    // FR-03: each time a feed is shown the order is worked out once and kept, so a card that
    // becomes seen while the reader scrolls does not move.
    function loaded(feed: Feed, saved: boolean): LoadState {
      // The saved copy shown offline changes nothing on the phone (SLICE-003 R2), so it does not
      // begin a visit; it is shown in feed order, nothing sunk and nothing marked new.
      const snapshot = saved
        ? { seenIds: new Set<string>(), firstShownAt: new Map<string, Date>(), previousVisitAt: null }
        : seenStore.beginVisit(
            visitId,
            feed.items.map((item) => item.id),
            now(),
          )
      return { phase: "loaded", feed, saved, ordered: orderFeed(feed.items, snapshot) }
    }

    void openFeed({ fetchFeedFile, store, isOnline, now }).then((result) => {
      if (cancelled) return
      if (result.kind === "failed") setState({ phase: "failed" })
      else if (result.kind === "offline-empty") setState({ phase: "offline-empty" })
      else setState(loaded(result.feed, result.kind === "saved"))
    })

    // FR-04: coming back to the front after more than 10 minutes checks for a newer feed. A check
    // that fails, or a return while offline, leaves the page as it is.
    function onVisibilityChange() {
      if (document.visibilityState !== "visible" || checking) return
      const returnedAt = now().getTime()
      if (returnedAt - lastLoad <= RECHECK_AFTER_MS || !isOnline()) return
      checking = true
      lastLoad = returnedAt
      void openFeed({ fetchFeedFile, store, isOnline, now }).then((result) => {
        checking = false
        if (!cancelled && result.kind === "fresh") {
          setState(loaded(result.feed, false))
        }
      })
    }
    document.addEventListener("visibilitychange", onVisibilityChange)

    return () => {
      cancelled = true
      document.removeEventListener("visibilitychange", onVisibilityChange)
    }
  }, [fetchFeedFile, store, isOnline, now, seenStore, visitId])

  // FR-01: an unseen card that stays half on screen for a second is remembered as seen. The
  // tracker lives as long as the feed it watches and is disconnected when the page goes away.
  const ordered = state.phase === "loaded" ? state.ordered : null
  useEffect(() => {
    if (ordered === null) return
    const tracker = createViewTracker(viewing)
    for (const { item } of ordered.unseen) {
      const element = cardElements.current.get(item.id)
      if (element !== undefined) tracker.watch(element, item.id, (id) => seenStore.markSeen(id, now()))
    }
    return () => tracker.disconnect()
  }, [ordered, viewing, seenStore, now])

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

  function row(item: FeedItem, seen: boolean, isNew: boolean) {
    return (
      <li
        key={item.id}
        data-item-id={item.id}
        data-seen={seen ? "true" : undefined}
        className={cn("min-w-0", seen && "opacity-60")}
      >
        <FeedCard
          item={item}
          topicLabel={topicLabels.get(item.topic) ?? item.topic}
          now={reference}
          isNew={isNew}
          onOpen={(id) => seenStore.markSeen(id, now(), { opened: true })}
          cardRef={(element) => {
            if (element === null) cardElements.current.delete(item.id)
            else cardElements.current.set(item.id, element)
          }}
        />
      </li>
    )
  }

  return (
    <>
      <StatusLine feed={feed} />
      {savedNote}
      <ul className="mt-4 flex min-w-0 flex-col gap-3">
        {state.ordered.unseen.map(({ item, isNew }) => row(item, false, isNew))}
        {state.ordered.seen.length === 0 ? null : (
          <li data-seen-divider className="text-muted-foreground flex items-center gap-3 text-xs">
            <Separator className="flex-1" />
            <span>{`Seen · ${state.ordered.seen.length}`}</span>
            <Separator className="flex-1" />
          </li>
        )}
        {state.ordered.seen.map((item) => row(item, true, false))}
      </ul>
      <FeedEnd nextRefresh={nextRefresh} />
    </>
  )
}
