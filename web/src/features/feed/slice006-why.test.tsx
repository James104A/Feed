import { render, screen } from "@testing-library/react"
import App from "@/App"
import { feedSchemaErrors } from "@/test/schema"
import { makeFeed, makeItem, type FixtureItem } from "@/test/feedFixture"
import { readFeed } from "./feed"

const NOW = new Date(2026, 10, 24, 14, 0, 0)

async function renderItem(item: FixtureItem) {
  const feed = makeFeed({ items: [item] })
  expect(feedSchemaErrors(feed)).toEqual([])
  const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))
  render(<App fetchFeedFile={fetchFeedFile} now={() => NOW} />)
  return screen.findByRole("link", { name: new RegExp(item.title) })
}

// SLICE-006 AC-01 (FR-02): the card shows the one-line reason to read the item.
test("AC-01 FR-02: a card shows its reason as plain text", async () => {
  const card = await renderItem(
    makeItem({ title: "Steelers sign a new kicker", why: "Roster move you care about" }),
  )

  expect(card).toHaveTextContent("Roster move you care about")
  expect(card).toHaveTextContent("A short summary.")
})

// SLICE-006 INV-03 with SLICE-002 INV-01: the reason is text, never markup.
test("INV-03: a reason holding markup is shown as those characters", async () => {
  const card = await renderItem(makeItem({ title: "Markup in a reason", why: "<b>bold</b>" }))

  expect(card).toHaveTextContent("<b>bold</b>")
  expect(card.querySelector("b")).toBeNull()
})

// SLICE-006 AC-07: an item with no reason shows its teaser and no reason.
test.each([
  ["null", { why: null }],
  ["missing", {}],
])("AC-07: an item whose reason is %s shows its teaser only", async (_name, overrides) => {
  const card = await renderItem(
    makeItem({ title: "No reason here", summary: "Just a teaser.", ...overrides }),
  )

  expect(card).toHaveTextContent("Just a teaser.")
  expect(card).not.toHaveTextContent("null")
  expect(card).not.toHaveTextContent("undefined")
})

// SLICE-006 FR-02: the page reads `why` as a string, null or missing, and nothing else.
test("FR-02: readFeed accepts why as a string, null or missing and rejects a number", () => {
  const withWhy = (why: unknown) => ({
    ...makeFeed({ items: [makeItem()] }),
    items: [{ ...makeItem(), why }],
  })

  expect(readFeed(withWhy("A reason"))).not.toBeNull()
  expect(readFeed(withWhy(null))).not.toBeNull()
  expect(readFeed(makeFeed({ items: [makeItem()] }))).not.toBeNull()
  expect(readFeed(withWhy(5))).toBeNull()
})

// SLICE-006 FR-02 with SLICE-002 INV-04: a paywalled card still shows only the publisher's teaser.
test("FR-02: a paywalled card with a reason shows only its teaser", async () => {
  const card = await renderItem(
    makeItem({
      title: "Behind a paywall",
      summary: "A short teaser.",
      paywalled: true,
      why: "A reason this was picked for the reader.",
    }),
  )

  expect(card).toHaveTextContent("A short teaser.")
  expect(card).not.toHaveTextContent("A reason this was picked for the reader.")
})
