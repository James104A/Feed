import { FeedPage } from "@/features/feed/FeedPage"
import type { FetchFeedFile } from "@/features/feed/feed"

interface AppProps {
  fetchFeedFile?: FetchFeedFile
  now?: () => Date
}

const defaultFetchFeedFile: FetchFeedFile = (path, init) => fetch(path, init)
const defaultNow = () => new Date()

export default function App({ fetchFeedFile = defaultFetchFeedFile, now = defaultNow }: AppProps) {
  return (
    <main className="mx-auto min-h-dvh max-w-xl px-4 py-6">
      <h1 className="text-2xl font-semibold tracking-tight">Feed</h1>
      <FeedPage fetchFeedFile={fetchFeedFile} now={now} />
    </main>
  )
}
