import { render, screen } from "@testing-library/react"
import App from "@/App"

const NOW = new Date(2026, 10, 24, 14, 0, 0)

// AC-07 (FR-07): a missing feed file (HTTP 404) gives a friendly message.
test("AC-07 FR-07: a missing feed file shows the friendly message", async () => {
  const fetchFeedFile = vi.fn(() => Promise.resolve(new Response("Not found", { status: 404 })))

  render(<App fetchFeedFile={fetchFeedFile} now={() => NOW} />)

  expect(
    await screen.findByText("Couldn't load your feed. Pull down or reopen Feed to try again."),
  ).toBeInTheDocument()
})
