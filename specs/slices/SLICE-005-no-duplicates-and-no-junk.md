# SLICE-005: No duplicates and no junk

> Epic: The best stuff rises to the top (EPIC-002). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** A feed refresh builds the feed from the reader's sources
- **Outcome:** Each story appears once with a note of other sources, and junk or low-score posts are left out

## Scope

### In scope

- Merging items from different sources that share the same link, ignoring tracking parts, "www" and a trailing slash
- Merging items whose headlines are nearly the same within 24 hours
- Recording which other sources covered a merged story, and showing "+N sources" on its card
- Dropping posts below a source's minimum score
- Dropping picture-only posts and removed posts

### Out of scope

- Judging quality against the reader's interests (Deferred to SLICE-006)
- Per-source filters and keyword mutes in the page (Deferred to SLICE-017)

## Preconditions

- The feed is built from the reader's sources as in SLICE-001
- A source may name a minimum score in the reader's source list

## Invariants

- **INV-01:** The feed MUST NOT show two items for the same story link.
- **INV-02:** A merged item MUST keep the names of every other source that covered it.

## Functional requirements

- **FR-01:** [Event-driven] When two items from different sources share the same link once tracking parts, "www" and a trailing slash are ignored, the system SHALL keep one item and record the other source as also covering it.
- **FR-02:** [Event-driven] When two items published within 24 hours of each other have headlines that share at least 60% of their words, the system SHALL keep one item and record the other source as also covering it.
- **FR-03:** [Ubiquitous] The system SHALL keep, of merged items, the one with more engagement, or the earlier one when engagement is equal or unknown.
- **FR-04:** [Unwanted behavior] If a post's score is below its source's minimum score, then the system SHALL leave it out.
- **FR-05:** [Unwanted behavior] If a post is picture-only or has been removed, then the system SHALL leave it out.
- **FR-06:** [State-driven] While an item has other sources recorded, the system SHALL show "+<n> sources" on its card.

## Acceptance criteria

### Decision matrix

| Rule | Post removed or picture-only | Below source minimum score | Duplicate of a kept item | Expected outcome | Side effects | Covers |
|------|------------------------------|----------------------------|--------------------------|------------------|--------------|--------|
| R1   | Yes                          | -                          | -                        | Post not shown; No message shown | None | FR-05 |
| R2   | No                           | Yes                        | -                        | Post not shown; No message shown | None | FR-04 |
| R3   | No                           | No                         | Yes                      | Story shown once with "+1 sources" | Other source recorded on the kept item | FR-01, FR-02, FR-03, FR-06, INV-01, INV-02 |
| R4   | No                           | No                         | No                       | Item shown on its own | Item added to the feed | INV-01 |

### Scenarios

#### AC-01: The same link from two sources appears once

- **Covers:** FR-01, FR-06, INV-01, INV-02
- **Given** "Example Sports" links "https://www.example.com/trade?utm_source=x" and "Example Daily" links "https://example.com/trade/"
- **When** a refresh runs
- **Then** one item for the trade appears, and its card shows "+1 sources"

#### AC-02: Near-identical headlines merge

- **Covers:** FR-02, FR-03
- **Given** "Steelers trade for star receiver" with 900 engagement and "Steelers trade for a star receiver" with 120 engagement, published 3 hours apart
- **When** a refresh runs
- **Then** one item remains, from the source with 900 engagement

#### AC-03: Headlines far apart in time do not merge

- **Covers:** FR-02
- **Given** two items with the same headline published 30 hours apart
- **When** a refresh runs
- **Then** both items appear

#### AC-04: Low-score posts are dropped

- **Covers:** FR-04
- **Given** a source with a minimum score of 50 has posts scoring 49 and 51
- **When** a refresh runs
- **Then** only the post scoring 51 appears

#### AC-05: Removed and picture-only posts are dropped

- **Covers:** FR-05
- **Given** a source has one removed post and one picture-only post
- **When** a refresh runs
- **Then** neither post appears

## Effects on shipped behaviour

None.

## Dependencies and permissions

- **External dependencies:** None.
- **Required permissions:** None. The refresh runs on the reader's behalf.

## Assumptions

- The 60% headline overlap and 24-hour window come from docs/architecture.md §3.1.

## Accepted defaults

- Headlines sharing at least 60% of their words within 24 hours count as the same story (FR-02).

## Open questions

- None.
