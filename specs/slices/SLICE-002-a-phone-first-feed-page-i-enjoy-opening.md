# SLICE-002: A phone-first feed page I enjoy opening

> Epic: A live feed on my phone (EPIC-001). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** The reader opens the Feed page on their phone
- **Outcome:** The reader sees the feed as readable cards that open the original, with a status line and a clear end

## Scope

### In scope

- Showing each feed item as a card with title, source, topic badge, how long ago it was posted and its summary or teaser
- Opening the original article in a new tab when a card is tapped
- A Paywall badge on paywalled items, which show only the publisher's teaser
- A status line with the update time, item and source counts, and the number of failing sources
- A clear end message with the next refresh time, and no further loading
- A friendly message when the feed cannot be loaded
- A phone-first layout with no sideways scrolling, built with the project's chosen design system

### Out of scope

- Installing Feed on the home screen and offline use (Deferred to SLICE-003)
- Unseen-first ordering and the seen divider (Deferred to SLICE-008)
- Topic chips (Deferred to SLICE-010)
- A stale banner and the list of failing sources (Deferred to SLICE-011)
- Expanding Reddit text posts in the page (Deferred to SLICE-013)
- Pictures on cards (Deferred to SLICE-015)
- Dark mode and visit stats (Deferred to SLICE-016)

## Preconditions

- A feed file in the agreed published format sits beside the page

## Invariants

- **INV-01:** Text from the feed MUST be shown as plain text and MUST NOT be interpreted as page markup.
- **INV-02:** The page MUST NOT scroll sideways on a screen 390 pixels wide.
- **INV-03:** The page's own code and styles MUST NOT exceed 150 KB once compressed.
- **INV-04:** A card MUST NOT show more than the publisher's teaser for a paywalled item.

## Functional requirements

- **FR-01:** [Event-driven] When the reader opens the page, the system SHALL show one card per feed item in the order of the feed file.
- **FR-02:** [Ubiquitous] The system SHALL show on each card the item's title, source name, topic, age as a short relative time such as "42m" or "3h", and summary or teaser.
- **FR-03:** [Event-driven] When the reader taps a card, the system SHALL open the item's original link in a new tab.
- **FR-04:** [State-driven] While an item is marked paywalled, the system SHALL show a "Paywall" badge on its card.
- **FR-05:** [Ubiquitous] The system SHALL show a status line reading "Updated <time> · <n> items · <n> sources" followed by " · <n> failing" when any source failed.
- **FR-06:** [Event-driven] When the reader reaches the last card, the system SHALL show "That's everything worth your time right now" with the next refresh time, and load nothing more.
- **FR-07:** [Unwanted behavior] If the feed file cannot be loaded or read, then the system SHALL show "Couldn't load your feed. Pull down or reopen Feed to try again."
- **FR-08:** [State-driven] While the feed file holds no items, the system SHALL show "Nothing new worth your time right now" with the next refresh time.

## Acceptance criteria

### Decision matrix

| Rule | Feed file loads | Feed has items | Item paywalled | Expected outcome | Side effects | Covers |
|------|-----------------|----------------|----------------|------------------|--------------|--------|
| R1   | No              | -              | -              | "Couldn't load your feed. Pull down or reopen Feed to try again." | None | FR-07 |
| R2   | Yes             | No             | -              | "Nothing new worth your time right now" with the next refresh time | None | FR-08 |
| R3   | Yes             | Yes            | Yes            | Card shows title, source, topic, age, teaser and a "Paywall" badge | Card added to the page | FR-01, FR-02, FR-04, INV-04 |
| R4   | Yes             | Yes            | No             | Card shows title, source, topic, age and summary | Card added to the page | FR-01, FR-02 |

### Scenarios

#### AC-01: The reader sees readable cards on a phone

- **Covers:** FR-01, FR-02, INV-02
- **Given** a feed file with 3 items, the first titled "Steelers sign a new kicker" from "Example Sports" in topic NFL, posted 42 minutes ago
- **When** the reader opens the page on a screen 390 pixels wide
- **Then** 3 cards appear in feed order and the first shows "Steelers sign a new kicker", "Example Sports", "NFL", "42m" and its summary
- **And** the page does not scroll sideways

#### AC-02: Tapping a card opens the original

- **Covers:** FR-03
- **Given** a card for the link "https://example.com/story"
- **When** the reader taps the card
- **Then** "https://example.com/story" opens in a new tab

#### AC-03: Paywalled items show a badge and only the teaser

- **Covers:** FR-04, INV-04
- **Given** an item marked paywalled with the teaser "A short teaser."
- **When** the reader opens the page
- **Then** its card shows a "Paywall" badge and only "A short teaser."

#### AC-04: The status line says how fresh the feed is

- **Covers:** FR-05
- **Given** a feed file built at 2:04pm with 42 items from 27 sources, 2 of them failing
- **When** the reader opens the page
- **Then** the status line reads "Updated 2:04pm · 42 items · 27 sources · 2 failing"

#### AC-05: The feed has a clear end

- **Covers:** FR-06
- **Given** a feed file with 5 items and a next refresh at 2:30pm
- **When** the reader scrolls past the fifth card
- **Then** the page shows "That's everything worth your time right now" and "Next refresh ~2:30pm"
- **And** no further items load

#### AC-06: Feed text is never treated as page markup

- **Covers:** INV-01
- **Given** an item whose title is "<b>Bold</b> <script>alert(1)</script>"
- **When** the reader opens the page
- **Then** the card shows those characters as plain text and nothing runs

#### AC-07: A missing feed gives a friendly message

- **Covers:** FR-07
- **Given** the feed file is missing
- **When** the reader opens the page
- **Then** the page shows "Couldn't load your feed. Pull down or reopen Feed to try again."

#### AC-08: An empty feed says so

- **Covers:** FR-08
- **Given** a feed file with no items and a next refresh at 7:00am
- **When** the reader opens the page
- **Then** the page shows "Nothing new worth your time right now" and "Next refresh ~7:00am"

#### AC-09: The page stays small

- **Covers:** INV-03
- **Given** the page is built for publishing
- **When** its code and styles are measured compressed
- **Then** they total at most 150 KB

## Effects on shipped behaviour

None.

## Dependencies and permissions

- **External dependencies:** None.
- **Required permissions:** None. The page is public and needs no sign-in.

## Assumptions

- A friendly message replaces a blank page when the feed cannot load: the reader said "you decide", and a blank page looks broken (FR-07).
- An empty feed shows its own message: the reader said "you decide", for the same reason (FR-08).
- The design system is shadcn/ui, from the accepted architecture decision docs/adr/0002-react-vite-tailwind-shadcn-pwa.md.

## Accepted defaults

- The size budget is 150 KB compressed (INV-03).
- The phone width checked is 390 pixels (INV-02).

## Open questions

- None.
