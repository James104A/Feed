import { act, fireEvent, render, screen, waitFor } from "@testing-library/react"
import App from "@/App"
import { makeFeed, makeItem } from "@/test/feedFixture"

const NOW = new Date(2026, 10, 24, 14, 0, 0)

function cardsIn(container: HTMLElement): HTMLElement[] {
  return Array.from(container.querySelectorAll<HTMLElement>('[data-slot="card"]'))
}

// AC-05 (FR-06): the feed has a clear end, and nothing more loads after it.
test("AC-05 FR-06: after the fifth card the page says it is the end and loads nothing more", async () => {
  const feed = makeFeed({
    // 2:30pm local, built from local components so the test passes in any time zone.
    next_refresh_at: new Date(2026, 10, 24, 14, 30, 0).toISOString(),
    items: Array.from({ length: 5 }, (_, index) => makeItem({ title: `Story number ${index + 1}` })),
  })
  const fetchFeedFile = vi.fn(() =>
    Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })),
  )
  vi.spyOn(window, "scrollTo").mockImplementation(() => {})

  const { container } = render(<App fetchFeedFile={fetchFeedFile} now={() => NOW} />)

  await waitFor(() => expect(cardsIn(container)).toHaveLength(5))
  const end = screen.getByText("That's everything worth your time right now")
  const lastCard = cardsIn(container)[4]!
  expect(lastCard.compareDocumentPosition(end) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
  expect(container).toHaveTextContent("Next refresh ~2:30pm")

  // The reader scrolls to the bottom: no sixth card, and the feed file is not fetched again.
  await act(async () => {
    window.scrollTo(0, document.body.scrollHeight)
    fireEvent.scroll(window)
  })

  expect(cardsIn(container)).toHaveLength(5)
  expect(fetchFeedFile).toHaveBeenCalledTimes(1)
})
