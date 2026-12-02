# SLICE-011: I am told when the feed is broken or stale

> Epic: It feels like an app, not a web page (EPIC-003). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** The reader opens Feed
- **Outcome:** A banner warns when the feed is stale during the day, and failing sources can be listed

## Scope

### In scope

- A banner when the feed is more than 3 hours old between 6am and midnight Eastern time
- A tappable failing-sources count that lists each failing source with its last error

### Out of scope

- Alerts sent outside the page (Deferred to SLICE-021)

## Preconditions

- The feed records when it was built and which sources failed

## Invariants

- **INV-01:** The stale banner MUST NOT appear between midnight and 6am Eastern time.

## Functional requirements

- **FR-01:** [State-driven] While it is between 6am and midnight Eastern time and the feed was built more than 3 hours ago, the system SHALL show a banner reading "Feed hasn't updated since <time>".
- **FR-02:** [Event-driven] When the reader taps the failing-sources count, the system SHALL list each failing source by its source id (for example "steelers-depot") with its last error.
- **FR-03:** [State-driven] While no source is failing, the system SHALL show no failing-sources count.

## Acceptance criteria

### Decision matrix

| Rule | Eastern time (6am to midnight / Midnight to 6am) | Feed older than 3 hours | Expected outcome | Side effects | Covers |
|------|---------------------------------------------------|-------------------------|------------------|--------------|--------|
| R1   | Midnight to 6am                                   | -                       | No banner; No message shown | None | INV-01 |
| R2   | 6am to midnight                                   | Yes                     | "Feed hasn't updated since <time>" | None | FR-01 |
| R3   | 6am to midnight                                   | No                      | No banner; No message shown | None | FR-01 |

### Scenarios

#### AC-01: A stale daytime feed shows a banner

- **Covers:** FR-01
- **Given** the feed was built at 9:00am and it is now 1:00pm Eastern time
- **When** the reader opens Feed
- **Then** the banner reads "Feed hasn't updated since 9:00am"

#### AC-02: No banner overnight

- **Covers:** INV-01
- **Given** the feed was built at 11:30pm and it is now 4:00am Eastern time
- **When** the reader opens Feed
- **Then** no banner shows

#### AC-03: Failing sources can be listed

- **Covers:** FR-02
- **Given** the source "steelers-depot" is failing with "Could not reach the site"
- **When** the reader taps "1 failing"
- **Then** the list shows "steelers-depot" and "Could not reach the site"

#### AC-04: No failures, no count

- **Covers:** FR-03
- **Given** no source is failing
- **When** the reader opens Feed
- **Then** the status line shows no failing count

## Effects on shipped behaviour

None.

## Dependencies and permissions

- **External dependencies:** None.
- **Required permissions:** None. The page is public.

## Assumptions

- The 3-hour threshold comes from docs/prd.md FR-12.
- The failing-sources list shows each source's id as written in the sources list (feeds.yaml), not a display name, because a source that failed has no title. This is the product owner's answer (Option A) to the builders' question on FR-02 and AC-03, given on 2026-11-30.

## Accepted defaults

- Stale after 3 hours during the day (FR-01).

## Open questions

- None.
