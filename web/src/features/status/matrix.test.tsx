import { cleanup, render, screen } from "@testing-library/react"
import App from "@/App"
import { formatClock } from "@/features/feed/format"
import { makeFeed, makeItem } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"

// Decision matrix of SLICE-011, rules R1 to R3 (FR-01, INV-01).
// The rows below are the cases of decision_matrix.cases in spec.json, with their case IDs.
// Instants carry an explicit Eastern offset, so the test gives the same answer in any host time zone.

const BANNER = "Feed hasn't updated since 9:00am"

// "Eastern time": 6am to midnight is 1:00pm, midnight to 6am is 4:00am.
const NOW = {
  "6am to midnight": new Date("2026-11-30T13:00:00-05:00"),
  "Midnight to 6am": new Date("2026-11-30T04:00:00-05:00"),
}

// "Feed older than 3 hours": Yes is 4 hours before now, No is 1 hour before.
const AGE_HOURS = { Yes: 4, No: 1 }

interface MatrixCase {
  id: string
  rule: "R1" | "R2" | "R3"
  eastern: keyof typeof NOW
  older: keyof typeof AGE_HOURS
  banner: boolean
}

const cases: MatrixCase[] = [
  { id: "R1-1", rule: "R1", eastern: "Midnight to 6am", older: "Yes", banner: false },
  { id: "R1-2", rule: "R1", eastern: "Midnight to 6am", older: "No", banner: false },
  { id: "R2-1", rule: "R2", eastern: "6am to midnight", older: "Yes", banner: true },
  { id: "R3-1", rule: "R3", eastern: "6am to midnight", older: "No", banner: false },
]

function feedFor(c: MatrixCase) {
  const generatedAt = new Date(NOW[c.eastern].getTime() - AGE_HOURS[c.older] * 60 * 60_000).toISOString()
  return makeFeed({ generated_at: generatedAt, items: [makeItem()] })
}

describe("decision matrix R1 to R3", () => {
  test("every case of decision_matrix.cases", async () => {
    for (const c of cases) {
      const feed = feedFor(c)
      expect(feedSchemaErrors(feed), `${c.id}: fixture`).toEqual([])
      const fetchFeedFile = vi.fn(() => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 })))

      const { container } = render(<App fetchFeedFile={fetchFeedFile} now={() => NOW[c.eastern]} />)

      // Side effects None: the status line and the one card are as they are without a banner.
      const statusLine = `Updated ${formatClock(new Date(feed.generated_at))} · 1 items · 1 sources`
      expect(await screen.findByText(statusLine), `${c.id}: status line`).toBeInTheDocument()
      expect(container.querySelectorAll('[data-slot="card"]'), `${c.id}: one card`).toHaveLength(1)

      if (c.banner) {
        const alerts = screen.getAllByRole("alert")
        expect(alerts, `${c.id}: one banner`).toHaveLength(1)
        expect(alerts[0], `${c.id}: banner text`).toHaveTextContent(new RegExp(`^${BANNER}$`))
      } else {
        expect(screen.queryByRole("alert"), `${c.id}: no banner`).not.toBeInTheDocument()
        expect(document.body, `${c.id}: no message`).not.toHaveTextContent("Feed hasn't updated")
      }
      cleanup()
    }
  })
})
