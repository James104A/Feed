import { render, screen } from "@testing-library/react"
import { StatusLine } from "@/features/feed/StatusLine"
import { makeFeed, makeItem, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"

const NOW = new Date(2026, 10, 24, 14, 30, 0)
const MARK = "Using last good config"
const READS = "Updated 2:04pm · 42 items · 27 sources"

// A feed built at 2:04pm local (built from local components so the test passes in any time zone)
// with 42 items from 27 sources, the given failing sources and the given `config_note`.
function feedWith(failing: number, configNote?: string | null): FixtureFeed {
  const status: FixtureFeed["status"] = {
    item_count: 42,
    source_count: 27,
    sources_failing: Array.from({ length: failing }, (_, index) => ({
      id: `broken-source-${index}`,
      error: "HTTP 500",
    })),
    ai: "off",
  }
  if (configNote !== undefined) status.config_note = configNote
  return makeFeed({
    generated_at: new Date(2026, 10, 24, 14, 4, 0).toISOString(),
    status,
    items: [makeItem()],
  })
}

function renderLine(feed: FixtureFeed) {
  return render(<StatusLine feed={feed} now={() => NOW} />)
}

// SLICE-014: the status line ends with " · Using last good config" when the refresh fell back.
describe("SLICE-014 FR-02: the fallback mark on the status line", () => {
  test("AC-02: the mark ends the line", () => {
    const feed = feedWith(0, MARK)
    expect(feedSchemaErrors(feed)).toEqual([])

    renderLine(feed)

    expect(screen.getByText(`${READS} · ${MARK}`)).toBeInTheDocument()
  })

  test("AC-05: with failing sources the mark is still the ending", () => {
    const feed = feedWith(2, MARK)
    expect(feedSchemaErrors(feed)).toEqual([])

    renderLine(feed)

    expect(screen.getByText(`${READS} · 2 failing · ${MARK}`)).toBeInTheDocument()
  })

  test("FR-02: a null or absent note leaves the line as it was", () => {
    for (const note of [null, undefined]) {
      const feed = feedWith(0, note)
      expect(feedSchemaErrors(feed)).toEqual([])

      const view = renderLine(feed)

      expect(screen.getByText(READS)).toBeInTheDocument()
      expect(view.container).not.toHaveTextContent(MARK)
      view.unmount()
    }
  })

  test("INV-01: a note over the contract's 200 characters is cut to its first 200 and the page renders", () => {
    renderLine(feedWith(0, "q".repeat(200) + "z".repeat(50)))

    expect(screen.getByText(`${READS} · ${"q".repeat(200)}`)).toBeInTheDocument()
    expect(screen.queryByText(/z/)).not.toBeInTheDocument()
  })
})
