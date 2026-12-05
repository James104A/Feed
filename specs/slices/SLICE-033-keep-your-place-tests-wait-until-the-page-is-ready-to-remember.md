# SLICE-033: Keep-your-place tests wait until the page is ready to remember

## Summary

- **Actor:** Engineer running the web tests
- **Trigger:** The engineer runs the keep-your-place web tests of SLICE-009, alone or as part of the full web test run
- **Outcome:** Every SLICE-009 test that hides or closes Feed right after the feed first appears first waits until the page is listening for Feed being hidden or closed, so the tests give the same result on every run with no change to what the app does

## Scope

### In scope

- One shared wait in the web test helpers that ends as soon as the page is listening for Feed being hidden or closed, and fails the test when the page never starts listening
- Using that wait in the SLICE-009 restore test (AC-01), in both of its cases, Feed hidden and Feed closed, before the test scrolls and hides Feed
- Using that wait in the SLICE-009 no-memory test (AC-04), in both of its cases, before the test scrolls and hides Feed
- A check of the shared wait itself, in the test helpers

### Out of scope

- None.

## Preconditions

- SLICE-009 has shipped with its web tests under web/src/features/position/, and they pass when the position folder runs alone
- Once the feed is shown, the page starts listening for Feed being hidden and for Feed being closed together, in one step that runs after the cards first appear
- The tests drive hiding and closing by hand and measure the page with the test layout, so no test waits for real time to pass
- "Listening for Feed being hidden or closed" means the page has started the step that remembers the item at the top of the screen when Feed is hidden or closed, and has not stopped it

## Invariants

- **INV-01:** The keep-your-place tests MUST pass in 30 runs in a row of "npx vitest run src/features/position/" from the web folder.
- **INV-02:** The full web test run MUST pass in 20 runs in a row of "npx vitest run" from the web folder.
- **INV-03:** The only files changed under web/src MUST be shared test helpers in web/src/test/ and SLICE-009 test files in web/src/features/position/.
- **INV-04:** Every check the SLICE-009 tests made before this slice MUST still be made unchanged, with none removed, loosened or skipped.

## Functional requirements

- **FR-01:** [Event-driven] When a SLICE-009 test is about to hide or close Feed after the feed first appears, the test suite SHALL wait until the page is listening for Feed being hidden or closed before it scrolls and hides Feed.
- **FR-02:** [Ubiquitous] The shared test helpers SHALL offer one wait that ends as soon as the page is listening for Feed being hidden or closed, used by every SLICE-009 test that hides or closes Feed right after the feed first appears.
- **FR-03:** [Unwanted behavior] If the page has not started listening for Feed being hidden or closed within 1 second, then the test suite SHALL fail the test with "The page never started listening for Feed being hidden".

## Acceptance criteria

### Decision matrix

| Rule | Page listening for hiding (From the start / Within 1 second / Not within 1 second) | Expected outcome | Side effects | Covers |
|------|------|------------------|--------------|--------|
| R1   | From the start | The wait ends at once and the hide reaches the page; No message shown | None | FR-01, FR-02, INV-03 |
| R2   | Within 1 second | The wait ends when the page starts listening and the hide reaches the page; No message shown | None | FR-01, FR-02, INV-01, INV-02 |
| R3   | Not within 1 second | The test fails with "The page never started listening for Feed being hidden" | None | FR-03, INV-04 |

### Scenarios

#### AC-01: The restore test waits before Feed is hidden

- **Covers:** FR-01, FR-02, INV-04
- **Given** the SLICE-009 restore test, with stories "Story A" to "Story F" on the page at 10:00am and D, E and F seen on an earlier visit
- **And** the step that remembers the place on hiding has not run yet when "Story F" first appears
- **When** the test hides Feed by making it hidden, after scrolling so "Story F" is 30 pixels above the top of the screen
- **Then** it has first waited until the page is listening for Feed being hidden or closed
- **And** the phone's Feed memory holds "Story F" at offset -30, recorded at 10:00am
- **And** after the reload at 10:30am "Story F" is 30 pixels above the top of the screen and the rows read "Story A", "Story B", "Story C", "Seen · 3", "Story D", "Story E", "Story F"
- **And** nothing about the position was sent anywhere and only the phone's Feed memory was written

#### AC-02: The restore test waits before Feed is closed

- **Covers:** FR-01, INV-04
- **Given** the same SLICE-009 restore test and page as AC-01
- **When** the test closes Feed, after scrolling so "Story F" is 30 pixels above the top of the screen
- **Then** it has first waited until the page is listening for Feed being hidden or closed
- **And** every check of AC-01 after the hide is still made unchanged

#### AC-03: The no-memory tests wait before Feed is hidden and closed

- **Covers:** FR-01, INV-04
- **Given** each of the two SLICE-009 no-memory cases: a memory that refuses every read and write, and no memory at all
- **When** the first open hides and closes Feed, after scrolling so "Story D" is 30 pixels above the top of the screen
- **Then** it has first waited until the page is listening for Feed being hidden or closed
- **And** hiding and closing raise no error, and the second open shows every story at the top of the list with no error shown

#### AC-04: A page that never listens fails the test

- **Covers:** FR-02, FR-03
- **Given** a test page that is not listening for Feed being hidden or closed
- **When** a test waits for the page to listen
- **Then** after 1 second the test fails with "The page never started listening for Feed being hidden"

#### AC-05: The keep-your-place tests pass on every run

- **Covers:** INV-01, INV-02, INV-03
- **Given** the change made by this slice, with no file changed under web/src outside web/src/test/ and web/src/features/position/
- **When** the engineer runs the position folder 30 times in a row and the full web test run 20 times in a row
- **Then** every run passes

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-009/FR-01 | kept | AC-01 | Only the test waits longer; the page still remembers the item at the top of the screen when Feed is hidden or closed. |
| SLICE-009/FR-02 | kept | AC-01 | The restore test still checks that "Story F" is back at its offset after the reload. |
| SLICE-009/FR-04 | kept | AC-03 | With no memory allowed Feed still opens at the top without errors. |
| SLICE-009/INV-01 | kept | AC-01 | The restore test still checks that nothing about the position is sent anywhere. |
| SLICE-009/R3 | kept | AC-01 | A remembered item still in the feed still opens at its remembered offset. |
| SLICE-009/R1 | kept | AC-03 | With nothing remembered Feed still opens at the top with no message. |
| SLICE-008/FR-03 | kept | AC-01 | The restore test still checks the order of unseen items, the divider and the seen items. |

## Dependencies and permissions

- **External dependencies:** None.
- **Required permissions:** None. Anyone with the repository can run the tests.

## Assumptions

- The ticket names the failing test (the restore test's hidden case), the bar of 20 clean full web runs and 30 clean position-folder runs, that the change is test-only unless the cause is an app bug, and that no assertion is weakened or removed (.factory/tickets/LOCAL-025.md).
- Cause, reproduced at the integration branch's commit eee1567 while the full web test run was running alongside: the restore test waits only until "Story F" appears, then scrolls and hides Feed at once. The page starts listening for Feed being hidden or closed in a step that runs after the cards first appear, so on a busy run the hide reaches a page that is not listening yet, nothing is remembered, and the test finds no stored position. A probe that counted the page's listeners when "Story F" appeared found none in every failing run and one in every passing run; waiting until the page listens gave 15 clean runs of 15 under the same load (web/src/features/feed/FeedPage.tsx, web/src/features/position/ac01-restore.test.tsx).
- The cause is a test race, not an app bug: in the app the listening step runs right after the feed is first drawn, before a reader can scroll, and a hide in that moment leaves the earlier memory in place, which already points where the reader is (web/src/features/feed/FeedPage.tsx).
- The restore test's closed case shares the same steps as its hidden case, so it has the same race (web/src/features/position/ac01-restore.test.tsx).
- The SLICE-009 no-memory test hides and closes Feed right after "Story D" appears in the same way; it cannot fail from the race, but on a busy run its hide reaches no listener and checks nothing (web/src/features/position/ac04-no-memory.test.tsx).
- The other SLICE-009 tests, the vanished-item, forgotten-position and decision matrix tests, never hide or close Feed, and the other web tests that hide Feed check the return to the front, which the page listens for from the moment it opens (web/src/features/position/, web/src/features/topics/ac04-empty-falls-back.test.tsx, web/src/features/offline/ac03-return-picks-up-newer.test.tsx).
- LOCAL-020 fixed the same shape of race in the seen tests with one shared wait in the test helpers that ends when the page is watching a card and fails after 1 second with a plain message (web/src/test/fakeViewing.ts, specs/slices/SLICE-027-seen-tests-wait-until-the-card-is-watched.md).
- Decided without a PM: the no-memory test also waits, because it has the same race and the wait makes its check of hiding without errors run every time, while removing or loosening nothing.
- Decided without a PM: the wait gives up after 1 second, the standard wait of the project's test library and the same as LOCAL-020's, because the page starts listening within one render step and a longer wait would only hide a real fault.
- Decided without a PM: the failure reads "The page never started listening for Feed being hidden", in the voice of LOCAL-020's "The page never started watching this card", so a real fault in the page names its cause.
- Decided without a PM: a new check of the shared wait in web/src/test/ counts as a test helper under INV-03, because it tests only test code.
- Decided without a PM: every shipped rule these tests check is kept, because the ticket allows no app change; each kept row names the scenario that still checks it.
- Decided without a PM: the actor is the engineer running the tests, because the change has no reader-facing behaviour.

## Accepted defaults

- None.

## Open questions

- None.
