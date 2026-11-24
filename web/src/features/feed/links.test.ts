import { safeHref } from "./links"

describe("safeHref (FR-03, ADR-0006, ADR-0008)", () => {
  test.each([
    ["http URL", "http://example.com/story", "http://example.com/story"],
    ["https URL", "https://example.com/story?a=1#top", "https://example.com/story?a=1#top"],
  ])("returns a %s unchanged", (_name, url, expected) => {
    expect(safeHref(url)).toBe(expected)
  })

  test.each([
    ["javascript scheme", "javascript:alert(1)"],
    ["uppercase javascript scheme", "JAVASCRIPT:alert(1)"],
    ["data scheme", "data:text/html,<script>alert(1)</script>"],
    ["relative path", "/story/1"],
    ["scheme-less host", "example.com/story"],
    ["empty string", ""],
    ["ftp scheme", "ftp://example.com/file"],
  ])("returns null for a %s", (_name, url) => {
    expect(safeHref(url)).toBeNull()
  })

  test.each([
    [
      "reddit.com",
      "https://reddit.com/r/steelers/comments/abc123/title/",
      "https://old.reddit.com/r/steelers/comments/abc123/title/",
    ],
    [
      "www.reddit.com",
      "https://www.reddit.com/r/steelers/comments/abc123/title/?x=1",
      "https://old.reddit.com/r/steelers/comments/abc123/title/?x=1",
    ],
  ])("rewrites a %s URL to the same path on old.reddit.com", (_name, url, expected) => {
    expect(safeHref(url)).toBe(expected)
  })

  test("leaves old.reddit.com and look-alike hosts alone", () => {
    expect(safeHref("https://old.reddit.com/r/nfl/")).toBe("https://old.reddit.com/r/nfl/")
    expect(safeHref("https://notreddit.com/r/nfl/")).toBe("https://notreddit.com/r/nfl/")
  })
})
