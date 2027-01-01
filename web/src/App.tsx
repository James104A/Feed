import { FeedPage, type Scrolling } from "@/features/feed/FeedPage"
import type { FetchFeedFile } from "@/features/feed/feed"
import { createFeedStore, type FeedStore } from "@/features/offline/storage"
import { createPositionStore, type PositionStore } from "@/features/position/storage"
import { createExpandedStore, type ExpandedStore } from "@/features/reddit/storage"
import type { AskRefresh } from "@/features/refresh/askRefresh"
import { createPasscodeStore, type PasscodeStore } from "@/features/refresh/storage"
import { createSeenStore, type SeenStore } from "@/features/seen/storage"
import type { ViewTrackerDeps } from "@/features/seen/viewTracker"
import { createTopicStore, type TopicStore } from "@/features/topics/storage"
import { createVisitStore, type VisitStore } from "@/features/visits/storage"
import { VisitStats } from "@/features/visits/VisitStats"
import { browserStorage } from "@/lib/storage"

interface AppProps {
  fetchFeedFile?: FetchFeedFile
  now?: () => Date
  isOnline?: () => boolean
  store?: FeedStore
  seenStore?: SeenStore
  topicStore?: TopicStore
  visitId?: string
  viewing?: ViewTrackerDeps
  positionStore?: PositionStore
  scrolling?: Scrolling
  visitStore?: VisitStore
  expandedStore?: ExpandedStore
  askRefresh?: AskRefresh
  passcodeStore?: PasscodeStore
}

const defaultFetchFeedFile: FetchFeedFile = (path, init) => fetch(path, init)
const defaultAskRefresh: AskRefresh = (path, init) => fetch(path, init)
const defaultNow = () => new Date()
const defaultIsOnline = () => navigator.onLine

const storage = browserStorage()
const defaultStore = createFeedStore(storage)
const defaultSeenStore = createSeenStore(storage)
const defaultTopicStore = createTopicStore(storage)
const defaultPositionStore = createPositionStore(storage)
const defaultVisitStore = createVisitStore(storage)
const defaultExpandedStore = createExpandedStore(storage)
const defaultPasscodeStore = createPasscodeStore(storage)

const defaultScrolling: Scrolling = {
  scrollY: () => window.scrollY,
  scrollTo: (top) => window.scrollTo(0, top),
}

// One visit is one page load: the id is made once here, so React's second mount in development is
// the same visit.
const defaultVisitId = `${Date.now().toString(36)}-${Math.random().toString(36).slice(2)}`

const defaultViewing: ViewTrackerDeps = {
  IntersectionObserver: globalThis.IntersectionObserver,
  schedule: (run, ms) => {
    const timer = window.setTimeout(run, ms)
    return () => window.clearTimeout(timer)
  },
}

export default function App({
  fetchFeedFile = defaultFetchFeedFile,
  now = defaultNow,
  isOnline = defaultIsOnline,
  store = defaultStore,
  seenStore = defaultSeenStore,
  topicStore = defaultTopicStore,
  visitId = defaultVisitId,
  viewing = defaultViewing,
  positionStore = defaultPositionStore,
  scrolling = defaultScrolling,
  visitStore = defaultVisitStore,
  expandedStore = defaultExpandedStore,
  askRefresh = defaultAskRefresh,
  passcodeStore = defaultPasscodeStore,
}: AppProps) {
  return (
    <main className="mx-auto min-h-dvh max-w-xl px-4 py-6">
      <h1 className="text-2xl font-semibold tracking-tight">Feed</h1>
      <FeedPage
        fetchFeedFile={fetchFeedFile}
        now={now}
        isOnline={isOnline}
        store={store}
        seenStore={seenStore}
        topicStore={topicStore}
        visitId={visitId}
        viewing={viewing}
        positionStore={positionStore}
        scrolling={scrolling}
        expandedStore={expandedStore}
        askRefresh={askRefresh}
        passcodeStore={passcodeStore}
      />
      <VisitStats visitStore={visitStore} now={now} />
    </main>
  )
}
