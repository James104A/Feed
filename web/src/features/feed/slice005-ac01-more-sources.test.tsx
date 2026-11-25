import { render, screen, within } from "@testing-library/react"
import App from "@/App"
import { makeFeed, makeItem } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"

const NOW = new Date(2026, 10, 24, 14, 0, 0)

const feed = makeFeed({
  items: [
    makeItem({ title: "Covered by one more", also_covered_by: ["Example Daily"] }),
    makeItem({
      title: "Covered by three more",
      also_covered_by: ["<b>Bold Daily</b>", "Second Daily", "Third Daily"],
    }),
    makeItem({ title: "Covered by nobody else", also_covered_by: [] }),
    makeItem({ title: "Older feed without the field" }),
  ],
})

async function renderFeed() {
  expect(feedSchemaErrors(feed)).toEqual([])
  const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))
  render(<App fetchFeedFile={fetchFeedFile} now={() => NOW} />)
  await screen.findByRole("link", { name: /Covered by one more/ })
}

// AC-01 (FR-06, INV-02): a card shows how many other sources covered the same story.
test("AC-01 FR-06 INV-02: one other source shows '+1 sources' on the card", async () => {
  await renderFeed()

  const card = screen.getByRole("link", { name: /Covered by one more/ })
  expect(within(card).getByText("+1 sources")).toBeInTheDocument()
})

test("AC-01 FR-06 INV-02: three other sources show '+3 sources' as text only", async () => {
  await renderFeed()

  const card = screen.getByRole("link", { name: /Covered by three more/ })
  expect(within(card).getByText("+3 sources")).toBeInTheDocument()
  expect(card.querySelector("b")).toBeNull()
  expect(card).not.toHaveTextContent("Bold Daily")
})

test("AC-01 FR-06: an empty or missing also_covered_by shows no sources note", async () => {
  await renderFeed()

  const empty = screen.getByRole("link", { name: /Covered by nobody else/ })
  const missing = screen.getByRole("link", { name: /Older feed without the field/ })
  expect(empty).not.toHaveTextContent(/sources/)
  expect(missing).not.toHaveTextContent(/sources/)
})
