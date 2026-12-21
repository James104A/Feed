# SLICE-045: One source's posts do not bunch together in my feed

## Summary

- **Actor:** Reader
- **Trigger:** A feed refresh writes the feed file
- **Outcome:** Items from one source are spread through the published feed: each further item from the same source ranks lower than the one before, and two items from the same source never sit next to each other while an item from another source is left to place between them

## Scope

### In scope

- Lowering the rank of each further item from the same source by a fixed step that shrinks with each repeat and never falls below a fixed floor
- Choosing which items fill the feed's places from that spread rank, within every source limit, the Reddit limit and the max_items setting
- Placing the items so that no two neighbours share a source while another source still has an item to place

### Out of scope

- Settings in the source list to change the spreading step, its floor or the neighbour rule (Deferred to SLICE-046)

## Preconditions

- SLICE-007 has shipped: each eligible item has a rank from its quality, freshness and boosts ("the item's base rank")
- SLICE-040 has shipped: the feed holds no more items from one source than that source's limit, and no more Reddit items than the feed's Reddit limit
- "An item from a source" is an item whose own source is that source; an item merged from several sources counts only for the source of the item kept, as in SLICE-040
- "An item's place among its source's items" is 0 for the source's item with the highest base rank, 1 for the next, and so on, equal base ranks ordered as the shipped ranking orders them
- "The spread multiplier" for place n is 0.8 times 0.5 to the power n, plus 0.2: 1 for place 0, 0.6 for place 1, 0.4 for place 2, 0.3 for place 3, 0.25 for place 4, never below 0.2
- "An item's spread rank" is its base rank times the spread multiplier for its place among its source's items
- "Neighbours" are two items next to each other in the feed file

## Invariants

- **INV-01:** Two neighbours in a published feed MUST NOT share a source while an item from another source was still left to place at that point.
- **INV-02:** The same items at the same moment MUST always produce the same feed order, whatever order the items arrive in.
- **INV-03:** A published feed MUST NOT hold more items from one source than that source's limit, nor more Reddit items than the feed's Reddit limit.
- **INV-04:** Among the items from one source, an item with a higher base rank MUST appear above an item with a lower base rank.

## Functional requirements

- **FR-01:** [Ubiquitous] The system SHALL give each eligible item a spread rank equal to its base rank times the spread multiplier for its place among its source's items.
- **FR-02:** [Event-driven] When a refresh writes the feed file, the system SHALL keep the eligible items with the highest spread rank, up to the max_items setting, passing over each item that would take its source past that source's limit or the feed past its Reddit limit.
- **FR-03:** [Event-driven] When a refresh places the kept items, the system SHALL fill each place from the top with the kept item of highest spread rank still unplaced whose source differs from the item just above it.
- **FR-04:** [Unwanted behavior] If every kept item still unplaced shares the source of the item just above, then the system SHALL fill the place with the one of them that has the highest spread rank.

## Acceptance criteria

### Decision matrix

| Rule | Best unplaced item shares the source above | Another source has an unplaced item | Expected outcome | Side effects | Covers |
|------|--------------------------------------------|-------------------------------------|------------------|--------------|--------|
| R1   | No                                         | -                                   | The best unplaced item by spread rank fills the place | Feed file written | FR-01, FR-03 |
| R2   | Yes                                        | Yes                                 | The best unplaced item by spread rank from another source fills the place | Feed file written | FR-03, INV-01 |
| R3   | Yes                                        | No                                  | The best unplaced item by spread rank, from the same source, fills the place | Feed file written | FR-04 |

### Scenarios

#### AC-01: A burst from one busy source is spread through the feed

- **Covers:** FR-02, FR-03, INV-01, INV-04
- **Given** judging is off, the source "steelers-depot" has 6 eligible items published 1 to 6 minutes ago, and the sources "good-blog" and "simon-willison" have 3 eligible items each published 6 to 10 hours ago
- **When** a refresh runs
- **Then** the feed holds all 12 items
- **And** no two neighbours share a source, except where every item still left to place was from that source
- **And** the first item is the newest item from "steelers-depot", and the "steelers-depot" items appear newest first

#### AC-02: Each further item from a source ranks lower than the one before

- **Covers:** FR-01, FR-03
- **Given** the source "a" has two eligible items with base ranks 1.0 and 0.9, the source "b" has one with base rank 0.6, and the source "c" has one with base rank 0.58
- **When** a refresh runs
- **Then** the feed order is "a" 1.0, "b" 0.6, "c" 0.58, "a" 0.9, because the second "a" item's spread rank is 0.54

#### AC-03: When only one source is left, its items may sit together at the end

- **Covers:** FR-04
- **Given** the source "steelers-depot" has 4 eligible items that rank above every other item, and the source "good-blog" has 1 eligible item
- **When** a refresh runs
- **Then** the feed order is a "steelers-depot" item, the "good-blog" item, then the other 3 "steelers-depot" items newest first

#### AC-04: The source limit and the Reddit limit still hold with spreading

- **Covers:** FR-02, INV-03
- **Given** a source list with max_items 60, no source_share setting and reddit_share 25, the source "steelers-depot" with 25 eligible items, seven Reddit sources with 25 eligible posts each, and blog sources with 80 eligible items, none of them with more than 9
- **When** a refresh runs
- **Then** the feed holds 60 items, at most 9 from any one source and at most 15 Reddit items
- **And** no two neighbours share a source, except where every item still left to place was from that source

#### AC-05: The same items always give the same order

- **Covers:** INV-02
- **Given** the items of AC-01, arriving in one order and then in the reverse order
- **When** a refresh runs for each at the same moment
- **Then** both feeds list the same items in the same order

#### AC-06: Spreading changes which items fill a short feed

- **Covers:** FR-01, FR-02
- **Given** a source list with max_items 3 and source_share 100, the source "a" with three eligible items of base rank 1.0, 0.9 and 0.8, and the source "b" with one eligible item of base rank 0.5
- **When** a refresh runs
- **Then** the feed holds "a" 1.0, "b" 0.5 and "a" 0.9, in that order, and not "a" 0.8

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-007/FR-01 | changed | FR-01 | Items are now ordered by the base rank times the spread multiplier for their place among their source's items, then placed so neighbours do not share a source. |
| SLICE-007/INV-02 | kept | AC-05 | The same items at the same moment still give the same order. |
| SLICE-040/FR-01 | changed | FR-02 | The feed now keeps the items with the highest spread rank, instead of the highest base rank, within the same limits. |
| SLICE-040/INV-01 | kept | AC-04 | No source holds more items than its limit. |
| SLICE-037/INV-01 | kept | AC-04 | The feed still holds no more Reddit items than the Reddit limit. |

## Dependencies and permissions

- **External dependencies:** None. The slice changes only the order and choice of ranked items.
- **Required permissions:** None.

## Assumptions

- The owner's report: on 21 December 2026 the live feed held 19 Steelers Depot items out of 38, and its first 17 items were all from Steelers Depot, because ranking is mostly by freshness and the source posts in bursts (public/feed.json; engine/src/feed_engine/rank.py).
- The owner chose X-style author diversity: each repeat from a source counts 100%, 60%, 40%, 30% and so on, never below 20% (interview, 21 December 2026).
- The owner chose that two items from the same source never sit next to each other unless no other source has an item left (interview, 21 December 2026).
- The owner chose fixed values rather than settings in the source list (interview, 21 December 2026).
- I decided that spreading is applied before the source limit, Reddit limit and max_items cut, so the places a busy source gives up go to other sources, because that is what the owner asked the cap and the spreading to achieve together.
- I decided that the neighbour rule uses spread rank to choose among other sources' items, so the next place goes to the best item from another source rather than the next one in arrival order.

## Accepted defaults

- Spreading step of one half and floor of 20%, as reported for X's author-diversity scorer (FR-01).

## Open questions

- None.
