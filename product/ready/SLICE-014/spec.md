# SLICE-014: Config mistakes cannot break my feed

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
- **FR-02:** [Unwanted behavior] If a refresh finds the settings broken, then the system SHALL use the last good settings and show "Using last good config" in the status line.
- **FR-03:** [Event-driven] When a refresh runs with valid settings, the system SHALL keep them as the last good settings.
- **FR-04:** [Event-driven] When the weekly link check runs or the reader starts it, the system SHALL try every feed link and report which work and which fail.

## Acceptance criteria

### Decision matrix

| Rule | Settings valid | Last good settings exist | Expected outcome | Side effects | Covers |
|------|----------------|--------------------------|------------------|--------------|--------|
| R1   | Yes            | -                        | Feed built from the current settings | Current settings kept as last good | FR-03 |
| R2   | No             | Yes                      | Feed built from the last good settings with "Using last good config" | None | FR-02, INV-01 |
| R3   | No             | No                       | Refresh marked failed; last published feed stays | Failure recorded | FR-02 |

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
- **Then** the feed is built from the 9:00am settings and the status line says "Using last good config"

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

## Effects on shipped behaviour

None.

## Dependencies and permissions

- **External dependencies:** The reader's news sources, checked live each week (failure: FR-02)
- **Required permissions:** None. Checks run on the reader's behalf.

## Assumptions

- The weekly live check runs on the code-hosting service's network because the build environment cannot reach feed sites (docs/architecture.md §10).

## Accepted defaults

- Link check weekly and on demand (FR-04).

## Open questions

- None.
