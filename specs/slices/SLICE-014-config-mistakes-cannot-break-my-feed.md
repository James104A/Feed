# SLICE-014: Config mistakes cannot break my feed

> Epic: Reddit, safely (EPIC-004). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** The reader edits the source list or interests file
- **Outcome:** Mistakes are named in plain English, refreshes keep using the last good settings, and feed links are checked every week

## Scope

### In scope

- Checking the source list and interests file on every change, with a plain-English message naming the problem
- Using the last good settings when a refresh meets broken settings, and saying so on the page
- A weekly and on-demand live check of every feed link, with a report

### Out of scope

- Editing settings from inside the page (Deferred to SLICE-023)

## Preconditions

- At least one earlier refresh ran with valid settings, for the fallback to exist

## Invariants

- **INV-01:** A refresh MUST NOT publish an empty feed because of broken settings while last good settings exist.

## Functional requirements

- **FR-01:** [Event-driven] When the source list or interests file changes, the system SHALL check it and report any problem in plain English naming the line or field.
- **FR-02:** [Unwanted behavior] If a refresh finds the source list (feeds.yaml) or the interests file (interests.md) broken, counting an interests file that is missing, blank or unreadable as broken, and last good settings exist, then the system SHALL use the last good source list and interests file together, as one pair, and end the status line with " · Using last good config".
- **FR-03:** [Event-driven] When a refresh runs with valid settings, the system SHALL keep them as the last good settings.
- **FR-04:** [Event-driven] When the weekly link check runs or the reader starts it, the system SHALL try every feed link and report which work and which fail.

## Acceptance criteria

### Decision matrix

| Rule | Settings valid (Yes / Source list broken / Only interests file broken) | Last good settings exist | Expected outcome | Side effects | Covers |
|------|----------------|--------------------------|------------------|--------------|--------|
| R1   | Yes            | -                        | Feed built from the current settings | Current settings kept as last good | FR-03 |
| R2   | not Yes        | Yes                      | Feed built from the last good settings; status line ends with " · Using last good config" | None | FR-02, INV-01 |
| R3   | Source list broken | No                   | Refresh refused as shipped, with its shipped message; last published feed stays | Shipped refusal message on stderr; non-zero exit; nothing published or saved | FR-02 |
| R4   | Only interests file broken | No           | Refresh not refused: it runs as shipped with "AI off" and publishes the feed | Feed published; no last good settings saved | FR-02 |

### Scenarios

#### AC-01: A typo is named in plain English

- **Covers:** FR-01
- **Given** the reader saves a source list where one source has no link
- **When** the change is checked
- **Then** the check fails with a message naming that source and saying its link is missing

#### AC-02: Broken settings fall back

- **Covers:** FR-02, INV-01
- **Given** last good settings from 9:00am and a broken source list saved at 10:00am
- **When** the 10:30am refresh runs
- **Then** the feed is built from the 9:00am settings and the status line ends with " · Using last good config"

#### AC-03: Good settings become the fallback

- **Covers:** FR-03
- **Given** a valid source list
- **When** a refresh runs
- **Then** those settings are kept as the last good settings

#### AC-04: The weekly link check reports

- **Covers:** FR-04
- **Given** 27 feed links, 2 of which fail
- **When** the weekly check runs
- **Then** the report lists 25 working and 2 failing links

#### AC-05: A missing interests file falls back with its source list

- **Covers:** FR-02, INV-01
- **Given** last good settings from 9:00am and an interests file deleted at 10:00am while the source list was also edited
- **When** the 10:30am refresh runs
- **Then** the feed is built from the 9:00am source list and the 9:00am interests file together, and the status line ends with " · Using last good config"

#### AC-06: A missing interests file with no last good settings still publishes

- **Covers:** FR-02
- **Given** a valid source list, no interests file and no last good settings
- **When** a refresh runs
- **Then** the refresh is not refused and the feed is published with "AI off"
- **And** no last good settings are saved

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-026/FR-01 | changed | FR-02 | Refused only when no last good settings exist; otherwise the refresh uses the last good settings. |
| SLICE-026/FR-02 | changed | FR-02 | Refused only when no last good settings exist; otherwise the refresh uses the last good settings. |
| SLICE-026/FR-03 | changed | FR-02 | Refused only when no last good settings exist; otherwise the refresh uses the last good settings. |
| SLICE-026/R1 | changed | R2 | Refused only when no last good settings exist (R3); otherwise the refresh uses the last good settings. |
| SLICE-026/R2 | changed | R2 | Refused only when no last good settings exist (R3); otherwise the refresh uses the last good settings. |
| SLICE-026/R3 | changed | R2 | Refused only when no last good settings exist (R3); otherwise the refresh uses the last good settings. |
| SLICE-002/FR-05 | changed | FR-02 | The status line ends with " · Using last good config" while the last good settings are in use. |

## Dependencies and permissions

- **External dependencies:** The reader's news sources, checked live each week (failure: FR-02)
- **Required permissions:** None. Checks run on the reader's behalf.

## Assumptions

- The weekly live check runs on the code-hosting service's network because the build environment cannot reach feed sites (docs/architecture.md §10).
- These are the product owner's answers to the builders' question on LOCAL-014, given on 2026-12-02: when the source list or interests file is broken at refresh time and last good settings exist, the refresh uses the last good settings, changing shipped SLICE-026 FR-01 to FR-03 and R1 to R3 for that case; when no last good settings exist, SLICE-026's refusal stays as shipped (R3); the status line ends with " · Using last good config" while the fallback is in use, extending shipped SLICE-002 FR-05; an interests file that is missing, blank or unreadable counts as broken; and the source list and interests file fall back together, as one pair.
- The product owner's answer, first given on 2026-12-03 and confirmed for this spec on 2026-12-05: when the source list is valid but the interests file is missing, blank or unreadable and no last good settings exist, the refresh is not refused; it runs as shipped with "AI off", publishes the feed and saves no last good settings (R4). A broken source list with no last good settings is still refused with SLICE-026's shipped message, and the last published feed stays (R3).

## Accepted defaults

- Link check weekly and on demand (FR-04).

## Open questions

- None.
