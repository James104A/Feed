# Change record: LOCAL-025

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-025
- Title: Keep-your-place tests wait until the page is ready to remember
- Slice: SLICE-033
- Spec: specs/slices/SLICE-033-keep-your-place-tests-wait-until-the-page-is-ready-to-remember.md
- Risk tier: Low
- App type: web

## Why

> # Intent: Keep-your-place tests wait until the page is ready to remember
>
> - **Ticket:** LOCAL-025 (local)
> - **Slice:** SLICE-033 at specs/slices/SLICE-033-keep-your-place-tests-wait-until-the-page-is-ready-to-remember.md
> - **Mode:** Headless
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** The SLICE-009 restore test fails about 1 run in 12 of the full web test run, and it failed LOCAL-024's verify run. On a busy run it hides Feed before the page has started listening for being hidden, so nothing is remembered and the test sees no stored position. Engineers cannot trust a red run, and unrelated tickets fail verification.
> - **Who it is for:** Engineer running the web tests
> - **Success looks like:** The position folder passes 30 runs in a row and the full web test run 20 runs in a row, with no app change and no check removed or loosened (INV-01, INV-02, INV-03, INV-04).
>
> ## Goal ancestry
>
> - **Goal:** Not stated.
> - **Epic:** Not stated.
> - **Ticket:** LOCAL-025: Fix flaky keep-your-place test: hidden-then-reload restore
> - **Slice:** SLICE-033: Every SLICE-009 test that hides or closes Feed right after the feed first appears first waits until the page is listening for it, so the tests give the same result on every run with no change to what the app does.
>
> ## Constraints
>
> - Test-only change: no app code changes (INV-03).
> - No assertion of the SLICE-009 tests is weakened or removed (INV-04).
> - The same fix shape as LOCAL-020: one shared wait in web/src/test/ (FR-02).
>
> ## Risk
>
> - **Tier:** Low
> - **Reason:** Only test helpers and SLICE-009 test files change; no reader-facing behaviour, contract or data changes.
>
> ## Deferred work
>
> - None.

## Effects on shipped behaviour

Shipped rules read at commit `eee15677675ef4225bcc9767708025b46f341ef3`.

- SLICE-008/FR-03: kept, proven again by AC-01. Note: "The restore test still checks the order of unseen items, the divider and the seen items."
- SLICE-009/FR-01: kept, proven again by AC-01. Note: "Only the test waits longer; the page still remembers the item at the top of the screen when Feed is hidden or closed."
- SLICE-009/FR-02: kept, proven again by AC-01. Note: "The restore test still checks that "Story F" is back at its offset after the reload."
- SLICE-009/FR-04: kept, proven again by AC-03. Note: "With no memory allowed Feed still opens at the top without errors."
- SLICE-009/INV-01: kept, proven again by AC-01. Note: "The restore test still checks that nothing about the position is sent anywhere."
- SLICE-009/R1: kept, proven again by AC-03. Note: "With nothing remembered Feed still opens at the top with no message."
- SLICE-009/R3: kept, proven again by AC-01. Note: "A remembered item still in the feed still opens at its remembered offset."

## Plan

Tasks, in the plan's order:

- T01 [test] Decision matrix R1 to R3, one table-driven 'test.each' over all 3 cases of 'decision_matrix.cases' (R1-1, R2-1, R3-1), copied from spec.json with their outcomes. Each case calls 'trackHiding()' and uses a 'pagehide' listener 'onHide = vi.fn()' on 'window' and a 'visibilitychange' listener on 'docum… (cut) (done)
- T02 [test] AC-04 A page that never listens fails the test: in the same file, with 'trackHiding()' called and no 'pagehide' or 'visibilitychange' listener added, 'hiding.waitUntilListening()' rejects with an error whose message is exactly "The page never started listening for Feed being hidden", no sooner than… (cut) (done)
- T03 [test] AC-01 and AC-02 The restore test waits before Feed is hidden and before it is closed: in the shared 'readAndReturn' helper, which both the "hidden by visibilitychange" case (AC-01, the flaky one) and the "hidden by pagehide" case (AC-02) run, add 'const hiding = trackHiding()' before 'const first =… (cut) (done)
- T04 [test] AC-03 The no-memory tests wait before Feed is hidden and closed: in the 'test.each' body (both rows: a storage whose reads and writes throw a SecurityError, and no storage), add 'const hiding = trackHiding()' before 'const first = fakeLayout()' and 'await hiding.waitUntilListening()' immediately af… (cut) (done)
- T05 [impl] Add 'web/src/test/waitUntil.ts' with 'waitUntil(check, message)' (Testing Library's 'waitFor' with '{ timeout: 1000 }' around a callback that throws 'new Error(message)' while 'check()' is false, then rethrowing 'new Error(message)' alone on timeout); change 'waitUntilWatched' in 'web/src/test/fake… (cut) (done)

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

Review loop 0, at commit `2de64bf37b5cafda7f44379120b0131ead2993dd`, recorded 2026-12-05T21:14:00+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/ac01-03-order.log (SHA-256 `be40bebc7511632da7de7194375c1a31ea45ecbeead9e79a1908dcc700fb5013`).
- AC-02 (scenario): pass. Evidence: evidence/ac01-03-order.log (SHA-256 `be40bebc7511632da7de7194375c1a31ea45ecbeead9e79a1908dcc700fb5013`).
- AC-03 (scenario): pass. Evidence: evidence/ac01-03-order.log (SHA-256 `be40bebc7511632da7de7194375c1a31ea45ecbeead9e79a1908dcc700fb5013`).
- AC-04 (scenario): pass. Evidence: evidence/helper-r1-r3-ac04.log (SHA-256 `f11330d53c5766653f051d8b7129ef940a98a8df03b237454c3579760bcd333b`).
- AC-05 (scenario): pass. Evidence: evidence/ac05-full-01-07.log (SHA-256 `3cea1366755e9d20ce1fd8c5d4e506e93fa138c5a7b62fa93e9726c95374fc61`); evidence/ac05-full-08-14.log (SHA-256 `4ab41f60ab49f2e7a32164a0da16be75262b9e6bd1662a6e0f7a6f7720426af5`); evidence/ac05-full-15-20.log (SHA-256 `4b36ff93322413ac5ddcff3a4bb63ddfedd1bdcb6e2018875dea85ececbe8e4c`); evidence/ac05-position-01-10.log (SHA-256 `eb0ac34f5119bdfa35a4d295d3e52f12203f3e03eaaa12cd8fd857eea98f23a1`); evidence/ac05-position-11-30.log (SHA-256 `e4186c79c8e196ae93fdbcaa9843e562484c554f1cf53576c3b2d45b4b116938`); evidence/ac05-scope.log (SHA-256 `e7c6f567bedb23c78df83561fae2644948e8bf301bce5578e2d4ece6d06d7526`).
- R1 (matrix rule): pass. Evidence: evidence/helper-r1-r3-ac04.log (SHA-256 `f11330d53c5766653f051d8b7129ef940a98a8df03b237454c3579760bcd333b`).
- R2 (matrix rule): pass. Evidence: evidence/helper-r1-r3-ac04.log (SHA-256 `f11330d53c5766653f051d8b7129ef940a98a8df03b237454c3579760bcd333b`).
- R3 (matrix rule): pass. Evidence: evidence/helper-r1-r3-ac04.log (SHA-256 `f11330d53c5766653f051d8b7129ef940a98a8df03b237454c3579760bcd333b`).

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `5afd4aabb9f2681cbceba9e4b551c6d8cd3c92d8fc00f16bb6d15e0fce81ac92`)
- evidence/e2e-position-run.log (SHA-256 `c993e568bcfc02dc143d2c89832ae9cc056f4043817c61cc7db43866eb81a1a4`)
- evidence/e2e_driver.py (SHA-256 `a3ee466ddc6b40f8d6081eb89e27d116b1dc269af406fcc3a7ea3945e512f12c`)
- evidence/helper.vtest.ts (SHA-256 `581bf26e04f28339ab7b9203c9c263bfdf29830dfb10983c6bcdaa86ae0eadc3`)
- evidence/helper_driver.py (SHA-256 `66237b0f941c16040a71a78d99931b1b12d92f3bd6a3874b4188627f34589b41`)
- evidence/hiding-spy.ts (SHA-256 `0a5b14bba21ce9d03502ab0638afd175507bde44c0ee23a0176dfe1ddcb62a76`)
- evidence/order_driver.py (SHA-256 `3a456e1757f1386bac09aa18135dc7b11d2d74aad092122bd94b106ca498a336`)
- evidence/pw-output/&lt;redacted>/test-finished-1.png (SHA-256 `258dbdc4b381b0bad2a0b7fe40f50410d6cf8a7123a387f21551e3b3f415df84`)
- evidence/pw-output/&lt;redacted>/trace.zip (SHA-256 `289af8e78b49193ba466621bb1e0b9df48612c296aad660ab77f98db164723dd`)
- evidence/pw-output/&lt;redacted>/video.webm (SHA-256 `99f3d0ae083a0a2e4f5b0954d0243541c98b592a94c2ad72f4b37c6640613b2e`)
- evidence/pw.position.config.ts (SHA-256 `9e250c9d7910bcb459b3b4045b736ee8e31490df41186f97233bf8b69ac9ad0c`)
- evidence/repeat_driver.py (SHA-256 `230608011d589ff27cfb569d81689c673f0fffe913eca18050384fd90ec8792a`)
- evidence/scope_driver.py (SHA-256 `0cbfdbcc51fb8ebae3f9f455a7119c63762052cbcbd0204043a04582c6273075`)
- evidence/test-suite.log (SHA-256 `905265ddd066392561716bb1c75146c5afe9d5192a5fc582ef8f6434b190966c`)
- evidence/vitest.helper.config.mjs (SHA-256 `1a4b07eee26cb6577e07061fc187a3b96cf148a9461eed9d314388374f53d0c4`)
- evidence/vitest.order.config.mjs (SHA-256 `66774b55e47b7e0ed6c29cb3d88e24961f8937235a85f890030687258d8f82cb`)

## Review

### Round 1: APPROVED

Risk tier Low; 1 approvals, 1 needed; reviewed commit `2de64bf37b5cafda7f44379120b0131ead2993dd`; decided 2026-12-05T21:15:01+00:00.

Votes:

- general: APPROVE

Findings:

- general, note, nit: **Verifier did not observe the race precondition of AC-01** The evidence summary says the page was already listening at WAIT-BEGIN in every run, so the Given 'the remembering step has not run yet when Story F first appears' was not shown happening on this build. The helper's behaviour for a late listener is covered by the R2-1 case in hiding.test.ts, so the wait is proven; only the end-to-end race itself is not reproduced in the evidence. Optional. File: evidence/summary.json.
- general, note, nit: **Listener tracking ignores capture options** trackListeners keys live listeners by callback only and ignores the capture flag and once, so a listener removed with a different capture flag, or one that fires once, would be counted incorrectly. The page does not do either today, so this has no effect now. It would matter only if FeedPage changed how it registers the listeners. File: web/src/test/hiding.ts:17.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 4.

Overrides the builder recorded, each with its reason:

- None.

## Commits

- Approved by review: `2de64bf37b5cafda7f44379120b0131ead2993dd`
- Brought up to date with the main branch (at `2282c0ff9b48c04df6e430f7b24bf306c2f0cbc6`) and tested again: `25dce89f136c79a91b02ced85414d132b44d6b95`
- This record was added on top of: `25dce89f136c79a91b02ced85414d132b44d6b95`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
