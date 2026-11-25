import { FeedPage } from "@/features/feed/FeedPage"
import type { FetchFeedFile } from "@/features/feed/feed"
import { createFeedStore, type FeedStore } from "@/features/offline/storage"

interface AppProps {
  fetchFeedFile?: FetchFeedFile
  now?: () => Date
  isOnline?: () => boolean
  store?: FeedStore
}

const defaultFetchFeedFile: FetchFeedFile = (path, init) => fetch(path, init)
const defaultNow = () => new Date()
const defaultIsOnline = () => navigator.onLine

function browserStorage(): Storage | null {
  try {
    return window.localStorage
  } catch {
    return null
  }
}

const defaultStore = createFeedStore(browserStorage())

export default function App({
  fetchFeedFile = defaultFetchFeedFile,
  now = defaultNow,
  isOnline = defaultIsOnline,
  store = defaultStore,
}: AppProps) {
  return (
    <main className="mx-auto min-h-dvh max-w-xl px-4 py-6">
      <h1 className="text-2xl font-semibold tracking-tight">Feed</h1>
      <FeedPage fetchFeedFile={fetchFeedFile} now={now} isOnline={isOnline} store={store} />
    </main>
  )
}
