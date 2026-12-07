# SLICE-015: Cards show pictures

> Epic: Polish (EPIC-005). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** The reader scrolls the feed
- **Outcome:** Cards show a thumbnail from the feed or the article's preview picture, with a topic placeholder otherwise and no page jumps

## Scope

### In scope

- Showing a feed or Reddit preview picture as a thumbnail that loads only when near the screen
- Looking up an article's preview picture once, for items in the feed, within a per-refresh limit
- A topic placeholder when there is no picture
- Fixed-shape picture boxes so nothing jumps while loading

### Out of scope

- A full-screen picture viewer (Deferred to SLICE-024)

## Preconditions

- The feed page shows cards as in SLICE-002

## Invariants

- **INV-01:** A refresh MUST NOT look up more than 60 article preview pictures.
- **INV-02:** An item's preview picture MUST be looked up at most once.
- **INV-03:** Every picture box MUST keep its size while the picture loads.

## Functional requirements

- **FR-01:** [State-driven] While an item has a picture, the system SHALL show it as a thumbnail that loads only when the card is near the screen.
- **FR-02:** [Event-driven] When a refresh finds a feed item with no picture that it has not looked up before, the system SHALL look up the article's preview picture and keep the result.
- **FR-03:** [Unwanted behavior] If an item has no picture or its picture fails to load, then the system SHALL show a placeholder for its topic.

## Acceptance criteria

### Decision matrix

| Rule | Picture in feed | Looked up before | Preview found | Expected outcome | Side effects | Covers |
|------|-----------------|------------------|---------------|------------------|--------------|--------|
| R1   | Yes             | -                | -             | Thumbnail shown | None | FR-01 |
| R2   | No              | No               | Yes           | Preview picture shown | Picture kept for later refreshes | FR-02, INV-02 |
| R3   | No              | No               | No            | Topic placeholder shown | Lookup result kept | FR-02, FR-03 |
| R4   | No              | Yes              | -             | Kept result shown, picture or placeholder | None | INV-02 |

### Scenarios

#### AC-01: A feed picture shows as a thumbnail

- **Covers:** FR-01, INV-03
- **Given** an item with the picture "https://example.com/a.jpg"
- **When** its card comes near the screen
- **Then** the thumbnail loads inside a box that keeps its size

#### AC-02: A preview picture is found once

- **Covers:** FR-02, INV-02
- **Given** an item with no picture whose article has a preview picture
- **When** two refreshes run
- **Then** the preview is looked up once and shown on both

#### AC-03: No picture shows a placeholder

- **Covers:** FR-03
- **Given** an item in topic AI with no picture anywhere
- **When** the reader opens Feed
- **Then** the card shows the AI placeholder

#### AC-04: Lookups are limited

- **Covers:** INV-01
- **Given** 90 items with no pictures
- **When** a refresh runs
- **Then** at most 60 previews are looked up

## Effects on shipped behaviour

None.

## Dependencies and permissions

- **External dependencies:** Article websites, which supply preview pictures (failure: FR-03)
- **Required permissions:** None. Lookups run on the reader's behalf.

## Assumptions

- The 60-lookup limit matches the feed's 60-item bottom (docs/architecture.md §3.1).

## Accepted defaults

- At most 60 preview lookups per refresh (INV-01).

## Open questions

- None.
