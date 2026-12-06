import { fireEvent, render, screen } from "@testing-library/react"
import App from "@/App"
import { makeFeed, makeItem } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"

// AC-01 (FR-01, INV-01): a Reddit link post opens the article it links to, never Reddit.

const KEY = "feed:v1"
const NOW = new Date(2026, 10, 24, 14, 0, 0)

const linkPost = makeItem({
  title: "Steelers trade rumour",
  summary: "Talk of a deadline deal.",
  source: { id: "reddit-steelers", name: "r/steelers" },
  kind: "link",
  url: "https://example.com/trade",
  thread_url: "https://old.reddit.com/r/steelers/comments/def456/trade_rumour/",
})
const feed = makeFeed({ items: [linkPost] })

beforeEach(() => {
  localStorage.clear()
})

describe("AC-01 a link post opens the article", () => {
  test("AC-01 FR-01 INV-01: the card's only link is the article, in a new tab, and no link goes to Reddit", async () => {
    // Given a feed holding a Reddit link post that links to https://example.com/trade
    expect(feedSchemaErrors(feed)).toEqual([])
    const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))

    // When Feed shows it
    const { container } = render(<App fetchFeedFile={fetchFeedFile} isOnline={() => true} now={() => NOW} />)
    const link = await screen.findByRole("link", { name: /Steelers trade rumour/ })

    // Then the card's only link has the article's address and opens in a new tab
    expect(screen.getAllByRole("link")).toHaveLength(1)
    expect(link).toHaveAttribute("href", "https://example.com/trade")
    expect(link).toHaveAttribute("target", "_blank")
    expect(link).toHaveAttribute("rel", "noopener noreferrer")
    // And nothing on the page links to a reddit.com host
    expect(container.querySelector('a[href*="reddit.com"]')).toBeNull()
  })

  test("AC-01 FR-01: tapping the link marks the item opened, as SLICE-008 does", async () => {
    const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))
    render(<App fetchFeedFile={fetchFeedFile} isOnline={() => true} now={() => NOW} />)

    fireEvent.click(await screen.findByRole("link", { name: /Steelers trade rumour/ }))

    const stored = JSON.parse(localStorage.getItem(KEY) ?? "{}") as {
      seen?: Record<string, { opened: boolean }>
    }
    expect(stored.seen?.[linkPost.id]?.opened).toBe(true)
  })
})
