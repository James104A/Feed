# Change record: LOCAL-020

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-020
- Title: Seen tests wait until the card is watched
- Slice: SLICE-027
- Spec: specs/slices/SLICE-027-seen-tests-wait-until-the-card-is-watched.md
- Risk tier: Low
- App type: web

## Why

> # Intent: Seen tests wait until the card is watched
>
> - **Ticket:** LOCAL-020 (local)
> - **Slice:** SLICE-027 at specs/slices/SLICE-027-seen-tests-wait-until-the-card-is-watched.md
> - **Mode:** Headless
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** Several SLICE-008 web tests fail about 1 run in 7 when the seen-feature folder runs together and pass on rerun with the same code, because they show a card before the page has started watching it. The flaky failures refused LOCAL-010's merge and hold up LOCAL-007 and LOCAL-009 behind it.
> - **Who it is for:** Engineer running the web tests
> - **Success looks like:** The seen-feature tests pass 30 runs in a row and the full project test run passes 5 runs in a row, with no change to the app and no check weakened (INV-01, INV-02, INV-03, INV-04).
>
> ## Goal ancestry
>
> - **Goal:** Not stated.
> - **Epic:** Not stated.
> - **Ticket:** LOCAL-020: Fix flaky seen-feature tests: wait until the card is being watched
> - **Slice:** SLICE-027: Every SLICE-008 test that shows an unseen card first waits until the page is watching that card, so the tests give the same result on every run with no change to what the app does.
>
> ## Constraints
>
> - Test-only change: no app code changes outside the shared test helpers and the SLICE-008 test files (INV-03).
> - No existing check in the SLICE-008 tests is removed, loosened or skipped (INV-04).
> - The fix must make the runs stable to the ticket's bar: 30 clean runs of the seen folder and 5 clean full runs (INV-01, INV-02).
>
> ## Risk
>
> - **Tier:** Low
> - **Reason:** The change touches only test code and test helpers; no behaviour a reader sees, no data and no boundary changes.
>
> ## Deferred work
>
> - None.

## Effects on shipped behaviour

Shipped rules read at commit `1fdc72cdbf80feb754171840200550a80470e60f`.

- SLICE-008/FR-01: kept, proven again by AC-01. Note: "Only the test waits longer; the page still remembers a card after half of it is on screen for 1 second."
- SLICE-008/FR-02: kept, proven again by AC-03. Note: "Opening an item is unchanged; the seen-sink test still opens "Story C"."
- SLICE-008/FR-03: kept, proven again by AC-03. Note: "The order of unseen items, the divider and dimmed seen items are unchanged."
- SLICE-008/FR-04: kept, proven again by AC-01. Note: "Case R2-1 still checks the "New" marker."
- SLICE-008/FR-05: kept, proven again by AC-04. Note: "With no memory allowed every item still shows as unseen without errors."
- SLICE-008/INV-01: kept, proven again by AC-05. Note: "The view-marks-seen test still checks that nothing is sent off the phone."
- SLICE-008/R1: kept, proven again by AC-02. Note: "An already-seen card is still dimmed below the divider and unchanged when viewed."
- SLICE-008/R2: kept, proven again by AC-01. Note: "Case R2-1 keeps every check it made."
- SLICE-008/R3: kept, proven again by AC-01. Note: "Case R3-1 keeps every check it made."

## Plan

Tasks, in the plan's order:

- T01 [test] Decision matrix R1 to R3, one table-driven 'test.each' over all 3 cases of 'decision_matrix.cases' (R1-1, R2-1, R3-1). Each case resets 'FakeIntersectionObserver', builds a card '&lt;li>' holding an inner '&lt;a>' attached to 'document.body', and one 'FakeIntersectionObserver' whose callback is a 'vi.fn(… (cut) (done)
- T02 [test] AC-06 A card the page never watches fails the test: in the same file, a card with an inner element that a 'FakeIntersectionObserver' exists for but never observes; 'waitUntilWatched(card)' rejects with an error whose message is exactly "The page never started watching this card", no sooner than 900… (cut) (done)
- T03 [test] AC-01 Matrix cases R2-1 and R3-1 wait for the card: in SLICE-008's decision matrix test, on the unseen-card path (after the FR-03/FR-04 checks and 'expect(seenEntry(itemX.id)).toBeUndefined()'), add 'await waitUntilWatched(card)' immediately before the 'act' that shows the card at 0.5 and advances… (cut) (done)
- T04 [test] AC-02 Matrix cases R1-1 and R1-2 show an already-seen card without waiting: in the R1 branch of the same test, add 'expect(isWatched(card)).toBe(false)' right before the existing 'act' that shows the card at 1, and no wait; the existing check that 'seenEntry(itemX.id)' is unchanged stays as it is.… (cut) (done)
- T05 [test] AC-03 The seen-sink test waits for cards A and B: in the first visit, after 'await screen.findByText(itemA.title)', add 'await waitUntilWatched(cardOf(itemA.title))' and 'await waitUntilWatched(cardOf(itemB.title))' before the 'act' that shows both and advances 1000 ms; the rest of the test (openin… (cut) (done)
- T06 [test] AC-04 The no-memory tests wait for card A: in the shared 'firstVisit' helper, after 'await screen.findByText(itemA.title)', add 'await waitUntilWatched(cardOf(itemA.title))' before the 'act' that shows A and advances 1000 ms; this covers the control test (working storage) and both 'test.each' rows… (cut) (done)
- T07 [test] AC-05 The view-marks-seen test waits for the first card: after 'expect(storedSeen()).toEqual({})', add 'await waitUntilWatched(card)' before the 'act' that shows the card at 0.5 and advances 1000 ms; the checks that only the first item is remembered, that 'fetch' and 'sendBeacon' are never called,… (cut) (done)
- T08 [impl] Add 'NOT_WATCHED', 'isWatched' and 'waitUntilWatched' to the test viewing helpers as described above, importing 'waitFor' from '@​testing-library/react'; 'FakeIntersectionObserver' and 'manualScheduler' are unchanged. Then confirm the stability bar the verify station will record: 'cd web && npx vite… (cut) (done)

Architecture decisions in force when it was planned:

- ADR-0001: Use Python 3.12 for the engine and strict TypeScript for the web app (digest `c1c9c38501d0fd5f830db73c95bf2914518b2df54f90e652b070d7efc70845cf`)
- ADR-0002: Build the web app with React, Vite, Tailwind CSS and the shadcn/ui design system as a static PWA (digest `0dae4bd841e09b23dc628fbd03d481a0ef67afbabb1a2517bb9071260ad6a8e1`)
- ADR-0003: Keep engine state as JSON on a data branch and personal state in browser storage; no database (digest `a035bfb5b74e35971ba1a6bb67565f7968ecf0eb49996667318e52fd2571a309`)
- ADR-0004: Test with pytest, Vitest + Testing Library and a Playwright phone smoke test, always against fixtures (digest `35cefca395637e53cbc636c27316167b1b5eb5640e61436087636c3a231dc6bd`)
- ADR-0005: Run the engine on a GitHub Actions schedule and publish the static site to GitHub Pages from a public repo (digest `812003a9286336e96a5c756bfbb901833ceb659bc9cf6a18a7905cbbcf1ab367`)
- ADR-0006: Lint and format with ruff and ESLint/Prettier, type-check strictly, and treat all feed and model text as untrusted (digest `b7396998372f1e0b2b04d74177084036afffb15e29f741e49e90a7036ad4d6d5`)
- ADR-0007: Score and summarize each new item once with Claude Haiku 5.5 using structured outputs, within hard cost caps (digest `7b9109fe1d192570dc1bb39642a2c858a2441580f39832151203ccdb51c58768`)
- ADR-0008: Fetch Reddit through its official API with an RSS fallback, and never link into the Reddit app (digest `4e862881332d217659c4de601d8cfc163fc743b75a5f414750d9a5a4084877c6`)
- ADR-0009: Rank by quality x freshness with engagement and coverage boosts, and put unseen items first on the device (digest `67d8b372f73bef3b0c326d09a18a77c0c3d5d3e194c30fc5aaef86465d4677a3`)
- ADR-0010: Make feed.json, described by contracts/feed.schema.json, the only interface between engine and web app (digest `40cafb56743a631d7f0ac9b1fa8b4e09d29acec89ad9e032263995e4fddb9840`)
- ADR-0011: Validate web test fixtures against the feed.json schema with Ajv (digest `b91589992e131c2ee4f47aed144f6f53fb39622c1a2d09e220ccb65aa000cd18`)

Exceptions to an architecture decision, recorded by a person:

- None.

## Verification

### Run 1 of 1: PASS

Review loop 0, at commit `00fa146fc304412cc5e806d39c15c8bf5ec6e08c`, recorded 2026-11-30T02:59:19+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/inv01-30-runs.log (SHA-256 `f0bcc4819343ee9635271b64d61a73e75f7132d46d6518f73a4b92fc05d1a786`); evidence/seen-verbose.log (SHA-256 `24490d78fbcf2caa031a306ce10c58825d80697a93524c1177892173719d158c`).
- AC-02 (scenario): pass. Evidence: evidence/inv01-30-runs.log (SHA-256 `f0bcc4819343ee9635271b64d61a73e75f7132d46d6518f73a4b92fc05d1a786`); evidence/seen-verbose.log (SHA-256 `24490d78fbcf2caa031a306ce10c58825d80697a93524c1177892173719d158c`).
- AC-03 (scenario): pass. Evidence: evidence/pw-out/&lt;redacted>/test-finished-1.png (SHA-256 `743cc6ecf9a6656f5aa44494cf189dc91ab9b8334298c464256345751ef7d53e`); evidence/pw-seen-e2e.log (SHA-256 `8cb72c7d029d5165b9496df065f9e63c77e8106b5cd4feae7858c2a75ece30d9`); evidence/seen-verbose.log (SHA-256 `24490d78fbcf2caa031a306ce10c58825d80697a93524c1177892173719d158c`).
- AC-04 (scenario): pass. Evidence: evidence/inv01-30-runs.log (SHA-256 `f0bcc4819343ee9635271b64d61a73e75f7132d46d6518f73a4b92fc05d1a786`); evidence/seen-verbose.log (SHA-256 `24490d78fbcf2caa031a306ce10c58825d80697a93524c1177892173719d158c`).
- AC-05 (scenario): pass. Evidence: evidence/inv01-30-runs.log (SHA-256 `f0bcc4819343ee9635271b64d61a73e75f7132d46d6518f73a4b92fc05d1a786`); evidence/seen-verbose.log (SHA-256 `24490d78fbcf2caa031a306ce10c58825d80697a93524c1177892173719d158c`).
- AC-06 (scenario): pass. Evidence: evidence/fakeviewing-verbose.log (SHA-256 `5dea4c5fae1bd40f2c6f5948940f37536ab83da15b055ad1ea30f999d81526c6`).
- R1 (matrix rule): pass. Evidence: evidence/fakeviewing-verbose.log (SHA-256 `5dea4c5fae1bd40f2c6f5948940f37536ab83da15b055ad1ea30f999d81526c6`).
- R2 (matrix rule): pass. Evidence: evidence/fakeviewing-verbose.log (SHA-256 `5dea4c5fae1bd40f2c6f5948940f37536ab83da15b055ad1ea30f999d81526c6`).
- R3 (matrix rule): pass. Evidence: evidence/fakeviewing-verbose.log (SHA-256 `5dea4c5fae1bd40f2c6f5948940f37536ab83da15b055ad1ea30f999d81526c6`).

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `ab51ef8fab844939fc6edebb2d2219633d9ca1d53c0e6c851f117e85da2bf582`)
- evidence/inv01-driver.py (SHA-256 `a8594fbd62b534cf572dfc37d8d06adcdff56e3c477eb76f29829cb571635d23`)
- evidence/inv02-5-make-test.log (SHA-256 `b1de37cabdb8138d7c8fad29e36df704f33c88d88b8bc508fbf374e89860d73f`)
- evidence/inv02-driver.py (SHA-256 `9181adcb8641b4d13550b18e8ee527e19a51afd56754f4e9eba3503d54a95365`)
- evidence/pw-driver.py (SHA-256 `b7c8091fa223a18fdd5f4dee11de383e28360c4cf9483e805f4f39d1b89528a9`)
- evidence/pw-out/&lt;redacted>/trace.zip (SHA-256 `4d0be57eb02a083abef40d05b3ee8a52ae71d7301f0e43ee4a6f6edfc5f2df41`)
- evidence/pw-out/&lt;redacted>/video.webm (SHA-256 `eb2afc51b6fe4e6948977179788a5db187303990f530af167face2a4124e28a1`)
- evidence/pw.config.mjs (SHA-256 `1244fb5e826f425f5070872bf5284ea30a4319f6b51092242fdb3a2c68fe1d81`)
- evidence/test-suite.log (SHA-256 `4deb0fd9698a4841298f814464c409ad7cd178b4a6556d36dd92cb4c428835b1`)
- evidence/verbose-driver.py (SHA-256 `009c3ebeac13ba22edd83ea107dc76c2bc682d1f61118e9900e2f8ae4a4e6f02`)
- evidence/verbose2-driver.py (SHA-256 `194dc8c99b92b19130103c0eec05d693bc47ef77bd63bc6c506140046b3777ba`)

## Review

### Round 1: APPROVED

Risk tier Low; 1 approvals, 1 needed; reviewed commit `00fa146fc304412cc5e806d39c15c8bf5ec6e08c`; decided 2026-11-30T03:00:05+00:00.

Votes:

- general: APPROVE

Findings:

- general, note, nit: **waitUntilWatched discards the underlying error** The catch in web/src/test/fakeViewing.ts rethrows NOT_WATCHED for any error from waitFor, which is correct today because the callback only throws NOT_WATCHED. If the callback ever gains another failure mode, its cause would be masked. Optionally attach the original as 'cause'. Optional polish, nothing breaks. File: web/src/test/fakeViewing.ts:80.
- general, note, nit: **Evidence for the wait-before-show order is indirect** The verifier's own notes say the internal order (wait before show) is not observed beyond the tests passing. The new helper tests cover the helper itself, and the 30 clean runs are the stability evidence the spec asks for, so this is acceptable. A mutation check (removing a wait and seeing a failure) would make it stronger. Optional. File: evidence/summary.json.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 7.

Overrides the builder recorded, each with its reason:

- None.

## Commits

- Approved by review: `00fa146fc304412cc5e806d39c15c8bf5ec6e08c`
- This record was added on top of: `00fa146fc304412cc5e806d39c15c8bf5ec6e08c`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
