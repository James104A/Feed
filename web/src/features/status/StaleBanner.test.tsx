import { render, screen } from "@testing-library/react"
import { StaleBanner } from "./StaleBanner"

describe("StaleBanner", () => {
  test("FR-01 INV-01: shows the banner for a stale daytime feed and nothing when fresh or overnight", () => {
    const built = "2026-11-30T09:00:00-05:00"

    const stale = render(<StaleBanner generatedAt={built} now={new Date("2026-11-30T13:00:00-05:00")} />)
    const banner = screen.getByRole("alert")
    expect(banner).toHaveTextContent(/^Feed hasn't updated since 9:00am$/)
    stale.unmount()

    const fresh = render(<StaleBanner generatedAt={built} now={new Date("2026-11-30T11:00:00-05:00")} />)
    expect(fresh.container).toBeEmptyDOMElement()
    expect(screen.queryByRole("alert")).not.toBeInTheDocument()
    fresh.unmount()

    const overnight = render(<StaleBanner generatedAt={built} now={new Date("2026-12-01T04:00:00-05:00")} />)
    expect(overnight.container).toBeEmptyDOMElement()
    expect(screen.queryByRole("alert")).not.toBeInTheDocument()
  })
})
