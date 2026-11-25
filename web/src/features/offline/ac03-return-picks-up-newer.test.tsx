import { act, render, screen, waitFor } from "@testing-library/react"
import App from "@/App"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"
import { createFeedStore } from "./storage"

// Times are built from local components so these tests pass in any time zone.
function at(hour: number, minute: number): Date {
  return new Date(2026, 10, 24, hour, minute, 0)
}

const feed9am: FixtureFeed = makeFeed({
  generated_at: at(9, 0).toISOString(),
  items: [makeItem({ title: "Nine o'clock story" }), makeItem({ title: "Second story" })],
})
const feed930am: FixtureFeed = makeFeed({
  generated_at: at(9, 30).toISOString(),
  items: [makeItem({ title: "Half past nine story" }), makeItem({ title: "Second story" })],
})

let clock: Date
let online: boolean
let visibility: DocumentVisibilityState
let served: FixtureFeed
let fetchFeedFile: ReturnType<typeof vi.fn<() => Promise<Response>>>

beforeEach(() => {
  localStorage.clear()
  clock = at(9, 0)
  online = true
  visibility = "visible"
  served = feed9am
  fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(served), { status: 200 })))
  Object.defineProperty(document, "visibilityState", { configurable: true, get: () => visibility })
})

afterEach(() => {
  // Removes the stub so the document's own visibilityState is back for other tests.
  Reflect.deleteProperty(document, "visibilityState")
})

/** Opens Feed at 9:00am and waits for the 9:00am feed. */
async function openAtNine() {
  const store = createFeedStore(localStorage)
  const view = render(
    <App
      fetchFeedFile={fetchFeedFile}
      isOnline={() => online}
      store={store}
      now={() => clock}
    />,
  )
  await waitFor(() => expect(screen.getByText("Nine o'clock story")).toBeInTheDocument())
  expect(fetchFeedFile).toHaveBeenCalledTimes(1)
  return { store, view }
}

/** The reader brings Feed back to the front at the given time. */
async function returnAt(time: Date) {
  clock = time
  await act(async () => {
    document.dispatchEvent(new Event("visibilitychange"))
  })
}

test("the fixture feeds validate against contracts/feed.schema.json (ADR-0010, ADR-0011)", () => {
  expect(feedSchemaErrors(feed9am)).toEqual([])
  expect(feedSchemaErrors(feed930am)).toEqual([])
})

// AC-03 (FR-04, INV-02): opened at 9:00am, a newer feed was published at 9:30am, and the
// reader comes back at 9:45am: the 9:30am feed is shown with no remount or manual reload.
test("AC-03 FR-04 INV-02: returning at 9:45am shows the 9:30am feed and saves it", async () => {
  const { store } = await openAtNine()
  expect(screen.getByText("Updated 9:00am · 2 items · 1 sources")).toBeInTheDocument()

  served = feed930am
  await returnAt(at(9, 45))

  await waitFor(() => expect(screen.getByText("Half past nine story")).toBeInTheDocument())
  expect(screen.queryByText("Nine o'clock story")).not.toBeInTheDocument()
  expect(screen.getByText("Updated 9:30am · 2 items · 1 sources")).toBeInTheDocument()
  expect(fetchFeedFile).toHaveBeenCalledTimes(2)
  await waitFor(() => expect(store.readSavedFeed()?.feed).toEqual(feed930am))
})

// FR-04: "more than 10 minutes", so exactly 10 minutes does not check.
test("FR-04: returning at exactly 9:10am (10 minutes) fetches nothing and keeps the 9:00am feed", async () => {
  const { store } = await openAtNine()

  served = feed930am
  await returnAt(at(9, 10))

  expect(fetchFeedFile).toHaveBeenCalledTimes(1)
  expect(screen.getByText("Nine o'clock story")).toBeInTheDocument()
  expect(screen.getByText("Updated 9:00am · 2 items · 1 sources")).toBeInTheDocument()
  expect(store.readSavedFeed()?.feed).toEqual(feed9am)
})

test("FR-04: a return while the page is hidden fetches nothing", async () => {
  const { store } = await openAtNine()

  served = feed930am
  visibility = "hidden"
  await returnAt(at(9, 45))

  expect(fetchFeedFile).toHaveBeenCalledTimes(1)
  expect(screen.getByText("Nine o'clock story")).toBeInTheDocument()
  expect(store.readSavedFeed()?.feed).toEqual(feed9am)
})

test("FR-04: a return at 9:45am while offline fetches nothing and leaves the page and the saved copy unchanged", async () => {
  const { store } = await openAtNine()
  const storedBefore = localStorage.getItem("feed:v1")

  served = feed930am
  online = false
  await returnAt(at(9, 45))

  expect(fetchFeedFile).toHaveBeenCalledTimes(1)
  expect(screen.getByText("Nine o'clock story")).toBeInTheDocument()
  expect(screen.getByText("Updated 9:00am · 2 items · 1 sources")).toBeInTheDocument()
  expect(screen.queryByText("Showing saved copy")).not.toBeInTheDocument()
  expect(localStorage.getItem("feed:v1")).toBe(storedBefore)
  expect(store.readSavedFeed()?.feed).toEqual(feed9am)
})
