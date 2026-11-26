import { fireEvent, render, screen } from "@testing-library/react"
import { TopicChips } from "./TopicChips"

const chips = [
  { id: "nfl", label: "NFL", count: 5 },
  { id: "ai", label: "AI", count: 3 },
]

function renderChips(chosen: string | null, onChoose = vi.fn()) {
  render(<TopicChips chips={chips} chosen={chosen} onChoose={onChoose} />)
  return onChoose
}

function chosenChips(): string[] {
  return screen
    .getAllByRole("radio")
    .filter((chip) => chip.getAttribute("aria-checked") === "true")
    .map((chip) => chip.textContent ?? "")
}

describe("the chip row shows All first, then each topic with its count (FR-01)", () => {
  test("FR-01 the chips are All, then NFL 5, then AI 3, in that order", () => {
    renderChips(null)
    expect(screen.getAllByRole("radio").map((chip) => chip.textContent)).toEqual(["All", "NFL 5", "AI 3"])
  })

  test("FR-01 each chip can be found by its accessible name", () => {
    renderChips(null)
    expect(screen.getByRole("radio", { name: "All" })).toBeInTheDocument()
    expect(screen.getByRole("radio", { name: "NFL 5" })).toBeInTheDocument()
    expect(screen.getByRole("radio", { name: "AI 3" })).toBeInTheDocument()
  })

  test("FR-01 the row is a group named Topics", () => {
    renderChips(null)
    expect(screen.getByRole("group", { name: "Topics" })).toBeInTheDocument()
  })
})

describe("exactly one chip is chosen (INV-02)", () => {
  test("INV-02 with no topic chosen, All is the one chosen chip", () => {
    renderChips(null)
    expect(chosenChips()).toEqual(["All"])
  })

  test("INV-02 with a topic chosen, that chip is the one chosen chip", () => {
    renderChips("nfl")
    expect(chosenChips()).toEqual(["NFL 5"])
    expect(screen.getByRole("radio", { name: "All" })).toHaveAttribute("aria-checked", "false")
  })
})

describe("tapping a chip chooses it (INV-02)", () => {
  test("INV-02 tapping a topic chip calls onChoose with its id", () => {
    const onChoose = renderChips(null)
    fireEvent.click(screen.getByRole("radio", { name: "AI 3" }))
    expect(onChoose).toHaveBeenCalledTimes(1)
    expect(onChoose).toHaveBeenCalledWith("ai")
  })

  test("INV-02 tapping All calls onChoose with null", () => {
    const onChoose = renderChips("nfl")
    fireEvent.click(screen.getByRole("radio", { name: "All" }))
    expect(onChoose).toHaveBeenCalledTimes(1)
    expect(onChoose).toHaveBeenCalledWith(null)
  })

  test("INV-02 tapping the chip that is already chosen calls nothing and keeps it chosen", () => {
    const onChoose = renderChips("nfl")
    fireEvent.click(screen.getByRole("radio", { name: "NFL 5" }))
    expect(onChoose).not.toHaveBeenCalled()
    expect(chosenChips()).toEqual(["NFL 5"])
  })

  test("INV-02 tapping All while All is chosen calls nothing and keeps it chosen", () => {
    const onChoose = renderChips(null)
    fireEvent.click(screen.getByRole("radio", { name: "All" }))
    expect(onChoose).not.toHaveBeenCalled()
    expect(chosenChips()).toEqual(["All"])
  })
})

describe("the row scrolls sideways instead of wrapping (FR-01)", () => {
  test("FR-01 the scroll container has overflow-x-auto and the chip group keeps chips on one line", () => {
    renderChips(null)
    const group = screen.getByRole("group", { name: "Topics" })
    const container = group.closest(".overflow-x-auto")
    expect(container).not.toBeNull()
    const row = container?.querySelector("[data-slot='toggle-group']")
    expect(row).not.toBeNull()
    expect(row).toHaveClass("flex-nowrap", "w-max")
  })
})

describe("chips are neither list items nor links (FR-01)", () => {
  test("FR-01 no chip is an li or an a", () => {
    const { container } = render(<TopicChips chips={chips} chosen={null} onChoose={vi.fn()} />)
    expect(container.querySelector("li")).toBeNull()
    expect(container.querySelector("a")).toBeNull()
    expect(screen.queryAllByRole("listitem")).toEqual([])
    expect(screen.queryAllByRole("link")).toEqual([])
  })
})
