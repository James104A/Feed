import { render } from "@testing-library/react"
import App from "@/App"
import type { Scrolling } from "@/features/feed/FeedPage"
import type { PositionStore } from "@/features/position/storage"
import type { SeenStore } from "@/features/seen/storage"
import type { ViewTrackerDeps } from "@/features/seen/viewTracker"
import type { FixtureFeed } from "@/test/feedFixture"

interface RenderFeedOptions {
  /** The feed the page is served. */
  feed: FixtureFeed
  /** The device clock when Feed opens. */
  now: Date
  positionStore: PositionStore
  seenStore: SeenStore
  /** The fake layout's scrolling (`fakeLayout().scrolling`). */
  scrolling: Scrolling
  visitId: string
  /** The fake view tracking, when the test reports cards on screen. */
  viewing?: ViewTrackerDeps
}

/** Opens Feed online, as a fresh page load does. Returns the render result and the served `fetchFeedFile` mock. */
export function renderFeed({
  feed,
  now,
  positionStore,
  seenStore,
  scrolling,
  visitId,
  viewing,
}: RenderFeedOptions) {
  const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))
  const result = render(
    <App
      fetchFeedFile={fetchFeedFile}
      isOnline={() => true}
      now={() => now}
      positionStore={positionStore}
      scrolling={scrolling}
      seenStore={seenStore}
      viewing={viewing}
      visitId={visitId}
    />,
  )
  return { ...result, fetchFeedFile }
}
