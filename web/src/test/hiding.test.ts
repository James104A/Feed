import { NOT_LISTENING, trackHiding } from "@/test/hiding"

// The shared wait for "the page is listening for Feed being hidden or closed" (SLICE-033).

const onHide = vi.fn()
const onVisibility = vi.fn()

function listen(): void {
  window.addEventListener("pagehide", onHide)
  document.addEventListener("visibilitychange", onVisibility)
}

afterEach(() => {
  window.removeEventListener("pagehide", onHide)
  document.removeEventListener("visibilitychange", onVisibility)
  onHide.mockClear()
  onVisibility.mockClear()
  vi.restoreAllMocks()
})

// The cases are copied from decision_matrix.cases in spec.json.
const cases = [
  {
    id: "R1-1",
    listening: "From the start",
    outcome: "The wait ends at once and the hide reaches the page; No message shown",
  },
  {
    id: "R2-1",
    listening: "Within 1 second",
    outcome: "The wait ends when the page starts listening and the hide reaches the page; No message shown",
  },
  {
    id: "R3-1",
    listening: "Not within 1 second",
    outcome: 'The test fails with "The page never started listening for Feed being hidden"',
  },
] as const

describe("waiting until the page listens for Feed being hidden", () => {
  // Matrix R1, R2, R3 (FR-01, FR-02, FR-03, INV-01, INV-02, INV-03, INV-04).
  test.each(cases)("$id: page listening $listening", async ({ id }) => {
    const hiding = trackHiding()

    if (id === "R1-1") {
      listen()
      await hiding.waitUntilListening()
      expect(hiding.isListening()).toBe(true)
      window.dispatchEvent(new Event("pagehide"))
      expect(onHide).toHaveBeenCalledTimes(1)
    } else if (id === "R2-1") {
      setTimeout(listen, 50)
      expect(hiding.isListening()).toBe(false)
      await hiding.waitUntilListening()
      expect(hiding.isListening()).toBe(true)
      window.dispatchEvent(new Event("pagehide"))
      expect(onHide).toHaveBeenCalledTimes(1)
    } else {
      expect(NOT_LISTENING).toBe("The page never started listening for Feed being hidden")
      await expect(hiding.waitUntilListening()).rejects.toThrow(NOT_LISTENING)
      expect(onHide).not.toHaveBeenCalled()
    }
  })

  // FR-02: "listening" needs both a live pagehide listener and a live visibilitychange listener.
  test("FR-02: only a pagehide listener is not listening", () => {
    const hiding = trackHiding()
    window.addEventListener("pagehide", onHide)
    expect(hiding.isListening()).toBe(false)
  })

  test("FR-02: only a visibilitychange listener is not listening", () => {
    const hiding = trackHiding()
    document.addEventListener("visibilitychange", onVisibility)
    expect(hiding.isListening()).toBe(false)
  })

  test("FR-02: removing the pagehide listener stops the page listening", () => {
    const hiding = trackHiding()
    listen()
    expect(hiding.isListening()).toBe(true)
    window.removeEventListener("pagehide", onHide)
    expect(hiding.isListening()).toBe(false)
  })

  test("FR-02: removing the visibilitychange listener stops the page listening", () => {
    const hiding = trackHiding()
    listen()
    expect(hiding.isListening()).toBe(true)
    document.removeEventListener("visibilitychange", onVisibility)
    expect(hiding.isListening()).toBe(false)
  })

  // AC-04 A page that never listens fails the test (FR-02, FR-03).
  test("AC-04: a page that never listens fails after about 1 second, naming the cause", async () => {
    // Given a test page that is not listening for Feed being hidden or closed
    const hiding = trackHiding()

    // When a test waits for the page to listen
    const started = performance.now()
    const outcome = await hiding.waitUntilListening().then(
      () => undefined,
      (error: unknown) => error,
    )
    const waited = performance.now() - started

    // Then after 1 second the test fails with the cause named
    expect(outcome).toBeInstanceOf(Error)
    expect((outcome as Error).message).toBe("The page never started listening for Feed being hidden")
    expect(waited).toBeGreaterThanOrEqual(900)
    expect(waited).toBeLessThan(2000)
  })
})
