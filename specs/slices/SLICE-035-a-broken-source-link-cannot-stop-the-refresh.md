# SLICE-035: A broken source link cannot stop the refresh

## Summary

- **Actor:** Reader
- **Trigger:** A feed refresh runs and reads a source whose link the web reader cannot turn into a request, or whose read breaks with an error the web reader does not report as a failed fetch
- **Outcome:** That source is listed as failing with a one-line reason naming the kind of error, and the refresh completes and writes the feed from the other sources instead of stopping

## Scope

### In scope

- Listing a source as failing, instead of stopping the refresh, when its link cannot be turned into a request: a host that is not a valid address (such as 999.1.1.1), a port that is not a number, a port too long to be a number, or a host name the web's naming rules refuse (such as an emoji domain)
- Listing a source as failing when reading it breaks with any other error of the web reader's own kinds that the web reader does not report as a failed fetch, such as an already-used answer or conflicting cookies, including kinds a later version of the web reader adds
- The same for every way a Reddit source is read
- Counting a picture lookup as failed when reading an article page breaks with any error of the web reader's own kinds, not only the kinds SLICE-034 named
- Replacing the SLICE-034 check that pinned a refused source link stopping the source read with a check that the source is listed as failing
- Making the SLICE-034 wall-clock check compare against a run where the given-up page read stops at once, as its scenario says, and making the SLICE-034 rule R1 check assert that no source is listed as failing
- Tidying the SLICE-034 test helpers: using or removing the unused list of broken links and the unread outcome fields of the decision matrix cases, and correcting the description of the page reader that says every failure is a failed fetch

### Out of scope

- None.

## Preconditions

- SLICE-001 has shipped: a source that cannot be reached or read is left out, listed as failing with a one-line reason, and the feed is still written from the other sources
- SLICE-034 has shipped: an article link the web reader refuses, or a page read that breaks in an unreported way, counts as a failed picture lookup and is kept as no picture
- The source list accepts any text as a source link; nothing checks a link before the refresh reads it
- "The web reader" is the part of the refresh that reads sources and article pages from the web
- "Cannot be turned into a request" means the web reader refuses the link before anything is sent, because its host, port or host name is not valid
- "The kind of error" is the web reader's own short name for the error, such as InvalidURL, and nothing else from the error

## Invariants

- **INV-01:** A refresh MUST complete and write the feed file whatever a source's link holds and whatever error of the web reader's own kinds a source read raises.
- **INV-02:** The reason a source is listed as failing with MUST be one line of at most 300 characters and MUST NOT contain the source's link or any text of the error other than the kind of error.
- **INV-03:** Every check the engine tests made before this slice MUST still be made and pass, with none removed, loosened or skipped, except the SLICE-034 check that a refused source link stops the source read, which AC-13 replaces.
- **INV-04:** A source whose read succeeds, or fails for a reason the web reader reports today, MUST be listed with the same items or the same reason it gets today.

## Functional requirements

- **FR-01:** [Unwanted behavior] If a source's link cannot be turned into a request, then the system SHALL leave that source out and list it as failing with "The source could not be fetched (<error kind>)".
- **FR-02:** [Unwanted behavior] If reading a source breaks with an error of the web reader's own kinds that the web reader does not report as a failed fetch, then the system SHALL leave that source out and list it as failing with "The source could not be fetched (<error kind>)".
- **FR-03:** [Event-driven] When a source has been listed as failing because its link was refused or its read broke, the system SHALL go on reading the remaining sources and write the feed file from them.
- **FR-04:** [Unwanted behavior] If every way of reading a Reddit source breaks with an error of the web reader's own kinds that the web reader does not report as a failed fetch, then the system SHALL list the subreddit as failing with "Reddit refused or could not be reached: The source could not be fetched (<error kind>)".
- **FR-05:** [Unwanted behavior] If reading an item's article page breaks with any error of the web reader's own kinds, then the system SHALL count its picture lookup as failed, show the item with no picture and keep the lookup result as no picture.
- **FR-06:** [Ubiquitous] The picture-lookup wall-clock test SHALL check that the lookup time it measures for each hostile page equals the time measured for the same page when the given-up page read stops at once.
- **FR-07:** [Ubiquitous] The SLICE-034 decision matrix test SHALL check, for every case of its rule R1, that no source is listed as failing.

## Acceptance criteria

### Decision matrix

| Rule | Source link can be turned into a request | Source read breaks in an unreported way | Expected outcome | Side effects | Covers |
|------|------------------------------------------|-----------------------------------------|------------------|--------------|--------|
| R1   | No                                       | -                                       | Source listed as failing with "The source could not be fetched (<error kind>)"; refresh completes and other sources still appear | Feed file written without this source | FR-01, FR-03, INV-01, INV-02 |
| R2   | Yes                                      | Yes                                     | Source listed as failing with "The source could not be fetched (<error kind>)"; refresh completes and other sources still appear | Feed file written without this source | FR-02, FR-03, INV-01, INV-02 |
| R3   | Yes                                      | No                                      | Source read as it is today: its items appear, or it is listed as failing with today's reason | Feed file written | FR-03, INV-04 |

### Scenarios

#### AC-01: A source link with an invalid address does not stop the refresh

- **Covers:** FR-01, FR-03, INV-01, INV-02
- **Given** a source "broken-blog" whose link is "https://999.1.1.1/feed.xml" and a source "good-blog" with one readable item
- **When** a refresh runs
- **Then** the refresh completes and the feed it writes is valid
- **And** "broken-blog" is listed as failing with "The source could not be fetched (InvalidURL)"
- **And** the item from "good-blog" is in the feed

#### AC-02: A source link with a port that is not a number does not stop the refresh

- **Covers:** FR-01, FR-03, INV-01, INV-02
- **Given** a source "broken-blog" whose link is "https://example.com:abc/feed.xml" and the same "good-blog"
- **When** a refresh runs
- **Then** "broken-blog" is listed as failing with "The source could not be fetched (InvalidURL)"
- **And** the item from "good-blog" is in the feed and the feed is valid

#### AC-03: A source link with an emoji host name does not stop the refresh

- **Covers:** FR-01, FR-03, INV-01, INV-02
- **Given** a source "broken-blog" whose link is "https://😀.example/feed.xml" and the same "good-blog"
- **When** a refresh runs
- **Then** "broken-blog" is listed as failing with "The source could not be fetched (InvalidURL)"
- **And** the item from "good-blog" is in the feed and the feed is valid

#### AC-04: A source link with a 5,000-digit port does not stop the refresh and its reason stays short

- **Covers:** FR-01, FR-03, INV-01, INV-02
- **Given** a source "broken-blog" whose link is "https://example.com:" followed by 5,000 nines and "/feed.xml", and the same "good-blog"
- **When** a refresh runs
- **Then** "broken-blog" is listed as failing with "The source could not be fetched (InvalidURL)"
- **And** that reason is one line of at most 300 characters with none of the port's digits in it
- **And** the item from "good-blog" is in the feed and the feed is valid

#### AC-05: A source read that breaks with an already-used answer does not stop the refresh

- **Covers:** FR-02, FR-03, INV-01, INV-02
- **Given** a source "broken-blog" whose link is "https://example.com/feed.xml" and whose answer breaks while it is read because it can no longer be read
- **And** the same "good-blog"
- **When** a refresh runs
- **Then** "broken-blog" is listed as failing with "The source could not be fetched (StreamConsumed)"
- **And** the item from "good-blog" is in the feed and the feed is valid

#### AC-06: Every kind of web reader error lists the source as failing

- **Covers:** FR-01, FR-02, FR-03, INV-01, INV-02
- **Given** a source "broken-blog" whose read breaks with one error of the web reader's own kinds, taken in turn for every kind the web reader has that it does not report as a failed fetch and for a kind a later version adds
- **And** the same "good-blog"
- **When** a refresh runs for each kind
- **Then** each refresh completes, the feed it writes is valid and holds the item from "good-blog"
- **And** "broken-blog" is listed as failing with a one-line reason of at most 300 characters that names that kind of error

#### AC-07: The refresh command completes with broken source links in the source list

- **Covers:** FR-01, FR-03, INV-01
- **Given** a source list naming four sources whose links are the invalid address, the port that is not a number, the emoji host name and the 5,000-digit port, and one source "good-blog" with one readable item
- **When** the reader runs the refresh command
- **Then** the command ends successfully and writes a valid feed file holding the item from "good-blog"
- **And** its summary lists the four broken sources as failing, each with "The source could not be fetched (InvalidURL)" in the feed file

#### AC-08: A Reddit source whose every read breaks is listed as failing

- **Covers:** FR-04, FR-03, INV-01
- **Given** a Reddit source for the subreddit "steelers" whose sign-in, listing and public feed reads all break with an already-used answer
- **And** the same "good-blog"
- **When** a refresh runs with the Reddit reader on
- **Then** the subreddit is listed as failing with "Reddit refused or could not be reached: The source could not be fetched (StreamConsumed)"
- **And** the item from "good-blog" is in the feed and the feed is valid

#### AC-09: Any web reader error in a page read counts as a failed picture lookup

- **Covers:** FR-05, INV-01
- **Given** a blog source with one item whose article link is "https://example.com/post/1" and which has never been looked up
- **And** reading that article page breaks with one error of the web reader's own kinds, taken in turn for every kind the web reader has and for a kind a later version adds
- **When** a refresh runs with picture lookups on for each kind
- **Then** each refresh completes and the feed it builds is valid
- **And** the item is in the feed with no picture and its kept lookup result is no picture

#### AC-10: Sources read today keep their results next to a broken source link

- **Covers:** INV-04, FR-03
- **Given** a source "broken-blog" whose link is "https://999.1.1.1/feed.xml", a source "example-blog" whose feed address answers "not found", a source "other-blog" that cannot be connected to, and the same "good-blog"
- **When** a refresh runs
- **Then** "broken-blog" is listed as failing with "The source could not be fetched (InvalidURL)"
- **And** "example-blog" is listed as failing with "The source answered with HTTP status 404"
- **And** "other-blog" is listed as failing with "Could not connect to the source"
- **And** the item from "good-blog" is in the feed

#### AC-11: The wall-clock check compares against a given-up read that stops at once

- **Covers:** FR-06, INV-03
- **Given** each of the four hostile article pages of the SLICE-015 wall-clock test
- **And** a page read the refresh gives up on goes on running for 100 more server steps of 4 seconds each before the time is measured
- **When** a refresh runs with picture lookups on, and again with the given-up read stopping at once
- **Then** the time the refresh spent on lookups is under 60 seconds and the same in both runs
- **And** the item is in the feed with no picture and its kept lookup result is no picture

#### AC-12: A kept picture result shows no failing source

- **Covers:** FR-07, INV-03
- **Given** each case of SLICE-034 rule R1: an item looked up before, whatever its link holds and however its page read would go
- **When** a refresh runs with picture lookups on
- **Then** the kept result is shown and the refresh completes
- **And** no source is listed as failing

#### AC-13: The source read of a refused link now lists the source as failing

- **Covers:** FR-01, INV-03
- **Given** the source "bad" whose link is "https://999.1.1.1/feed.xml"
- **When** the source is read
- **Then** the read is refused as a failed fetch with "The source could not be fetched (InvalidURL)" instead of stopping with the web reader's own error
- **And** no request is sent

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-034/INV-03 | replaced | FR-01 | The ticket asks for exactly this change; SLICE-034 kept the source read unchanged only to defer it to SLICE-035. Reasons for sources read today are kept by INV-04. |
| SLICE-001/FR-04 | kept | AC-10 | A source that cannot be reached or read is still left out and listed with its one-line reason. |
| SLICE-001/R1 | kept | AC-01 | An unreadable source is listed as failing and the other sources still appear. |
| SLICE-001/FR-07 | kept | AC-07 | The feed file still records which sources failed. |
| SLICE-011/FR-02 | kept | AC-01 | Each failing source still carries its last error, now including a refused link. |
| SLICE-012/FR-04 | kept | AC-08 | A subreddit Reddit refuses is still listed as failing and the refresh continues. |
| SLICE-012/R3 | kept | AC-08 | The rest of the feed still appears when Reddit cannot be read. |
| SLICE-026/INV-05 | kept | AC-04 | The new reason is exactly one line. |
| SLICE-034/FR-02 | kept | AC-09 | A page read that breaks in an unreported way still counts as a failed lookup, now for every kind of error. |
| SLICE-034/R3 | kept | AC-09 | Such an item is still shown with no picture and the result kept. |
| SLICE-034/FR-04 | kept | AC-11 | The wall-clock test still uses a clock a given-up read cannot move. |
| SLICE-034/R1 | kept | AC-12 | A kept result is still shown with no message. |

## Dependencies and permissions

- **External dependencies:** Source feeds on the web, read for their items (failure: FR-02); Reddit, read for a subreddit's posts (failure: FR-04); article pages on the web, read for their preview pictures (failure: FR-05)
- **Required permissions:** None. The refresh runs for the reader with no sign-in.

## Assumptions

- The ticket names the fault, the wanted behaviour, the four example links, the tests through the refresh or the command, the replacement of the SLICE-034 check, the handling of every kind of web reader error on both the source read and the page read with the reason limited to the kind of error, and the tidying of the SLICE-034 tests, and says "No other behaviour change" (.factory/tickets/LOCAL-027.md).
- Cause: the web reader refuses each of the four example links before anything is sent with an error it does not report as a failed fetch (InvalidURL), and the source read lets it through, so the refresh stops; reproduced at commit de2c463 (engine/src/feed_engine/fetch.py, `HttpFetcher.fetch` and `_read`; engine/src/feed_engine/refresh.py, `run_refresh`).
- The web reader's error kinds outside those it reports as a failed fetch are, today, InvalidURL, CookieConflict and StreamError with its four narrower kinds (the installed web reader library, version 0.28.1).
- The source list copies a source's link as written, with no check (engine/src/feed_engine/config.py).
- The reason "The source could not be fetched (<error kind>)" is the one the source read already gives for other unexpected fetch errors (engine/src/feed_engine/fetch.py, `_read`), and Reddit adds "Reddit refused or could not be reached: " before its last reason (engine/src/feed_engine/sources/reddit.py).
- SLICE-034's test `test_inv03_a_source_with_an_invalid_address_is_still_refused_by_the_source_read` pins today's crash; AC-13 replaces it (engine/tests/test_slice034_scenarios.py).
- The 5,000-digit port case applies the factory rule on bounding values from outside (CLAUDE.md, "Bound what comes from outside").
- Decided without a PM: the ticket names SLICE-034/INV-03 for replacement and asks for the T09 check to be updated, so replacing that shipped rule is the ticket's own decision, not an unresolved conflict; the other shipped rules found are kept.
- Decided without a PM: a refused source link uses the source read's existing wording "The source could not be fetched (<error kind>)", the product's voice for an unexpected fetch error, because the ticket asks for the reason to name only the kind of error.
- Decided without a PM: "any error of the web reader's own kinds" includes kinds a later version of the web reader adds, so the protection does not depend on a fixed list, as the ticket asks; errors from outside the web reader are not changed (No other behaviour change).
- Decided without a PM: the SLICE-034 list of broken links is reused for the new source scenarios rather than removed, and the unread outcome fields of the SLICE-034 decision matrix cases are removed, because no check reads them and removing them removes no check (INV-03).

## Accepted defaults

- None.

## Open questions

- None.
