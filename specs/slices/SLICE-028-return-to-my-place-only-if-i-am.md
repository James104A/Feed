# SLICE-028: Return to my place only if I am back soon

> Epic: It feels like an app, not a web page (EPIC-003). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** The reader opens Feed again after leaving it
- **Outcome:** Feed returns to the card the reader was on only if they left less than 30 minutes ago; otherwise it opens at the top

## Scope

### In scope

- Returning to the remembered card only when the reader left less than 30 minutes ago
- Opening at the top when the reader left 30 minutes or more ago
- Finding the remembered card wherever it now sits, including below the "Seen" divider, when the reader is back within 30 minutes

### Out of scope

- None.

## Preconditions

- Feed remembers the card at the top of the screen and its offset when it is hidden or closed, as shipped in SLICE-009

## Invariants

- **INV-01:** Feed MUST NOT return to a remembered card when the reader left it 30 minutes or more ago.

## Functional requirements

- **FR-01:** [Event-driven] When Feed opens less than 30 minutes after the position was remembered and the remembered card is still in the feed, the system SHALL scroll so that card is at the top of the screen at its remembered offset, wherever the card now sits in the list, including below the "Seen" divider.
- **FR-02:** [Event-driven] When Feed opens 30 minutes or more after the position was remembered, the system SHALL open at the top of the list.
- **FR-03:** [Unwanted behavior] If the remembered card is no longer in the feed, then the system SHALL open at the top of the list without errors.

## Acceptance criteria

### Decision matrix

| Rule | Left less than 30 minutes ago | Remembered card still in feed | Expected outcome | Side effects | Covers |
|------|-------------------------------|-------------------------------|------------------|--------------|--------|
| R1   | Yes                           | Yes                           | Feed opens at the remembered card and offset, wherever the card now sits; No message shown | None | FR-01 |
| R2   | Yes                           | No                            | Feed opens at the top; No message shown | None | FR-03 |
| R3   | No                            | -                             | Feed opens at the top; No message shown | None | FR-02, INV-01 |

### Scenarios

#### AC-01: Back within 30 minutes returns to the card

- **Covers:** FR-01
- **Given** the reader left Feed at 10:00am with card F at the top of the screen
- **When** the reader opens Feed again at 10:20am and card F is still in the feed
- **Then** card F is at the top of the screen at its remembered offset

#### AC-02: A card that sank below the Seen divider is still found

- **Covers:** FR-01
- **Given** the reader left Feed at 10:00am with card F at the top of the screen, and card F has since been marked seen and now sits below the "Seen · <n>" divider
- **When** the reader opens Feed again at 10:25am
- **Then** unseen cards still come first, then the "Seen · <n>" divider, then seen cards, and the list is scrolled so card F, below the divider, is at the top of the screen at its remembered offset

#### AC-03: Back after 30 minutes opens at the top

- **Covers:** FR-02, INV-01
- **Given** the reader left Feed at 10:00am with card F at the top of the screen, and card F is still in the feed below the "Seen · <n>" divider
- **When** the reader opens Feed again at 10:30am
- **Then** Feed opens at the top of the list

#### AC-04: A vanished card opens at the top

- **Covers:** FR-03
- **Given** the reader left Feed at 10:00am with card F at the top of the screen, and card F has left the feed after a refresh
- **When** the reader opens Feed again at 10:10am
- **Then** the list opens at the top without errors

#### AC-05: A position older than 72 hours is still forgotten

- **Covers:** FR-02
- **Given** the position was remembered 73 hours ago
- **When** the reader opens Feed
- **Then** Feed opens at the top and the old position is no longer remembered

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-009/FR-02 | changed | FR-01 | Feed returns to the remembered card only if the reader left less than 30 minutes ago, wherever the card now sits. |
| SLICE-009/R3 | changed | R1 | Opens at the remembered card and offset only within 30 minutes; otherwise at the top (R3). |
| SLICE-009/FR-03 | kept | AC-04 | A remembered card that left the feed still opens at the top. |
| SLICE-009/INV-02 | kept | AC-05 | The remembered position is still forgotten 72 hours after it was recorded. |
| SLICE-016/INV-02 | kept | AC-02 | Unseen cards still lead and seen cards still sit below the divider; only the scroll position follows the card. |

## Dependencies and permissions

- **External dependencies:** None.
- **Required permissions:** None. Memory stays on the reader's own phone.

## Assumptions

- The 30-minute limit, opening at the top otherwise or when the remembered card is no longer in the feed, scrolling to a remembered card below the "Seen" divider within 30 minutes and opening at the top after 30 minutes, and keeping the 72-hour forgetting (SLICE-009 INV-02) as shipped are the product owner's decisions, given on 2026-12-02.
- This change left the light path because it changes two shipped rules (SLICE-009 FR-02 and R3); the full interview was answered from the product owner's decisions above. Exactly 30 minutes counts as 30 minutes or more, from the owner's words "less than 30 minutes" (AC-03).
- The time the reader left is the time Feed remembered the position, when it was hidden or closed (SLICE-009 FR-01, specs/slices/SLICE-009-i-never-lose-my-place.md).

## Accepted defaults

- None.

## Open questions

- None.
