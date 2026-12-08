# MACH observation report: LOCAL-005 to LOCAL-026

## Analyzed data
20 of 25 finished tickets analyzed (LOCAL-005 to LOCAL-026), 2026-11-25 to 2026-12-08, 0 lines skipped. LOCAL-023 appears twice in the sample (one abandoned run and one merged run), as the script lists it.

| Measure | Value | Target | Met |
|---------|-------|--------|-----|
| average_rounds | 1.5 (27 rounds over 18 merged) | < 1.3 | no |
| first_pass_rate | 0.667 (12 of 18 merged) | > 0.85 | no |
| escalation_rate | 0.0 (0 of 20) | < 0.05 | yes |
| abandonment_rate | 0.1 (2 of 20) | none | n/a |
| tests_failing_first_share | 0.964 (213 of 221) | > 0.9 | yes |
| deviations_per_ticket | 2.0 (40 over 20) | none | n/a |

First pass by risk: High 0 of 3 merged, Medium 10 of 13, Low 2 of 2. Open cells: 1 (building); none blocked waiting for a person. Audit: 92, Gold.

Control bands: A Factory measure is outside its control band: abandonment_rate, deviations_per_ticket. /mach bands shows the tickets behind it.

## Patterns
### deviation: test-amended
18 amendments in 11 tickets (LOCAL-005, 008, 009, 011, 022, 024, 016, 014, 013, 015, 026). Most were a committed test that failed lint or the strict type check (LOCAL-005 E501, LOCAL-009 and LOCAL-011 noUncheckedIndexedAccess, LOCAL-015 cast), a test whose own premise was wrong (LOCAL-014 line count, LOCAL-016 dates, LOCAL-015 schema format, LOCAL-026 schema), or a review-driven move of shared helpers (LOCAL-022, 024, 015). Cause: a rule exists and was not followed or not yet in force for earlier tickets.

### deviation: red-not-attributed
10 in LOCAL-008, 009, 010, 016, 014, 013, 023, 015: make test stops at a red Vitest run so the Playwright spec never ran alone. Cause: a rule for exactly this exists in CLAUDE.md.

### deviation: test-passed-first-run
8 in LOCAL-011, 022, 024, 013, 023, 015: tests guarding already-shipped behaviour passed when first run. Mostly legitimate guards of shipped behaviour; no rule would fix it.

### deviation: files-outside-plan
4 in LOCAL-006, 022, 014, 015: small unplanned edits (.gitignore, a docstring over the lint limit, a workflow test helper). Different causes each time.

### review-blocker: claude.md: reuse before you copy
4 blockers in LOCAL-024, 023, 015: new tests copied scaffolding instead of sharing it. The rule is already in CLAUDE.md.

### verify-failure: matrix rule
4 in LOCAL-024, 014, 023: each is a different product defect found by verification (an unmatched config key pattern, an unchecked missing interests file, scroll restore). No shared cause.

### band: abandonment_rate
Rule 2 (2 of the last 3 tickets beyond 2 standard deviations, same side, worse), tickets LOCAL-014 and LOCAL-023, tier 2, since LOCAL-023. Not dismissed.

### band: deviations_per_ticket
Rule 1 (one ticket beyond 3 standard deviations, worse), ticket LOCAL-015 (10 deviations), tier 2, since LOCAL-015. Not dismissed.

### note-theme: leftover aliases and unused code after a change
LOCAL-024 (leftover alias Run = CheckRun), LOCAL-016 (older blockedStorage copies, aliased readStored), LOCAL-015 (MAX_PREVIEW_URL_CHARS alias, duplicate Source definitions), LOCAL-026 (unused BROKEN_LINKS constant and Case fields), LOCAL-023 (unused fetchFeedFile return, seven copies of a describe block). REVIEW.md already says no dead code or unused helpers.

## Proposed changes
- None.

## Not proposed
- test-amended, red-not-attributed, reuse before you copy: the rules already exist in CLAUDE.md under "Rules learned by the factory" (check a new test before committing, show an e2e test failing by itself, reuse before you copy). The problem is enforcement, or the rules arrived after several of these tickets; another copy would not help. A person may want to check whether later tickets (LOCAL-026 amended T10 for a wrong schema premise) still break them.
- Leftover aliases and dead code: already covered by the architecture checklist in REVIEW.md ("No dead code, unused helpers"); reviewers raised it as notes and blockers, so enforcement, not a missing rule.
- test-passed-first-run, files-outside-plan, matrix-rule verify failures: causes differ per ticket; no single rule would have prevented them.
- Band breaches on abandonment_rate (LOCAL-014, LOCAL-023) and deviations_per_ticket (LOCAL-015): no rule fits; a person should look at why LOCAL-015 produced 10 deviations and why two tickets were abandoned. Bands and tiers are a person's setting.
- Scorecard targets average_rounds and first_pass_rate are unmet, driven by High-risk tickets (0 of 3 first pass); not a reason to change any threshold or gate, which is a person's decision.
- Single-ticket observations (LOCAL-013 unrecorded effects on shipped behaviour; LOCAL-015 tests traced to the wrong invariant, no private-address check on fetches) are not patterns.
