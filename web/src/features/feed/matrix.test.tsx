import { render, screen, waitFor } from "@testing-library/react"
import App from "@/App"
import ac01Fixture from "../../../e2e/fixtures/feed-ac01.json"
import { makeFeed, makeItem, minutesBefore, type FixtureFeed } from "@/test/feedFixture"
import { feedSchemaErrors } from "@/test/schema"

// Decision matrix of SLICE-002, rules R1 to R4 (FR-01, FR-02, FR-04, FR-07, FR-08, INV-04).
// The rows below are the cases of decision_matrix.cases in spec.json, with their case IDs.

const LOAD_ERROR = "Couldn't load your feed. Pull down or reopen Feed to try again."
const EMPTY_MESSAGE = "Nothing new worth your time right now"

// The device clock is fixed at 2:00pm local on 24 Nov 2026; times are built from local
// components so the test passes in any time zone.
const NOW = new Date(2026, 10, 24, 14, 0, 0)
const NEXT_REFRESH = new Date(2026, 10, 25, 7, 0, 0).toISOString()

const TITLE = "Steelers sign a new kicker"
const SOURCE_NAME = "Example Sports"
const TOPIC_LABEL = "NFL"
const AGE = "42m"
const TEASER = "Subscribe to read how Pittsburgh fixed its kicking game."
const SUMMARY = "Pittsburgh added a kicker on a one-year deal."
const BODY_TEXT = "The full paywalled article text that a card must never show."

interface MatrixCase {
  id: string
  rule: "R1" | "R2" | "R3" | "R4"
  feedLoads: boolean
  hasItems: boolean
  paywalled: boolean
}

const cases: MatrixCase[] = [
  { id: "R1-1", rule: "R1", feedLoads: false, hasItems: true, paywalled: true },
  { id: "R1-2", rule: "R1", feedLoads: false, hasItems: true, paywalled: false },
  { id: "R1-3", rule: "R1", feedLoads: false, hasItems: false, paywalled: true },
  { id: "R1-4", rule: "R1", feedLoads: false, hasItems: false, paywalled: false },
  { id: "R2-1", rule: "R2", feedLoads: true, hasItems: false, paywalled: true },
  { id: "R2-2", rule: "R2", feedLoads: true, hasItems: false, paywalled: false },
  { id: "R3-1", rule: "R3", feedLoads: true, hasItems: true, paywalled: true },
  { id: "R4-1", rule: "R4", feedLoads: true, hasItems: true, paywalled: false },
]

/** The feed file the case describes; for R1 it is the content that fails to load. */
function feedFor(c: MatrixCase): FixtureFeed {
  const items = c.hasItems
    ? [
        makeItem({
          title: TITLE,
          source: { id: "example-sports", name: SOURCE_NAME },
          topic: "nfl",
          published_at: minutesBefore(NOW, 42),
          summary: c.paywalled ? TEASER : SUMMARY,
          paywalled: c.paywalled,
          body: c.paywalled ? BODY_TEXT : null,
        }),
      ]
    : []
  return makeFeed({
    items,
    topics: [{ id: "nfl", label: TOPIC_LABEL }],
    next_refresh_at: NEXT_REFRESH,
  })
}

/** The four ways the feed file fails to load, one per R1 case, over the case's would-be content. */
const loadFailures: Record<string, (feed: FixtureFeed) => Promise<Response>> = {
  "R1-1": () => Promise.reject(new TypeError("Failed to fetch")),
  "R1-2": (feed) => Promise.resolve(new Response(JSON.stringify(feed), { status: 404 })),
  "R1-3": (feed) => Promise.resolve(new Response(JSON.stringify(feed), { status: 500 })),
  "R1-4": () => Promise.resolve(new Response("this is not json", { status: 200 })),
}

function fetchFor(c: MatrixCase): (path: string) => Promise<Response> {
  const feed = feedFor(c)
  const respond = c.feedLoads
    ? () => Promise.resolve(new Response(JSON.stringify(feed), { status: 200 }))
    : () => loadFailures[c.id]!(feed)
  return vi.fn(respond)
}

function cardsIn(container: HTMLElement): HTMLElement[] {
  return Array.from(container.querySelectorAll<HTMLElement>('[data-slot="card"]'))
}

describe("decision matrix R1 to R4", () => {
  test.each(cases)("$id: $rule", async (c) => {
    const { container } = render(<App fetchFeedFile={fetchFor(c)} now={() => NOW} />)

    if (c.rule === "R1") {
      // FR-07: any load failure shows the friendly message and adds no card.
      await waitFor(() => expect(document.body).toHaveTextContent(LOAD_ERROR))
      expect(cardsIn(container)).toHaveLength(0)
      return
    }

    if (c.rule === "R2") {
      // FR-08: an empty feed says so and names the next refresh time; no card is added.
      await waitFor(() => expect(document.body).toHaveTextContent(EMPTY_MESSAGE))
      expect(document.body).toHaveTextContent("Next refresh ~7:00am")
      expect(cardsIn(container)).toHaveLength(0)
      return
    }

    // R3 and R4 (FR-01, FR-02): one card with title, source, topic label, age and summary.
    await waitFor(() => expect(cardsIn(container)).toHaveLength(1))
    const card = cardsIn(container)[0]!
    expect(card).toHaveTextContent(TITLE)
    expect(card).toHaveTextContent(SOURCE_NAME)
    expect(card).toHaveTextContent(TOPIC_LABEL)
    expect(card).toHaveTextContent(AGE)
    expect(document.body).not.toHaveTextContent(LOAD_ERROR)

    if (c.rule === "R3") {
      // FR-04, INV-04: the teaser and a Paywall badge; nothing of the body.
      expect(card).toHaveTextContent(TEASER)
      expect(screen.getByText("Paywall")).toBeInTheDocument()
      expect(card).toContainElement(screen.getByText("Paywall"))
      expect(document.body).not.toHaveTextContent(BODY_TEXT)
    } else {
      expect(card).toHaveTextContent(SUMMARY)
      expect(screen.queryByText("Paywall")).not.toBeInTheDocument()
    }
  })
})

describe("test fixtures match the feed.json contract (ADR-0010, ADR-0011)", () => {
  test.each(cases)("$id fixture validates against contracts/feed.schema.json", (c) => {
    expect(feedSchemaErrors(feedFor(c))).toEqual([])
  })

  test("web/e2e/fixtures/feed-ac01.json validates against contracts/feed.schema.json", () => {
    expect(feedSchemaErrors(ac01Fixture)).toEqual([])
  })

  test("the validator rejects a feed that breaks the contract", () => {
    expect(feedSchemaErrors({ ...feedFor(cases[7]!), version: 2 })).not.toEqual([])
  })
})
