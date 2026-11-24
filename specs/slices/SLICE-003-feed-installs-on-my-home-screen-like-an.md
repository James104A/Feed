# SLICE-003: Feed installs on my home screen like an app

> Epic: A live feed on my phone (EPIC-001). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** The reader adds Feed to their phone's home screen and opens it from the icon
- **Outcome:** Feed opens full screen like an app, still shows the last feed offline and picks up new feeds without a manual reload

## Scope

### In scope

- An app name, icon and theme colour so Feed can be added to the home screen and opens full screen
- Keeping the page and the last feed on the phone after a visit
- Showing the saved feed with a "Showing saved copy" note when offline
- Picking up a newer feed when Feed is opened or brought back to the front

### Out of scope

- Restoring scroll position and opened items after leaving (Deferred to SLICE-009)
- A stale banner when the feed is old (Deferred to SLICE-011)

## Preconditions

- The feed page from SLICE-002 is published at a secure web address

## Invariants

- **INV-01:** Feed MUST open without browser bars when launched from the home screen icon.
- **INV-02:** The saved copy MUST be replaced whenever a newer feed is loaded.

## Functional requirements

- **FR-01:** [Ubiquitous] The system SHALL describe itself to the phone with the name "Feed", an icon in 192 and 512 pixel sizes, a theme colour and a full-screen display.
- **FR-02:** [Event-driven] When the reader opens Feed online, the system SHALL load the newest feed and keep a saved copy of the page and feed on the phone.
- **FR-03:** [Unwanted behavior] If the reader opens Feed while offline, then the system SHALL show the saved feed with the note "Showing saved copy".
- **FR-04:** [Event-driven] When the reader brings Feed back to the front more than 10 minutes after it last loaded, the system SHALL check for a newer feed and show it without a manual reload.
- **FR-05:** [Unwanted behavior] If the reader opens Feed offline and no saved copy exists, then the system SHALL show "You're offline and Feed hasn't been saved yet. Connect once to save it."

## Acceptance criteria

### Decision matrix

| Rule | Online | Saved copy exists | Expected outcome | Side effects | Covers |
|------|--------|-------------------|------------------|--------------|--------|
| R1   | Yes    | -                 | Newest feed shown | Saved copy of page and feed updated | FR-02, INV-02 |
| R2   | No     | Yes               | Saved feed shown with "Showing saved copy" | None | FR-03 |
| R3   | No     | No                | "You're offline and Feed hasn't been saved yet. Connect once to save it." | None | FR-05 |

### Scenarios

#### AC-01: Feed can be installed and opens full screen

- **Covers:** FR-01, INV-01
- **Given** the published Feed page
- **When** the phone reads how Feed describes itself
- **Then** it finds the name "Feed", icons of 192 and 512 pixels, a theme colour and a full-screen display

#### AC-02: Feed works offline after one visit

- **Covers:** FR-02, FR-03
- **Given** the reader opened Feed once online and saw 12 items
- **When** the reader opens Feed with no connection
- **Then** the same 12 items appear with the note "Showing saved copy"

#### AC-03: Coming back picks up a newer feed

- **Covers:** FR-04, INV-02
- **Given** the reader opened Feed at 9:00am and a newer feed was published at 9:30am
- **When** the reader brings Feed back to the front at 9:45am
- **Then** the 9:30am feed is shown without a manual reload

#### AC-04: Offline before any visit explains itself

- **Covers:** FR-05
- **Given** the reader has never opened Feed on this phone
- **When** the reader opens Feed with no connection
- **Then** the page shows "You're offline and Feed hasn't been saved yet. Connect once to save it."

## Effects on shipped behaviour

None.

## Dependencies and permissions

- **External dependencies:** None.
- **Required permissions:** None. Anyone with the address can add Feed to their home screen.

## Assumptions

- A newer feed is checked for when Feed returns to the front after 10 minutes: decided by the agent as "you decide" from the architecture (docs/architecture.md §6.5) (FR-04).
- The offline-before-first-visit message is the agent's wording, accepted as "you decide" (FR-05).

## Accepted defaults

- Feed checks for a newer feed when brought back after 10 minutes (FR-04).

## Open questions

- None.
