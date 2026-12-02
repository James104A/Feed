import { render, screen } from "@testing-library/react"
import App from "@/App"
import { formatClock } from "@/features/feed/format"
import { makeFeed, makeItem } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"

// AC-04 (FR-03): no failures, no count.
// Given a feed with no failing sources.
const BUILT = "2026-11-30T09:00:00-05:00"
const NOW = new Date("2026-11-30T09:05:00-05:00")

describe("AC-04 FR-03: no failures, no count", () => {
  test("the status line has no failing part and nothing to tap", async () => {
    const feed = makeFeed({
      generated_at: BUILT,
      status: { item_count: 3, source_count: 5, sources_failing: [], ai: "off" },
      items: [makeItem()],
    })
    expect(feedSchemaErrors(feed)).toEqual([])
    const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))

    // When the reader opens Feed.
    render(<App fetchFeedFile={fetchFeedFile} now={() => NOW} />)

    // Then the status line reads with no count of failing sources, and nothing opens a list.
    const line = await screen.findByText(`Updated ${formatClock(new Date(BUILT))} · 3 items · 5 sources`)
    expect(line).not.toHaveTextContent("failing")
    expect(line.tagName).not.toBe("BUTTON")
    expect(screen.queryByRole("button", { name: /failing/ })).not.toBeInTheDocument()
    expect(document.body).not.toHaveTextContent("failing")
    // The failing-sources list is the only list with an id; the card list has none.
    expect(document.querySelector("ul[id]")).toBeNull()
  })
})
