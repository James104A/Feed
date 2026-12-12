import { render, waitFor } from "@testing-library/react"
import App from "@/App"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { createFeedStore } from "./storage"

// Decision matrix of SLICE-003, rules R1 to R3 (FR-02, FR-03, FR-05, INV-02).
// The rows below are the cases of decision_matrix.cases in spec.json, with their case IDs.

const KEY = "feed:v1"
const SAVED_NOTE = "Showing saved copy"
const OFFLINE_EMPTY = "You're offline and Feed hasn't been saved yet. Connect once to save it."

// The device clock is fixed at 9:45am local on 24 Nov 2026; times are built from local
// components so the test passes in any time zone.
const NOW = new Date(2026, 10, 24, 9, 45, 0)
const OLD_SAVED_AT = new Date(2026, 10, 23, 18, 0, 0)

const OLD_TITLE = "Yesterday's saved story"
const NEW_TITLE = "Today's newest story"

const olderFeed: FixtureFeed = makeFeed({
  generated_at: new Date(2026, 10, 23, 18, 0, 0).toISOString(),
  items: [makeItem({ title: OLD_TITLE })],
})
const newestFeed: FixtureFeed = makeFeed({
  generated_at: new Date(2026, 10, 24, 9, 30, 0).toISOString(),
  items: [makeItem({ title: NEW_TITLE })],
})

interface MatrixCase {
  id: string
  rule: "R1" | "R2" | "R3"
  online: boolean
  savedCopyExists: boolean
}

const cases: MatrixCase[] = [
  { id: "R1-1", rule: "R1", online: true, savedCopyExists: true },
  { id: "R1-2", rule: "R1", online: true, savedCopyExists: false },
  { id: "R2-1", rule: "R2", online: false, savedCopyExists: true },
  { id: "R3-1", rule: "R3", online: false, savedCopyExists: false },
]

function cardsIn(container: HTMLElement): HTMLElement[] {
  return Array.from(container.querySelectorAll<HTMLElement>('[data-slot="card"]'))
}

/** The whole feed:v1 object as stored now (SLICE-016/FR-02: opening Feed also records a visit). */
function storedObject(): Record<string, unknown> {
  return JSON.parse(localStorage.getItem(KEY) ?? "{}") as Record<string, unknown>
}

beforeEach(() => {
  localStorage.clear()
})

describe("decision matrix R1 to R3", () => {
  test.each(cases)("$id: $rule", async (c) => {
    const store = createFeedStore(localStorage)
    if (c.savedCopyExists) store.saveFeed(olderFeed, OLD_SAVED_AT)
    const savedCopyBefore = storedObject().savedFeed
    const fetchFeedFile = vi.fn(() =>
      Promise.resolve(new Response(JSON.stringify(newestFeed), { status: 200 })),
    )

    const { container } = render(
      <App fetchFeedFile={fetchFeedFile} isOnline={() => c.online} store={store} now={() => NOW} />,
    )

    if (c.rule === "R1") {
      // FR-02, INV-02: the newest feed is shown and replaces whatever copy was saved.
      await waitFor(() => expect(cardsIn(container)).toHaveLength(1))
      expect(cardsIn(container)[0]).toHaveTextContent(NEW_TITLE)
      expect(document.body).not.toHaveTextContent(OLD_TITLE)
      expect(document.body).not.toHaveTextContent(SAVED_NOTE)
      await waitFor(() => expect(store.readSavedFeed()?.feed).toEqual(newestFeed))
      return
    }

    if (c.rule === "R2") {
      // FR-03: the saved feed with the exact note; nothing is fetched and the saved copy is unchanged.
      // SLICE-016/FR-02: opening Feed offline still records one visit.
      await waitFor(() => expect(cardsIn(container)).toHaveLength(1))
      expect(cardsIn(container)[0]).toHaveTextContent(OLD_TITLE)
      expect(document.body).toHaveTextContent(SAVED_NOTE)
      expect(fetchFeedFile).not.toHaveBeenCalled()
      expect(storedObject().savedFeed).toEqual(savedCopyBefore)
      expect(storedObject().visits).toEqual([{ at: NOW.toISOString(), ms: null }])
      return
    }

    // R3, FR-05: the offline message, no card, nothing is fetched and nothing is saved.
    await waitFor(() => expect(document.body).toHaveTextContent(OFFLINE_EMPTY))
    expect(cardsIn(container)).toHaveLength(0)
    expect(document.body).not.toHaveTextContent(SAVED_NOTE)
    expect(fetchFeedFile).not.toHaveBeenCalled()
    // Nothing is saved (no saved copy); SLICE-016/FR-02 records one visit started at NOW.
    expect(storedObject().savedFeed).toBeUndefined()
    expect(storedObject().visits).toEqual([{ at: NOW.toISOString(), ms: null }])
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test("INV-02 the older and the newest fixture feeds validate against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(olderFeed)).toEqual([])
    expect(feedSchemaErrors(newestFeed)).toEqual([])
  })
})
