import { render, screen, waitFor } from "@testing-library/react"
import App from "@/App"
import { createFeedStore } from "./storage"

const OFFLINE_EMPTY = "You're offline and Feed hasn't been saved yet. Connect once to save it."
const LOAD_ERROR = "Couldn't load your feed. Pull down or reopen Feed to try again."

const NOW = new Date(2026, 10, 24, 9, 45, 0)

beforeEach(() => {
  localStorage.clear()
})

// AC-04 (FR-05): no feed has been saved on this phone, and the reader opens Feed with no
// connection. The page explains itself instead of showing the SLICE-002 load error.
test("AC-04 FR-05: offline with nothing saved shows the connect-once message, no card and no load error", async () => {
  const fetchFeedFile = vi.fn(() => Promise.reject(new TypeError("Failed to fetch")))

  const { container } = render(
    <App
      fetchFeedFile={fetchFeedFile}
      isOnline={() => false}
      store={createFeedStore(localStorage)}
      now={() => NOW}
    />,
  )

  await waitFor(() => expect(screen.getByText(OFFLINE_EMPTY)).toBeInTheDocument())
  expect(container.querySelectorAll('[data-slot="card"]')).toHaveLength(0)
  expect(document.body).not.toHaveTextContent(LOAD_ERROR)
  expect(fetchFeedFile).not.toHaveBeenCalled()
})
