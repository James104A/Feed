# Change record: LOCAL-009

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-009
- Title: SLICE-009: I never lose my place
- Slice: SLICE-009, revision 2
- Epic: EPIC-003
- Spec: specs/slices/SLICE-009-i-never-lose-my-place.md
- Risk tier: Medium
- App type: web

## Why

> # Intent: I never lose my place
>
> - **Ticket:** LOCAL-009 (local)
> - **Slice:** SLICE-009 at specs/slices/SLICE-009-i-never-lose-my-place.md
> - **Mode:** Interactive (Product Studio, approved by a product manager)
> - **PRD:** PRD-01 (sha256 &lt;redacted>), lines 88-91
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** On iPhone the home-screen app can reload after the reader reads an article, losing their place.
> - **Who it is for:** Reader
> - **Success looks like:** After reading an article the reader is back at the same item in the list.
>
> ## Goal ancestry
>
> - **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
> - **Epic:** EPIC-003: It feels like an app, not a web page
> - **Ticket:** LOCAL-009: I never lose my place
> - **Slice:** SLICE-009: The reader's position in the list is restored after leaving to read.
>
> ## Constraints
>
> - The remembered position stays on the reader's phone (INV-01).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Ordinary product behavior; device-only data.
>
> ## Deferred work
>
> - Remembering the chosen topic chip (SLICE-010)
> - Remembering which Reddit text posts were expanded (SLICE-013)
> - Position shared between phone and tablet (SLICE-020)

## Effects on shipped behaviour

Shipped rules read at commit `a8444db23d93eb116e118812206d7c38e3ba184b`.

- SLICE-008/FR-03: kept, proven again by AC-01. Note: "Unseen items still lead and seen items sit below the divider; only the scroll position is restored."

## Plan

Tasks, in the plan's order:

- T01 [test] The position store keeps one remembered position on the phone only, under 'feed:v1': over jsdom's 'localStorage' (cleared before each test), 'createPositionStore(storage)': (a) FR-01: 'remember({ itemId, offset }, at)' stores 'scroll = { anchorId: itemId, offset, at: at.toISOString() }' in 'feed:v1… (cut) (done)
- T02 [impl] Implement the position store: 'createPositionStore(storage: Storage | null): PositionStore' with 'remember(anchor: Anchor, at: Date): void' and 'recall(now: Date): Anchor | null', where 'Anchor = { itemId: string; offset: number }'. It reads, spreads and writes back the whole 'feed:v1' object the s… (cut) (done)
- T03 [test] Finding and restoring the anchor, as pure functions over measured rows: 'pickAnchor(rows)' takes the card rows in page order as '{ id, top, bottom }' (pixels from the top of the screen) and returns '{ itemId, offset: top }' for the first row whose 'bottom' is greater than 0, or null when there is n… (cut) (done)
- T04 [impl] Implement 'pickAnchor', 'restoreTarget' and 'findRow' as small pure functions with no DOM, storage or clock access — 'web/src/features/position/anchor.ts' (FR-01, FR-02, FR-03) (done)
- T05 [test] Decision matrix R1 to R3, one table-driven test over all 4 cases of 'decision_matrix.cases' (R1-1, R1-2, R2-1, R3-1). A test helper 'web/src/test/fakeLayout.ts' provides 'fakeLayout()': it spies on 'HTMLElement.prototype.getBoundingClientRect' so that each '&lt;li>' of the feed list gets a box laid ou… (cut) (done)
- T06 [test] AC-01 Coming back after reading restores the position, with SLICE-008's order kept: a 6-item feed A to F; before the first visit 'createSeenStore(localStorage)' records a previous visit and marks D, E and F seen, so the page shows A, B, C, the divider "Seen · 3", then D, E, F. First visit: '&lt;App>'… (cut) (done)
- T07 [test] AC-02 A vanished item opens at the top: 'feed:v1.scroll' is remembered for item F at offset -30 through the store API; the feed served after the refresh no longer holds F; '&lt;App>' opens with a 'fakeLayout()' at scroll 0; the list is shown, 'scrollY()' is 0 and 'scrollTo' was never called with a non… (cut) (done)
- T08 [test] AC-03 An old position is forgotten: a position for item F, which is in the feed, is remembered through the store API at 'now − 73 h'; '&lt;App>' opens at 'now'; Feed opens at the top ('scrollY()' 0, no non-zero 'scrollTo'), and afterwards 'feed:v1' has no 'scroll' field. In the same file, a position r… (cut) (done)
- T09 [test] AC-04 No memory allowed still works: with a position store over a storage whose 'getItem' and 'setItem' throw a 'DOMException' named 'SecurityError', and again with 'createPositionStore(null)': the reader scrolls ('scrollItemToTop(D, -30)'), Feed is hidden ('pagehide' and a hidden 'visibilitychange… (cut) (done)
- T10 [test] AC-01 in a real phone browser against the built site (iPhone 13 profile, ADR-0004), with no installed clock: 'data/feed.json' is routed to the existing 12-item fixture 'web/e2e/fixtures/feed-ac02.json' (read, not changed); 'page.addInitScript' installs a probe that, on every load, records 'window.s… (cut) (done)
- T11 [impl] Wire the position into the page. 'App' gains optional props 'positionStore' (default 'createPositionStore' over the same 'browserStorage()' it already uses) and 'scrolling' (default '{ scrollY: () => window.scrollY, scrollTo: (top) => window.scrollTo(0, top) }') and passes them to 'FeedPage'. 'Feed… (cut) (done)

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

Review loop 0, at commit `cdf4d3aa9aa0e65701b56beb465abe92e9a68961`, recorded 2026-11-27T03:33:45+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/ac-01-after-return.png (SHA-256 `67fe1c07f80541b9ee36547a129626efda50bf76da1b771a1052d29b18d6bcde`); evidence/ac-01-before-leaving.png (SHA-256 `3b64dfc4664446bf550b424c295da3f8aad3089e8297c2300be406781f0e0ca1`); evidence/consumer-run.log (SHA-256 `7c54243722cc2ed00c7de394e509908d113c2f3cb02c90ea443fed28e3553d9a`).
- AC-02 (scenario): pass. Evidence: evidence/ac-02-after-return.png (SHA-256 `3476d04953c1912cf4019fff5500b037792bfdae5239b89a50522b9b42d2998e`); evidence/consumer-run.log (SHA-256 `7c54243722cc2ed00c7de394e509908d113c2f3cb02c90ea443fed28e3553d9a`).
- AC-03 (scenario): pass. Evidence: evidence/ac-03-after-return.png (SHA-256 `1103dc2acc5a93f70004893dc51f5c250b793df21d56f1e6d566f04701cb96be`); evidence/ac-03-control-71h-after-return.png (SHA-256 `252f869658197a781fca756b1581bf0b80ebe5ea771a86fbf4dfb16ff7745972`); evidence/consumer-run.log (SHA-256 `7c54243722cc2ed00c7de394e509908d113c2f3cb02c90ea443fed28e3553d9a`).
- AC-04 (scenario): pass. Evidence: evidence/ac-04-after-return.png (SHA-256 `1dd385c40ef3fe909bf996efe4bd8d06c701c031cbdbde3eeaf9a45490c88a74`); evidence/ac-04-scrolled-storage-blocked.png (SHA-256 `986dcc0457cf16ae2d41566ab829a110638c38b421abd80701f4e59706cf6a6e`); evidence/consumer-run.log (SHA-256 `7c54243722cc2ed00c7de394e509908d113c2f3cb02c90ea443fed28e3553d9a`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/consumer-run.log (SHA-256 `7c54243722cc2ed00c7de394e509908d113c2f3cb02c90ea443fed28e3553d9a`); evidence/neighbour-1-screen.png (SHA-256 `1dd385c40ef3fe909bf996efe4bd8d06c701c031cbdbde3eeaf9a45490c88a74`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/consumer-run.log (SHA-256 `7c54243722cc2ed00c7de394e509908d113c2f3cb02c90ea443fed28e3553d9a`); evidence/neighbour-2-visit-0900.png (SHA-256 `9fce6c8d50566ad78d736798d4ad0b3f7edac249c25b9600c43d7972f29edac5`); evidence/neighbour-2-visit-1000.png (SHA-256 `cd65f8661b3fd0652349b1e6292ff6499d70fe8f1361fdf1f5f99ef973091754`).
- R1 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `7c54243722cc2ed00c7de394e509908d113c2f3cb02c90ea443fed28e3553d9a`); evidence/r1-first-open.png (SHA-256 `5b06ec6f0a0d68818cdc4d2d10bcf27dd5d763063c51f6e85fbc087a28905c3e`).
- R2 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `7c54243722cc2ed00c7de394e509908d113c2f3cb02c90ea443fed28e3553d9a`); evidence/r2-after-return.png (SHA-256 `58ee364d8bf365d4ce8971e71b83a99fefda365f14fd55faf016ec9b16beaf7f`).
- R3 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `7c54243722cc2ed00c7de394e509908d113c2f3cb02c90ea443fed28e3553d9a`); evidence/r3-after-reload.png (SHA-256 `3f79162b5c69500eb9e82f0e459d42c5e8e4b3c5b4b1c7f43083761a69000478`).

Shipped scenarios of neighbouring slices proven again, read at commit `1fdc72cdbf80feb754171840200550a80470e60f`:

- NEIGHBOUR-1: SLICE-008 AC-01 "Viewing a card marks it seen" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-008 AC-03 "New items are marked" (this slice depends on it): pass.

Other evidence files from this run:

- evidence/ac-02-before-leaving.png (SHA-256 `9e76846ba00274314e4cfc5b747b124e790ad11745ec37ecbe40c5544117f995`)
- evidence/contract-check.log (SHA-256 `a9ecff6379453e3b460272b9783ff4eb6d58ae1ad307d1d39e27103292e62864`)
- evidence/explore.js (SHA-256 `6019650ea2734415e4d2eb04a1d5d06ea1051dc140f12e6facee2d33ea75d9d9`)
- evidence/explore.log (SHA-256 `b2fa1c028f14b6d2991c4bf3b1b8d465974d0be9dabe599c6577793c5059ff81`)
- evidence/explore.py (SHA-256 `da23eee44e2ffe0cd10c4d77ffc5ea3a67c5f474eba2f735518bd010a67aad5d`)
- evidence/lib.js (SHA-256 `e8ccd6ff1bba86f642c8cddb482fe933a742b31b786e6abb37cba661d9407e48`)
- evidence/r2-before-leaving.png (SHA-256 `1e4af517d51bec56672f86b9839c3d6365af96a70acb11cce42920a9f49f11df`)
- evidence/run.js (SHA-256 `351dc22d39c5233dfbdf223d109e7397ced05da820a87bc06821cf88ccda8d09`)
- evidence/run.py (SHA-256 `2e7422d97a78745e89d6e6d183cc9aad77146e27a7c6e97dab54bee23a7a23df`)
- evidence/test-suite.log (SHA-256 `f9ef64fb1be1402a57c6f7463a716ee4c6ea2f14a97a433e89063c94a408d775`)
- evidence/video-ac01/&lt;email> (SHA-256 `ea447d14bbf6fa672114d6d9f0cc89da98988c94af0df43540ef73df65ac771d`)
- evidence/video-ac01/&lt;email> (SHA-256 `ad72e8156865632b366c835f27cd6a465e7ad9fc4ef64bf3d16531681c26a7d6`)

## Review

### Round 1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `cdf4d3aa9aa0e65701b56beb465abe92e9a68961`; decided 2026-11-30T02:45:18+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, nit: **feed:v1 read-spread-write is now repeated in three stores** position/storage.ts re-implements readStored, write and isRecord for the whole feed:v1 object, as seen/storage.ts and offline/storage.ts already do (the plan says it follows the seen store). It works and is the plan's stated choice, so it is not a defect, but a shared helper for the key would stop the three copies drifting when a fourth field arrives. File: web/src/features/position/storage.ts:26.
- architecture, note, nit: **FeedPage keeps growing** FeedPage.tsx is now 263 lines and holds loading, ordering, view tracking, the return check, restore and remember. The new code is small and well commented, but a later slice that adds more per-page behaviour (SLICE-010, SLICE-013) may want to pull the position effects into a small hook such as usePosition. File: web/src/features/feed/FeedPage.tsx:140.
- product, note, important: **Restore follows the item, so a reader who only looked at the top of the list may land below the Unseen items after a reload** The anchor is the item, as FR-02 and the plan say, and SLICE-008's ordering runs again on the new page load. A reader who left with the first cards at the top (so they were marked seen after about 1 s) will, after a reload, find those cards sunk below the divider. Feed will then scroll down to them and hide the new unseen items above. This follows FR-02 literally and the plan flags it for reviewers, so it is not a blocker, but no test or evidence exercises it. AC-01 in jsdom pre-seeds the seen set so the order is the same in both visits, and the e2e and verifier runs use feeds where the order… (cut) File: web/src/features/feed/FeedPage.tsx:141.
- product, note, important: **Two builder deviations accepted with a reservation: e2e test never seen failing, and four tests edited after commit** T10 (red-not-attributed): position.spec.ts was never seen failing on its own. I judge it would catch a broken restore, because it compares the card top before and after a real reload and probes the first-frame scrollY, so the browser's own offset restore cannot pass it. T11 (test-amended): the build report says only the naming of fixture items changed in ac01, ac03, ac04 and matrix to satisfy noUncheckedIndexedAccess, with no assertion touched. The final assertions in the diff are consistent with the plan's T05 to T09 descriptions, so I accept this, but a reader should know that these tests w… (cut) File: no file.
- product, note, nit: **history.scrollRestoration = manual is a page-wide behavior the spec does not mention** main.tsx turns off the browser's own scroll restore for the whole app. The plan justifies it as needed so the browser's raw-offset restore does not fight the anchor restore, and the e2e first-frame probe depends on it. It is not a requirement in the spec. It is small and guarded, but it also removes native restore on every page load, including the case where nothing is remembered, so the page then always opens at the top. File: web/src/main.tsx:9.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 8.

Overrides the builder recorded, each with its reason:

- T10, red-not-attributed: make test stops at the Vitest unit tests of T05 to T09, which fail because T11 (the page wiring) is not written yet, so the Playwright step that runs position.spec.ts is never reached; the e2e test has not been seen failing on its own and is first run, and judged, at T11 green
- T11, test-amended: web/src/features/position/ac01-restore.test.tsx, web/src/features/position/ac03-forgotten.test.tsx, web/src/features/position/ac04-no-memory.test.tsx, web/src/features/position/matrix.test.tsx: the committed tests of T05 to T09 failed the project's TypeScript check (noUncheckedIndexedAccess: items[3], items[0] and array destructuring are possibly undefined) so make test stopped before running anything; only the way the fixture items are named was changed, no assertion, case or expectation was touched

## Commits

- Approved by review: `cdf4d3aa9aa0e65701b56beb465abe92e9a68961`
- Brought up to date with the main branch (at `74ae72d434dbb146853cee5e84de9b0e19b17553`) and tested again: `d61e643591faabb4fdee7c6a7f09f4650538db52`
- This record was added on top of: `d61e643591faabb4fdee7c6a7f09f4650538db52`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
