import { render, waitFor } from "@testing-library/react"
import App from "@/App"
import { makeFeed } from "@/test/feedFixture"

const NOW = new Date(2026, 10, 24, 6, 0, 0)

// AC-08 (FR-08): a feed with no items says so and names the next refresh time.
test("AC-08 FR-08: an empty feed shows the empty message and the next refresh time", async () => {
  // 7:00am local, built from local components so the test passes in any time zone.
  const feed = makeFeed({ items: [], next_refresh_at: new Date(2026, 10, 24, 7, 0, 0).toISOString() })
  const fetchFeedFile = vi.fn(() =>
    Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })),
  )

  const { container } = render(<App fetchFeedFile={fetchFeedFile} now={() => NOW} />)

  await waitFor(() => expect(container).toHaveTextContent("Nothing new worth your time right now"))
  expect(container).toHaveTextContent("Next refresh ~7:00am")
})
