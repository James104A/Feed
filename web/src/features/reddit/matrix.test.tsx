import { fireEvent, render, screen } from "@testing-library/react"
import { FeedCard } from "@/features/feed/FeedCard"
import { makeFeed, makeItem, type FixtureItem } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"

// Decision matrix of SLICE-013, rules R1 to R4 (FR-01, FR-02, FR-03, FR-04, INV-01, INV-02).
// The rows below are the cases of decision_matrix.cases in spec.json, with their case IDs. Each
// case renders one card: the card is the page's last guard, and a contract-valid feed.json cannot
// carry the "No" links, so those cases are checked as a card (ADR-0010, ADR-0011).

const NOW = new Date(2026, 10, 24, 14, 0, 0)
const BAD_LINK = "javascript:alert(1)"
const TITLE = "Film room: the second half"
const TEASER = "Film breakdown of the second half"
const SECOND_PARAGRAPH = "Pittsburgh's third-down calls changed after the break."
const THREAD = "https://old.reddit.com/r/steelers/comments/abc123/film_room/"
const REDDIT_SOURCE = { id: "reddit-steelers", name: "r/steelers" }

type ItemKind = "Reddit link" | "Reddit text" | "Other"

interface MatrixCase {
  id: string
  rule: "R1" | "R2" | "R3" | "R4"
  itemKind: ItemKind
  normalAddress: boolean
}

const cases: MatrixCase[] = [
  { id: "R1-1", rule: "R1", itemKind: "Reddit link", normalAddress: false },
  { id: "R1-2", rule: "R1", itemKind: "Reddit text", normalAddress: false },
  { id: "R1-3", rule: "R1", itemKind: "Other", normalAddress: false },
  { id: "R2-1", rule: "R2", itemKind: "Reddit link", normalAddress: true },
  { id: "R3-1", rule: "R3", itemKind: "Reddit text", normalAddress: true },
  { id: "R4-1", rule: "R4", itemKind: "Other", normalAddress: true },
]

/** The item the case describes; a "No" case puts a link that is not a web address in its links. */
function itemFor(c: MatrixCase): FixtureItem {
  switch (c.itemKind) {
    case "Reddit link":
      return makeItem({
        title: "Steelers trade rumour",
        source: REDDIT_SOURCE,
        kind: "link",
        url: c.normalAddress ? "https://example.com/trade" : BAD_LINK,
      })
    case "Reddit text":
      return makeItem({
        title: TITLE,
        source: REDDIT_SOURCE,
        kind: "text",
        url: c.normalAddress ? THREAD : BAD_LINK,
        thread_url: c.normalAddress ? THREAD : BAD_LINK,
        summary: TEASER,
        body: `${TEASER}\n\n${SECOND_PARAGRAPH}`,
      })
    case "Other":
      return makeItem({
        title: "Steelers sign a kicker",
        kind: "link",
        url: c.normalAddress ? "https://example.com/story" : BAD_LINK,
      })
  }
}

function renderCard(item: FixtureItem) {
  const onOpen = vi.fn()
  const onExpand = vi.fn()
  const view = render(
    <FeedCard item={item} topicLabel="News" now={NOW} onOpen={onOpen} onExpand={onExpand} />,
  )
  const card = view.container.querySelector<HTMLElement>('[data-slot="card"]')!
  return { ...view, card, onOpen, onExpand }
}

describe("decision matrix R1 to R4", () => {
  test.each(cases)("$id: $rule, $itemKind, normal web address $normalAddress", (c) => {
    const item = itemFor(c)
    const { container, card, onOpen, onExpand } = renderCard(item)

    if (c.rule === "R1") {
      // FR-04, INV-02: the item is shown without a link and without a notice; nothing happens on a tap.
      expect(container.querySelector("a")).toBeNull()
      expect(screen.queryAllByRole("button")).toHaveLength(0)
      const content = card.querySelector('[data-slot="card-content"]')!
      expect(content.children).toHaveLength(3)
      expect(content.querySelector("h2")).toHaveTextContent(item.title)
      expect(content.children[2]).toHaveTextContent(item.summary)
      fireEvent.click(card)
      expect(onOpen).not.toHaveBeenCalled()
      expect(onExpand).not.toHaveBeenCalled()
      return
    }

    if (c.rule === "R2") {
      // FR-01, INV-01: one link, to the article itself, and no reddit.com link.
      const link = screen.getByRole("link")
      expect(screen.getAllByRole("link")).toHaveLength(1)
      expect(link).toHaveAttribute("href", "https://example.com/trade")
      expect(link).toHaveAttribute("target", "_blank")
      expect(link).toHaveAttribute("rel", "noopener noreferrer")
      expect(container.querySelector('a[href*="reddit.com"]')).toBeNull()
      fireEvent.click(link)
      expect(onExpand).not.toHaveBeenCalled()
      return
    }

    if (c.rule === "R3") {
      // FR-02, FR-03, INV-01: a button, no link; a tap shows the body and "View thread" on old Reddit.
      const button = screen.getByRole("button", { name: TITLE })
      expect(button).toHaveAttribute("aria-expanded", "false")
      expect(screen.queryAllByRole("link")).toHaveLength(0)
      expect(card).not.toHaveTextContent(SECOND_PARAGRAPH)

      fireEvent.click(button)

      expect(card).toHaveTextContent(SECOND_PARAGRAPH)
      expect(card.textContent?.split(TEASER)).toHaveLength(2)
      const thread = screen.getByRole("link", { name: "View thread" })
      expect(thread.getAttribute("href")).toMatch(/^https:\/\/old\.reddit\.com\//)
      expect(thread).toHaveAttribute("target", "_blank")
      expect(thread).toHaveAttribute("rel", "noopener noreferrer")
      expect(screen.queryAllByRole("button")).toHaveLength(0)
      expect(onExpand).toHaveBeenCalledTimes(1)
      expect(onExpand).toHaveBeenCalledWith(item.id)
      expect(onOpen).not.toHaveBeenCalled()
      return
    }

    // R4 (INV-02): an ordinary item is one link to its own address.
    const link = screen.getByRole("link")
    expect(screen.getAllByRole("link")).toHaveLength(1)
    expect(link).toHaveAttribute("href", "https://example.com/story")
    fireEvent.click(link)
    expect(onExpand).not.toHaveBeenCalled()
  })
})

describe("each case's fixture matches the feed.json contract (ADR-0010, ADR-0011)", () => {
  test.each(cases)("$id fixture validates, or breaks only the link patterns on purpose", (c) => {
    const errors = feedSchemaErrors(makeFeed({ items: [itemFor(c)] }))
    if (c.normalAddress) {
      expect(errors).toEqual([])
      return
    }
    expect(errors.length).toBeGreaterThan(0)
    for (const error of errors) {
      expect(error).toMatch(/^\/items\/0\/(url|thread_url) must match pattern/)
    }
  })
})
