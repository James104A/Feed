# SLICE-007: The feed reshuffles by what is good and fresh

> Epic: The best stuff rises to the top (EPIC-002). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** A feed refresh orders the eligible items
- **Outcome:** The feed is ordered by quality and freshness with small boosts, below-floor items are left out, and older items sink

## Scope

### In scope

- Ordering by quality times freshness, with small boosts for engagement and for coverage by several sources
- Leaving out items below the quality floor when judging is on
- The same order for the same items at the same moment
- Recomputing the order on every refresh
- Replacing the newest-first order: the 60-item bottom keeps the 60 highest-ranked items
- Ranking an item Claude could not score like "AI off"
- A small per-source adjustment, 0 unless the reader sets one
- Comparing engagement only with the same kind of source

### Out of scope

- Putting unseen items first on the reader's phone (Deferred to SLICE-008)
- Season-aware and game-day ranking (Deferred to SLICE-019)

## Preconditions

- Items carry quality scores from SLICE-006, or the feed is in "AI off" mode

## Invariants

- **INV-01:** The engagement boost MUST NOT add more than 50% to an item's rank, and the coverage boost MUST NOT add more than 30%.
- **INV-02:** The same items at the same moment MUST always produce the same order.

## Functional requirements

- **FR-01:** [Ubiquitous] The system SHALL order items by quality times freshness times one plus the engagement and coverage boosts, as set out in the architecture's ranking section.
- **FR-02:** [Unwanted behavior] If an item's quality score is below the quality floor, then the system SHALL leave it out of the feed.
- **FR-03:** [State-driven] While the feed is in "AI off" mode, the system SHALL rank every item at a middle quality plus its source's small adjustment.
- **FR-05:** [State-driven] While the feed is in "AI off" mode, the system SHALL NOT apply the quality floor.
- **FR-04:** [Event-driven] When a refresh runs, the system SHALL recompute the order of all eligible items.
- **FR-06:** [Event-driven] When a refresh writes the feed file, the system SHALL keep at most the 60 highest-ranked eligible items, in rank order.
- **FR-07:** [State-driven] While judging is on and an item has no usable score, the system SHALL rank it at a middle quality plus its source's small adjustment, without the quality floor.
- **FR-08:** [Ubiquitous] The system SHALL take each source's small adjustment from the reader's source list, using 0 when none is set.
- **FR-09:** [Ubiquitous] The system SHALL compare an item's engagement only with items from the same kind of source.

## Acceptance criteria

### Decision matrix

| Rule | Judging on | Item has a score | Score below floor | Expected outcome | Side effects | Covers |
|------|------------|------------------|-------------------|------------------|--------------|--------|
| R1   | Yes        | Yes              | Yes               | Item not shown; No message shown | None | FR-02 |
| R2   | Yes        | Yes              | No                | Item ranked by quality, freshness and boosts | Item placed in the feed | FR-01, FR-04, FR-06, INV-01 |
| R3   | No         | -                | -                 | Item ranked at a middle quality, freshness and boosts | Item placed in the feed | FR-03, FR-05 |
| R4   | Yes        | No               | -                 | Item ranked at a middle quality, freshness and boosts, with no floor | Item placed in the feed | FR-07 |

### Scenarios

#### AC-01: Fresh good items lead

- **Covers:** FR-01, FR-04
- **Given** item A scored 80 posted 1 hour ago and item B scored 80 posted 8 hours ago, both from one source with equal engagement
- **When** a refresh runs
- **Then** A appears above B

#### AC-02: Quality beats a small freshness gap

- **Covers:** FR-01
- **Given** item A scored 90 posted 3 hours ago and item B scored 40 posted 2 hours ago
- **When** a refresh runs
- **Then** A appears above B

#### AC-03: Below-floor items are left out

- **Covers:** FR-02
- **Given** a quality floor of 35 and an item scored 20
- **When** a refresh runs
- **Then** the item is not in the feed

#### AC-04: Boosts are capped

- **Covers:** INV-01
- **Given** an item with very high engagement covered by 10 sources
- **When** its rank is computed
- **Then** the engagement boost adds at most 50% and the coverage boost at most 30%

#### AC-05: Same inputs, same order

- **Covers:** INV-02
- **Given** the same 20 items and the same moment
- **When** the order is computed twice
- **Then** both orders are identical

#### AC-06: AI off still orders by freshness

- **Covers:** FR-03, FR-05
- **Given** "AI off" mode and an item that would score 20
- **When** a refresh runs
- **Then** the item is in the feed, ordered by freshness and boosts

#### AC-07: The bottom keeps the best 60, not the newest 60

- **Covers:** FR-06
- **Given** 75 eligible items where the 10 newest scored 36 and the other 65 scored 90
- **When** a refresh runs
- **Then** the feed holds 60 items, in rank order, and none of the 10 newest low scorers is among them

#### AC-08: An unscored item is ranked like AI off

- **Covers:** FR-07
- **Given** judging is on, item A has no usable score and item B scored 20, both posted 1 hour ago
- **When** a refresh runs
- **Then** A is in the feed ranked at a middle quality and B is left out by the floor

#### AC-09: Source adjustments default to 0

- **Covers:** FR-08
- **Given** "AI off" mode, source "Example Blog" with an adjustment of 0.1 and source "Example Daily" with none, each with one item posted 1 hour ago
- **When** a refresh runs
- **Then** the "Example Blog" item ranks above the "Example Daily" item

#### AC-10: Engagement is compared within one kind of source

- **Covers:** FR-09
- **Given** a Hacker News item with 300 points and a blog item with no engagement, both scored 70 and posted 1 hour ago, and another Hacker News item with 30 points
- **When** a refresh runs
- **Then** the 300-point item gets a larger boost than the 30-point item, and the blog item gets no engagement boost

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-001/FR-02 | replaced | FR-06 | The reader decided ranked order replaces newest first, as the epics planned ("freshness order until AI ranking lands"). |
| SLICE-001/INV-01 | kept | AC-07 | The feed still holds at most 60 items. |
| SLICE-002/FR-01 | kept | AC-01 | Cards still follow the feed file's order, which is now rank order. |

## Dependencies and permissions

- **External dependencies:** None.
- **Required permissions:** None. Ordering happens during the refresh.

## Assumptions

- The ranking formula, floor and caps come from docs/adr/0009-ranking-quality-times-freshness.md.

## Accepted defaults

- Source adjustments default to 0 (FR-08).
- An unscored item ranks at a middle quality with no floor (FR-07).
- Quality floor of 35 (FR-02).
- Boost caps of 50% and 30% (INV-01).

## Open questions

- None.
