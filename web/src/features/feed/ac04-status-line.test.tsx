import { render, screen } from "@testing-library/react"
import App from "@/App"
import { makeFeed, makeItem } from "@/test/feedFixture"

const NOW = new Date(2026, 10, 24, 14, 30, 0)

// A feed built at 2:04pm local (built from local components so the test passes in any time zone)
// with 42 items from 27 sources, with the given number of failing sources.
function feedWithFailing(failing: number) {
  return makeFeed({
    generated_at: new Date(2026, 10, 24, 14, 4, 0).toISOString(),
    status: {
      item_count: 42,
      source_count: 27,
      sources_failing: Array.from({ length: failing }, (_, index) => ({
        id: `broken-source-${index}`,
        error: "HTTP 500",
      })),
      ai: "off",
    },
    items: [makeItem()],
  })
}

function renderFeed(feed: ReturnType<typeof feedWithFailing>) {
  const fetchFeedFile = vi.fn(() =>
    Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })),
  )
  render(<App fetchFeedFile={fetchFeedFile} now={() => NOW} />)
}

// AC-04 (FR-05): the status line says how fresh the feed is.
describe("AC-04 FR-05: the status line", () => {
  test("shows the failing count when sources failed", async () => {
    renderFeed(feedWithFailing(2))

    expect(
      await screen.findByText("Updated 2:04pm · 42 items · 27 sources · 2 failing"),
    ).toBeInTheDocument()
  })

  test("has no failing part when no source failed", async () => {
    renderFeed(feedWithFailing(0))

    const line = await screen.findByText("Updated 2:04pm · 42 items · 27 sources")
    expect(line).not.toHaveTextContent("failing")
  })
})
