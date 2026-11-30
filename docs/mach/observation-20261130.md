# MACH observation report: LOCAL-001 to LOCAL-010

## Analyzed data

12 finished tickets (LOCAL-001, LOCAL-002, LOCAL-017, LOCAL-003, LOCAL-004, LOCAL-005, LOCAL-006, LOCAL-008, LOCAL-020, LOCAL-007, LOCAL-009, LOCAL-010), from 2026-11-24T19:17:45+00:00 to 2026-11-30T14:42:49+00:00. 0 lines skipped.

| Measure | Value | Target | Met |
|---|---|---|---|
| average_rounds | 1.273 | < 1.3 | yes |
| first_pass_rate | 0.727 | > 0.85 | no |
| escalation_rate | 0.0 | < 0.05 | yes |
| abandonment_rate | 0.083 | none | n/a |
| tests_failing_first_share | 0.993 | > 0.9 | yes |
| deviations_per_ticket | 0.75 | none | n/a |

Control bands: not enough finished tickets yet for any measure (a band needs 20 finished tickets with a value and one more to check; there are 11 or 12). Open cells: 2 (building 1, planned 1), none blocked waiting for a person. Audit: Gold, 92.

## Patterns

### deviation: red-not-attributed
LOCAL-003, LOCAL-008, LOCAL-009, LOCAL-010 (4 tickets, 0.333 of the sample), all web slices. In each, the end-to-end (Playwright) test task could not be seen failing on its own: `make test` runs Vitest first, and Vitest was already red from component tests committed in earlier tasks, so the run stopped before the e2e spec was reached and its output never named the spec. LOCAL-003 T13, LOCAL-008 T13, LOCAL-009 T10 and LOCAL-010 T12 say this. Likely cause: an instruction that is missing. The build skill says to check that the test fails for the right reason, but nothing says what to do when an earlier red suite hides the e2e step.

### deviation: test-amended
LOCAL-005 (R1-T03: docstring shortened for the linter's line-length rule), LOCAL-008 (T14: an ac03 test unmounted before the feed loaded), LOCAL-009 (T11: four committed tests failed the TypeScript check). 3 tickets, 0.25. Two of the three (LOCAL-005, LOCAL-009) are edits forced by a lint or type check the test had not been run through when it was committed. Likely cause: a missing instruction. LOCAL-008's edit was a logic slip in the test and is not covered by the same rule.

### review-blocker: fr-03
LOCAL-006 (the "AI off" note was never published or shown) and LOCAL-008 (offline open shows seen items un-sunk and undimmed). The two are FR-03 of two different slices, so the shared key is a numbering coincidence, and the defects differ (a message never produced; a secondary code path that skips a feature). Reported, no proposal.

### note-theme: the same read/write helper is copied into each new store
LOCAL-008 "isRecord and the read-spread-write helper are now duplicated across the two stores"; LOCAL-009 "feed:v1 read-spread-write is now repeated in three stores"; LOCAL-010 "Third copy of the feed:v1 read helper" (twice). Same note on "FeedPage keeps growing" in LOCAL-008, LOCAL-009. Already the subject of a pending proposal (see Not proposed).

### note-theme: evidence does not show the behavior the spec asks for
LOCAL-006 ("proven only by the Vitest log, not by the verifier's evidence"), LOCAL-007 ("proven only at the engine, not on the cards"), LOCAL-008 ("AC-04 and R3 evidence did not look at the New marker"), LOCAL-010 ("One recording in the evidence folder is empty"; "Several screenshots are byte-identical"), LOCAL-020 ("Evidence for the wait-before-show order is indirect"). The rule already exists (see Not proposed).

## Proposed changes

### See an e2e test fail on its own when an earlier red suite hides it
- **Target:** `CLAUDE.md`
- **Evidence:** LOCAL-003 (T13), LOCAL-008 (T13), LOCAL-009 (T10), LOCAL-010 (T12): each recorded a `red-not-attributed` deviation because Vitest, red from earlier committed tasks, stopped `make test` before the Playwright spec ran.
- **Change:** add, after the `mach:end` marker, under the heading `## Rules learned by the factory` (create the heading if absent; another pending proposal from the 2026-11-25 report may create it first, in which case add this as a further bullet):
  ```
  ## Rules learned by the factory

  - **Show an e2e test failing by itself.** For a `[test]` task that adds a Playwright spec, if `make test` stops earlier at a red Vitest run, run the spec alone (`cd web && npm run build && npm run e2e -- <spec file>`) before `BUILD red`, and confirm it fails because the behavior is missing. Put that failure, naming the spec file, in the task's red record. If the spec cannot be run alone, report a plan defect at that task instead of recording `red-not-attributed`.
  ```
- **Expected effect:** the `red-not-attributed` pattern disappears from `deviations`; deviations_per_ticket goes down.

### Run lint and the type check on a test before committing it
- **Target:** `CLAUDE.md`
- **Evidence:** LOCAL-005 (R1-T03 test edited after commit to satisfy the linter's E501), LOCAL-009 (T11: four committed tests edited because they failed the TypeScript check under `noUncheckedIndexedAccess`).
- **Change:** add under `## Rules learned by the factory`:
  ```
  - **Check a new test before committing it.** Before `BUILD red` on a `[test]` task, run `make lint` and, for web tests, `cd web && npx tsc -b`, and fix every finding in the new test file. A committed test must not need an edit later only to pass lint or the type check.
  ```
- **Expected effect:** fewer `test-amended` deviations (pattern now 3 tickets); deviations_per_ticket goes down.

## Not proposed

- **Copied read/write helpers and growing `FeedPage` (LOCAL-008, LOCAL-009, LOCAL-010).** The 2026-11-25 report already proposes "Reuse before writing a second copy" in `CLAUDE.md` (tuning ticket LOCAL-018, still open; `CLAUDE.md` has no `## Rules learned by the factory` section yet). Another copy of that rule would not help; it needs LOCAL-018 to land. `REVIEW.md` architecture also already says no file may grow past what one person can review, so a growing `FeedPage` is an enforcement matter, and whether to enforce it harder is a person's call.
- **Range checks on new numeric settings (LOCAL-007 notes on `prior` and `quality_floor`; LOCAL-001 earlier).** Covered by the pending "Bound what comes from outside" proposal in LOCAL-018.
- **Weak or empty evidence (LOCAL-006, 007, 008, 010, 020).** `REVIEW.md` Product already requires that the evidence shows the scenarios actually happening, and reviewers caught each case as a note. The rule exists and is being met at review; the gap is in the verify station's output. Tightening verify is a decision for a person, so no rule is proposed.
- **FR-03 blockers (LOCAL-006, LOCAL-008).** Two different slices and two different defects; one rule would be a guess.
- **Dropped error reasons (LOCAL-006 two notes, LOCAL-020 test helper).** Two tickets, different layers; too thin to call a pattern.
- **first_pass_rate 0.727 against target > 0.85.** The three first-round failures (LOCAL-005 security, LOCAL-006 product, LOCAL-008 product) have different causes. Nothing here suggests lowering the target, and it is not proposed. Security and product seats each blocked 2 tickets.
- **Spec-silent behavior and unrecorded plan departures (LOCAL-008, LOCAL-009, LOCAL-010 notes).** `REVIEW.md` already says nothing may be built that the spec does not ask for; reviewers noted rather than blocked. A matter for the people who own the spec.
- **Archived cells were not opened;** the analysis rests on the run records in `runs.jsonl` and the reviewer note samples.
