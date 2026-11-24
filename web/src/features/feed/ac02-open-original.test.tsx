import { render, screen } from "@testing-library/react"
import App from "@/App"
import { makeFeed, makeItem } from "@/test/feedFixture"

const NOW = new Date(2026, 10, 24, 14, 0, 0)

// AC-02 (FR-03): a card for "https://example.com/story" opens that link in a new tab.
test("AC-02 FR-03: tapping a card opens the original link in a new tab", async () => {
  const feed = makeFeed({
    items: [makeItem({ title: "A story worth opening", url: "https://example.com/story" })],
  })
  const fetchFeedFile = vi.fn(() =>
    Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })),
  )

  render(<App fetchFeedFile={fetchFeedFile} now={() => NOW} />)

  const card = await screen.findByRole("link", { name: /A story worth opening/ })
  expect(card).toHaveAttribute("href", "https://example.com/story")
  expect(card).toHaveAttribute("target", "_blank")
  expect(card).toHaveAttribute("rel", "noopener noreferrer")
})
