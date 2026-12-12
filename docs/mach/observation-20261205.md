# MACH observation report: LOCAL-001 to LOCAL-016

## Analyzed data
19 finished-ticket records analyzed (18 distinct IDs: LOCAL-004 appears twice, archives LOCAL-004 and LOCAL-004-2), closed 2026-11-24 to 2026-12-05. 0 lines skipped. Enough data: yes.

| Measure | Value | Target | Met |
|---------|-------|--------|-----|
| average_rounds | 1.389 | < 1.3 | no |
| first_pass_rate | 0.722 | > 0.85 | no |
| escalation_rate | 0.0 | < 0.05 | yes |
| abandonment_rate | 0.053 | none | n/a |
| tests_failing_first_share | 0.974 | > 0.9 | yes |
| deviations_per_ticket | 1.158 | none | n/a |

Basis: 25 judging rounds over 18 merged tickets; 13 of 18 passed first round; 1 of 19 abandoned; 226 of 232 test tasks seen failing first; 22 deviations over 19 tickets.
Blocked cells waiting for a person: none (3 open cells: 2 planned, 1 spec-ready). Audit: 92, Gold.
Control bands: not enough finished tickets yet for any measure (a band needs 20 with a value, plus one to check; there are 18 to 19). No breach.

## Patterns
### deviation: test-amended
LOCAL-005, LOCAL-008, LOCAL-009, LOCAL-011, LOCAL-022, LOCAL-024, LOCAL-016 (7 tickets, 0.368). The causes differ. LOCAL-005, LOCAL-009 and LOCAL-011 were lint or type-check slips; the CLAUDE.md rule "Check a new test before committing it" (added 2026-12-02) already covers these, and LOCAL-011 closed just before it. LOCAL-022 R1-T04 and LOCAL-024 R2-T01 were review-ordered refactors of copied test helpers, with no assertion changed. LOCAL-008 (test unmounted before the feed loaded) and LOCAL-016 T04 (seeded dates fell after the fixed clock) were each a one-off logic slip in the test data.

### deviation: red-not-attributed
LOCAL-003, LOCAL-008, LOCAL-009, LOCAL-010, LOCAL-016 (5 tickets, 0.263). An earlier red Vitest run hid the Playwright spec. The rule "Show an e2e test failing by itself" was added 2026-12-02. LOCAL-016 T12, the one ticket that followed it, ran the spec alone and recorded the failure naming web/e2e/visits.spec.ts, so the rule is followed and the deviation is only the record of that. The other four predate the rule.

### deviation: test-passed-first-run
LOCAL-002 (T05 size guard), LOCAL-011 (T14, T15), LOCAL-022 (T17, R1-T03), LOCAL-024 (T28). 4 tickets, 0.211. Each is a guard test written after the planned change, or a requirement an earlier task already met, and each gave a reason. No defect recurs.

### note-theme: test scaffolding and helpers are copied instead of shared
LOCAL-022 ("Sample-feed setup duplicated across two scenario tests", "Step naming logic copied instead of extending step_key"), LOCAL-024 ("One more inline check-state call and artifact build is left in the SLICE-032 scenarios"), LOCAL-016 ("New e2e specs copy the fixture and clock scaffolding instead of sharing it", "Older copies of blockedStorage() are left beside the new shared one"). LOCAL-024's round 2 architecture blocker cited the rule by name.

## Proposed changes
- None.

## Not proposed
- Copied test scaffolding (LOCAL-022, LOCAL-024, LOCAL-016): CLAUDE.md already says "Reuse before you copy", including shared test helpers in conftest.py. It is being broken anyway, so the problem is enforcement and another copy of the rule would not help. It also contributes to the missed first-pass and average-rounds targets (LOCAL-022 and LOCAL-024 each took 3 rounds). Whether the plan or build station should check for this earlier is a person's decision.
- red-not-attributed and lint/type-check amendments: rules were added 2026-12-02 and the one post-rule ticket (LOCAL-016) followed the e2e rule. Too early to say whether they work; no new rule.
- test-passed-first-run: guard tasks that cannot fail first are a legitimate plan shape, and each gave a reason. Loosening the test-first gate is a person's decision.
- Test-data slips (LOCAL-008, LOCAL-016): two different causes, no shared rule.
- first_pass_rate 0.722 and average_rounds 1.389 miss their targets. The High-risk tickets (2) did not pass first round; Medium 0.786; no rule change is proposed, and raising the round limit or lowering targets is not on the table.
- Data note: LOCAL-004 is counted twice in the sample (two archived runs), so the ticket counts above are over records, not distinct tickets.
