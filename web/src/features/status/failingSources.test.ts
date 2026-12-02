import { failingSources } from "./failingSources"

describe("failingSources", () => {
  test("FR-02: keeps the feeds.yaml id and the error exactly as written, in feed order", () => {
    expect(
      failingSources([
        { id: "steelers-depot", error: "Could not reach the site" },
        { id: "example-source", error: "HTTP 500" },
      ]),
    ).toEqual([
      { id: "steelers-depot", error: "Could not reach the site" },
      { id: "example-source", error: "HTTP 500" },
    ])
  })

  test("FR-02: an optional since is ignored", () => {
    expect(
      failingSources([{ id: "steelers-depot", error: "Timed out", since: "2026-11-30T09:00:00Z" }]),
    ).toEqual([{ id: "steelers-depot", error: "Timed out" }])
  })

  test("FR-02: an entry that is not an object, or lacks a text id or error, is skipped", () => {
    expect(
      failingSources([
        null,
        "steelers-depot",
        42,
        { id: "no-error" },
        { error: "no id" },
        { id: 7, error: "id is a number" },
        { id: "error-is-a-number", error: 7 },
        { id: "kept", error: "Still listed" },
      ]),
    ).toEqual([{ id: "kept", error: "Still listed" }])
  })

  test("FR-03: an empty list gives no sources", () => {
    expect(failingSources([])).toEqual([])
  })
})
