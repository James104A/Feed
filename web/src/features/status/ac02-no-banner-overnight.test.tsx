import { render, screen } from "@testing-library/react"
import App from "@/App"
import { formatClock } from "@/features/feed/format"
import { makeFeed, makeItem } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"

// AC-02 (INV-01): no banner overnight.
// Given the feed was built at 11:30pm and it is now 4:00am Eastern time.
const BUILT = "2026-11-29T23:30:00-05:00"
const NOW = new Date("2026-11-30T04:00:00-05:00")

describe("AC-02 INV-01: no banner overnight", () => {
  test("opening Feed shows no banner", async () => {
    const feed = makeFeed({ generated_at: BUILT, items: [makeItem()] })
    expect(feedSchemaErrors(feed)).toEqual([])
    const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))

    // When the reader opens Feed.
    render(<App fetchFeedFile={fetchFeedFile} now={() => NOW} />)
    await screen.findByText(`Updated ${formatClock(new Date(BUILT))} · 1 items · 1 sources`)

    // Then no banner shows.
    expect(screen.queryByRole("alert")).not.toBeInTheDocument()
    expect(document.body).not.toHaveTextContent("Feed hasn't updated")
  })
})
