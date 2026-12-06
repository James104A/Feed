import { fireEvent, render, screen } from "@testing-library/react"
import App from "@/App"
import { feedSchemaErrors } from "@/test/schema"
import fixture from "../../../e2e/fixtures/feed-slice013.json"

// AC-02 (FR-02, FR-03, INV-01): a Reddit text post expands inside Feed, with a way on to the thread.
// R3 side effect: the post is remembered as expanded, and nothing else in feed:v1 changes.

const KEY = "feed:v1"
const NOW = new Date(2026, 10, 24, 14, 0, 0)

const TEXT_POST_ID = "bbbbbbbbbbbbbbb1"
const TITLE = "Film room: the second half"
const SECOND_PARAGRAPH = "Pittsburgh's third-down calls changed after the break."

function stored(): Record<string, unknown> {
  return JSON.parse(localStorage.getItem(KEY) ?? "{}") as Record<string, unknown>
}

beforeEach(() => {
  localStorage.clear()
})

describe("AC-02 a text post expands in the page", () => {
  test("AC-02 FR-02 FR-03 INV-01: tapping the post shows its body and a View thread link on old Reddit", async () => {
    // Given Feed shows a Reddit text post whose card shows only the teaser
    expect(feedSchemaErrors(fixture)).toEqual([])
    const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(fixture), { status: 200 })))
    const { container } = render(<App fetchFeedFile={fetchFeedFile} isOnline={() => true} now={() => NOW} />)
    const button = await screen.findByRole("button", { name: TITLE })
    const card = container.querySelector<HTMLElement>(`li[data-item-id="${TEXT_POST_ID}"]`)!
    expect(card).toHaveTextContent("Film breakdown of the second half")
    expect(card).not.toHaveTextContent(SECOND_PARAGRAPH)
    const before = stored()

    // When the reader taps it
    fireEvent.click(button)

    // Then the body, the teaser and the second paragraph, is in the page
    expect(card).toHaveTextContent("Film breakdown of the second half")
    expect(card).toHaveTextContent(SECOND_PARAGRAPH)
    // And a "View thread" link goes to old Reddit, in a new tab
    const thread = screen.getByRole("link", { name: "View thread" })
    expect(thread.getAttribute("href")).toMatch(/^https:\/\/old\.reddit\.com\//)
    expect(thread).toHaveAttribute("target", "_blank")
    expect(thread).toHaveAttribute("rel", "noopener noreferrer")
    expect(screen.queryByRole("button", { name: TITLE })).toBeNull()

    // And the post is remembered as expanded at this time, and every other field is kept
    expect(stored()).toEqual({ ...before, expanded: { [TEXT_POST_ID]: NOW.toISOString() } })
  })
})
