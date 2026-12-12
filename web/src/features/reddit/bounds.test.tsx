import { fireEvent, render, screen } from "@testing-library/react"
import App from "@/App"
import { feedSchemaErrors } from "@/test/schema"
import fixture from "../../../e2e/fixtures/feed-slice013.json"

// INV-03, FR-05 (CLAUDE.md, "Bound what comes from outside"): what is read back from the phone's
// storage is limited before it is used, and a value over the limit never breaks the page.

const KEY = "feed:v1"
const NOW = new Date(2026, 10, 24, 14, 0, 0)

const TEXT_POST_ID = "bbbbbbbbbbbbbbb1"
const TITLE = "Film room: the second half"

function storedExpanded(): Record<string, string> {
  const stored = JSON.parse(localStorage.getItem(KEY) ?? "{}") as { expanded?: Record<string, string> }
  return stored.expanded ?? {}
}

function renderApp() {
  const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(fixture), { status: 200 })))
  return render(<App fetchFeedFile={fetchFeedFile} isOnline={() => true} now={() => NOW} />)
}

beforeEach(() => {
  localStorage.clear()
})

describe("INV-03 FR-05 over-limit memory does not break the page", () => {
  test("INV-03 FR-05 the fixture validates against contracts/feed.schema.json (ADR-0011)", () => {
    expect(feedSchemaErrors(fixture)).toEqual([])
  })

  test("INV-03 FR-05 5,000 remembered posts: the feed renders and a tap keeps exactly 200, including the new one", async () => {
    const expanded: Record<string, string> = {}
    for (let i = 0; i < 5000; i += 1) {
      expanded[`seeded-post-${i}`] = new Date(NOW.getTime() - (i + 1) * 1000).toISOString()
    }
    localStorage.setItem(KEY, JSON.stringify({ expanded }))
    renderApp()

    fireEvent.click(await screen.findByRole("button", { name: TITLE }))

    expect(screen.getByRole("link", { name: "View thread" })).toBeInTheDocument()
    const kept = storedExpanded()
    expect(Object.keys(kept)).toHaveLength(200)
    expect(kept[TEXT_POST_ID]).toBe(NOW.toISOString())
  })

  test("INV-03 FR-05 a remembered time of 41 characters is ignored and the page still renders", async () => {
    const tooLong = `${NOW.toISOString()}${" ".repeat(17)}`
    expect(tooLong).toHaveLength(41)
    localStorage.setItem(KEY, JSON.stringify({ expanded: { [TEXT_POST_ID]: tooLong } }))
    renderApp()

    expect(await screen.findByRole("button", { name: TITLE })).toHaveAttribute("aria-expanded", "false")
    expect(screen.getAllByRole("link")).toHaveLength(2)
  })
})
