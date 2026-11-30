import { FakeIntersectionObserver, NOT_WATCHED, isWatched, waitUntilWatched } from "./fakeViewing"

// The shared wait for "the page is watching this card" (SLICE-027).

function makeCard(): { card: HTMLElement; inner: HTMLElement } {
  const card = document.createElement("li")
  const inner = document.createElement("a")
  card.append(inner)
  document.body.append(card)
  return { card, inner }
}

beforeEach(() => {
  FakeIntersectionObserver.reset()
})

afterEach(() => {
  document.body.replaceChildren()
  FakeIntersectionObserver.reset()
})

// The cases are copied from decision_matrix.cases in spec.json.
const cases = [
  {
    id: "R1-1",
    watching: "From the start",
    outcome: "The wait ends at once and the show reaches the page; No message shown",
  },
  {
    id: "R2-1",
    watching: "Within 1 second",
    outcome: "The wait ends when the page starts watching and the show reaches the page; No message shown",
  },
  {
    id: "R3-1",
    watching: "Not within 1 second",
    outcome: 'The wait fails with "The page never started watching this card"',
  },
] as const

describe("waiting until the page watches a card", () => {
  // Matrix R1, R2, R3 (FR-01, FR-02, FR-04, INV-01, INV-02, INV-03, INV-04).
  test.each(cases)("$id: page watching the card $watching", async ({ id }) => {
    const { card, inner } = makeCard()
    const callback = vi.fn()
    const observer = new FakeIntersectionObserver(callback)

    if (id === "R1-1") {
      observer.observe(inner)
      await waitUntilWatched(card)
      expect(isWatched(card)).toBe(true)
      FakeIntersectionObserver.show(inner, 0.5)
      expect(callback).toHaveBeenCalledTimes(1)
      expect(callback.mock.calls[0]?.[0][0].target).toBe(inner)
    } else if (id === "R2-1") {
      setTimeout(() => {
        observer.observe(inner)
      }, 50)
      expect(isWatched(card)).toBe(false)
      await waitUntilWatched(card)
      expect(isWatched(card)).toBe(true)
      FakeIntersectionObserver.show(inner, 0.5)
      expect(callback).toHaveBeenCalledTimes(1)
      expect(callback.mock.calls[0]?.[0][0].target).toBe(inner)
    } else {
      expect(NOT_WATCHED).toBe("The page never started watching this card")
      await expect(waitUntilWatched(card)).rejects.toThrow(NOT_WATCHED)
      expect(callback).not.toHaveBeenCalled()
    }
  })

  // FR-02: "watched" means the card itself or an element inside it is observed.
  test("FR-02: the card itself being observed counts as watched", () => {
    const { card } = makeCard()
    new FakeIntersectionObserver(vi.fn()).observe(card)
    expect(isWatched(card)).toBe(true)
  })

  test("FR-02: an element outside the card is not the card being watched", () => {
    const { card } = makeCard()
    const outside = document.createElement("p")
    document.body.append(outside)
    new FakeIntersectionObserver(vi.fn()).observe(outside)
    expect(isWatched(card)).toBe(false)
  })

  test("FR-02: a card stops being watched after unobserve", () => {
    const { card, inner } = makeCard()
    const observer = new FakeIntersectionObserver(vi.fn())
    observer.observe(inner)
    expect(isWatched(card)).toBe(true)
    observer.unobserve(inner)
    expect(isWatched(card)).toBe(false)
  })

  test("FR-02: a card stops being watched after disconnect", () => {
    const { card, inner } = makeCard()
    const observer = new FakeIntersectionObserver(vi.fn())
    observer.observe(inner)
    expect(isWatched(card)).toBe(true)
    observer.disconnect()
    expect(isWatched(card)).toBe(false)
  })

  test("FR-02: a card stops being watched after the fake observers are reset", () => {
    const { card, inner } = makeCard()
    new FakeIntersectionObserver(vi.fn()).observe(inner)
    expect(isWatched(card)).toBe(true)
    FakeIntersectionObserver.reset()
    expect(isWatched(card)).toBe(false)
  })

  // AC-06 A card the page never watches fails the test (FR-02, FR-04).
  test("AC-06: a card no observer watches fails after about 1 second, naming the cause", async () => {
    const { card } = makeCard()
    // Given an observer exists for the page but it never observes this card
    new FakeIntersectionObserver(vi.fn())

    // When a test waits for the page to watch the card
    const started = performance.now()
    const outcome = await waitUntilWatched(card).then(
      () => undefined,
      (error: unknown) => error,
    )
    const waited = performance.now() - started

    // Then after 1 second the test fails with the cause named
    expect(outcome).toBeInstanceOf(Error)
    expect((outcome as Error).message).toBe("The page never started watching this card")
    expect(waited).toBeGreaterThanOrEqual(900)
    expect(waited).toBeLessThan(2000)
  })
})
