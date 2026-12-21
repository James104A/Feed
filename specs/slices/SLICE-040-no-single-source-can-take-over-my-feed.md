# SLICE-040: No single source can take over my feed

## Summary

- **Actor:** Reader
- **Trigger:** A feed refresh writes the feed file
- **Outcome:** The published feed holds no more items from any one source than that source's limit, keeping each source's best-ranked items and giving the places left to the next-best items from other sources

## Scope

### In scope

- A new source_share setting under settings in the source list: the most items any one source may put in one published feed, as a whole-number percent of the feed's max_items setting, 15 when absent
- Honouring every source's own max_items setting, not only a Reddit source's, as a lower limit for that source
- Keeping each source's best-ranked items when its limit applies, and giving the places left to the next-best items from other sources
- Refusing a source_share outside 1 to 100, or any source's max_items outside 1 to 60, the same way out-of-range window_hours, max_items and reddit_share are refused today, and naming each in the settings check

### Out of scope

- None.

## Preconditions

- SLICE-007 has shipped: eligible items are ranked, and the feed keeps at most the max_items setting's number of them, in rank order
- SLICE-037 has shipped: the feed holds no more Reddit items than the feed's Reddit limit, a Reddit source's own max_items setting limits that subreddit, and an out-of-range reddit_share or Reddit source max_items setting breaks the source list
- SLICE-014 and SLICE-026 have shipped: a source list with an out-of-range setting is broken; the refresh then uses the last good settings when they exist, and is refused with a one-line reason when they do not
- "An item from a source" is an item kept in the feed whose own source is that source; an item merged from several sources counts only for the source of the item kept
- "The feed's source limit" is the source_share setting's percent of the max_items setting, rounded down, and never less than 1: 9 for 15% of 60
- "A source's limit" is the smaller of the feed's source limit and that source's own max_items setting, or the feed's source limit when the source has no max_items setting
- "A whole number" excludes true and false, fractions, text and an empty value

## Invariants

- **INV-01:** A published feed MUST NOT hold more items from one source than that source's limit.
- **INV-02:** A source's own max_items setting MUST NOT raise that source's limit above the feed's source limit.
- **INV-03:** A refresh MUST NOT build a feed with a source_share setting outside the whole numbers 1 to 100 or any source's max_items setting outside the whole numbers 1 to 60.
- **INV-04:** The reason given for an out-of-range window_hours or max_items setting MUST stay exactly as shipped, whatever the source_share and source max_items settings hold.
- **INV-05:** A published feed MUST NOT hold more Reddit items than the feed's Reddit limit.

## Functional requirements

- **FR-01:** [Event-driven] When a refresh writes the feed file, the system SHALL keep the highest-ranked eligible items in rank order up to the max_items setting, passing over each item that would take its source past that source's limit or the feed past its Reddit limit.
- **FR-02:** [Ubiquitous] The system SHALL set the feed's source limit to the source_share setting's percent of the max_items setting, rounded down, and to 1 when that comes to less than 1.
- **FR-03:** [State-driven] While the source list has no source_share setting, the system SHALL use a source_share of 15.
- **FR-04:** [Ubiquitous] The system SHALL set a source's limit to the smaller of the feed's source limit and that source's own max_items setting.
- **FR-05:** [Unwanted behavior] If the window_hours and max_items settings are in range and the source_share setting, the reddit_share setting or any source's max_items setting is out of range, then the system SHALL treat the source list as broken with the reason "The source list <path> is not usable: <problems>", naming each out-of-range setting in file order, joined by "; ".
- **FR-06:** [Ubiquitous] The system SHALL name an out-of-range source_share setting as "source_share must be a whole number from 1 to 100, not <value>".
- **FR-07:** [Ubiquitous] The system SHALL name an out-of-range max_items setting of any source as "source <id> max_items must be a whole number from 1 to 60, not <value>".
- **FR-08:** [Event-driven] When the reader checks the settings, the system SHALL list each out-of-range source_share or source max_items setting as one problem line that names its line in the source list and uses the wording of FR-06 or FR-07.

## Acceptance criteria

### Decision matrix

| Rule | Feed limits in range | Share and source settings in range | Last good settings exist | Items past a source's limit | Expected outcome | Side effects | Covers |
|------|----------------------|------------------------------------|--------------------------|-----------------------------|------------------|--------------|--------|
| R1   | No                   | -                                  | -                        | -                           | Settings handled exactly as shipped: refused with the shipped window_hours or max_items reason, or the feed built from the last good settings | As shipped by SLICE-014 and SLICE-026 | INV-04 |
| R2   | Yes                  | No                                 | No                       | -                           | Refresh refused with "The source list <path> is not usable: <problems>"; the last published feed stays | None | FR-05, FR-06, FR-07, INV-03 |
| R3   | Yes                  | No                                 | Yes                      | -                           | Feed built from the last good settings; status line ends with " · Using last good config" | Feed file written | FR-05, INV-03 |
| R4   | Yes                  | Yes                                | -                        | No                          | Every eligible item appears by rank, up to the max_items setting | Feed file written | FR-01 |
| R5   | Yes                  | Yes                                | -                        | Yes                         | Only each source's best-ranked items within its limit appear; the places left go to the next-best items from other sources | Feed file written | FR-01, FR-02, FR-03, FR-04, INV-01, INV-02, INV-05 |

### Scenarios

#### AC-01: With no source_share setting, one busy source holds at most 9 of 60 places

- **Covers:** FR-01, FR-02, FR-03, INV-01
- **Given** a source list with max_items 60, no source_share setting, the source "steelers-depot" with no max_items setting and 25 eligible items that all rank above every other item, and other sources with 70 eligible items in all, none of them with more than 9
- **When** a refresh runs
- **Then** the feed holds exactly 9 items from "steelers-depot", the 9 highest-ranked of its 25
- **And** the feed holds 60 items, the other 51 being the 51 highest-ranked items from the other sources, in rank order

#### AC-02: A source's own max_items lowers its limit

- **Covers:** FR-01, FR-04, INV-01
- **Given** a source list with max_items 60 and source_share 15, the source "simon-willison" with max_items 4 and 10 eligible items, and other sources with 20 eligible items, none of them with more than 9
- **When** a refresh runs
- **Then** the feed holds exactly 4 items from "simon-willison", the 4 highest-ranked of its 10
- **And** it holds all 20 items from the other sources

#### AC-03: A source's own max_items cannot raise its limit past the feed's source limit

- **Covers:** FR-04, INV-02, INV-01
- **Given** a source list with max_items 60 and no source_share setting, the source "hacker-news" with max_items 15 and 20 eligible items, and other sources with 10 eligible items
- **When** a refresh runs
- **Then** the feed holds exactly 9 items from "hacker-news", the 9 highest-ranked of its 20

#### AC-04: When too few other items are left, the feed is shorter

- **Covers:** FR-01, INV-01
- **Given** a source list with max_items 60 and source_share 15, the source "steelers-depot" with 30 eligible items and the source "good-blog" with 5 eligible items
- **When** a refresh runs
- **Then** the feed holds 14 items: the 9 highest-ranked from "steelers-depot" and all 5 from "good-blog"

#### AC-05: A tiny feed still gives each source one place

- **Covers:** FR-02, INV-01
- **Given** a source list with max_items 5 and source_share 15, the source "steelers-depot" with 4 eligible items that rank above every other item, and the source "good-blog" with 4 eligible items
- **When** a refresh runs
- **Then** the feed holds 2 items: the highest-ranked item from "steelers-depot" and the highest-ranked item from "good-blog"

#### AC-06: A source_share of 100 leaves only the feed's own bottom and the Reddit limit

- **Covers:** FR-01, FR-02, INV-05
- **Given** a source list with max_items 60, source_share 100 and reddit_share 25, the blog source "steelers-depot" with 70 eligible items, and the Reddit source "reddit-nfl" with 25 eligible posts that all rank above every blog item
- **When** a refresh runs
- **Then** the feed holds 60 items: the 15 highest-ranked posts from "reddit-nfl" and the 45 highest-ranked items from "steelers-depot"

#### AC-07: The Reddit limit still holds under the source limit

- **Covers:** FR-01, INV-05, INV-01
- **Given** a source list with max_items 60, no source_share setting and reddit_share 25, seven Reddit sources with 25 eligible posts each that all rank above every blog item, and blog sources with 80 eligible items, none of them with more than 9
- **When** a refresh runs
- **Then** the feed holds at most 15 Reddit items and no more than 9 items from any one source
- **And** the feed holds 60 items

#### AC-08: An out-of-range source_share is refused when there are no last good settings

- **Covers:** FR-05, FR-06, INV-03
- **Given** no last good settings, and a source list "feeds.yaml" with window_hours 36 and max_items 60 whose source_share is, in turn, 0, 101, -1, 15.5, true, "lots", empty and 100000000000000000000
- **When** the reader runs the refresh command for each
- **Then** each refresh is refused with the one line "The source list feeds.yaml is not usable: source_share must be a whole number from 1 to 100, not <value>", with the value as written
- **And** the last published feed is unchanged

#### AC-09: An out-of-range max_items on a source that is not a Reddit source is refused with its source named

- **Covers:** FR-05, FR-07, INV-03
- **Given** no last good settings, and a source list "feeds.yaml" with window_hours 36, max_items 60, source_share 200 and the blog source "steelers-depot" with max_items 0
- **When** the reader runs the refresh command
- **Then** the refresh is refused with the one line "The source list feeds.yaml is not usable: source_share must be a whole number from 1 to 100, not 200; source steelers-depot max_items must be a whole number from 1 to 60, not 0"

#### AC-10: An out-of-range source setting with last good settings still completes the refresh

- **Covers:** FR-05, INV-03
- **Given** last good settings exist, and the source list "feeds.yaml" now sets source_share to 100000000000000000000 and the blog source "steelers-depot" max_items to 61
- **When** the reader runs the refresh command
- **Then** the command ends successfully and writes a valid feed built from the last good settings
- **And** the status line ends with " · Using last good config"

#### AC-11: The settings check names each out-of-range source setting with its line

- **Covers:** FR-08, FR-06, FR-07
- **Given** a source list "feeds.yaml" whose source_share on line 5 is 150 and whose blog source "steelers-depot" on line 14 has max_items 61
- **When** the reader checks the settings
- **Then** the check lists "feeds.yaml line 5: source_share must be a whole number from 1 to 100, not 150"
- **And** it lists "feeds.yaml line 14: source steelers-depot max_items must be a whole number from 1 to 60, not 61"

#### AC-12: The shipped reasons for window_hours and max_items do not change

- **Covers:** INV-04
- **Given** no last good settings, and a source list "feeds.yaml" with window_hours 36, max_items 61 and source_share 150
- **When** the reader runs the refresh command
- **Then** the refresh is refused with exactly "The source list feeds.yaml is not usable: max_items must be a whole number from 1 to 60, not 61"

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-037/FR-01 | changed | FR-01 | The owner asked for a cap on every source: the feed now also passes over any source's items past that source's limit, not only Reddit items. |
| SLICE-037/FR-04 | changed | FR-05 | The broken-settings reason now also names an out-of-range source_share and any source's out-of-range max_items. |
| SLICE-037/FR-06 | changed | FR-07 | The same wording now names an out-of-range max_items on any source, not only a Reddit source. |
| SLICE-037/FR-07 | changed | FR-08 | The settings check now also lists source_share and any source's max_items. |
| SLICE-037/INV-01 | kept | AC-07 | The feed still holds no more Reddit items than the Reddit limit. |
| SLICE-037/INV-05 | kept | AC-12 | The shipped window_hours and max_items reasons stay exactly as they are. |
| SLICE-026/INV-01 | kept | AC-12 | A max_items outside 1 to 60 is still refused. |
| SLICE-014/R2 | kept | AC-10 | Broken settings with last good settings still build the feed from the last good ones. |
| SLICE-014/R3 | kept | AC-08 | Broken settings with no last good settings are still refused and the last published feed stays. |

## Dependencies and permissions

- **External dependencies:** None. The slice changes only which ranked items are kept.
- **Required permissions:** None.

## Assumptions

- The owner's request: put a cap on the most entries any one source can show, because Steelers Depot held 19 of the 60 items on the live feed on 16 December 2026 (.factory/tickets/LOCAL-033.md).
- Today only a Reddit source's own max_items setting is read; other sources' max_items settings are ignored, although feeds.yaml documents max_items for every source and sets it on steelers-depot (10), athletic-nfl (15), simon-willison (10), hacker-news (15) and economist-latest (10) (engine/src/feed_engine/config.py, feeds.yaml; SLICE-037 deferred this to SLICE-040).
- The feed's Reddit limit is reddit_share percent of max_items, 25 by default, and out-of-range Reddit settings are refused with "reddit_share must be a whole number from 0 to 100, not <value>" and "source <id> max_items must be a whole number from 1 to 60, not <value>" (SLICE-037; engine/src/feed_engine/config.py).
- The owner chose 15% (9 of 60) as the default share and chose that a source's own max_items can only lower its limit, never raise it past the share (interview, 16 December 2026).
- The owner confirmed that each source keeps at least 1 place, that source_share runs from 1 to 100, and that when too few other items are left the feed is shorter rather than letting a source past its limit (interview, 16 December 2026).
- An empty or null source_share is out of range, like an empty reddit_share; only a missing source_share takes the default.

## Accepted defaults

- None.

## Open questions

- None.
