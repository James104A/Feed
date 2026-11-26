# SLICE-010: Narrow the feed to one topic

> Epic: It feels like an app, not a web page (EPIC-003). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** The reader taps a topic chip
- **Outcome:** The feed shows only that topic, the choice is remembered, and "All" brings everything back

## Scope

### In scope

- A sideways-scrolling row of chips: "All" plus each topic that has items, with counts
- Filtering the feed to one topic, with the seen divider and end message still correct
- Remembering the chosen chip for the next visit

### Out of scope

- Per-source filters and keyword mutes (Deferred to SLICE-017)

## Preconditions

- The feed lists its topics with labels
- The seen divider and "New" marker from SLICE-008 are in place

## Invariants

- **INV-01:** A chip MUST NOT be shown for a topic with no items in the feed.
- **INV-02:** Exactly one chip MUST be chosen at any time.

## Functional requirements

- **FR-01:** [Ubiquitous] The system SHALL show a sideways-scrolling row of chips with "All" first, then each topic that has items, each labelled with its item count.
- **FR-02:** [Event-driven] When the reader taps a topic chip, the system SHALL show only that topic's items, keeping the seen divider and end message.
- **FR-03:** [Event-driven] When the reader taps "All", the system SHALL show every item.
- **FR-04:** [Event-driven] When the reader opens Feed, the system SHALL choose the chip remembered from the last visit.
- **FR-05:** [Unwanted behavior] If the remembered topic has no items now, then the system SHALL choose "All".

## Acceptance criteria

### Decision matrix

| Rule | Chip tapped (All / Topic) | Topic has items | Expected outcome | Side effects | Covers |
|------|---------------------------|-----------------|------------------|--------------|--------|
| R1   | All                       | -               | Every item shown | Choice "All" remembered | FR-03, INV-02 |
| R2   | Topic                     | Yes             | Only that topic's items shown | Topic choice remembered | FR-01, FR-02, INV-02 |
| R3   | Topic                     | No              | Not possible: chips for empty topics are not shown | None | INV-01 |

### Scenarios

#### AC-01: Tapping a chip narrows the feed

- **Covers:** FR-01, FR-02
- **Given** a feed with 5 NFL items and 3 AI items
- **When** the reader taps "NFL 5"
- **Then** only the 5 NFL items show, followed by the end message

#### AC-02: All restores everything

- **Covers:** FR-03
- **Given** the reader is viewing NFL only
- **When** the reader taps "All"
- **Then** all 8 items show

#### AC-03: The choice is remembered

- **Covers:** FR-04
- **Given** the reader chose AI on the last visit
- **When** the reader opens Feed again
- **Then** the AI chip is chosen and only AI items show

#### AC-04: An empty remembered topic falls back to All

- **Covers:** FR-05, INV-01
- **Given** the reader chose Wheel of Time last time and it now has no items
- **When** the reader opens Feed
- **Then** no Wheel of Time chip shows and "All" is chosen

## Effects on shipped behaviour

None.

## Dependencies and permissions

- **External dependencies:** None.
- **Required permissions:** None. The page is public.

## Assumptions

- None.

## Accepted defaults

- "All" is the first chip and the fallback (FR-01, FR-05).

## Open questions

- None.
