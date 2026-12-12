import { safeHref } from "./links"

// A made-up user name and password, joined at run time so that no file holds a login in a URL.
const LOGIN = ["reader", "not-real"].join(":")

// INV-01: no link on the page may open the Reddit app, so every reddit.com host goes to old Reddit.
// INV-02: an address that is not a normal web address is never linked.
describe("safeHref sends every reddit.com host to old Reddit (INV-01, INV-02, ADR-0008)", () => {
  test.each([
    ["new.reddit.com", "https://new.reddit.com/r/nfl/comments/abc/t/?x=1#c"],
    ["m.reddit.com", "https://m.reddit.com/r/nfl/comments/abc/t/?x=1#c"],
    ["np.reddit.com", "https://np.reddit.com/r/nfl/comments/abc/t/?x=1#c"],
    ["de.reddit.com", "https://de.reddit.com/r/nfl/comments/abc/t/?x=1#c"],
    ["fr.reddit.com", "https://fr.reddit.com/r/nfl/comments/abc/t/?x=1#c"],
    ["i.reddit.com", "https://i.reddit.com/r/nfl/comments/abc/t/?x=1#c"],
    ["out.reddit.com", "https://out.reddit.com/r/nfl/comments/abc/t/?x=1#c"],
    ["amp.reddit.com", "https://amp.reddit.com/r/nfl/comments/abc/t/?x=1#c"],
    ["an upper-case host", "https://WWW.Reddit.COM/r/nfl/comments/abc/t/?x=1#c"],
    ["a host with a trailing dot", "https://www.reddit.com./r/nfl/comments/abc/t/?x=1#c"],
    ["an http link", "http://reddit.com/r/nfl/comments/abc/t/?x=1#c"],
    ["an http old.reddit.com link", "http://old.reddit.com/r/nfl/comments/abc/t/?x=1#c"],
    [
      "a link with a user name, password and port",
      `https://${LOGIN}@www.reddit.com:8443/r/nfl/comments/abc/t/?x=1#c`,
    ],
  ])("INV-01: %s becomes https://old.reddit.com with the same path, query and fragment", (_name, url) => {
    expect(safeHref(url)).toBe("https://old.reddit.com/r/nfl/comments/abc/t/?x=1#c")
  })

  test.each([
    ["evilreddit.com", "https://evilreddit.com/r/nfl/"],
    ["reddit.com.example.net", "https://reddit.com.example.net/r/nfl/"],
    ["reddit.co", "https://reddit.co/r/nfl/"],
  ])("INV-01: the look-alike host %s comes back unchanged", (_name, url) => {
    expect(safeHref(url)).toBe(url)
  })

  test.each([
    ["javascript scheme", "javascript:alert(1)"],
    ["data scheme", "data:text/html,<script>alert(1)</script>"],
    ["ftp scheme", "ftp://www.reddit.com/r/nfl/"],
    ["a Reddit link with no scheme", "www.reddit.com/r/nfl/"],
  ])("INV-02: %s still gives null", (_name, url) => {
    expect(safeHref(url)).toBeNull()
  })
})
