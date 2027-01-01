import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react"
import { Alert, AlertDescription } from "@/components/ui/alert"
import { Separator } from "@/components/ui/separator"
import { openFeed } from "@/features/offline/openFeed"
import type { FeedStore } from "@/features/offline/storage"
import { findRow, pickAnchor, restoreTarget, type Row } from "@/features/position/anchor"
import type { PositionStore } from "@/features/position/storage"
import type { ExpandedStore } from "@/features/reddit/storage"
import type { AskRefresh } from "@/features/refresh/askRefresh"
import { RefreshNow } from "@/features/refresh/RefreshNow"
import type { PasscodeStore } from "@/features/refresh/storage"
import { orderFeed, type OrderedFeed } from "@/features/seen/order"
import type { SeenStore } from "@/features/seen/storage"
import { createViewTracker, type ViewTrackerDeps } from "@/features/seen/viewTracker"
import { chooseTopic, narrowFeed, topicChips } from "@/features/topics/chips"
import type { TopicStore } from "@/features/topics/storage"
import { TopicChips } from "@/features/topics/TopicChips"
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
  topicStore: TopicStore
  visitId: string
  viewing: ViewTrackerDeps
  positionStore: PositionStore
  scrolling: Scrolling
  expandedStore: ExpandedStore
  askRefresh: AskRefresh
  passcodeStore: PasscodeStore
}

/** The page's scroll position, read and set through here so tests can supply their own (ADR-0006). */
export interface Scrolling {
  scrollY: () => number
  scrollTo: (top: number) => void
}

type LoadState =
  | { phase: "loading" }
  | { phase: "failed" }
  | { phase: "offline-empty" }
  | { phase: "loaded"; feed: Feed; saved: boolean; ordered: OrderedFeed; chosen: string | null }

/** FR-04: a return checks for a newer feed only when the last load is more than 10 minutes old. */
const RECHECK_AFTER_MS = 10 * 60_000

function nextRefreshText(feed: Feed): string | null {
  return feed.next_refresh_at === null ? null : `Next refresh ~${formatClock(new Date(feed.next_refresh_at))}`
}

/** The card rows of the list in page order, measured in pixels from the top of the screen. */
function measureRows(list: HTMLElement): Row[] {
  return Array.from(list.querySelectorAll<HTMLElement>("li[data-item-id]")).map((element) => {
    const { top, bottom } = element.getBoundingClientRect()
    return { id: element.dataset.itemId ?? "", top, bottom }
  })
}

export function FeedPage({
  fetchFeedFile,
  now,
  isOnline,
  store,
  seenStore,
  topicStore,
  visitId,
  viewing,
  positionStore,
  scrolling,
  expandedStore,
  askRefresh,
  passcodeStore,
}: FeedPageProps) {
  const [state, setState] = useState<LoadState>({ phase: "loading" })
  // FR-05: the text posts expanded within the last 72 hours, read once when the page opens. A tap adds
  // to it, so a card that is mounted again after a topic change stays open.
  const [expandedIds, setExpandedIds] = useState<ReadonlySet<string>>(() => expandedStore.remembered(now()))
  const cardElements = useRef(new Map<string, HTMLElement>())
  // The topic chosen now, so a newer feed can keep it while it still has items (INV-02).
  const chosenTopic = useRef<string | null>(null)
  const listElement = useRef<HTMLUListElement>(null)
  const positionRestored = useRef(false)

  // FR-03: each time a feed is shown the order is worked out once and kept, so a card that
  // becomes seen while the reader scrolls does not move.
  // FR-04, FR-05: the chosen topic is the remembered one (or, on a newer feed, the one chosen now)
  // while it still has items, otherwise "All". Falling back stores nothing; only a tap writes.
  const loaded = useCallback(
    (feed: Feed, saved: boolean, wanted: string | null): LoadState => {
      // The saved copy shown offline changes nothing on the phone (SLICE-003 R2), so it does not
      // begin a visit; it is shown in feed order, nothing sunk and nothing marked new.
      const snapshot = saved
        ? { seenIds: new Set<string>(), firstShownAt: new Map<string, Date>(), previousVisitAt: null }
        : seenStore.beginVisit(
            visitId,
            feed.items.map((item) => item.id),
            now(),
          )
      // FR-05: a fresh open removes the expanded-post records that are 72 hours old or more.
      if (!saved) expandedStore.forgetOld(now())
      const chosen = chooseTopic(wanted, topicChips(feed))
      chosenTopic.current = chosen
      return { phase: "loaded", feed, saved, ordered: orderFeed(feed.items, snapshot), chosen }
    },
    [seenStore, visitId, now, expandedStore],
  )

  useEffect(() => {
    let cancelled = false
    let lastLoad = now().getTime()
    let checking = false

    void openFeed({ fetchFeedFile, store, isOnline, now }).then((result) => {
      if (cancelled) return
      if (result.kind === "failed") setState({ phase: "failed" })
      else if (result.kind === "offline-empty") setState({ phase: "offline-empty" })
      else {
        const saved = result.kind === "saved"
        const next = loaded(result.feed, saved, topicStore.remembered(now()))
        // A fresh feed opened on a remembered topic renews it (ADR-0003's 72 hours); the saved copy
        // changes nothing on the phone.
        if (next.phase === "loaded" && !saved && next.chosen !== null) topicStore.remember(next.chosen, now())
        setState(next)
      }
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
          setState(loaded(result.feed, false, chosenTopic.current))
        }
      })
    }
    document.addEventListener("visibilitychange", onVisibilityChange)

    return () => {
      cancelled = true
      document.removeEventListener("visibilitychange", onVisibilityChange)
    }
  }, [fetchFeedFile, store, isOnline, now, topicStore, loaded])

  // FR-01: an unseen card that stays half on screen for a second is remembered as seen. The
  // tracker lives as long as the feed it watches and is disconnected when the page goes away.
  // FR-02: only the chosen topic's cards are shown, so only those are watched.
  const shown = useMemo(
    () => (state.phase === "loaded" ? narrowFeed(state.ordered, state.chosen) : null),
    [state],
  )
  useEffect(() => {
    if (shown === null) return
    const tracker = createViewTracker(viewing)
    for (const { item } of shown.unseen) {
      const element = cardElements.current.get(item.id)
      if (element !== undefined) tracker.watch(element, item.id, (id) => seenStore.markSeen(id, now()))
    }
    return () => tracker.disconnect()
  }, [shown, viewing, seenStore, now])

  // FR-02, FR-03, FR-04, INV-02: the first time a feed is shown in this page load, before the browser
  // paints it, Feed scrolls to the item the reader was at. A later return check does not restore
  // again: the page was not reloaded, so the reader is still where they were. With no memory, an old
  // one, or an item that has left the feed, the page stays at the top.
  const showing = state.phase === "loaded"
  useLayoutEffect(() => {
    if (!showing || positionRestored.current) return
    positionRestored.current = true
    const list = listElement.current
    if (list === null) return
    const anchor = positionStore.recall(now())
    if (anchor === null) return
    const row = findRow(measureRows(list), anchor.itemId)
    if (row === undefined) return
    const current = scrolling.scrollY()
    const target = restoreTarget(current, row.top, anchor.offset)
    if (target !== current) scrolling.scrollTo(target)
  }, [showing, positionStore, scrolling, now])

  // FR-01: when Feed is hidden or closed, the item at the top of the screen and its offset are
  // remembered. With no card on screen nothing is written and the earlier memory stays.
  useEffect(() => {
    if (!showing) return
    function remember() {
      const list = listElement.current
      if (list === null) return
      const anchor = pickAnchor(measureRows(list))
      if (anchor !== null) positionStore.remember(anchor, now())
    }
    function onHidden() {
      if (document.visibilityState === "hidden") remember()
    }
    window.addEventListener("pagehide", remember)
    document.addEventListener("visibilitychange", onHidden)
    return () => {
      window.removeEventListener("pagehide", remember)
      document.removeEventListener("visibilitychange", onHidden)
    }
  }, [showing, positionStore, now])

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

  const { feed, chosen } = state
  const chips = topicChips(feed)
  const nextRefresh = nextRefreshText(feed)
  const savedNote = state.saved ? (
    <p role="status" className="text-muted-foreground mt-1 text-sm">
      Showing saved copy
    </p>
  ) : null

  const refreshNow = state.saved ? null : (
    <RefreshNow
      feed={feed}
      ask={askRefresh}
      passcodeStore={passcodeStore}
      loadNewest={async () => {
        const result = await openFeed({ fetchFeedFile, store, isOnline, now })
        return result.kind === "fresh" ? result.feed : null
      }}
      onShow={(newest) => setState(loaded(newest, false, chosenTopic.current))}
      scrollY={scrolling.scrollY}
      scrollToTop={() => scrolling.scrollTo(0)}
      now={now}
    />
  )

  if (feed.items.length === 0) {
    return (
      <>
        <StatusLine feed={feed} now={now} />
        {refreshNow}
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
  const narrowed = narrowFeed(state.ordered, chosen)

  // FR-02, FR-03, FR-04: a tap chooses a topic, or "All", and is remembered on this phone.
  function choose(topicId: string | null) {
    chosenTopic.current = topicId
    topicStore.remember(topicId, now())
    setState((current) => (current.phase === "loaded" ? { ...current, chosen: topicId } : current))
  }

  function row(item: FeedItem, seen: boolean, isNew: boolean) {
    return (
      <li
        key={item.id}
        data-item-id={item.id}
        data-seen={seen ? "true" : undefined}
        className={cn("min-w-0", seen && "feed-seen")}
      >
        <FeedCard
          item={item}
          topicLabel={topicLabels.get(item.topic) ?? item.topic}
          now={reference}
          isNew={isNew}
          onOpen={(id) => seenStore.markSeen(id, now(), { opened: true })}
          expanded={expandedIds.has(item.id)}
          onExpand={(id) => {
            expandedStore.remember(id, now())
            setExpandedIds((current) => new Set(current).add(id))
          }}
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
      <StatusLine feed={feed} now={now} />
      {refreshNow}
      {savedNote}
      <div className="mt-4">
        <TopicChips chips={chips} chosen={chosen} onChoose={choose} />
      </div>
      <ul ref={listElement} className="mt-4 flex min-w-0 flex-col gap-3">
        {narrowed.unseen.map(({ item, isNew }) => row(item, false, isNew))}
        {narrowed.seen.length === 0 ? null : (
          <li data-seen-divider className="text-muted-foreground flex items-center gap-3 text-xs">
            <Separator className="flex-1" />
            <span>{`Seen · ${narrowed.seen.length}`}</span>
            <Separator className="flex-1" />
          </li>
        )}
        {narrowed.seen.map((item) => row(item, true, false))}
      </ul>
      <FeedEnd nextRefresh={nextRefresh} />
    </>
  )
}
