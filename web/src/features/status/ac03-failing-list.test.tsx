import { fireEvent, render, screen } from "@testing-library/react"
import App from "@/App"
import { makeFeed, makeItem } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"

// AC-03 (FR-02): failing sources can be listed.
// Given a feed (fresh, so no banner) whose only failing source is steelers-depot.
const BUILT = "2026-11-30T09:00:00-05:00"
const NOW = new Date("2026-11-30T09:05:00-05:00")

describe("AC-03 FR-02: failing sources can be listed", () => {
  test("tapping the failing count shows the source id and its last error", async () => {
    const feed = makeFeed({
      generated_at: BUILT,
      status: {
        item_count: 1,
        source_count: 1,
        sources_failing: [{ id: "steelers-depot", error: "Could not reach the site" }],
        ai: "off",
      },
      items: [makeItem()],
    })
    expect(feedSchemaErrors(feed)).toEqual([])
    const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))

    // When the reader opens Feed and taps the status line that ends in "· 1 failing".
    render(<App fetchFeedFile={fetchFeedFile} now={() => NOW} />)
    const button = await screen.findByRole("button", { name: /· 1 failing$/ })
    expect(screen.queryByText("steelers-depot")).not.toBeInTheDocument()
    expect(screen.queryByText("Could not reach the site")).not.toBeInTheDocument()
    fireEvent.click(button)

    // Then the list shows the source and its last error.
    expect(screen.getByText("steelers-depot")).toBeInTheDocument()
    expect(screen.getByText("Could not reach the site")).toBeInTheDocument()
  })
})
