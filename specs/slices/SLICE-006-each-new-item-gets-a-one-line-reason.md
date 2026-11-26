# SLICE-006: Each new item gets a one-line reason to read it

> Epic: The best stuff rises to the top (EPIC-002). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** A feed refresh finds items it has not judged before
- **Outcome:** Each new item carries a 0 to 100 quality score and a one-line reason to read it, judged once and within a cost limit

## Scope

### In scope

- Judging each new item once against the reader's written interests and the item's signals
- A quality score from 0 to 100 and a reason of at most 140 characters per item
- Remembering judged items so they are never judged again
- Publishing in "AI off" mode when judging is unavailable
- Judging paywalled items from the publisher's teaser only
- Recording what judging cost on every refresh, with per-refresh and per-day limits

### Out of scope

- Ordering the feed by quality and freshness (Deferred to SLICE-007)
- Thumbs up and down feedback that tunes judging (Deferred to SLICE-018)

## Preconditions

- The reader's interests file exists
- The judging service key is set up as a secret, or is absent

## Invariants

- **INV-01:** An item MUST NOT be sent for judging more than once.
- **INV-02:** A refresh MUST NOT judge more items than the per-refresh limit, and a day MUST NOT exceed the per-day limit.
- **INV-03:** A reason to read MUST be at most 140 characters.
- **INV-04:** Only a paywalled item's publisher teaser MUST be sent for judging.
- **INV-05:** Automated checks MUST NOT call the real judging service.

## Functional requirements

- **FR-01:** [Event-driven] When a refresh finds items not judged before, the system SHALL send them, with the reader's interests, to the judging service in batches.
- **FR-02:** [Event-driven] When judging returns, the system SHALL store each item's score and reason and show the reason on its card.
- **FR-03:** [Unwanted behavior] If the judging key is missing, the service fails, it declines, or a limit is reached, then the system SHALL publish the feed with each unjudged item's teaser as its summary and the note "AI off".
- **FR-04:** [Ubiquitous] The system SHALL record the amount of judging used and its estimated cost on every refresh.
- **FR-05:** [Unwanted behavior] If judging returns no usable result for an item, then the system SHALL treat that item as unjudged for this refresh.

## Acceptance criteria

### Decision matrix

| Rule | Already judged | Judging available | Within limits | Expected outcome | Side effects | Covers |
|------|----------------|-------------------|---------------|------------------|--------------|--------|
| R1   | Yes            | -                 | -             | Stored score and reason reused; No message shown | None | INV-01 |
| R2   | No             | No                | -             | Teaser shown as summary; status says "AI off" | Usage recorded | FR-03, FR-04 |
| R3   | No             | Yes               | No            | Teaser shown as summary; status says "AI off" | Usage recorded | FR-03, INV-02 |
| R4   | No             | Yes               | Yes           | Reason shown on the card | Score and reason stored; usage recorded | FR-01, FR-02, FR-04, INV-03 |

### Scenarios

#### AC-01: A new item is judged and shows its reason

- **Covers:** FR-01, FR-02, INV-03
- **Given** a new item "Steelers sign a new kicker" and a stand-in judging service that scores it 82 with the reason "Roster move you care about"
- **When** a refresh runs
- **Then** the card shows "Roster move you care about" and the score 82 is stored

#### AC-02: A judged item is never judged again

- **Covers:** INV-01
- **Given** the item was judged on the previous refresh
- **When** another refresh runs
- **Then** the item is not sent for judging and keeps its stored reason

#### AC-03: No key means AI off, not a broken feed

- **Covers:** FR-03
- **Given** no judging key is set up
- **When** a refresh runs
- **Then** the feed is published with teasers as summaries and the status says "AI off"

#### AC-04: The daily limit stops judging

- **Covers:** INV-02, FR-03
- **Given** a per-day limit of 600 items and 600 already judged today
- **When** a refresh finds 20 new items
- **Then** none is judged and the status says "AI off"

#### AC-05: Paywalled items are judged from the teaser only

- **Covers:** INV-04
- **Given** a paywalled item with the teaser "A short teaser."
- **When** it is sent for judging
- **Then** only "A short teaser." and its title are sent

#### AC-06: Usage is recorded every refresh

- **Covers:** FR-04
- **Given** a refresh judges 25 items
- **When** the refresh finishes
- **Then** the amount used and an estimated cost are recorded

#### AC-07: A bad result for one item does not stop the others

- **Covers:** FR-05
- **Given** the stand-in judging service returns no result for 1 of 3 items
- **When** a refresh runs
- **Then** 2 items show reasons and the third shows its teaser

#### AC-08: Checks never use the real service

- **Covers:** INV-05
- **Given** the project's automated checks run
- **When** judging is exercised
- **Then** a stand-in service answers and the real service is never called

## Effects on shipped behaviour

None.

## Dependencies and permissions

- **External dependencies:** The AI judging service, which scores items and writes reasons (failure: FR-03)
- **Required permissions:** None. Judging runs on the reader's behalf with their own key.

## Assumptions

- The model, batch size and limits come from docs/adr/0007-claude-haiku-structured-scoring-once.md and feeds.yaml.

## Accepted defaults

- Per-refresh limit 150 items and per-day limit 600 items (INV-02).
- Reasons of at most 140 characters (INV-03).

## Open questions

- None.
