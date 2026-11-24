# SLICE-001: Recent items from my sources become one feed file

> Epic: A live feed on my phone (EPIC-001). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** A feed refresh runs against the reader's source list
- **Outcome:** One feed file holds at most 60 recent items from the reader's working sources, newest first, and names any source that failed

## Scope

### In scope

- Reading every source on the reader's source list, in both common news-feed formats (RSS and Atom)
- Turning each source's entries into feed items with a title, link, source, topic, publish time and plain-text teaser
- Leaving out items older than the 36-hour window
- Keeping at most 60 items, newest first
- Naming each source that could not be read, while still building the feed from the rest
- Writing the result as one feed file in the agreed published format
- A refresh mode that reads saved sample feeds instead of the internet

### Out of scope

- Cross-source duplicate and junk removal (Deferred to SLICE-005)
- Quality judging and one-line reasons (Deferred to SLICE-006)
- Ranking by quality and freshness (Deferred to SLICE-007)
- Reddit sources (Deferred to SLICE-012)
- Config checks and weekly feed link checks (Deferred to SLICE-014)
- Pictures on items (Deferred to SLICE-015)

## Preconditions

- The reader's source list exists and names at least one source, each with a topic
- The refresh knows the current time

## Invariants

- **INV-01:** The feed file MUST NOT contain more than 60 items.
- **INV-02:** The feed file MUST NOT contain an item published more than 36 hours before the refresh time.
- **INV-03:** An item teaser MUST be plain text of at most 600 characters.
- **INV-04:** Every item in the feed file MUST carry a normal website link.

## Functional requirements

- **FR-01:** [Event-driven] When a refresh runs, the system SHALL read every source on the reader's source list.
- **FR-02:** [Event-driven] When a refresh finishes reading sources, the system SHALL write one feed file holding the eligible items newest first.
- **FR-03:** [Ubiquitous] The system SHALL give each item its title, link, source name, topic, publish time and teaser.
- **FR-04:** [Unwanted behavior] If a source cannot be reached or does not contain a readable feed, then the system SHALL leave that source out, list it as failing with a one-line reason, and still write the feed file from the other sources.
- **FR-05:** [Unwanted behavior] If an entry has no title or no web link, then the system SHALL leave that entry out.
- **FR-06:** [Event-driven] When the same source lists the same link more than once, the system SHALL keep one item for that link.
- **FR-07:** [Ubiquitous] The system SHALL record in the feed file when it was built, how many items and sources it holds, and which sources failed.
- **FR-08:** [Optional feature] Where the sample-feeds mode is on, the system SHALL read saved sample feeds instead of the internet.

## Acceptance criteria

### Decision matrix

| Rule | Source readable | Entry has title and web link | Entry age (Within 36 hours / Older than 36 hours) | Expected outcome | Side effects | Covers |
|------|-----------------|------------------------------|---------------------------------------------------|------------------|--------------|--------|
| R1   | No              | -                            | -                                                 | Source listed as failing with a reason; other sources still appear | Feed file written without this source | FR-04, FR-07 |
| R2   | Yes             | No                           | -                                                 | Entry not shown; No message shown | None | FR-05, INV-04 |
| R3   | Yes             | Yes                          | Older than 36 hours                               | Entry not shown; No message shown | None | INV-02 |
| R4   | Yes             | Yes                          | Within 36 hours                                   | Item shown with title, link, source, topic, time and teaser | Item added to the feed file | FR-01, FR-02, FR-03 |

### Scenarios

#### AC-01: Recent items from two sources become one newest-first feed

- **Covers:** FR-01, FR-02, FR-03, FR-07, FR-08
- **Given** the source list names "Example Blog" (topic AI) and "Example Sports" (topic NFL) and sample-feeds mode is on
- **And** each sample feed has 3 entries published within the last 10 hours
- **When** a refresh runs
- **Then** the feed file holds 6 items ordered newest first, each with its title, link, source, topic, time and teaser
- **And** the feed file records its build time, 6 items, 2 sources and no failing sources

#### AC-02: A broken source does not stop the feed

- **Covers:** FR-04, FR-07
- **Given** the source list names "Example Blog", whose sample feed is valid, and "Broken Feed", whose sample contains unreadable text
- **When** a refresh runs
- **Then** the feed file holds the items from "Example Blog"
- **And** "Broken Feed" is listed as failing with a one-line reason

#### AC-03: Old items are left out

- **Covers:** INV-02
- **Given** a source has one entry published 2 hours ago and one published 40 hours ago
- **When** a refresh runs
- **Then** only the 2-hour-old item is in the feed file

#### AC-04: The feed stops at 60 items

- **Covers:** INV-01, FR-02
- **Given** the sources together have 75 entries published within the last 36 hours
- **When** a refresh runs
- **Then** the feed file holds exactly the 60 newest items

#### AC-05: Teasers are plain and short

- **Covers:** INV-03
- **Given** an entry's teaser contains page markup, a script and 2,000 characters of text
- **When** a refresh runs
- **Then** that item's teaser is plain text with no markup or script, at most 600 characters long

#### AC-06: Repeated links from one source appear once

- **Covers:** FR-06
- **Given** one source lists the link "https://example.com/story" twice within the window
- **When** a refresh runs
- **Then** the feed file holds one item for "https://example.com/story"

#### AC-07: Entries without a title or web link are skipped

- **Covers:** FR-05, INV-04
- **Given** a source has one entry with no title and one whose link starts with "mailto:"
- **When** a refresh runs
- **Then** neither entry appears in the feed file

## Effects on shipped behaviour

None.

## Dependencies and permissions

- **External dependencies:** The reader's news sources on the internet, which supply the entries (failure: FR-04)
- **Required permissions:** None. The refresh runs on the reader's own behalf with no sign-in.

## Assumptions

- Repeated links within one source count as one item: the reader said "you decide" on this point, and one item per link avoids visible repeats (FR-06).
- An entry without a title or web link is skipped: the reader said "you decide" on this point, and the page cannot show or open such an entry (FR-05).
- The 36-hour window and 60-item limit come from the reader's settings in feeds.yaml (INV-01, INV-02).

## Accepted defaults

- Items older than 36 hours are left out (INV-02).
- The feed holds at most 60 items (INV-01).
- Teasers are cut to 600 characters (INV-03).

## Open questions

- None.
