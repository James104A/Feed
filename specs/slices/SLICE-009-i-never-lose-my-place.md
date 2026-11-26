# SLICE-009: I never lose my place

> Epic: It feels like an app, not a web page (EPIC-003). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** The reader returns to Feed after leaving to read an article
- **Outcome:** The same topic, expanded items and position in the list come back, even if the phone reloaded Feed

## Scope

### In scope

- Remembering the chosen topic, expanded items and the item the reader was on, whenever Feed is hidden or closed
- Restoring them when Feed opens again, before the reader sees the list
- Opening at the top when the remembered item has left the feed

### Out of scope

- Position shared between phone and tablet (Deferred to SLICE-020)

## Preconditions

- The seen memory from SLICE-008 is on the phone

## Invariants

- **INV-01:** Place memory MUST stay on the reader's device and MUST NOT be sent anywhere.
- **INV-02:** Place memory MUST be forgotten 72 hours after it was recorded.

## Functional requirements

- **FR-01:** [Event-driven] When Feed is hidden or closed, the system SHALL remember the chosen topic, the expanded items and the item at the top of the screen with its offset.
- **FR-02:** [Event-driven] When Feed opens and the remembered item is still in the feed, the system SHALL restore the topic, the expanded items and the scroll position at that item.
- **FR-03:** [Unwanted behavior] If the remembered item is no longer in the feed, then the system SHALL restore the topic and open at the top of the list without errors.

## Acceptance criteria

### Decision matrix

| Rule | Place remembered | Remembered item still in feed | Expected outcome | Side effects | Covers |
|------|------------------|-------------------------------|------------------|--------------|--------|
| R1   | No               | -                             | Feed opens at the top; No message shown | None | FR-02 |
| R2   | Yes              | No                            | Topic restored and feed opens at the top; No message shown | None | FR-03 |
| R3   | Yes              | Yes                           | Topic, expanded items and position restored | None | FR-01, FR-02, INV-01 |

### Scenarios

#### AC-01: Coming back after reading restores the place

- **Covers:** FR-01, FR-02, INV-01
- **Given** the reader chose topic NFL, expanded item C and scrolled so item F is at the top
- **When** the reader returns from an article and the phone has reloaded Feed
- **Then** topic NFL is chosen, item C is expanded and item F is at the top of the screen

#### AC-02: A vanished item opens at the top

- **Covers:** FR-03
- **Given** the remembered item F has left the feed after a refresh
- **When** the reader returns to Feed
- **Then** the remembered topic is chosen and the list opens at the top without errors

#### AC-03: Old place memory is forgotten

- **Covers:** INV-02
- **Given** the place was remembered 73 hours ago
- **When** the reader opens Feed
- **Then** Feed opens at the top with no topic restored

## Effects on shipped behaviour

None.

## Dependencies and permissions

- **External dependencies:** None.
- **Required permissions:** None. Memory is on the reader's own phone.

## Assumptions

- Anchoring to an item and offset, rather than a raw position, comes from docs/architecture.md §6.4.

## Accepted defaults

- Place memory forgotten after 72 hours (INV-02).

## Open questions

- None.
