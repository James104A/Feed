import { render, screen } from "@testing-library/react"
import App from "@/App"
import { makeFeed, makeItem } from "@/test/feedFixture"

const NOW = new Date(2026, 10, 24, 14, 0, 0)
const MARKUP_TITLE = "<b>Bold</b> <script>alert(1)</script>"

// AC-06 (INV-01): feed text is shown as plain text and never interpreted as page markup.
test("AC-06 INV-01: a title with markup shows those characters as text and nothing runs", async () => {
  const alertSpy = vi.spyOn(window, "alert").mockImplementation(() => {})
  const feed = makeFeed({ items: [makeItem({ title: MARKUP_TITLE })] })
  const fetchFeedFile = vi.fn(() =>
    Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })),
  )

  render(<App fetchFeedFile={fetchFeedFile} now={() => NOW} />)

  const card = await screen.findByRole("link")
  expect(card).toHaveTextContent(MARKUP_TITLE)
  expect(card.querySelector("b")).toBeNull()
  expect(card.querySelector("script")).toBeNull()
  expect(alertSpy).not.toHaveBeenCalled()
})
