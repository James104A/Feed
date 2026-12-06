# SLICE-013: Reddit items never open the Reddit app

> Epic: Reddit, safely (EPIC-004). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** The reader taps a Reddit item in the feed
- **Outcome:** Link posts open the article, text posts expand in the page, and nothing sends the reader into the Reddit app

## Scope

### In scope

- Opening a Reddit link post's article directly
- Expanding a Reddit text post's text in the page, with a secondary "View thread" link on the old Reddit website
- Rendering only normal web links anywhere on the page
- Remembering which text posts the reader expanded, on the phone, for 72 hours

### Out of scope

- Reading Reddit comments in the page (Deferred to SLICE-022)

## Preconditions

- Reddit posts in the feed carry their kind, link and text from SLICE-012

## Invariants

- **INV-01:** A card MUST NOT link to a reddit.com address other than the old Reddit website.
- **INV-02:** Only addresses starting with "http://" or "https://" MUST be rendered as links.
- **INV-03:** The memory of expanded posts MUST stay on the reader's device and MUST be forgotten 72 hours after it was recorded.

## Functional requirements

- **FR-01:** [Event-driven] When the reader taps a Reddit link post, the system SHALL open the linked article.
- **FR-02:** [Event-driven] When the reader taps a Reddit text post, the system SHALL expand its text in the page.
- **FR-03:** [State-driven] While a Reddit text post is expanded, the system SHALL show a "View thread" link to the post on the old Reddit website that opens in a new tab.
- **FR-04:** [Unwanted behavior] If an item's link is not a normal web address, then the system SHALL show the item without a link.
- **FR-05:** [Event-driven] When the reader returns to Feed, the system SHALL show expanded every text post the reader expanded in the last 72 hours.

## Acceptance criteria

### Decision matrix

| Rule | Item kind (Reddit link / Reddit text / Other) | Link is a normal web address | Expected outcome | Side effects | Covers |
|------|-----------------------------------------------|------------------------------|------------------|--------------|--------|
| R1   | -                                             | No                           | Item shown without a link; No message shown | None | FR-04, INV-02 |
| R2   | Reddit link                                   | Yes                          | Tapping opens the linked article | None | FR-01, INV-01 |
| R3   | Reddit text                                   | Yes                          | Tapping expands the text with "View thread" on old Reddit | Item remembered as expanded | FR-02, FR-03, INV-01 |
| R4   | Other                                         | Yes                          | Tapping opens the original link | None | INV-02 |

### Scenarios

#### AC-01: A link post opens the article

- **Covers:** FR-01, INV-01
- **Given** a Reddit link post pointing to "https://example.com/trade"
- **When** the reader taps it
- **Then** "https://example.com/trade" opens, not reddit.com

#### AC-02: A text post expands in the page

- **Covers:** FR-02, FR-03
- **Given** a Reddit text post with the text "Film breakdown of the second half"
- **When** the reader taps it
- **Then** the text appears in the page with a "View thread" link starting "https://old.reddit.com/"

#### AC-03: Odd links are never links

- **Covers:** FR-04, INV-02
- **Given** an item whose link is "javascript:alert(1)"
- **When** the reader opens Feed
- **Then** the item shows with no link

#### AC-04: Expanded posts stay expanded after leaving

- **Covers:** FR-05, INV-03
- **Given** the reader expanded the text post "Film breakdown of the second half", then opened an article
- **When** the reader returns to Feed and the phone has reloaded it
- **Then** that post is still expanded, and the memory is on this phone only

## Effects on shipped behaviour

None.

## Dependencies and permissions

- **External dependencies:** None.
- **Required permissions:** None. The page is public.

## Assumptions

- Using the old Reddit website for threads comes from docs/adr/0008-reddit-api-with-rss-fallback-and-escape-proof-links.md; whether the phone sends it to the app is still to be checked on a real device.

## Accepted defaults

- "View thread" uses the old Reddit website (FR-03).

## Open questions

- None.
