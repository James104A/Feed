import { render, screen, within } from "@testing-library/react"
import App from "@/App"
import { makeFeed, makeItem } from "@/test/feedFixture"

const NOW = new Date(2026, 10, 24, 14, 0, 0)

// AC-03 (FR-04, INV-04): a paywalled item shows a "Paywall" badge and only its teaser.
test("AC-03 FR-04 INV-04: a paywalled card shows the badge and only the teaser", async () => {
  const feed = makeFeed({
    items: [
      makeItem({
        title: "A story behind a paywall",
        summary: "A short teaser.",
        paywalled: true,
        body: "The full article text that only subscribers may read.",
        why: "A reason this was picked for the reader.",
      }),
    ],
  })
  const fetchFeedFile = vi.fn(() =>
    Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })),
  )

  render(<App fetchFeedFile={fetchFeedFile} now={() => NOW} />)

  const card = await screen.findByRole("link", { name: /A story behind a paywall/ })
  expect(within(card).getByText("Paywall")).toBeInTheDocument()
  expect(card).toHaveTextContent("A short teaser.")
  expect(document.body).not.toHaveTextContent("The full article text that only subscribers may read.")
  expect(document.body).not.toHaveTextContent("A reason this was picked for the reader.")
})
