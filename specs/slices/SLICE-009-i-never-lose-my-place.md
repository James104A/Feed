# SLICE-009: I never lose my place

> Epic: It feels like an app, not a web page (EPIC-003). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** The reader returns to Feed after leaving to read an article
- **Outcome:** Feed opens at the item the reader was on, even if the phone reloaded it

## Scope

### In scope

- Remembering which item was at the top of the screen, and how far down it was, whenever Feed is hidden or closed
- Restoring that position when Feed opens again, before the reader sees the list
- Opening at the top when the remembered item has left the feed
- Forgetting the remembered position after 72 hours

### Out of scope

- Remembering the chosen topic chip (Deferred to SLICE-010)
- Remembering which Reddit text posts were expanded (Deferred to SLICE-013)
- Position shared between phone and tablet (Deferred to SLICE-020)

## Preconditions

- The feed page from SLICE-002 shows the feed, ordered as in SLICE-008

## Invariants

- **INV-01:** The remembered position MUST stay on the reader's device and MUST NOT be sent anywhere.
- **INV-02:** The remembered position MUST be forgotten 72 hours after it was recorded.

## Functional requirements

- **FR-01:** [Event-driven] When Feed is hidden or closed, the system SHALL remember the item at the top of the screen and its offset.
- **FR-02:** [Event-driven] When Feed opens and the remembered item is still in the feed, the system SHALL scroll so that item is at the top of the screen at its remembered offset.
- **FR-03:** [Unwanted behavior] If the remembered item is no longer in the feed, then the system SHALL open at the top of the list without errors.
- **FR-04:** [Unwanted behavior] If the phone does not allow Feed to remember anything, then the system SHALL open at the top of the list without errors.

## Acceptance criteria

### Decision matrix

| Rule | Position remembered | Remembered item still in feed | Expected outcome | Side effects | Covers |
|------|---------------------|-------------------------------|------------------|--------------|--------|
| R1   | No                  | -                             | Feed opens at the top; No message shown | None | FR-02, FR-04 |
| R2   | Yes                 | No                            | Feed opens at the top; No message shown | None | FR-03 |
| R3   | Yes                 | Yes                           | Feed opens at the remembered item and offset | None | FR-01, FR-02, INV-01 |

### Scenarios

#### AC-01: Coming back after reading restores the position

- **Covers:** FR-01, FR-02, INV-01
- **Given** the reader scrolled so item F is at the top of the screen, then opened an article
- **When** the reader returns and the phone has reloaded Feed
- **Then** item F is at the top of the screen again and nothing about the position was sent anywhere

#### AC-02: A vanished item opens at the top

- **Covers:** FR-03
- **Given** the remembered item F has left the feed after a refresh
- **When** the reader returns to Feed
- **Then** the list opens at the top without errors

#### AC-03: An old position is forgotten

- **Covers:** INV-02
- **Given** the position was remembered 73 hours ago
- **When** the reader opens Feed
- **Then** Feed opens at the top

#### AC-04: No memory allowed still works

- **Covers:** FR-04
- **Given** the phone blocks Feed from remembering anything
- **When** the reader returns to Feed
- **Then** the list opens at the top without errors

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-008/FR-03 | kept | AC-01 | Unseen items still lead and seen items sit below the divider; only the scroll position is restored. |

## Dependencies and permissions

- **External dependencies:** None.
- **Required permissions:** None. Memory is on the reader's own phone.

## Assumptions

- Remembering the topic belongs to SLICE-010 and remembering expanded posts to SLICE-013, as the reader decided.
- Anchoring to an item and offset, rather than a raw position, comes from docs/architecture.md §6.4.

## Accepted defaults

- The remembered position is forgotten after 72 hours (INV-02).

## Open questions

- None.
