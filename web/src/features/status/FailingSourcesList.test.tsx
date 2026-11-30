import { render, screen, within } from "@testing-library/react"
import { FailingSourcesList } from "./FailingSourcesList"

describe("FailingSourcesList", () => {
  test("FR-02: lists each source id and its last error, in the given order", () => {
    const { container } = render(
      <FailingSourcesList
        id="failing-sources"
        sources={[
          { id: "steelers-depot", error: "Could not reach the site" },
          { id: "example-source", error: "HTTP 500" },
        ]}
      />,
    )

    const list = container.querySelector("ul")
    expect(list).toHaveAttribute("id", "failing-sources")
    const rows = within(list as HTMLElement).getAllByRole("listitem")
    expect(rows).toHaveLength(2)
    const [first, second] = rows as [HTMLElement, HTMLElement]
    expect(within(first).getByText("steelers-depot")).toBeInTheDocument()
    expect(within(first).getByText("Could not reach the site")).toBeInTheDocument()
    expect(within(second).getByText("example-source")).toBeInTheDocument()
    expect(within(second).getByText("HTTP 500")).toBeInTheDocument()
  })

  test("FR-02: an error is shown as plain text, never as markup (ADR-0006)", () => {
    const { container } = render(
      <FailingSourcesList
        id="failing-sources"
        sources={[{ id: "steelers-depot", error: "<b>bold</b> & <script>x</script>" }]}
      />,
    )

    expect(screen.getByText("<b>bold</b> & <script>x</script>")).toBeInTheDocument()
    expect(container.querySelector("b")).toBeNull()
    expect(container.querySelector("script")).toBeNull()
  })
})
