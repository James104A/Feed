import { fireEvent, render, screen, waitFor } from "@testing-library/react"
import { formatClock } from "@/features/feed/format"
import { StatusLine } from "@/features/feed/StatusLine"
import { makeFeed, makeItem } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"

// Every instant has an explicit Eastern offset, so the tests give the same answer in any host time zone.
const BUILT = "2026-11-30T09:00:00-05:00"
const FAILING = [
  { id: "steelers-depot", error: "Could not reach the site" },
  { id: "example-source", error: "HTTP 500" },
]

function feedWith(sourcesFailing: { id: string; error: string }[], generatedAt = BUILT) {
  return makeFeed({
    generated_at: generatedAt,
    status: { item_count: 42, source_count: 27, sources_failing: sourcesFailing, ai: "off" },
    items: [makeItem()],
  })
}

function lineText(generatedAt: string, failing = ""): string {
  return `Updated ${formatClock(new Date(generatedAt))} · 42 items · 27 sources${failing}`
}

describe("StatusLine", () => {
  test("FR-01 INV-01: the banner comes before the status line by day and is absent overnight", () => {
    const feed = feedWith([])
    expect(feedSchemaErrors(feed)).toEqual([])

    const day = render(<StatusLine feed={feed} now={() => new Date("2026-11-30T13:00:00-05:00")} />)
    const banner = screen.getByRole("alert")
    expect(banner).toHaveTextContent(/^Feed hasn't updated since 9:00am$/)
    const line = screen.getByText(lineText(BUILT))
    expect(banner.compareDocumentPosition(line) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
    day.unmount()

    render(<StatusLine feed={feed} now={() => new Date("2026-12-01T04:00:00-05:00")} />)
    expect(screen.queryByRole("alert")).not.toBeInTheDocument()
    expect(screen.getByText(lineText(BUILT))).toBeInTheDocument()
  })

  test("FR-02 FR-03: failing sources open and close from the status line, and are absent when none fail", async () => {
    const fresh = new Date("2026-11-30T09:05:00-05:00")
    const feed = feedWith(FAILING)
    expect(feedSchemaErrors(feed)).toEqual([])

    const failing = render(<StatusLine feed={feed} now={() => fresh} />)
    const button = screen.getByRole("button")
    expect(button).toHaveTextContent(new RegExp(`^${lineText(BUILT, " · 2 failing")}$`))
    expect(button).toHaveAttribute("aria-expanded", "false")
    expect(screen.queryByText("steelers-depot")).not.toBeInTheDocument()
    expect(screen.queryAllByRole("listitem")).toHaveLength(0)

    fireEvent.click(button)
    expect(button).toHaveAttribute("aria-expanded", "true")
    const rows = screen.getAllByRole("listitem")
    expect(rows).toHaveLength(2)
    expect(rows[0]).toHaveTextContent("steelers-depot")
    expect(rows[0]).toHaveTextContent("Could not reach the site")
    expect(rows[1]).toHaveTextContent("example-source")
    expect(rows[1]).toHaveTextContent("HTTP 500")

    fireEvent.click(button)
    expect(button).toHaveAttribute("aria-expanded", "false")
    await waitFor(() => expect(screen.queryByText("steelers-depot")).not.toBeInTheDocument())
    failing.unmount()

    const none = feedWith([])
    expect(feedSchemaErrors(none)).toEqual([])
    const { container } = render(<StatusLine feed={none} now={() => fresh} />)
    expect(screen.getByText(lineText(BUILT))).toBeInTheDocument()
    expect(container).not.toHaveTextContent("failing")
    expect(screen.queryByRole("button")).not.toBeInTheDocument()
    expect(screen.queryByRole("list")).not.toBeInTheDocument()
  })
})
