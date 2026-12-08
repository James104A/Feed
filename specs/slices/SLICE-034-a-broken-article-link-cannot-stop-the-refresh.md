# SLICE-034: A broken article link cannot stop the refresh

## Summary

- **Actor:** Reader
- **Trigger:** A feed refresh runs and looks up the preview picture of an item whose article link the page reader cannot turn into a page request
- **Outcome:** The picture lookup counts as failed, the item is shown with no picture and that result is kept, and the refresh completes and builds the feed instead of stopping

## Scope

### In scope

- Treating a picture lookup as failed when the item's article link cannot be turned into a page request: a host that is not a valid address (such as 999.1.1.1), a port that is not a number, a port too long to be a number, or a host name the web's naming rules refuse (such as an emoji domain)
- Treating a picture lookup as failed when reading the article page breaks in another way the page reader does not report as a failed fetch: a broken or already-used page answer, or conflicting cookies
- Recording each such failed lookup as no picture, so the item is not looked up again while it stays in the feed
- Making the picture-lookup wall-clock test's 60-second check give the same result however a page read that the refresh gave up on goes on running afterwards

### Out of scope

- A source link the page reader refuses is listed as a failing source instead of stopping the refresh (Deferred to SLICE-035)

## Preconditions

- SLICE-015 has shipped: a refresh looks up the preview picture of each published item that has no picture and was not looked up before, at most 60 lookups and for at most 60 seconds in a refresh, each page read for at most 5 seconds and to its first 512 KB
- Only items whose link starts with http or https and names a host are kept in the feed, so every link that reaches a picture lookup has passed that check
- "Cannot be turned into a page request" means the page reader refuses the link before anything is sent, because its host, port or host name is not valid
- A picture lookup that fails today for a reported reason (a time-out, a refused connection, an answer other than success, an answer that is cut off) is already recorded as no picture

## Invariants

- **INV-01:** A refresh MUST complete and build the feed whatever an item's article link holds; a picture lookup MUST NOT stop it.
- **INV-02:** Every check the engine tests made before this slice MUST still be made and pass, with none removed, loosened or skipped.
- **INV-03:** Reading a source MUST give the same result it gives today for every source link, including the one-line reason a failing source is listed with.

## Functional requirements

- **FR-01:** [Unwanted behavior] If an item's article link cannot be turned into a page request, then the system SHALL count its picture lookup as failed, show the item with no picture and keep the lookup result as no picture.
- **FR-02:** [Unwanted behavior] If reading an item's article page breaks in a way the page reader does not report as a failed fetch, then the system SHALL count its picture lookup as failed, show the item with no picture and keep the lookup result as no picture.
- **FR-03:** [Event-driven] When a picture lookup in a refresh has failed, the system SHALL go on with the remaining lookups and complete the refresh with the feed built from every item and source as it would be otherwise.
- **FR-04:** [Ubiquitous] The picture-lookup wall-clock test SHALL measure the time a refresh spent on lookups with a test clock that a page read given up by the refresh cannot move.

## Acceptance criteria

### Decision matrix

| Rule | Looked up before | Article link can be turned into a page request | Page read breaks in an unreported way | Expected outcome | Side effects | Covers |
|------|------------------|------------------------------------------------|---------------------------------------|------------------|--------------|--------|
| R1   | Yes              | -                                              | -                                     | Kept result shown, picture or placeholder; refresh completes; No message shown | None | FR-03, INV-01 |
| R2   | No               | No                                             | -                                     | Item shown with no picture; refresh completes and the feed is built | Lookup result kept as no picture | FR-01, FR-03, INV-01 |
| R3   | No               | Yes                                            | Yes                                   | Item shown with no picture; refresh completes and the feed is built | Lookup result kept as no picture | FR-02, FR-03, INV-01 |
| R4   | No               | Yes                                            | No                                    | Lookup works as it does today: preview picture shown when the page has one, otherwise no picture; refresh completes | Lookup result kept | FR-03, INV-02 |

### Scenarios

#### AC-01: An article link with an invalid address does not stop the refresh

- **Covers:** FR-01, FR-03, INV-01
- **Given** a blog source whose feed has one item, "A post", whose article link is "https://999.1.1.1/post" and which has no picture of its own
- **And** that item has never been looked up
- **When** a refresh runs with picture lookups on
- **Then** the refresh completes and the feed it builds is valid
- **And** the item is in the feed with no picture
- **And** the kept lookup result for the item is no picture

#### AC-02: An article link with a port that is not a number does not stop the refresh

- **Covers:** FR-01, FR-03, INV-01
- **Given** the same blog source with one item whose article link is "https://example.com:abc/post"
- **When** a refresh runs with picture lookups on
- **Then** the refresh completes and the feed it builds is valid
- **And** the item is in the feed with no picture and its kept lookup result is no picture

#### AC-03: An article link with an emoji host name does not stop the refresh

- **Covers:** FR-01, FR-03, INV-01
- **Given** the same blog source with one item whose article link has an emoji host name, "https://😀.example/post"
- **When** a refresh runs with picture lookups on
- **Then** the refresh completes and the feed it builds is valid
- **And** the item is in the feed with no picture and its kept lookup result is no picture

#### AC-04: An article link with a 5,000-digit port does not stop the refresh

- **Covers:** FR-01, FR-03, INV-01
- **Given** the same blog source with one item whose article link is "https://example.com:" followed by 5,000 nines and "/post"
- **When** a refresh runs with picture lookups on
- **Then** the refresh completes and the feed it builds is valid
- **And** the item is in the feed with no picture and its kept lookup result is no picture

#### AC-05: A page read that breaks in an unreported way does not stop the refresh

- **Covers:** FR-02, FR-03, INV-01
- **Given** the same blog source with one item whose article link is "https://example.com/post/1"
- **And** reading that article page breaks with a page answer that can no longer be read, which the page reader does not report as a failed fetch
- **When** a refresh runs with picture lookups on
- **Then** the refresh completes and the feed it builds is valid
- **And** the item is in the feed with no picture and its kept lookup result is no picture

#### AC-06: A failed lookup is not tried again in the next refresh

- **Covers:** FR-01, INV-01
- **Given** a refresh at 12:00 kept the lookup result no picture for the item whose article link is "https://999.1.1.1/post"
- **When** the next refresh runs at 12:30 with the same item still in the feed
- **Then** no picture lookup is made for that item
- **And** the item is in the feed with no picture and the refresh completes

#### AC-07: Other items still get their pictures in the same refresh

- **Covers:** FR-03, INV-01
- **Given** a blog source with two items: one whose article link is "https://999.1.1.1/post" and one whose article page "https://example.com/post/2" names the preview picture "https://example.com/preview.jpg"
- **When** a refresh runs with picture lookups on
- **Then** the refresh completes and the feed it builds is valid
- **And** the first item has no picture and the second item shows "https://example.com/preview.jpg"
- **And** both lookup results are kept

#### AC-08: Source reads keep their results

- **Covers:** INV-03
- **Given** a source "example-blog" whose feed address answers "not found", a source "other-blog" that cannot be connected to, and a source "good-blog" with one readable item
- **When** a refresh runs
- **Then** "example-blog" is listed as failing with "The source answered with HTTP status 404"
- **And** "other-blog" is listed as failing with "Could not connect to the source"
- **And** the feed is built with the item from "good-blog"

#### AC-09: The wall-clock check cannot be moved by a given-up page read

- **Covers:** FR-04, INV-02
- **Given** each of the four hostile article pages of the SLICE-015 wall-clock test: a stream of empty pieces, a compressed body of empty blocks, response headers that never end, and a chain of redirects
- **And** a page read the refresh gives up on goes on running for 100 more server steps of 4 seconds each before the time is measured
- **When** a refresh runs with picture lookups on
- **Then** the time the refresh spent on lookups, read from the test clock, is under 60 seconds and the same as when the given-up read stops at once
- **And** the item is in the feed with no picture and its kept lookup result is no picture

#### AC-10: Every earlier engine check still passes

- **Covers:** INV-02
- **Given** the change made by this slice
- **When** the engineer runs the full engine test run
- **Then** every test passes and every check made before this slice is still made, with none removed, loosened or skipped

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-015/FR-02 | kept | AC-07 | A new item with no picture is still looked up once and the result kept, including when its link is broken. |
| SLICE-015/R2 | kept | AC-07 | A page that names a preview picture still has it shown and kept. |
| SLICE-015/R3 | kept | AC-01 | A lookup that finds no picture, now including a broken link, shows the placeholder and keeps the result. |
| SLICE-015/R4 | kept | AC-06 | A kept result is shown again with no new lookup. |
| SLICE-015/INV-02 | kept | AC-06 | A failed lookup is kept, so the item is still looked up at most once. |
| SLICE-015/INV-01 | kept | AC-09 | The wall-clock test still proves lookups end within their limits; only its clock changes. |
| SLICE-001/FR-04 | kept | AC-08 | A source that cannot be reached is still listed as failing with its one-line reason. |

## Dependencies and permissions

- **External dependencies:** Article pages on the web, read for their preview pictures (failure: FR-02)
- **Required permissions:** None. The refresh runs for the reader with no sign-in.

## Assumptions

- The ticket names the fault, the wanted behaviour, the three example links and the non-numeric port, the wall-clock test change, and "No other behaviour change" (.factory/tickets/LOCAL-026.md).
- Cause: the page reader refuses a link such as "https://999.1.1.1/post", "https://example.com:abc/post" or an emoji host name before anything is sent, with an error it does not report as a failed fetch, so the picture lookup lets it through and the refresh stops; reproduced at the integration branch's commit a61a063 (engine/src/feed_engine/fetch.py, engine/src/feed_engine/previews.py).
- The feed keeps any link that starts with http or https and names a host, so such links reach the picture lookup (engine/src/feed_engine/normalize.py, `_is_web_link`).
- The same page reader also refuses a port of 5,000 digits before anything is sent; that case applies the factory rule on bounding values from outside (CLAUDE.md, "Bound what comes from outside").
- The wall-clock test's fake clock moves whenever the hostile server takes a step, including steps a given-up page read goes on taking after the refresh has given up, and the test reads the clock after the refresh returns, so a slow run could measure 60 seconds or more (engine/tests/test_slice015_wall_clock.py).
- Decided without a PM: a source link the page reader refuses is out of scope and deferred to SLICE-035, because the ticket says "No other behaviour change" and asks only for picture lookups; INV-03 keeps source reads as they are.
- Decided without a PM: "similar errors" in the ticket means every error the page reader raises that it does not report as a failed fetch: an invalid link, a broken or already-used page answer, and conflicting cookies (FR-02).
- Decided without a PM: a failed lookup is kept as no picture, the same as a lookup that failed for a reported reason today, so it is not retried while the item stays in the feed (FR-01, FR-02).

## Accepted defaults

- None.

## Open questions

- None.
