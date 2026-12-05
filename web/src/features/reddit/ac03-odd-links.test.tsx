import { fireEvent, render } from "@testing-library/react"
import { FeedCard } from "@/features/feed/FeedCard"
import { makeItem, type FixtureItem } from "@/test/feedFixture"

// AC-03 (FR-04, INV-02): a card whose link is not a normal web address is shown as plain text with
// no link and no button. The card is the page's last guard: a contract-valid feed.json cannot carry
// this link (ADR-0010), so the cards are rendered directly, as the decision matrix test does.

const NOW = new Date(2026, 10, 24, 14, 0, 0)
const BAD_LINK = "javascript:alert(1)"
const REDDIT_SOURCE = { id: "reddit-steelers", name: "r/steelers" }

const items: [string, FixtureItem][] = [
  [
    "an ordinary item",
    makeItem({ title: "Steelers sign a kicker", summary: "A one-year deal.", kind: "link", url: BAD_LINK }),
  ],
  [
    "a Reddit link post",
    makeItem({
      title: "Steelers trade rumour",
      summary: "Talk of a deadline deal.",
      source: REDDIT_SOURCE,
      kind: "link",
      url: BAD_LINK,
    }),
  ],
  [
    "a Reddit text post",
    makeItem({
      title: "Film room: the second half",
      summary: "Film breakdown of the second half",
      source: REDDIT_SOURCE,
      kind: "text",
      url: BAD_LINK,
      thread_url: BAD_LINK,
      body: "Film breakdown of the second half\n\nPittsburgh's third-down calls changed after the break.",
    }),
  ],
]

describe("AC-03 odd links are never links", () => {
  test.each(items)(
    "AC-03 FR-04 INV-02: %s with a javascript: link shows its text and does nothing",
    (_name, item) => {
      const onOpen = vi.fn()
      const onExpand = vi.fn()
      const { container } = render(
        <FeedCard item={item} topicLabel="News" now={NOW} onOpen={onOpen} onExpand={onExpand} />,
      )
      const card = container.querySelector<HTMLElement>('[data-slot="card"]')!

      expect(card).toHaveTextContent(item.title)
      expect(card).toHaveTextContent(item.summary)
      expect(container.querySelector("a")).toBeNull()
      expect(container.querySelector("button")).toBeNull()

      const textBefore = card.textContent
      fireEvent.click(card)
      expect(card.textContent).toBe(textBefore)
      expect(container.querySelector("a")).toBeNull()
      expect(container.querySelector("button")).toBeNull()
      expect(onOpen).not.toHaveBeenCalled()
      expect(onExpand).not.toHaveBeenCalled()
    },
  )
})
