import { render, screen } from "@testing-library/react"
import App from "@/App"
import { feedSchemaErrors } from "@/test/schema"
import { makeFeed, makeItem } from "@/test/feedFixture"

const NOW = new Date(2026, 10, 24, 14, 0, 0)
const PICTURE = "https://example.com/a.jpg"

// SLICE-015 AC-03 (FR-03, FR-01): an item with no picture shows its topic's placeholder, and an
// item with a picture shows its lazy thumbnail.
test("AC-03: a card with no picture shows the AI placeholder and a card with a picture shows its thumbnail", async () => {
  const withoutPicture = makeItem({ title: "A story with no picture", topic: "ai" })
  const withPicture = { ...makeItem({ title: "A story with a picture", topic: "news" }), image: PICTURE }
  const feed = makeFeed({
    topics: [
      { id: "ai", label: "AI" },
      { id: "news", label: "News" },
    ],
    items: [withoutPicture, withPicture],
  })
  expect(feedSchemaErrors(feed)).toEqual([])
  const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))

  render(<App fetchFeedFile={fetchFeedFile} now={() => NOW} />)

  const plain = await screen.findByRole("link", { name: /A story with no picture/ })
  const placeholder = plain.querySelector('[data-topic="ai"]')
  expect(placeholder).not.toBeNull()
  expect(placeholder).toHaveAttribute("aria-hidden", "true")
  expect(placeholder).toHaveTextContent(/^A$/)
  expect(plain.querySelector("img")).toBeNull()

  const pictured = screen.getByRole("link", { name: /A story with a picture/ })
  const thumbnail = pictured.querySelector("img")
  expect(thumbnail).not.toBeNull()
  expect(thumbnail).toHaveAttribute("src", PICTURE)
  expect(thumbnail).toHaveAttribute("loading", "lazy")
  expect(pictured.querySelector("[data-topic]")).toBeNull()
})
