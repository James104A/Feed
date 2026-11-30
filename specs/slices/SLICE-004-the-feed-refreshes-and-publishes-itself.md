# SLICE-004: The feed refreshes and publishes itself

> Epic: A live feed on my phone (EPIC-001). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** The scheduled refresh time arrives, or the reader asks for a refresh by hand
- **Outcome:** A new feed and page are published to the reader's free public website without the reader doing anything

## Scope

### In scope

- A refresh about every 30 minutes between 6am and midnight Eastern time, correct through daylight saving changes
- A refresh the reader can start by hand
- Building the feed and the page and publishing both to the free public website
- Keeping the refresh's working memory apart from the project's main history
- A small keepalive in the main history after 45 quiet days, so the schedule is not switched off
- Automatic checks of every change to the project, using no secret keys
- Never running two refreshes at once

### Out of scope

- Quality judging during the refresh (Deferred to SLICE-006)
- Reddit fetching during the refresh (Deferred to SLICE-012)
- Config checks and weekly feed link checks (Deferred to SLICE-014)

## Preconditions

- The engine from SLICE-001 and the page from SLICE-002 can each be built from the project
- The reader has switched on the free public website for the project

## Invariants

- **INV-01:** Scheduled refreshes MUST NOT start between midnight and 6am Eastern time.
- **INV-02:** Two refreshes MUST NOT run at the same time.
- **INV-03:** Routine refresh records MUST NOT be added to the project's main history.
- **INV-04:** The automatic checks of project changes MUST NOT use any secret key.

## Functional requirements

- **FR-01:** [Ubiquitous] The system SHALL start a refresh about every 30 minutes between 6am and midnight Eastern time.
- **FR-02:** [Event-driven] When the reader starts a refresh by hand, the system SHALL run it at once, whatever the time.
- **FR-03:** [Event-driven] When a refresh runs, the system SHALL build the feed and the page and publish both to the public website.
- **FR-04:** [Event-driven] When a refresh finishes, the system SHALL save its working memory separately from the project's main history.
- **FR-05:** [Event-driven] When a refresh runs and the main history has had no change for 45 days or more, the system SHALL add one small keepalive change to the main history.
- **FR-06:** [Event-driven] When any change is made to the project, the system SHALL run the project's tests and checks.
- **FR-07:** [Unwanted behavior] If a refresh fails to build, then the system SHALL leave the last published feed in place and mark the refresh as failed.
- **FR-08:** [Unwanted behavior] If a refresh is due while another is still running, then the system SHALL wait for the running one to finish instead of starting a second.

## Acceptance criteria

### Decision matrix

| Rule | Started by (Schedule / Reader) | Eastern time (6am to midnight / Midnight to 6am) | Build succeeds | Expected outcome | Side effects | Covers |
|------|--------------------------------|---------------------------------------------------|----------------|------------------|--------------|--------|
| R1   | Schedule                       | Midnight to 6am                                   | -              | No refresh runs; No message shown | None | INV-01 |
| R2   | Schedule                       | 6am to midnight                                   | Yes            | New feed and page published | Working memory saved separately | FR-01, FR-03, FR-04 |
| R3   | Reader                         | -                                                 | Yes            | New feed and page published | Working memory saved separately | FR-02, FR-03, FR-04 |
| R4   | not Reader                     | 6am to midnight                                   | No             | Last published feed stays | Refresh recorded as failed | FR-07 |
| R5   | Reader                         | -                                                 | No             | Last published feed stays | Refresh recorded as failed | FR-07 |

### Scenarios

#### AC-01: A daytime refresh publishes a new feed

- **Covers:** FR-01, FR-03, FR-04, INV-03
- **Given** it is 9:00am Eastern time on a weekday
- **When** the scheduled refresh runs
- **Then** a new feed and page are published to the public website
- **And** the working memory is saved separately and the main history gains no routine refresh record

#### AC-02: No scheduled refresh overnight, in summer or winter

- **Covers:** INV-01
- **Given** it is 2:00am Eastern time in July and again at 2:00am Eastern time in January
- **When** the schedule fires
- **Then** no refresh runs either time

#### AC-03: The reader can refresh by hand at any time

- **Covers:** FR-02
- **Given** it is 1:00am Eastern time
- **When** the reader starts a refresh by hand
- **Then** a new feed and page are published

#### AC-04: Quiet projects keep their schedule

- **Covers:** FR-05
- **Given** the main history has had no change for 46 days
- **When** a refresh runs
- **Then** one small keepalive change is added to the main history

#### AC-05: Refreshes are set up never to overlap

- **Covers:** FR-08, INV-02
- **Given** the refresh's schedule settings as they will be published
- **When** they are checked before launch
- **Then** they put every refresh in one queue that lets a running refresh finish and holds the next one until it does, never cancelling or running two at once

#### AC-06: A failed build keeps the last feed

- **Covers:** FR-07
- **Given** the feed published at 9:00am and a build error in the 9:30am refresh
- **When** the 9:30am refresh runs
- **Then** the 9:00am feed is still published and the refresh is marked failed

#### AC-07: Every project change is set up to be checked without secrets

- **Covers:** FR-06, INV-04
- **Given** the automatic checks' settings as they will be published
- **When** they are checked before launch
- **Then** they run the project's tests and checks on every change and every proposed change, and they name no secret key the reader stores

## Effects on shipped behaviour

None.

## Dependencies and permissions

- **External dependencies:** The code-hosting service's scheduler and free website, which run and publish the refresh (failure: FR-07)
- **Required permissions:** None. The refresh runs on the reader's behalf; only the reader can start one by hand.

## Assumptions

- AC-05 and AC-07 are proven from the published settings before launch, as the reader decided, because overlapping runs and the checks' secrets can only be observed on the live code-hosting service; the first live runs are watched after launch (docs/mach/NEXT-STEPS.md).
- Hosting, scheduling and publishing use the services decided in docs/adr/0005-github-actions-schedule-and-github-pages.md.
- The refresh's working memory is kept apart from the main history as decided in docs/adr/0003-no-database-json-state-and-local-storage.md.

## Accepted defaults

- Refresh about every 30 minutes (FR-01).
- Active hours 6am to midnight Eastern time (INV-01).
- Keepalive after 45 quiet days (FR-05).

## Open questions

- None.
