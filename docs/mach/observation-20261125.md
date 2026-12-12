# MACH observation report: LOCAL-001 to LOCAL-005

## Analyzed data

6 finished tickets (LOCAL-001, LOCAL-002, LOCAL-017, LOCAL-003, LOCAL-004, LOCAL-005), from 2026-11-24T19:17:45+00:00 to 2026-11-25T15:08:24+00:00. 0 lines skipped.

| Measure | Value | Target | Met |
|---|---|---|---|
| average_rounds | 1.4 | < 1.3 | no |
| first_pass_rate | 0.6 | > 0.85 | no |
| escalation_rate | 0.0 | < 0.05 | yes |
| abandonment_rate | 0.167 | none | n/a |
| tests_failing_first_share | 0.988 | > 0.9 | yes |
| deviations_per_ticket | 0.5 | none | n/a |

Control bands: not enough finished tickets yet for any measure. Open cells: 3 (built 1, planned 1, spec-ready 1), none blocked waiting for a person. Audit: Gold, 92.

## Patterns

No entry in `patterns` (no blocker, deviation or verify-failure group reached 2 tickets and 15%). Two recurring themes among reviewers' non-blocking notes:

### note-theme: values read from outside are not bounded before use
- LOCAL-001: "HttpFetcher reads the whole response with no size limit"; "Settings window_hours and max_items are not range-checked".
- LOCAL-017: "The 5 MB cap is checked on decoded bytes after each chunk, and no total time limit bounds a slow source"; "declared.isdigit() accepts non-ASCII digits that int() rejects".
- LOCAL-005: "Headline matching is quadratic in the number of items, with no cap before it runs" (and in round 1 a security blocker on an unbounded digit run that crashed `int()`).

Likely cause: REVIEW.md already asks reviewers to check that outside input is validated and growth is bounded, and they catch it; but nothing asks builders to plan the bound and its test up front, so it arrives as a note or a rejected round.

### note-theme: the same logic is written twice
- LOCAL-001: "One-line-reason helper is written twice".
- LOCAL-002: "Next-refresh markup written twice".
- LOCAL-005: "Window cutoff and same-source link dedupe now exist in both clean_items and select_items".
- LOCAL-017: "Test scaffolding is repeated across four new test files".

Likely cause: builders write new code for each task without searching the package for an existing helper or rule that already does it.

## Proposed changes

### Bound every outside value before it is used
- **Target:** `CLAUDE.md`
- **Evidence:** LOCAL-001 (no response size limit; unranged settings), LOCAL-017 (cap checked after decompression; no total time limit), LOCAL-005 (unbounded digits crashed the refresh; quadratic matching with no cap).
- **Change:** add, after the `mach:end` marker, under a new heading `## Rules learned by the factory`:
  ```
  ## Rules learned by the factory

  - **Bound what comes from outside.** When code reads a size, a count, a number or a duration from a feed, a network response or the reader's settings, it applies an explicit limit before using the value (bytes read, digits parsed, items compared, time spent), and a test sends a value over that limit through the public entry point (`run_refresh` or the CLI) and asserts the refresh still completes.
  ```
- **Expected effect:** fewer security rejections (first_pass_rate up, average_rounds down) and fewer "unbounded" reviewer notes.

### Reuse before writing a second copy
- **Target:** `CLAUDE.md`
- **Evidence:** LOCAL-001 (one-line helper twice), LOCAL-002 (next-refresh markup twice), LOCAL-005 (window cutoff and link dedupe in two places), LOCAL-017 (test scaffolding repeated in four files).
- **Change:** add under `## Rules learned by the factory`, after the rule above:
  ```
  - **Reuse before you copy.** Before writing a helper, a rule, a piece of markup or test scaffolding, search the package for one that already does it; call or move the existing one (a shared test helper goes in `conftest.py` or `src/test/`) instead of writing a second copy.
  ```
- **Expected effect:** fewer architecture notes about duplication; less drift between copies.

## Not proposed

- Lint and format failing only at the build station's `finish` (hit every ticket: LOCAL-001, LOCAL-002, LOCAL-017, LOCAL-003, LOCAL-004, LOCAL-005 and LOCAL-006). The fix belongs in MACH's own build skill (run the formatter and lint at each red/green), which this project must not edit; it is reported to the MACH maintainer in `docs/mach/mach-feedback.md` (item 13). A person currently commits formatter-only fixes under the owner's standing approval.
- LOCAL-004 abandonment: two scenarios needed the live platform to prove; a spec wording issue for the product manager, not a builder rule (feedback item 23).
- Product decisions raised in notes (LOCAL-005 headline chaining and in-source merging; LOCAL-003 offline-but-flaky behaviour) are the product owner's, not rules.
