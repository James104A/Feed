# SLICE-008: New things first, seen things sink

> Epic: It feels like an app, not a web page (EPIC-003). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** The reader opens Feed again after an earlier visit
- **Outcome:** Unseen items lead, seen items sit dimmed below a divider, and items new since the last visit are marked

## Scope

### In scope

- Counting a card as seen once at least half of it has been on screen for 1 second, or once it was opened
- Unseen items first in feed order, then a "Seen · N" divider, then seen items dimmed
- A "New" marker on items that appeared since the last visit
- Forgetting seen items after 72 hours
- Keeping this memory only on the reader's phone

### Out of scope

- Restoring scroll position after leaving (Deferred to SLICE-009)
- Seen state shared between phone and tablet (Deferred to SLICE-020)

## Preconditions

- The feed page from SLICE-002 shows the feed

## Invariants

- **INV-01:** Seen and visit memory MUST stay on the reader's device and MUST NOT be sent anywhere.
- **INV-02:** Seen memory MUST be forgotten 72 hours after it was recorded.

## Functional requirements

- **FR-01:** [Event-driven] When at least half of a card has been on screen for 1 second, the system SHALL remember the item as seen.
- **FR-02:** [Event-driven] When the reader opens an item, the system SHALL remember it as seen and opened.
- **FR-03:** [Event-driven] When the reader opens Feed, the system SHALL show unseen items first in feed order, then a "Seen · <n>" divider, then seen items dimmed.
- **FR-04:** [State-driven] While an item first appeared after the reader's previous visit, the system SHALL show a "New" marker on its card.
- **FR-05:** [Unwanted behavior] If the phone does not allow Feed to remember anything, then the system SHALL show every item as unseen without errors.

## Acceptance criteria

### Decision matrix

| Rule | Item seen before | Appeared since last visit | Expected outcome | Side effects | Covers |
|------|------------------|---------------------------|------------------|--------------|--------|
| R1   | Yes              | -                         | Item shown dimmed below the "Seen · N" divider | None | FR-03 |
| R2   | No               | Yes                       | Item shown above the divider with a "New" marker | Item remembered as seen once viewed | FR-01, FR-03, FR-04 |
| R3   | No               | No                        | Item shown above the divider | Item remembered as seen once viewed | FR-01, FR-03 |

### Scenarios

#### AC-01: Viewing a card marks it seen

- **Covers:** FR-01, INV-01
- **Given** a card is on screen
- **When** at least half of it stays visible for 1 second
- **Then** the item is remembered as seen on this phone only

#### AC-02: Seen items sink on the next visit

- **Covers:** FR-03, FR-02
- **Given** the reader saw items A and B and opened C on the last visit, and D is unseen
- **When** the reader opens Feed again
- **Then** D appears first, then "Seen · 3", then A, B and C dimmed

#### AC-03: New items are marked

- **Covers:** FR-04
- **Given** the last visit was at 9:00am and item E first appeared at 9:30am
- **When** the reader opens Feed at 10:00am
- **Then** E shows a "New" marker

#### AC-04: Old memory is forgotten

- **Covers:** INV-02
- **Given** an item was seen 73 hours ago
- **When** the reader opens Feed
- **Then** that seen record is gone

#### AC-05: No memory allowed still works

- **Covers:** FR-05
- **Given** the phone blocks Feed from remembering anything
- **When** the reader opens Feed
- **Then** all items show as unseen and the page works

## Effects on shipped behaviour

None.

## Dependencies and permissions

- **External dependencies:** None.
- **Required permissions:** None. Memory is on the reader's own phone.

## Assumptions

- Device-only memory comes from docs/adr/0003-no-database-json-state-and-local-storage.md.

## Accepted defaults

- Seen after half a card is visible for 1 second (FR-01).
- Memory forgotten after 72 hours (INV-02).

## Open questions

- None.
