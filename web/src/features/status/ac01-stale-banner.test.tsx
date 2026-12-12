import { render, screen } from "@testing-library/react"
import App from "@/App"
import { makeFeed, makeItem } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"

// AC-01 (FR-01): a stale daytime feed shows a banner.
// Given the feed was built at 9:00am and it is now 1:00pm Eastern time.
const BUILT = "2026-11-30T09:00:00-05:00"
const NOW = new Date("2026-11-30T13:00:00-05:00")

describe("AC-01 FR-01: a stale daytime feed shows a banner", () => {
  test("opening Feed shows the banner with the build time", async () => {
    const feed = makeFeed({ generated_at: BUILT, items: [makeItem()] })
    expect(feedSchemaErrors(feed)).toEqual([])
    const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))

    // When the reader opens Feed.
    render(<App fetchFeedFile={fetchFeedFile} now={() => NOW} />)

    // Then the banner reads "Feed hasn't updated since 9:00am".
    const banner = await screen.findByRole("alert")
    expect(banner).toHaveTextContent(/^Feed hasn't updated since 9:00am$/)
  })
})
