import { render, waitFor } from "@testing-library/react"
import App from "@/App"
import { feedSchemaErrors } from "@/test/schema"
import ac02Fixture from "../../../e2e/fixtures/feed-ac02.json"
import { createFeedStore } from "./storage"

const SAVED_NOTE = "Showing saved copy"

// The device clock is fixed at 8:00pm local on 24 Nov 2026; times are built from local
// components so the test passes in any time zone.
const NOW = new Date(2026, 10, 24, 20, 0, 0)

function cardsIn(container: HTMLElement): HTMLElement[] {
  return Array.from(container.querySelectorAll<HTMLElement>('[data-slot="card"]'))
}

function titlesIn(container: HTMLElement): (string | null)[] {
  return cardsIn(container).map((card) => card.querySelector("h2, h3")?.textContent ?? null)
}

beforeEach(() => {
  localStorage.clear()
})

test("the 12-item fixture validates against contracts/feed.schema.json (ADR-0010, ADR-0011)", () => {
  expect(feedSchemaErrors(ac02Fixture)).toEqual([])
  expect(ac02Fixture.items).toHaveLength(12)
})

// AC-02 (FR-02, FR-03): the reader opened Feed once online and saw 12 items; opening it again
// with no connection shows the same 12 items, in the same order, with the saved-copy note.
test("AC-02 FR-02 FR-03: after one online visit, the same 12 cards appear offline with the saved-copy note", async () => {
  const store = createFeedStore(localStorage)
  const onlineFetch = vi.fn(() =>
    Promise.resolve(new Response(JSON.stringify(ac02Fixture), { status: 200 })),
  )

  const first = render(
    <App fetchFeedFile={onlineFetch} isOnline={() => true} store={store} now={() => NOW} />,
  )
  await waitFor(() => expect(cardsIn(first.container)).toHaveLength(12))
  expect(first.container).not.toHaveTextContent(SAVED_NOTE)
  const titlesOnline = titlesIn(first.container)
  expect(titlesOnline.every((title) => title !== null && title.length > 0)).toBe(true)
  await waitFor(() => expect(store.readSavedFeed()).not.toBeNull())
  first.unmount()

  const offlineFetch = vi.fn(() => Promise.reject(new TypeError("Failed to fetch")))
  const second = render(
    <App fetchFeedFile={offlineFetch} isOnline={() => false} store={store} now={() => NOW} />,
  )

  await waitFor(() => expect(cardsIn(second.container)).toHaveLength(12))
  expect(titlesIn(second.container)).toEqual(titlesOnline)
  expect(second.container).toHaveTextContent(SAVED_NOTE)
  expect(offlineFetch).not.toHaveBeenCalled()
})
