# Change record: LOCAL-023

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-023, a full slice that began as a small change. This is not a small change: a small change changes or replaces at most 1 shipped rule, and this one changes more.
- Title: SLICE-028: Return to my place only if I am back soon
- Slice: SLICE-028, revision 2
- Epic: EPIC-003
- Spec: specs/slices/SLICE-028-return-to-my-place-only-if-i-am.md
- Risk tier: Medium
- App type: web

## Why

> # Intent: Return to my place only if I am back soon
>
> - **Ticket:** LOCAL-023 (local)
> - **Slice:** SLICE-028 at specs/slices/SLICE-028-return-to-my-place-only-if-i-am-back-soon.md
> - **Mode:** Interactive (Product Studio, approved by a product manager)
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** Feed always returns the reader to the card they were on, even hours later, when a fresh visit should start at the top with what is new.
> - **Who it is for:** Reader
> - **Success looks like:** A reader back within 30 minutes is at the card they left; a reader back later starts at the top.
>
> ## Goal ancestry
>
> - **Goal:** Each visit leads with something new and ends naturally within a few minutes.
> - **Epic:** EPIC-003: It feels like an app, not a web page
> - **Ticket:** LOCAL-023: Return to my place only if I am back soon
> - **Slice:** SLICE-028: Feed returns to the reader's place only if they left less than 30 minutes ago.
>
> ## Constraints
>
> - The 72-hour forgetting of the remembered position stays as shipped in SLICE-009 (SLICE-009 INV-02).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Ordinary product behavior; device-only data.
>
> ## Deferred work
>
> - None.

## Effects on shipped behaviour

Shipped rules read at commit `3c7792ac55983f556afb3f395fd2dbbce2245493`.

- SLICE-009/FR-02: changed, by FR-01 in this slice. Note: "Feed returns to the remembered card only if the reader left less than 30 minutes ago, wherever the card now sits."
- SLICE-009/FR-03: kept, proven again by AC-04. Note: "A remembered card that left the feed still opens at the top."
- SLICE-009/INV-02: kept, proven again by AC-05. Note: "The remembered position is still forgotten 72 hours after it was recorded."
- SLICE-009/R3: changed, by R1 in this slice. Note: "Opens at the remembered card and offset only within 30 minutes; otherwise at the top (R3)."
- SLICE-016/INV-02: kept, proven again by AC-02. Note: "Unseen cards still lead and seen cards still sit below the divider; only the scroll position follows the card."

## Plan

Tasks, in the plan's order:

- T01 [test] The remembered position is returned to only within 30 minutes, as units of 'createPositionStore(localStorage).recall(now)'. Returned: a position recorded 20 minutes before, and 29 minutes 59.999 seconds before (FR-01). Not returned, and the stored 'scroll' field is left byte for byte as it was with… (cut) (done)
- T02 [test] One table-driven test of the decision matrix through 'App', rules R1 to R3, 4 cases (R1-1, R2-1, R3-1, R3-2), copied from 'decision_matrix.cases' with their case IDs. Each case remembers card F at offset -30 at 10:00 through 'createPositionStore(localStorage).remember', then renders 'App' at the ca… (cut) (done)
- T03 [test] A remembered time later than now opens at the top, through 'App' (CLAUDE.md, "Bound what comes from outside"). With F in the feed and 'feed:v1' holding 'scroll: {anchorId: F, offset: -30, at}' where 'at' is 1 minute after 'now', and again where it is '2099-01-01T00:00:00.000Z', Feed opens with ever… (cut) (done)
- T04 [test] AC-01: back within 30 minutes returns to the card. Given six cards, the reader opens Feed at 10:00, the test waits until the page is listening ('trackHiding().waitUntilListening()', as LOCAL-025 made the shipped tests do), scrolls card F to the top at offset -30 ('scrollItemToTop'), and Feed is hid… (cut) (done)
- T05 [test] AC-02: a card that sank below the Seen divider is still found, reproducing what the LOCAL-009 verifier explored (card at the top of the screen, marked seen while the reader looked at it, then Feed reopened). Given an earlier visit at 08:00 that leaves the first two cards seen, the reader opens Feed… (cut) (done)
- T06 [test] AC-03: back after 30 minutes opens at the top. The same setup as AC-02, so F is still in the feed below the 'Seen · &lt;n>' divider, left at 10:00 by 'pagehide'; when a new page opens at exactly 10:30, every 'scrollTo' call is 0, 'scrollY()' is 0, the rows are still unseen cards, then the divider, the… (cut) (done)
- T07 [test] AC-04: a vanished card opens at the top. The reader leaves at 10:00 with card F at the top at offset -30 (hidden by 'pagehide', as in AC-01); the refreshed feed served to the next page no longer holds F; when the new page opens at 10:10, every 'scrollTo' call is 0, 'scrollY()' is 0, every story of… (cut) (done)
- T08 [test] AC-05: a position older than 72 hours is still forgotten. With 'feed:v1' holding the other features' fields and F remembered 73 hours before 'now', and F in the feed, Feed opens with every 'scrollTo' call 0 and 'scrollY()' 0, and afterwards 'feed:v1' has no 'scroll' field while 'savedFeed', 'seen',… (cut) (done)
- T09 [test] AC-02 and AC-03 in a phone browser, against the built site, with Chromium's real IntersectionObserver (ADR-0004). It serves the existing fixture 'e2e/fixtures/feed-ac02.json' (12 cards) with 'page.route', installs the page clock at '2026-11-24T19:04:00Z' (after the fixture's 19:00 feed, as 'e2e/see… (cut) (done)
- T10 [impl] Return only within 30 minutes. In 'position/storage.ts' add 'RETURN_WITHIN_MS = 30 * 60 * 1000' and make 'recall(now)' return the remembered anchor only when the time since it was recorded is at least 0 and less than 30 minutes; otherwise it returns null and leaves the stored position alone. Keep t… (cut) (done)
- T11 [refactor] Replace the 'rows()' copy in 'ac01-restore.test.tsx' with the shared 'listRows' from 'web/src/test/listRows.ts', with no assertion changed. — 'web/src/features/position/ac01-restore.test.tsx' (FR-01) (done)
- R1-T01 [test] Verifier findings 1 to 4, in Chromium with a 40-card feed, left by about:blank and reopened later in the same context: the real cause is that Feed remembers the card at the top of the screen (the first card whose bottom edge is below the top, SLICE-009 FR-01), which is the card above F when F sits… (cut) (done)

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

### Run 1 of 2: FAIL_WITH_EVIDENCE

Review loop 0, at commit `a52bd9386e1e6e0b1139d4b3568c1524a4adb4d5`, recorded 2026-12-07T00:02:50+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-1/ac01-2-reopened.png (SHA-256 `6dbe9ef06c623f98467ed9bee1a81d3ea90581d56fcba53e6400ac682d3df1e1`); evidence/previous-1/scenario-run.log (SHA-256 `c4dd034e62c537651e3f040ad85db00ba29239d38ec3c92799c6af027d7d3e94`); evidence/previous-1/video-ac01/&lt;email> (SHA-256 `00faaea9bf5be0834cedc8960096814c2b2075e03af52b3509c5c853e4ce913f`).
- AC-02 (scenario): fail. Spec: reopening at 25 min with card F below the Seen divider scrolls so F is at the top at its remembered offset. Observed (2 of 2 runs): order is right (card 40 unseen at 4743, divider Seen 11 at 4862, F at 5979 below it) but the list is scrolled to scrollY 709 and F is at 5270px from the viewport… (cut) Evidence: evidence/previous-1/ac02-2-reopened.png (SHA-256 `81edbb33ddefceb42f83c9ce3a712f2a2f9abed0d03925959d07b7511db50d0c`); evidence/previous-1/debug2.log (SHA-256 `6001da908ec56320560c673a40622d8ea4fb9bc45463696a9aa761bc0b810a42`); evidence/previous-1/scenario-run.log (SHA-256 `c4dd034e62c537651e3f040ad85db00ba29239d38ec3c92799c6af027d7d3e94`); evidence/previous-1/video-ac02/&lt;email> (SHA-256 `ebc281ed4e4546445a46eced36779e76c8ca7c2a6bdc60be44feb85df462db2d`).
- AC-03 (scenario): pass. Evidence: evidence/previous-1/ac03-2-reopened.png (SHA-256 `814cd1ccdc4e06acff731faa9188ce3788278e1d41f21a8ed6aafa551f4b4a0c`); evidence/previous-1/scenario-run.log (SHA-256 `c4dd034e62c537651e3f040ad85db00ba29239d38ec3c92799c6af027d7d3e94`); evidence/previous-1/video-ac03/&lt;email> (SHA-256 `4db875e574996011c75408e2c7a966db12a0236cfe550fac57f59b0a4f90213d`).
- AC-04 (scenario): fail. Spec: card F left the feed after a refresh, reopen at 10 min, list opens at the top without errors. Observed (2 of 2 runs): F absent from the feed, no console or page errors, but scrollY is 709 (not 0). debug3.log shows the same with a simple jump scroll: scrollY stays 1751 with the card gone. The… (cut) Evidence: evidence/previous-1/ac04-2-reopened.png (SHA-256 `d6ddf925e8fa8d67fac36eae46ffe7e350ca934658e4511e58dc36471f841131`); evidence/previous-1/debug3.log (SHA-256 `eac20e12cd1b9f09a16d6f46a436666e3888b26d7bc37f86e8d1fd10565b1259`); evidence/previous-1/scenario-run.log (SHA-256 `c4dd034e62c537651e3f040ad85db00ba29239d38ec3c92799c6af027d7d3e94`); evidence/previous-1/video-ac04/&lt;email> (SHA-256 `1a44dd05b56a831870616a798340562488c4fabbd3991fd3805a95cdf9bb3cb3`).
- AC-05 (scenario): pass. Evidence: evidence/previous-1/ac05-2-reopened.png (SHA-256 `1b1da8adeecd12f50975d65445ed8ecc11eba22bf5e3d0d2f3ee6e47a9bd0cc7`); evidence/previous-1/ac05-forgotten.log (SHA-256 `c819828c7ff78e7e13414351795a0f35ba8b2c2c846cbfd1909a75a6178d7bb8`); evidence/previous-1/scenario-run.log (SHA-256 `c4dd034e62c537651e3f040ad85db00ba29239d38ec3c92799c6af027d7d3e94`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/previous-1/neighbour1-banner.png (SHA-256 `ea7846f3f869f91c4785d8e28c70879baa11c4012b618da366dd11029ce672c5`); evidence/previous-1/scenario-run.log (SHA-256 `c4dd034e62c537651e3f040ad85db00ba29239d38ec3c92799c6af027d7d3e94`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/previous-1/neighbour2-nfl.png (SHA-256 `5adc2120da47bdb8bc02d8bc416d2e81c351e973e9035c369dc1246acf943ef2`); evidence/previous-1/scenario-run.log (SHA-256 `c4dd034e62c537651e3f040ad85db00ba29239d38ec3c92799c6af027d7d3e94`).
- R1 (matrix rule): fail. Spec: left under 30 min ago and card still in feed opens at the remembered card and offset wherever it now sits. Holds when the card keeps its place (20 min, F top 70px) but fails when the card sank below the Seen divider (25 min, F at 5270px, scrollY 709). No message shown in either case. Evidence: evidence/previous-1/ac01-2-reopened.png (SHA-256 `6dbe9ef06c623f98467ed9bee1a81d3ea90581d56fcba53e6400ac682d3df1e1`); evidence/previous-1/ac02-2-reopened.png (SHA-256 `81edbb33ddefceb42f83c9ce3a712f2a2f9abed0d03925959d07b7511db50d0c`); evidence/previous-1/scenario-run.log (SHA-256 `c4dd034e62c537651e3f040ad85db00ba29239d38ec3c92799c6af027d7d3e94`).
- R2 (matrix rule): fail. Spec: left under 30 min ago and card gone opens at the top, no message. Observed at 10 min with card removed: no message, no errors, but scrollY 709 (jump variant 1751), not 0. Evidence: evidence/previous-1/ac04-2-reopened.png (SHA-256 `d6ddf925e8fa8d67fac36eae46ffe7e350ca934658e4511e58dc36471f841131`); evidence/previous-1/debug3.log (SHA-256 `eac20e12cd1b9f09a16d6f46a436666e3888b26d7bc37f86e8d1fd10565b1259`); evidence/previous-1/scenario-run.log (SHA-256 `c4dd034e62c537651e3f040ad85db00ba29239d38ec3c92799c6af027d7d3e94`).
- R3 (matrix rule): pass. Evidence: evidence/previous-1/ac03-2-reopened.png (SHA-256 `814cd1ccdc4e06acff731faa9188ce3788278e1d41f21a8ed6aafa551f4b4a0c`); evidence/previous-1/debug2.log (SHA-256 `6001da908ec56320560c673a40622d8ea4fb9bc45463696a9aa761bc0b810a42`); evidence/previous-1/scenario-run.log (SHA-256 `c4dd034e62c537651e3f040ad85db00ba29239d38ec3c92799c6af027d7d3e94`).

Failures recorded by the verifier:

- AC-02 (scenario): Spec: reopening at 25 min with card F below the Seen divider scrolls so F is at the top at its remembered offset. Observed (2 of 2 runs): order is right (card 40 unseen at 4743, divider Seen 11 at 4862, F at 5979 below it) but the list is scrolled to scrollY 709 and F is at 5270px… (cut)
- AC-04 (scenario): Spec: card F left the feed after a refresh, reopen at 10 min, list opens at the top without errors. Observed (2 of 2 runs): F absent from the feed, no console or page errors, but scrollY is 709 (not 0). debug3.log shows the same with a simple jump scroll: scrollY stays 1751 with t… (cut)
- R1 (matrix rule): Spec: left under 30 min ago and card still in feed opens at the remembered card and offset wherever it now sits. Holds when the card keeps its place (20 min, F top 70px) but fails when the card sank below the Seen divider (25 min, F at 5270px, scrollY 709). No message shown in eit… (cut)
- R2 (matrix rule): Spec: left under 30 min ago and card gone opens at the top, no message. Observed at 10 min with card removed: no message, no errors, but scrollY 709 (jump variant 1751), not 0.

Shipped scenarios of neighbouring slices proven again, read at commit `3c7792ac55983f556afb3f395fd2dbbce2245493`:

- NEIGHBOUR-1: SLICE-011 AC-01 "A stale daytime feed shows a banner" (a recently shipped slice of the same epic): pass.
- NEIGHBOUR-2: SLICE-010 AC-01 "Tapping a chip narrows the feed" (a recently shipped slice of the same epic): pass.

Other evidence files from this run:

- evidence/previous-1/ac01-1-left.png (SHA-256 `6dbe9ef06c623f98467ed9bee1a81d3ea90581d56fcba53e6400ac682d3df1e1`)
- evidence/previous-1/ac02-1-left.png (SHA-256 `6dbe9ef06c623f98467ed9bee1a81d3ea90581d56fcba53e6400ac682d3df1e1`)
- evidence/previous-1/ac03-1-left.png (SHA-256 `6dbe9ef06c623f98467ed9bee1a81d3ea90581d56fcba53e6400ac682d3df1e1`)
- evidence/previous-1/ac04-1-left.png (SHA-256 `6dbe9ef06c623f98467ed9bee1a81d3ea90581d56fcba53e6400ac682d3df1e1`)
- evidence/previous-1/ac05-1-left.png (SHA-256 `6dbe9ef06c623f98467ed9bee1a81d3ea90581d56fcba53e6400ac682d3df1e1`)
- evidence/previous-1/contract-check.log (SHA-256 `4e54b2c1e4a47633f901733a9760127081a445cee3548afa9f4cd4e03e045548`)
- evidence/previous-1/debug.js (SHA-256 `56d638463dd306b7d6466bfcbc1338c4ac852b609fdb292b7cfc87bb877e0c75`)
- evidence/previous-1/debug.log (SHA-256 `da525fd43734d0c551d109593cd1d00c1df98e495a9fa8c0f0b2ddb3fd152112`)
- evidence/previous-1/dist/assets/main-Cu6WeH-P.js (SHA-256 `0b4b0acb629c2321357babf0932e12979ab0869e9a2d507a5c8f07544071ad89`)
- evidence/previous-1/dist/assets/main-OVOyuhGc.css (SHA-256 `05bb319a0f3a57fde31c5c126420ab56252a68a98cd67723dc75fb395b54241a`)
- evidence/previous-1/dist/icons/icon-192.png (SHA-256 `0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38`)
- evidence/previous-1/dist/icons/icon-512.png (SHA-256 `3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed`)
- evidence/previous-1/dist/index.html (SHA-256 `ada7baa6dead45cc4eb936868e7cc62599496a5ef41978154fb81f449f1307dc`)
- evidence/previous-1/dist/manifest.webmanifest (SHA-256 `f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810`)
- evidence/previous-1/dist/sw.js (SHA-256 `4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b`)
- evidence/previous-1/driver.py (SHA-256 `0b2401a271933c9f28c65532addc72b2f114fa1f0f6e3a0ae2c0db2c8828c315`)
- evidence/previous-1/driver_debug.py (SHA-256 `11171385b0a15a06bd898f0d526c10785236fab0743e7f1329ab7543ed53f094`)
- evidence/previous-1/edge-29-55-1-left.png (SHA-256 `6dbe9ef06c623f98467ed9bee1a81d3ea90581d56fcba53e6400ac682d3df1e1`)
- evidence/previous-1/edge-29-55-2-reopened.png (SHA-256 `81edbb33ddefceb42f83c9ce3a712f2a2f9abed0d03925959d07b7511db50d0c`)
- evidence/previous-1/edge-29-59-1-left.png (SHA-256 `6dbe9ef06c623f98467ed9bee1a81d3ea90581d56fcba53e6400ac682d3df1e1`)
- evidence/previous-1/edge-29-59-2-reopened.png (SHA-256 `81edbb33ddefceb42f83c9ce3a712f2a2f9abed0d03925959d07b7511db50d0c`)
- evidence/previous-1/edge-30-01-1-left.png (SHA-256 `6dbe9ef06c623f98467ed9bee1a81d3ea90581d56fcba53e6400ac682d3df1e1`)
- evidence/previous-1/edge-30-01-2-reopened.png (SHA-256 `814cd1ccdc4e06acff731faa9188ce3788278e1d41f21a8ed6aafa551f4b4a0c`)
- evidence/previous-1/findings.md (SHA-256 `93809ab5265c955bb2e79a5008ce4ffff7a3de94663f3be94df8ea11fc0ca899`)
- evidence/previous-1/probe.js (SHA-256 `057cf7e6eef969f6b77da2c87515be3ec494d690f1fdb001c077e58cf9b6e878`)
- evidence/previous-1/probe.log (SHA-256 `f5cb210a36c07981b1fa8fb5210e74ad61ab1ebdb64ea9a4f2569e28bf59cc11`)
- evidence/previous-1/probe_driver.py (SHA-256 `0222102cf5ec2c71ae6d919e3326d0d1a4c1f94a77eef4a254df7518c3b066be`)
- evidence/previous-1/scenarios.js (SHA-256 `eaab86112af2ea49176a484f904b5fcad576c2bbf8295eb0122812df5ed56340`)
- evidence/previous-1/test-suite.log (SHA-256 `8ec3ee1761764990e5776d71c2dde3390300fb075f1033720bc014b32af9d05a`)
- evidence/previous-1/video-ac01/&lt;email> (SHA-256 `04804fb03c4d4486da38d4dba2e80ce702d363bbcdd20f19ac90e43f37306924`)
- evidence/previous-1/video-ac01/&lt;email> (SHA-256 `8887e51ad43f3817b7d1f7d2fe690e1bed79d0846145e9691c9dd45c2538694a`)
- evidence/previous-1/video-ac01/&lt;email> (SHA-256 `b8622d301839b307845b6f8a072d7da593ebd8d24b466397983cf1e929096247`)
- evidence/previous-1/video-ac02/&lt;email> (SHA-256 `ada48180e72e6ca149500f98301d242bf8637cbd059008303fe1af56397d0148`)
- evidence/previous-1/video-ac02/&lt;email> (SHA-256 `ac306ac649d07977a2e1af7db8a78eb54750f9dc82e952e8d4fa5a54eff10faf`)
- evidence/previous-1/video-ac02/&lt;email> (SHA-256 `0628f4486fc156f87e0d1092347e2adeb5ef6237c26ff3862a694333555bc9dc`)
- evidence/previous-1/video-ac03/&lt;email> (SHA-256 `c69be78ddd1cc6b89d8edba615f113c60645cd4a404b8e0729c0673370e3da1d`)
- evidence/previous-1/video-ac03/&lt;email> (SHA-256 `2eb099fc2fa858e644ed4cd0292184f843eff7398934eb118df22caaab98b56a`)
- evidence/previous-1/video-ac03/&lt;email> (SHA-256 `7e037a92101107002163f62dff30be7d6a42ea674ea7e58878fc26d30944207c`)
- evidence/previous-1/video-ac04/&lt;email> (SHA-256 `8792f19c2397f7be30ba033d6c29b82fc705aa938810bbdf46e4a0d24992c4b0`)
- evidence/previous-1/video-ac04/&lt;email> (SHA-256 `de9abaf0db2da47f21f5b759d690c744e7f06f059bdbb0b7b73d9a101b90fcc3`)
- evidence/previous-1/video-ac04/&lt;email> (SHA-256 `0b6c8a5b1ae1a6e9f3e532ef45e33d1b937a9a20e4f5ec0e4b0f30bf6eaad43e`)
- evidence/previous-1/video-ac05/&lt;email> (SHA-256 `3d0c794417407b892a0f83b1912034c4684d7f6b9ba990d5c365b67eec5775ad`)
- evidence/previous-1/video-ac05/&lt;email> (SHA-256 `92077e9ed0f2f3e861df6a3294dcc5d64445316c43cad950fd0958771c683c0e`)
- evidence/previous-1/video-ac05/&lt;email> (SHA-256 `a5e597fd9864ce75b776bc93829abb13a4db65879be6207d19984f3cebf735a1`)
- evidence/previous-1/video-ac05/&lt;email> (SHA-256 `e08b8b20af386f558f9962cf7ad3dc7df531fe69ddf61d8ede63cd6e530d7044`)
- evidence/previous-1/video-edge-29-55/&lt;email> (SHA-256 `b685225343ae704b371aeaa108fafeb103337bc259940d9eee6a91db45ee19a1`)
- evidence/previous-1/video-edge-29-55/&lt;email> (SHA-256 `4d480c38b9dc33013fbc36b5a18ae5368ac53344920ed7aefb46cb19f80772fc`)
- evidence/previous-1/video-edge-29-59/&lt;email> (SHA-256 `7475f416a55e2fa10c5afe779eff53a4af7536889ddb24c722f2fc3da11bba78`)
- evidence/previous-1/video-edge-29-59/&lt;email> (SHA-256 `35086c3d261edaa63bad3fe963fc11277d53bba2859ee0ce263ec4236072efd3`)
- evidence/previous-1/video-edge-30-01/&lt;email> (SHA-256 `cd5ed20e652f193fc5e9bb08d4c4cd9371f99b10940df3647ca6e7f5176a40fb`)
- evidence/previous-1/video-edge-30-01/&lt;email> (SHA-256 `8a86ac4b6c262730f84e6bfe6d3f5928666b8a08e98d1b2b55b82dab39344852`)
- evidence/previous-1/video-edge-30-01/&lt;email> (SHA-256 `47e89059d354fc61aedee7cdeb3db14b8457f148c65e81b0413d483fcfa2152d`)
- evidence/previous-1/video-edge-30-01/&lt;email> (SHA-256 `ad519c3e496a4d345101b98d05e146b6eff7cc0985d26c7412cde6bfd786960d`)
- evidence/previous-1/video-n1/&lt;email> (SHA-256 `39b4ef1a309d91209f1005f8fb0be714a2d9a3b440e7c91f626075dbde46db67`)
- evidence/previous-1/video-n1/&lt;email> (SHA-256 `2464f05529fdcc48cffc86aae7688a606469823c9d4f16712d4e1e923e500c60`)
- evidence/previous-1/video-n2/&lt;email> (SHA-256 `4a07330580bd0ccb380002fbd3f9930aadfebd4d5c9d0c524f3c5d1346e2491c`)
- evidence/previous-1/video-n2/&lt;email> (SHA-256 `2db4fb008ccc54f9d48d3a30804c6f7acd42cddb31a340b0f1994a71229aedd9`)

### Run 2 of 2: PASS

Review loop 1, at commit `d945dc9f7a952a72cb0d6a41233def7787abfd25`, recorded 2026-12-07T00:15:42+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/scenario-run4.log (SHA-256 `092197ff9fcd9dc9a1ed984fc686c969c9796fc77d14688bbd243fbcc558640f`); evidence/v2-ac01-1-left.png (SHA-256 `99da8fab227b416c4d5ed8f76343d374fab7e8123b1a78ee72ecd5d2a5689891`); evidence/v2-ac01-2-reopened.png (SHA-256 `1437e9ad06edbc3ebd36daa7679fca1732a3784e7365999f9a4ffab5f08a7dd9`); evidence/video2-v2-ac01/&lt;email> (SHA-256 `e804f56f2dac3a471d1b133109d19ea2c355768e712dbaa61bc08911bedec0e3`).
- AC-02 (scenario): pass. Evidence: evidence/scenario-run4.log (SHA-256 `092197ff9fcd9dc9a1ed984fc686c969c9796fc77d14688bbd243fbcc558640f`); evidence/v2-ac02-1-left.png (SHA-256 `99da8fab227b416c4d5ed8f76343d374fab7e8123b1a78ee72ecd5d2a5689891`); evidence/v2-ac02-2-reopened.png (SHA-256 `4c09ffe2340fc110c3175bd763171c11843c3e46761fdb82cdbf1f6880f7a695`); evidence/video2-v2-ac02/&lt;email> (SHA-256 `8f62741e39476e14b7a873cf5ae4c05c75d5dc223dea03eb3757078080f69a83`).
- AC-03 (scenario): pass. Evidence: evidence/scenario-run4.log (SHA-256 `092197ff9fcd9dc9a1ed984fc686c969c9796fc77d14688bbd243fbcc558640f`); evidence/v2-ac03-1-left.png (SHA-256 `99da8fab227b416c4d5ed8f76343d374fab7e8123b1a78ee72ecd5d2a5689891`); evidence/v2-ac03-2-reopened.png (SHA-256 `814cd1ccdc4e06acff731faa9188ce3788278e1d41f21a8ed6aafa551f4b4a0c`); evidence/video2-v2-ac03/&lt;email> (SHA-256 `93f156e686ca80793bcb41efcc7f8ee4b77a8edcc2c8fd747ef8c9ed061c293a`).
- AC-04 (scenario): pass. Evidence: evidence/scenario-run4.log (SHA-256 `092197ff9fcd9dc9a1ed984fc686c969c9796fc77d14688bbd243fbcc558640f`); evidence/v2-ac04-1-left.png (SHA-256 `99da8fab227b416c4d5ed8f76343d374fab7e8123b1a78ee72ecd5d2a5689891`); evidence/v2-ac04-2-reopened.png (SHA-256 `54e17b9fc34ebc6991a64026e3b4f0543ecb29a39dfd0f4d228cb3a83f3652b0`); evidence/video2-v2-ac04/&lt;email> (SHA-256 `b7468700b87f83739315d686cec6b1abd795d42c9842f741d41231a9a33e843d`).
- AC-05 (scenario): pass. Evidence: evidence/scenario-run4.log (SHA-256 `092197ff9fcd9dc9a1ed984fc686c969c9796fc77d14688bbd243fbcc558640f`); evidence/v2-ac05-1-left.png (SHA-256 `99da8fab227b416c4d5ed8f76343d374fab7e8123b1a78ee72ecd5d2a5689891`); evidence/v2-ac05-2-reopened.png (SHA-256 `1b1da8adeecd12f50975d65445ed8ecc11eba22bf5e3d0d2f3ee6e47a9bd0cc7`); evidence/video2-v2-ac05/&lt;email> (SHA-256 `52d21e123226baa72cf7dddc9aa60ff1f56b29d99a30090f443637210ebda20a`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/scenario-run4.log (SHA-256 `092197ff9fcd9dc9a1ed984fc686c969c9796fc77d14688bbd243fbcc558640f`); evidence/v2-neighbour1-banner.png (SHA-256 `ea7846f3f869f91c4785d8e28c70879baa11c4012b618da366dd11029ce672c5`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/scenario-run4.log (SHA-256 `092197ff9fcd9dc9a1ed984fc686c969c9796fc77d14688bbd243fbcc558640f`); evidence/v2-neighbour2-nfl.png (SHA-256 `5adc2120da47bdb8bc02d8bc416d2e81c351e973e9035c369dc1246acf943ef2`).
- R1 (matrix rule): pass. Evidence: evidence/scenario-run4.log (SHA-256 `092197ff9fcd9dc9a1ed984fc686c969c9796fc77d14688bbd243fbcc558640f`); evidence/v2-ac01-2-reopened.png (SHA-256 `1437e9ad06edbc3ebd36daa7679fca1732a3784e7365999f9a4ffab5f08a7dd9`); evidence/v2-ac02-2-reopened.png (SHA-256 `4c09ffe2340fc110c3175bd763171c11843c3e46761fdb82cdbf1f6880f7a695`).
- R2 (matrix rule): pass. Evidence: evidence/scenario-run4.log (SHA-256 `092197ff9fcd9dc9a1ed984fc686c969c9796fc77d14688bbd243fbcc558640f`); evidence/v2-ac04-2-reopened.png (SHA-256 `54e17b9fc34ebc6991a64026e3b4f0543ecb29a39dfd0f4d228cb3a83f3652b0`).
- R3 (matrix rule): pass. Evidence: evidence/scenario-run4.log (SHA-256 `092197ff9fcd9dc9a1ed984fc686c969c9796fc77d14688bbd243fbcc558640f`); evidence/v2-ac03-2-reopened.png (SHA-256 `814cd1ccdc4e06acff731faa9188ce3788278e1d41f21a8ed6aafa551f4b4a0c`); evidence/v2-gone-30-2-reopened.png (SHA-256 `54e17b9fc34ebc6991a64026e3b4f0543ecb29a39dfd0f4d228cb3a83f3652b0`).

Shipped scenarios of neighbouring slices proven again, read at commit `3c7792ac55983f556afb3f395fd2dbbce2245493`:

- NEIGHBOUR-1: SLICE-011 AC-01 "A stale daytime feed shows a banner" (a recently shipped slice of the same epic): pass.
- NEIGHBOUR-2: SLICE-010 AC-01 "Tapping a chip narrows the feed" (a recently shipped slice of the same epic): pass.

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `620ed6f0efeed6dc154addd7339c08a4d3bd42a79e9df1396afadf5e0c8b91c5`)
- evidence/dist2/assets/main-Cu6WeH-P.js (SHA-256 `0b4b0acb629c2321357babf0932e12979ab0869e9a2d507a5c8f07544071ad89`)
- evidence/dist2/assets/main-OVOyuhGc.css (SHA-256 `05bb319a0f3a57fde31c5c126420ab56252a68a98cd67723dc75fb395b54241a`)
- evidence/dist2/icons/icon-192.png (SHA-256 `0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38`)
- evidence/dist2/icons/icon-512.png (SHA-256 `3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed`)
- evidence/dist2/index.html (SHA-256 `ada7baa6dead45cc4eb936868e7cc62599496a5ef41978154fb81f449f1307dc`)
- evidence/dist2/manifest.webmanifest (SHA-256 `f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810`)
- evidence/dist2/sw.js (SHA-256 `4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b`)
- evidence/driver2.py (SHA-256 `8dd172dd3b597e766a0988a79465c15c8dd58541a85188b331a2b27232295714`)
- evidence/scenario-run2.log (SHA-256 `3fbee30a4bf336977f37f2bf60f6ffb53000f9074e82321076e5007c0201f4e3`)
- evidence/scenario-run3.log (SHA-256 `62dc143f8aeee8e25d2fa0ac2090d6e9d65b3cb161aeb53070366e47fe45adb2`)
- evidence/scenarios2.js (SHA-256 `68f9d251ccdc4ad6105d016cc671ce371bcca2a21bd8971b014d0fc898f08ed6`)
- evidence/test-suite.log (SHA-256 `e6b921c99fa8a6dd5ff654e7401933a11c2874a3d9222496dae212671f9997e0`)
- evidence/v2-edge-29-59-1-left.png (SHA-256 `99da8fab227b416c4d5ed8f76343d374fab7e8123b1a78ee72ecd5d2a5689891`)
- evidence/v2-edge-29-59-2-reopened.png (SHA-256 `f64e373dc062076d84fbe6896bf1aaa8895eb19ecedafe4302b38383e9a2a560`)
- evidence/v2-gone-30-1-left.png (SHA-256 `99da8fab227b416c4d5ed8f76343d374fab7e8123b1a78ee72ecd5d2a5689891`)
- evidence/video2-v2-ac01/&lt;email> (SHA-256 `dc7ab7cb4fe77f69eae3544aaf05e43990276f5662e6b4315fefffeb59345d6a`)
- evidence/video2-v2-ac01/&lt;email> (SHA-256 `f795f9862c0e1da6ce3dd5bb06a6e666594ba5e0891491b79e799c162faca6ce`)
- evidence/video2-v2-ac01/&lt;email> (SHA-256 `39bccf86ca66a266e777bb7c5b9dda780ea0cd4fd9f2548fc6ffb3e1551fce4d`)
- evidence/video2-v2-ac01/&lt;email> (SHA-256 `349f71090a7aa2bb4f2fd8609cb4d597ead059c7aa4ecf12c8bd35a4483b197a`)
- evidence/video2-v2-ac01/&lt;email> (SHA-256 `b149f993f1f31592104ab6600b92776c3d1a1bc05cb8cf25ee4683eca8153c67`)
- evidence/video2-v2-ac01/&lt;email> (SHA-256 `d09c12e7791d0df7b61e4d7d2960a18315f3e1fbaa4fe770af8cb383f019bfa5`)
- evidence/video2-v2-ac01/&lt;email> (SHA-256 `3dd52942b350146a9c43ede1fe9faa38dec0b3c2aba471a03a847e74f88a5fa2`)
- evidence/video2-v2-ac02/&lt;email> (SHA-256 `bd0ebdac8aaccac9427097dd3d42bb6c2aa1906b66a64a676ef98b61a8dd641b`)
- evidence/video2-v2-ac02/&lt;email> (SHA-256 `d057409a2979fe77db3b5a9bee5574ed957fa9ac3a18f09e456db6c3befa286b`)
- evidence/video2-v2-ac02/&lt;email> (SHA-256 `4715dc7502e83df769d6f7b21045b46e28d44ac04cf6c75d93320ea2bada6932`)
- evidence/video2-v2-ac02/&lt;email> (SHA-256 `777796085003735747d6df5c951d28c3abb9849040c58dbb36d7a1a33f331bfd`)
- evidence/video2-v2-ac02/&lt;email> (SHA-256 `4c70df0d78458c79c0e93da5302e5bda7f529dfc063a517e15103c3e007a2a67`)
- evidence/video2-v2-ac02/&lt;email> (SHA-256 `64790d83b552e1480df529bb996166863fa117b6a6cae763b722d41dc455994e`)
- evidence/video2-v2-ac02/&lt;email> (SHA-256 `b12c7cc0e406ec232769d02801aa48aa388da08f12d257f64839923fe300cc1e`)
- evidence/video2-v2-ac03/&lt;email> (SHA-256 `0a4284917645641ee90d5266a88279aaff85dfa4b7b6a8848ca3967e8226c983`)
- evidence/video2-v2-ac03/&lt;email> (SHA-256 `7a10af8a1c075de5dd330faf4143012fa793bde2fe0a9275218fe603d76b8829`)
- evidence/video2-v2-ac03/&lt;email> (SHA-256 `e2838cad567ae66d480d6d8a7ba9e48785eae4a42521730f8c5f30d3c20f151a`)
- evidence/video2-v2-ac03/&lt;email> (SHA-256 `601c992b2123f68f5ab34290c9f5f03ea3e6e491f7892735f307920e498ae537`)
- evidence/video2-v2-ac03/&lt;email> (SHA-256 `e2cf787ff5e0c0c45093be96a0c095589c4bb9e22956849fefd13ef50a2b6b25`)
- evidence/video2-v2-ac03/&lt;email> (SHA-256 `1197ac129af85536e6449b6b4384535106409cb699b039157479c9595b0c2cfb`)
- evidence/video2-v2-ac03/&lt;email> (SHA-256 `5c6ae30eabee04f543b24ac1ff51aae99ef45fad10696164cc09d732ea5a40b5`)
- evidence/video2-v2-ac04/&lt;email> (SHA-256 `2932cac3e6aee057c95b7e63e3ea322d98d05137e4d74a58c340eb01ec1cb3c3`)
- evidence/video2-v2-ac04/&lt;email> (SHA-256 `a4818b35a5a9398df3d2c8d41bd5649a1b2ba3a083a8287380fade2bd23a2450`)
- evidence/video2-v2-ac04/&lt;email> (SHA-256 `6d918a830b85214294deb16aa4c9ef995e754179505038fbdc87c94f9c2fc201`)
- evidence/video2-v2-ac04/&lt;email> (SHA-256 `374f687ecee809546ead9f16aa0f331bc2ae5da754403509cd78f871d6a5937d`)
- evidence/video2-v2-ac04/&lt;email> (SHA-256 `f683f04f76103abf59e76e708ec0165bea80f86ac196aff0feafa9f607951109`)
- evidence/video2-v2-ac04/&lt;email> (SHA-256 `eb4bee74fd8aeae10d87ae1edc8dfa7538ae1719e5e27c9bbfc581824f8e16a7`)
- evidence/video2-v2-ac04/&lt;email> (SHA-256 `788785d6a66ec1513d6532c8e735eb07461d4240a4ec00232a6f5f266ced49fe`)
- evidence/video2-v2-ac05/&lt;email> (SHA-256 `c976f2b45dd5be1a83153ada14096b295ebced7b1dc7314eadbfc2099e827200`)
- evidence/video2-v2-ac05/&lt;email> (SHA-256 `b1f089c62f1799546dd944401295f60aaca6dbacc1fbdaeb89a5053f5aca338e`)
- evidence/video2-v2-ac05/&lt;email> (SHA-256 `fc3ebd20a2bab0fee1b7b721386488005d205490a5142c066653b4e769a9c9e4`)
- evidence/video2-v2-ac05/&lt;email> (SHA-256 `8094ba0d958783a25a5cc559f186748b5958653ee0893ba8161941008cc6f68f`)
- evidence/video2-v2-ac05/&lt;email> (SHA-256 `2328aac780515a5c8764705c7cb1850de9681b6a14f468b7fcc26117013e7d99`)
- evidence/video2-v2-ac05/&lt;email> (SHA-256 `6a584131ce4b2237cc7cca3659faa21f58ede65f29a2e9b82158157da5763a70`)
- evidence/video2-v2-ac05/&lt;email> (SHA-256 `df8825f0a8f410d5f93a3d10959e5b595073a57ad9a352091a5229d8c5e01659`)
- evidence/video2-v2-edge-29-59/&lt;email> (SHA-256 `befb65d87e4331f4c9b929a1b0f6bfaaeff6d9f369858f9e5e53e52bc5dfe0ba`)
- evidence/video2-v2-edge-29-59/&lt;email> (SHA-256 `c9dda81178c34a71843d2970034346d0d27f582f26eecaabbcb56358a707987f`)
- evidence/video2-v2-edge-29-59/&lt;email> (SHA-256 `b045183ea1a326c4942e70b76e95cd400bc16de2b47ad72c8630911384206e78`)
- evidence/video2-v2-edge-29-59/&lt;email> (SHA-256 `31335ed16850cc29b959ad6ae24ee87875c565d5a17cfb862e96897169597d60`)
- evidence/video2-v2-edge-29-59/&lt;email> (SHA-256 `be2d44783e1b33f1cae4641c3a75621ce6427a6f12b302eac231a59b716dd091`)
- evidence/video2-v2-edge-29-59/&lt;email> (SHA-256 `914337678752de2a625b2cadd878cfdc18a7cf7bc187fcd94f8224e064cda4ff`)
- evidence/video2-v2-edge-29-59/&lt;email> (SHA-256 `8ae8168df457559e03da95291e77f0f38e28621d8c99a4a8c253f699c312d413`)
- evidence/video2-v2-edge-29-59/&lt;email> (SHA-256 `9917fbc5de1deab800a2562d491ce4b251c760243e984c246e66748451136caf`)
- evidence/video2-v2-gone-30/&lt;email> (SHA-256 `07f4072008da77281fd8538e6527d63f25d787c0966094a8f76a100063dfef27`)
- evidence/video2-v2-gone-30/&lt;email> (SHA-256 `4ecf47c7bddf64c7fce6dd36153c9d6580707cd94270e597e5e84c5b06dad2f1`)
- evidence/video2-v2-gone-30/&lt;email> (SHA-256 `9ce68e830bbb8fe7f8ce3aa9054f37bcffd9f7eba753d991413445d9f5092fee`)
- evidence/video2-v2-gone-30/&lt;email> (SHA-256 `70d2e758d245e1d17a1c6fd521c5b5d46ebd686a51c9c634ef6202b9354211e8`)
- evidence/video2-v2-gone-30/&lt;email> (SHA-256 `f23295b7ed1a9e469cadb9737f5b5949a335954d566dc6ab9a43f3803e5c153b`)
- evidence/video2-v2-gone-30/&lt;email> (SHA-256 `17d6241695c65806c3d60ed55e89837bb23383d3fc60a7d7b07733a1b1650f35`)
- evidence/video2-v2-gone-30/&lt;email> (SHA-256 `a435b0362dd5e93d1aabd2fc0d164c02961f227ea34a0f37f986fdbeb79f589b`)
- evidence/video2-v2-gone-30/&lt;email> (SHA-256 `c8af562115120672efe03654a98f9cf02ad08f2a8f65d32fe666615e6b13b175`)
- evidence/video2-v2-n1/&lt;email> (SHA-256 `1a29aee1d8ccc224b3737217fc004f03faa5968c2e85335c86f1cefc25dbea91`)
- evidence/video2-v2-n1/&lt;email> (SHA-256 `80b8132b4c372e378cd30e9f993775740baa78831d098d2001c6395ff6ca86cd`)
- evidence/video2-v2-n1/&lt;email> (SHA-256 `8a1e39b3df9d9326e3beb06c06ebef8dd1238366f6de25996a7b98e697266bf5`)
- evidence/video2-v2-n2/&lt;email> (SHA-256 `62a4fd68292fee35744d29afaa5a644f2b0bb51efdc2dc4803355fa64e500a03`)
- evidence/video2-v2-n2/&lt;email> (SHA-256 `3e7872e74f9666cf8f0abfcacb0f776ad19ebde682bd538e5ae0932ad6533abd`)
- evidence/video2-v2-n2/&lt;email> (SHA-256 `3c66e9e6fbb20458b586718b4da4283619847972ab10855e53bcc3a4a899e070`)

## Review

### Round 2: APPROVED

Risk tier Medium; 2 approvals, 2 needed; reviewed commit `d945dc9f7a952a72cb0d6a41233def7787abfd25`; decided 2026-12-07T00:17:12+00:00.

Votes:

- architecture: REJECT
- product: APPROVE
- security: APPROVE

Findings:

- architecture, blocker: **New tests copy scaffolding instead of sharing it (Reuse before you copy)** CLAUDE.md, rules learned by the factory: 'Before writing a helper, a rule, a piece of markup or test scaffolding, search the package for one that already does it; call or move the existing one (a shared test helper goes in conftest.py or src/test/) instead of writing a second copy.' The plan itself invoked this rule for renderFeed and listRows, then the ticket wrote more copies of the same kind. (1) Vitest: slice028-ac02-below-divider.test.tsx and slice028-ac03-after-30.test.tsx each contain the same cardOf(title) helper (ac02 line 37, ac03 line 36) and the same inline loop that reports card… (cut) Cites: CLAUDE.md: Reuse before you copy. File: web/src/features/position/slice028-ac03-after-30.test.tsx:81.
- architecture, note, important: **R1-T01 tests were never seen failing and guard shipped behaviour only** R1-T01 (return-soon-long-feed.spec.ts) passed on its first run and was recorded with --covered. That matches the plan's explanation (the verifier's F was 70 px down, so the remembered card was the card above it) and the evidence summary passes AC-02 and AC-04 on this build, so it is accepted. A reader should know the three tests are regression guards, not proof of new behaviour. File: web/e2e/return-soon-long-feed.spec.ts:1.
- architecture, note, nit: **renderFeed returns fetchFeedFile that no caller uses** renderFeed in web/src/test/renderFeed.tsx returns { ...result, fetchFeedFile }, and none of the slice028 tests reads fetchFeedFile. The plan's T02 describes it as returned ('a fetchFeedFile mock it returns'), so it is plan-conformant, but it is unused surface; drop it or use it in a test that asserts only data/feed.json is fetched. File: web/src/test/renderFeed.tsx:47.
- architecture, note, nit: **Seven copies of the fixture-schema describe block** Each slice028 Vitest file ends with the same describe('test fixtures match the feed.json contract') block with one feedSchemaErrors assertion. ADR-0011 only asks that fixtures be validated, so each is acceptable, but the validation could live once in makeFeed or renderFeed instead of seven near-identical tests. File: web/src/features/position/slice028-ac04-vanished.test.tsx:83.
- product, note, nit: **Vanished-card checks cannot tell a working restore from none** AC-04 / R2 (slice028-ac04-vanished.test.tsx, the second test in web/e2e/return-soon-long-feed.spec.ts, and R2-1/R3-2 in slice028-matrix.test.tsx) assert only that Feed opens at the top with no error. A do-nothing implementation passes them. That is inherent in a kept shipped rule (SLICE-009 FR-03), and the sibling tests R1-1 and AC-02 do prove the restore itself, so this is not a blocker. A paired assertion in the same test that the card is restored when it is present would make the guard sharper. Cites: FR-03. File: web/src/features/position/slice028-ac04-vanished.test.tsx:76.
- product, note, nit: **Lenient branch in the long-feed offset helper** expectAtOffsetWithinPageHeight accepts any top >= offset - 1 when the page is at its bottom limit. For the card near the end of a 40-card feed that is the right allowance (the plan says so). The third test, F 70 px down, does not also assert scrollY > 0, as the first test does. It still fails if nothing is restored, because the card would then sit thousands of px down with scrollY below the maximum. Adding the scrollY > 0 assertion would make that explicit. Cites: FR-01. File: web/e2e/return-soon-long-feed.spec.ts:129.
- security, note, nit: **A future-dated stored position is never forgotten until the clock catches up** In recall, a negative elapsed time (stored 'at' later than now) fails the 30 minute test and, because a negative number is below FORGET_AFTER_MS, returns null without removing the entry. A position stamped far in the future (for example by a bad phone clock) therefore stays in feed:v1 until the next remember() overwrites it, which happens on the next pagehide. The value is bounded in size and only self-written, so there is no exploit and no resource growth; it only means the 72 hour forgetting does not apply to such an entry. Optional: forget a position whose elapsed time is negative. File: web/src/features/position/storage.ts:53.

Security scan: nothing flagged.

## Build

Revision 1 was the last build. Tests seen failing before their code was written: 9.

Overrides the builder recorded, each with its reason:

- T09, red-not-attributed: make test stops at the red Vitest run before Playwright starts. Run alone (npm run build, then npm run e2e -- e2e/return-soon.spec.ts), e2e/return-soon.spec.ts fails in test 2, AC-03 FR-02 INV-01: Expected window.scrollY 0, Received 1450, because Feed still returns to the remembered card 30 minutes after the reader left; AC-02 (test 1) passed
- R1-T01, test-passed-first-run: shipped SLICE-009 restore (FeedPage.tsx and position/storage.ts) already does this; the verifier's F was 70 px down the screen, so the remembered card was the card above it, and these Chromium tests with a 40-card feed guard the restore and the vanished-card rule against that

## Commits

- Approved by review: `d945dc9f7a952a72cb0d6a41233def7787abfd25`
- This record was added on top of: `d945dc9f7a952a72cb0d6a41233def7787abfd25`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
