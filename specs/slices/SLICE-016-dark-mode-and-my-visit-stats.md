# SLICE-016: Dark mode and my visit stats

> Epic: Polish (EPIC-005). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** The reader opens Feed
- **Outcome:** Feed follows the phone's dark mode, and a quiet footer shows the reader's own visit stats

## Scope

### In scope

- A dark theme that follows the phone's setting, with readable contrast
- A footer showing visits today, visits this week and the average visit length
- Keeping visit records only on the reader's phone

### Out of scope

- A manual light or dark switch (Deferred to SLICE-025)

## Preconditions

- The feed page from SLICE-002 is shown

## Invariants

- **INV-01:** Visit records MUST stay on the reader's device and MUST NOT be sent anywhere.
- **INV-02:** Body text MUST have a contrast ratio of at least 4.5 to 1 in both themes.

## Functional requirements

- **FR-01:** [State-driven] While the phone is in dark mode, the system SHALL show the dark theme.
- **FR-02:** [Event-driven] When the reader opens Feed, the system SHALL record a visit start on the phone.
- **FR-03:** [Event-driven] When Feed is hidden or closed, the system SHALL record the visit's length on the phone.
- **FR-04:** [Ubiquitous] The system SHALL show in the footer "<n> visits today · <n> this week · avg <m> min".
- **FR-05:** [Unwanted behavior] If the phone does not allow Feed to remember anything, then the system SHALL hide the visit stats.

## Acceptance criteria

### Decision matrix

| Rule | Phone in dark mode | Memory allowed | Expected outcome | Side effects | Covers |
|------|--------------------|----------------|------------------|--------------|--------|
| R1   | Yes                | Yes            | Dark theme with visit stats | Visit recorded | FR-01, FR-02, FR-04 |
| R2   | No                 | Yes            | Light theme with visit stats | Visit recorded | FR-02, FR-04 |
| R3   | -                  | No             | Theme follows the phone; stats hidden; No message shown | None | FR-05 |

### Scenarios

#### AC-01: Dark mode follows the phone

- **Covers:** FR-01, INV-02
- **Given** the phone is in dark mode
- **When** the reader opens Feed
- **Then** the dark theme shows and body text has at least 4.5 to 1 contrast

#### AC-02: Visit stats count up

- **Covers:** FR-02, FR-03, FR-04, INV-01
- **Given** the reader visited twice today for 4 and 6 minutes, and 5 times this week
- **When** the reader opens Feed a third time today
- **Then** the footer shows "3 visits today · 6 this week · avg 5 min" and nothing is sent anywhere

#### AC-03: No memory hides the stats

- **Covers:** FR-05
- **Given** the phone blocks Feed from remembering anything
- **When** the reader opens Feed
- **Then** no visit stats show and the page works

## Effects on shipped behaviour

None.

## Dependencies and permissions

- **External dependencies:** None.
- **Required permissions:** None. Records stay on the reader's phone.

## Assumptions

- Visit stats double as the habit measure in docs/prd.md §8.

## Accepted defaults

- Contrast of at least 4.5 to 1 (INV-02).

## Open questions

- None.
