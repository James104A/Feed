# SLICE-027: Seen tests wait until the card is watched

## Summary

- **Actor:** Engineer running the web tests
- **Trigger:** The engineer runs the seen-feature web tests of SLICE-008, alone or as part of the full project test run
- **Outcome:** Every SLICE-008 test that shows an unseen card first waits until the page is watching that card, so the tests give the same result on every run with no change to what the app does

## Scope

### In scope

- One shared wait in the web test helpers that ends as soon as the page is watching any part of a given card, and fails the test when the page never starts watching it
- Using that wait before every show of an unseen card in the SLICE-008 tests named in the ticket: the decision matrix test (cases R2-1 and R3-1), the seen-sink test, the no-memory tests and the view-marks-seen test
- Leaving the already-seen cases (matrix cases R1-1 and R1-2) showing their card without a wait, because the page never watches a seen card
- A check of the shared wait itself, in the test helpers

### Out of scope

- None.

## Preconditions

- SLICE-008 has shipped with its web tests under web/src/features/seen/, and they pass when run one file at a time
- Once the feed is shown, the page starts watching every unseen card and never watches a seen card
- The tests drive viewing by hand, through the test viewing observer and a hand-moved clock, so no test waits for real time to pass
- "Watching a card" means at least one test viewing observer is watching the card or an element inside it

## Invariants

- **INV-01:** The seen-feature tests MUST pass in 30 runs in a row of "npx vitest run src/features/seen/" from the web folder.
- **INV-02:** The full project test run MUST pass in 5 runs in a row of "make test" from the project folder.
- **INV-03:** The only files changed under web/src MUST be shared test helpers in web/src/test/ and SLICE-008 test files in web/src/features/seen/.
- **INV-04:** Every check the SLICE-008 tests made before this slice MUST still be made unchanged, with none removed, loosened or skipped.

## Functional requirements

- **FR-01:** [Event-driven] When a SLICE-008 test is about to show an unseen card, the test suite SHALL wait until the page is watching that card before showing it.
- **FR-02:** [Ubiquitous] The shared test helpers SHALL offer one wait that ends as soon as the page is watching any part of the given card, used by every SLICE-008 test that shows an unseen card.
- **FR-03:** [State-driven] While a card is already seen, the test suite SHALL show it without waiting for the page to watch it.
- **FR-04:** [Unwanted behavior] If the page has not started watching a card within 1 second, then the test suite SHALL fail the test with "The page never started watching this card".

## Acceptance criteria

### Decision matrix

| Rule | Page watching the card (From the start / Within 1 second / Not within 1 second) | Expected outcome | Side effects | Covers |
|------|------|------------------|--------------|--------|
| R1   | From the start | The wait ends at once and the show reaches the page; No message shown | None | FR-01, FR-02, INV-03 |
| R2   | Within 1 second | The wait ends when the page starts watching and the show reaches the page; No message shown | None | FR-01, FR-02, INV-01, INV-02 |
| R3   | Not within 1 second | The test fails with "The page never started watching this card" | None | FR-04, INV-04 |

### Scenarios

#### AC-01: Matrix cases R2-1 and R3-1 wait for the card before showing it

- **Covers:** FR-01, FR-02, INV-04
- **Given** the SLICE-008 decision matrix test for rules R2 and R3, with the unseen card "Story under test" on the page at 10:00am
- **When** the test shows half of the card for 1 second
- **Then** it has first waited until the page is watching the card
- **And** the item is remembered as seen at 10:00am and not opened
- **And** every check the test made before this slice is still made unchanged

#### AC-02: Matrix cases R1-1 and R1-2 show an already-seen card without waiting

- **Covers:** FR-03, INV-04
- **Given** the SLICE-008 decision matrix test for rule R1, with "Story under test" seen at 9:15am and shown dimmed below "Seen · 1"
- **When** the test shows the whole card for 1 second
- **Then** it does not wait for the page to watch the card
- **And** the item's seen memory is exactly what it was before the show

#### AC-03: The seen-sink test waits for cards A and B on the first visit

- **Covers:** FR-01, INV-04
- **Given** the first visit of the SLICE-008 seen-sink test, with unseen stories "Story A", "Story B", "Story C" and "Story D"
- **When** the test shows the whole of cards A and B for 1 second
- **Then** it has first waited until the page is watching card A and card B
- **And** on the next visit the rows read "Story D", "Seen · 3", "Story A", "Story B", "Story C"

#### AC-04: The no-memory tests wait for card A on the first visit

- **Covers:** FR-01, INV-04
- **Given** each of the three SLICE-008 no-memory cases: a working phone memory, a memory that refuses every read and write, and no memory at all
- **When** the first visit shows the whole of card "Story A" for 1 second
- **Then** it has first waited until the page is watching card "Story A"
- **And** on the second visit the working-memory case shows "Story B", "Story C", "Seen · 1", "Story A", and the other two show "Story A", "Story B", "Story C" with no divider

#### AC-05: The view-marks-seen test waits for the first card

- **Covers:** FR-01, INV-04
- **Given** the SLICE-008 view-marks-seen test, with unseen cards "First story", "Second story" and "Third story" on the page at 10:00am
- **When** the test shows half of "First story" for 1 second
- **Then** it has first waited until the page is watching that card
- **And** only "First story" is remembered as seen, nothing is sent off the phone, and only the phone's Feed memory is written

#### AC-06: A card the page never watches fails the test

- **Covers:** FR-02, FR-04
- **Given** a card on a test page that no test viewing observer is watching
- **When** a test waits for the page to watch the card
- **Then** after 1 second the test fails with "The page never started watching this card"

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-008/FR-01 | kept | AC-01 | Only the test waits longer; the page still remembers a card after half of it is on screen for 1 second. |
| SLICE-008/FR-02 | kept | AC-03 | Opening an item is unchanged; the seen-sink test still opens "Story C". |
| SLICE-008/FR-03 | kept | AC-03 | The order of unseen items, the divider and dimmed seen items are unchanged. |
| SLICE-008/FR-04 | kept | AC-01 | Case R2-1 still checks the "New" marker. |
| SLICE-008/FR-05 | kept | AC-04 | With no memory allowed every item still shows as unseen without errors. |
| SLICE-008/INV-01 | kept | AC-05 | The view-marks-seen test still checks that nothing is sent off the phone. |
| SLICE-008/R1 | kept | AC-02 | An already-seen card is still dimmed below the divider and unchanged when viewed. |
| SLICE-008/R2 | kept | AC-01 | Case R2-1 keeps every check it made. |
| SLICE-008/R3 | kept | AC-01 | Case R3-1 keeps every check it made. |

## Dependencies and permissions

- **External dependencies:** None.
- **Required permissions:** None. Anyone with the repository can run the tests.

## Assumptions

- The ticket names the failing tests (matrix cases R2-1 and R3-1, seen-sink, no-memory, view-marks-seen), the bar of 30 clean runs of the seen folder and 5 clean full runs, the shared helper in web/src/test/fakeViewing.ts, and that no app code changes and no assertion is weakened (.factory/tickets/LOCAL-020.md).
- The page watches only unseen cards, once the feed is shown, in a step that runs after the cards first appear, which is why a show straight after a card appears can reach no observer (web/src/features/feed/FeedPage.tsx).
- A show reaches only an observer that is already watching the element (web/src/test/fakeViewing.ts, and the show helpers in each SLICE-008 test file).
- Each listed test shows an unseen card right after it first appears; the already-seen matrix cases R1-1 and R1-2 show a card the page never watches and check that nothing changes (web/src/features/seen/matrix.test.tsx, ac01-view-marks-seen.test.tsx, ac02-seen-sink.test.tsx, ac05-no-memory.test.tsx).
- The owner tried this fix on the matrix test and it removed the failures there: wait until any observer is watching an element inside the card, then show it (.factory/tickets/LOCAL-020.md and the owner's notes on LOCAL-010).
- Decided without a PM: the wait gives up after 1 second, the standard wait of the project's test library, because the page starts watching within one render step and a longer wait would only hide a real fault; the 30-run bar shows whether it is enough.
- Decided without a PM: the failure reads "The page never started watching this card", in the plain voice of the existing test names, so a real fault in the page names its cause.
- Decided without a PM: a new check of the shared wait in web/src/test/ counts as a test helper under INV-03, because it tests only test code.
- Decided without a PM: every SLICE-008 rule these tests check is kept, because the ticket allows no app change; each kept row names the scenario that still checks it.
- Decided without a PM: the actor is the engineer running the tests, because the change has no reader-facing behaviour.

## Accepted defaults

- None.

## Open questions

- None.
