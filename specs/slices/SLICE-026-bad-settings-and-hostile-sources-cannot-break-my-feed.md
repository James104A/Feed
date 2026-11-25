# SLICE-026: Bad settings and hostile sources cannot break my feed

## Summary

- **Actor:** Reader
- **Trigger:** A feed refresh runs with the reader's source list and settings
- **Outcome:** The refresh either writes a valid feed file of at most 60 items or is refused with one plain-English line, whatever the settings say or a source sends

## Scope

### In scope

- Refusing a refresh whose window_hours setting is not a whole number from 1 to 168, with a one-line reason naming the setting and its value
- Refusing a refresh whose max_items setting is not a whole number from 1 to 60, with a one-line reason naming the setting and its value
- Reading no more than 5 MB of any one source's response, and listing a larger source as failing with a one-line reason while the refresh carries on
- Writing every item link's web scheme in lower case, so an entry such as "HTTP://example.com/a" can never make the feed file invalid against the published feed format
- Refusing a refresh whose feed file cannot be written, with a one-line reason and the documented refused result, never a crash report
- Starting the refresh as "python -m feed_engine refresh", as the architecture document describes
- An internal tidy-up with no behaviour change: one shared way of turning a reason into one line (upheld by INV-05)

### Out of scope

- Checking the settings when the reader saves them, and falling back to the last good settings when they are broken (Deferred to SLICE-014)

## Preconditions

- The reader's source list exists, can be read, and names at least one source under a topic
- The refresh knows the current time
- A whole number means a number written in the settings with no fractional part; text, true or false, and fractions are not whole numbers

## Invariants

- **INV-01:** A refresh MUST NOT build a feed with a max_items setting outside the whole numbers 1 to 60.
- **INV-02:** A refresh MUST NOT build a feed with a window_hours setting outside the whole numbers 1 to 168.
- **INV-03:** A refresh MUST NOT read more than 5 MB (5,000,000 bytes) of any one source's response.
- **INV-04:** Every item link in the feed file MUST begin with "http://" or "https://" written in lower case.
- **INV-05:** Every refusal reason the refresh shows MUST be exactly one line of text.
- **INV-06:** A refused refresh MUST NOT change or remove a feed file that already exists at the output path.

## Functional requirements

- **FR-01:** [Unwanted behavior] If the window_hours setting is not a whole number from 1 to 168 and the max_items setting is a whole number from 1 to 60, then the system SHALL refuse the refresh and show "The source list <path> is not usable: window_hours must be a whole number from 1 to 168, not <value>".
- **FR-02:** [Unwanted behavior] If the max_items setting is not a whole number from 1 to 60 and the window_hours setting is a whole number from 1 to 168, then the system SHALL refuse the refresh and show "The source list <path> is not usable: max_items must be a whole number from 1 to 60, not <value>".
- **FR-03:** [Unwanted behavior] If neither setting is a whole number in its range, then the system SHALL refuse the refresh and show "The source list <path> is not usable: window_hours must be a whole number from 1 to 168, not <value>; max_items must be a whole number from 1 to 60, not <value>".
- **FR-04:** [Unwanted behavior] If a source's response is larger than 5 MB, then the system SHALL leave that source out, list it as failing with "The source sent more than 5 MB", and still write the feed file from the other sources.
- **FR-05:** [Event-driven] When an entry's link begins with "http://" or "https://" written in any mix of upper and lower case, the system SHALL keep the item with that part of its link written in lower case.
- **FR-06:** [Unwanted behavior] If the feed file cannot be written to the output path, then the system SHALL refuse the refresh and show "Cannot write the feed file <path>: <reason>".
- **FR-07:** [Ubiquitous] The system SHALL run a refresh started as "python -m feed_engine refresh" exactly as it runs one started as "feed-engine refresh".

## Acceptance criteria

### Decision matrix

| Rule | window_hours (In range / Out of range) | max_items (In range / Out of range) | Output path writable | Source response size (Up to 5 MB / Over 5 MB) | Link scheme case (Lower case / Upper or mixed case) | Expected outcome | Side effects | Covers |
|------|------|------|------|------|------|------------------|--------------|--------|
| R1   | Out of range | In range | - | - | - | Refresh refused with "The source list <path> is not usable: window_hours must be a whole number from 1 to 168, not <value>" | None | FR-01, INV-02, INV-05, INV-06 |
| R2   | In range | Out of range | - | - | - | Refresh refused with "The source list <path> is not usable: max_items must be a whole number from 1 to 60, not <value>" | None | FR-02, INV-01, INV-05, INV-06 |
| R3   | Out of range | Out of range | - | - | - | Refresh refused with "The source list <path> is not usable: window_hours must be a whole number from 1 to 168, not <value>; max_items must be a whole number from 1 to 60, not <value>" | None | FR-03, INV-01, INV-02, INV-05, INV-06 |
| R4   | In range | In range | No | - | - | Refresh refused with "Cannot write the feed file <path>: <reason>" | None | FR-06, INV-05, INV-06 |
| R5   | In range | In range | Yes | Over 5 MB | - | Source listed as failing with "The source sent more than 5 MB"; other sources still appear | Feed file written without this source | FR-04, INV-03 |
| R6   | In range | In range | Yes | Up to 5 MB | Upper or mixed case | Item shown with its link's scheme written in lower case | Item added to the feed file | FR-05, INV-04 |
| R7   | In range | In range | Yes | Up to 5 MB | Lower case | Item shown with its link unchanged | Item added to the feed file | INV-04 |

### Scenarios

#### AC-01: Too many items in the settings is refused

- **Covers:** FR-02, INV-01, INV-05, INV-06
- **Given** the source list "feeds.yaml" sets window_hours to 36 and max_items to 61
- **And** a feed file from an earlier refresh exists at the output path
- **When** a refresh runs
- **Then** the refresh is refused with the one line "The source list feeds.yaml is not usable: max_items must be a whole number from 1 to 60, not 61"
- **And** the earlier feed file is unchanged and no summary is shown

#### AC-02: A zero-hour window is refused

- **Covers:** FR-01, INV-02, INV-05, INV-06
- **Given** the source list "feeds.yaml" sets window_hours to 0 and max_items to 60
- **When** a refresh runs
- **Then** the refresh is refused with the one line "The source list feeds.yaml is not usable: window_hours must be a whole number from 1 to 168, not 0"
- **And** no feed file is written

#### AC-03: Two bad settings are named together in one line

- **Covers:** FR-03, INV-01, INV-02, INV-05
- **Given** the source list "feeds.yaml" sets window_hours to 200 and max_items to -5
- **When** a refresh runs
- **Then** the refresh is refused with the one line "The source list feeds.yaml is not usable: window_hours must be a whole number from 1 to 168, not 200; max_items must be a whole number from 1 to 60, not -5"

#### AC-04: The highest allowed settings still stop at 60 items

- **Covers:** INV-01, INV-02
- **Given** the source list sets window_hours to 168 and max_items to 60 and sample-feeds mode is on
- **And** the sources together have 75 entries published within the last 100 hours
- **When** a refresh runs
- **Then** the feed file holds exactly the 60 newest items

#### AC-05: The lowest allowed settings are accepted

- **Covers:** INV-01, INV-02
- **Given** the source list sets window_hours to 1 and max_items to 1 and sample-feeds mode is on
- **And** one source has 3 entries published 10, 20 and 30 minutes ago and one published 2 hours ago
- **When** a refresh runs
- **Then** the feed file holds only the entry published 10 minutes ago

#### AC-06: An oversized source fails alone

- **Covers:** FR-04, INV-03
- **Given** the source list names "Example Blog", whose feed is valid, and "Big Feed", whose response is 5,000,001 bytes long
- **When** a refresh runs
- **Then** the feed file holds the items from "Example Blog"
- **And** "Big Feed" is listed as failing with "The source sent more than 5 MB"
- **And** the refresh finishes as written, not refused

#### AC-07: A source of exactly 5 MB is read

- **Covers:** INV-03
- **Given** the source "Example Blog" sends a valid feed exactly 5,000,000 bytes long with one entry published 1 hour ago
- **When** a refresh runs
- **Then** that entry is in the feed file and "Example Blog" is not listed as failing

#### AC-08: An upper-case link scheme is written in lower case

- **Covers:** FR-05, INV-04
- **Given** a source has one entry published 1 hour ago with the link "HTTP://example.com/a" and one with the link "Https://example.com/b"
- **When** a refresh runs
- **Then** the feed file holds both items, with the links "http://example.com/a" and "https://example.com/b"
- **And** the feed file is valid against the published feed format

#### AC-09: The same link in two letter cases appears once

- **Covers:** FR-05
- **Given** one source lists "HTTP://example.com/story" and "http://example.com/story" within the window
- **When** a refresh runs
- **Then** the feed file holds one item, with the link "http://example.com/story"

#### AC-10: An unwritable output path is refused in one line

- **Covers:** FR-06, INV-05, INV-06
- **Given** the output path "out/feed.json" sits under "out", which is a file and not a folder
- **When** a refresh runs
- **Then** the refresh is refused with one line starting "Cannot write the feed file out/feed.json: "
- **And** no crash report and no summary are shown, and "out" is unchanged

#### AC-11: The refresh starts the documented way

- **Covers:** FR-07
- **Given** sample-feeds mode is on and the source list names "Example Blog" with 3 entries published within the last 10 hours
- **When** the reader starts the refresh as "python -m feed_engine refresh"
- **Then** the feed file holds the 3 items newest first and the summary line is shown, exactly as for "feed-engine refresh"

#### AC-12: The reader's 36-hour window still leaves old items out

- **Covers:** INV-02
- **Given** the source list sets window_hours to 36 and a source has one entry published 2 hours ago and one published 40 hours ago
- **When** a refresh runs
- **Then** only the 2-hour-old item is in the feed file

#### AC-13: A link that is not a web link is still left out in any letter case

- **Covers:** INV-04
- **Given** a source has one entry published 1 hour ago whose link is "MAILTO:reader@example.com"
- **When** a refresh runs
- **Then** that entry is not in the feed file

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-001/INV-01 | kept | AC-04 | The 60-item cap now holds for every accepted setting. |
| SLICE-001/INV-02 | kept | AC-12 | How the window is applied is unchanged; this slice only refuses settings outside 1 to 168. |
| SLICE-001/INV-04 | kept | AC-08 | Links are still normal website links, now always with a lower-case scheme. |
| SLICE-001/FR-02 | kept | AC-11 | The feed file is still written newest first when it can be written. |
| SLICE-001/FR-03 | kept | AC-08 | Each item still carries its link, with only the scheme's letter case changed. |
| SLICE-001/FR-04 | kept | AC-06 | An oversized source is one more way a source fails; the other sources still appear. |
| SLICE-001/FR-05 | kept | AC-13 | An entry without a web link is still left out, whatever its letter case. |
| SLICE-001/FR-06 | kept | AC-09 | Repeated links from one source still give one item, comparing schemes in lower case. |
| SLICE-001/FR-07 | kept | AC-06 | The oversized source is recorded among the failing sources. |
| SLICE-001/R1 | kept | AC-06 | An unreadable source is still listed as failing while the others appear. |
| SLICE-001/R4 | kept | AC-08 | A recent entry with a title and web link is still shown. |
| SLICE-002/FR-03 | kept | AC-08 | A card still opens the item's original link; a lower-case scheme names the same web address. |
| SLICE-002/FR-05 | kept | AC-06 | An oversized source is counted in the status line's failing sources like any other failing source. |
| SLICE-002/FR-07 | kept | AC-01 | A refused refresh leaves the earlier feed file in place, so the page still loads it. |

## Dependencies and permissions

- **External dependencies:** The reader's news sources on the internet, which supply the entries and can send oversized responses (failure: FR-04)
- **Required permissions:** None. The refresh runs on the reader's own behalf with no sign-in.

## Assumptions

- The ticket sets the ranges: max_items 1 to 60 and window_hours 1 to 168; out-of-range values are refused with a plain-English reason (.factory/tickets/LOCAL-017.md, item 1) (INV-01, INV-02, FR-01, FR-02).
- Today both settings are read as any whole number with no range, so a negative max_items drops the newest items and a value above 60 breaks the 60-item bottom (engine/src/feed_engine/config.py, engine/src/feed_engine/selection.py; docs/changes/LOCAL-001.md review notes).
- SLICE-001 says its 36-hour window and 60-item limit come from the reader's settings in feeds.yaml, and the shipped feeds.yaml sets window_hours 36 and max_items 60 (specs/slices/SLICE-001-recent-items-from-my-sources-become-one-feed.md, feeds.yaml).
- The published feed format requires each item link to start with lower-case "http://" or "https://" (contracts/feed.schema.json), while the current link check accepts an upper-case scheme and stores it as written (engine/src/feed_engine/normalize.py).
- The documented refused result is the command's "nothing was written" result, which prints a one-line reason; today an unwritable output path ends in a crash report instead (contracts/cli/feed-engine-refresh.schema.json, engine/src/feed_engine/cli.py).
- The architecture document starts the engine as "python -m feed_engine refresh" (docs/architecture.md) (FR-07).
- Decided without a PM: the source size cap is 5 MB, counted as 5,000,000 bytes, the ticket's own example and the stricter of the two readings of "5 MB"; a response of exactly 5,000,000 bytes is read (INV-03, FR-04).
- Decided without a PM: the size cap also applies to saved sample feeds in sample-feeds mode, the stricter reading, so the cap can be checked without the internet (FR-04).
- Decided without a PM: when both settings are out of range, one line names both, window_hours first, so the reader can fix both at once (FR-03).
- Decided without a PM: settings are checked before the output path, so a bad setting is reported even when the output path is also unwritable (R1, R2, R3).
- Decided without a PM: only the scheme of a link is lower-cased; the rest of the link is kept as the source wrote it, and the lower-cased link is the one used to spot repeated links (FR-05).
- Decided without a PM: the refusal messages copy the voice of the existing messages ("The source list <path> is not usable: ...", "Cannot read the source list <path>: ...", "The source answered with HTTP status <n>") (FR-01, FR-02, FR-03, FR-04, FR-06).
- Decided without a PM: a setting written as text, true or false, or a fraction is refused like an out-of-range number, the stricter reading; a missing setting keeps today's refusal (Preconditions, FR-01, FR-02).
- Decided without a PM: SLICE-001/INV-02 is kept. Its 36 hours is the reader's window_hours setting by SLICE-001's own assumption, this slice does not change how the window is applied, and today any window is accepted, so refusing values above 168 narrows rather than widens what a refresh can do (AC-12).
- Decided without a PM: the shipped SLICE-001 and SLICE-002 rules listed under Effects on shipped behaviour are kept, each proved by the named scenario.

## Accepted defaults

- None.

## Open questions

- None.
