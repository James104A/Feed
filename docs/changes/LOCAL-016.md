# Change record: LOCAL-016

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-016
- Title: SLICE-016: Dark mode and my visit stats
- Slice: SLICE-016, revision 2
- Epic: EPIC-005
- Spec: specs/slices/SLICE-016-dark-mode-and-my-visit-stats.md
- Risk tier: Medium
- App type: web

## Why

> # Intent: Dark mode and my visit stats
>
> - **Ticket:** LOCAL-016 (local)
> - **Slice:** SLICE-016 at specs/slices/SLICE-016-dark-mode-and-my-visit-stats.md
> - **Mode:** Interactive (Product Studio, approved by a product manager)
> - **PRD:** PRD-01 (sha256 &lt;redacted>), lines 131-135
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** A bright page at night and no sense of habit progress.
> - **Who it is for:** Reader
> - **Success looks like:** Feed matches the phone's dark mode and the reader can see their visit habit.
>
> ## Goal ancestry
>
> - **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
> - **Epic:** EPIC-005: Polish
> - **Ticket:** LOCAL-016: Dark mode and my visit stats
> - **Slice:** SLICE-016: Dark mode and on-device visit stats.
>
> ## Constraints
>
> - Visit records stay on the reader's phone (INV-01).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Presentation and device-only data. (Product proposed Low; product-sourced work is reviewed at Medium or above.)
>
> ## Deferred work
>
> - A manual light or dark switch (SLICE-025)

## Effects on shipped behaviour

Shipped rules read at commit `e4f465f4cb14494a8a6d3de78753a23b6de1bae1`.

- SLICE-008/FR-03: changed, by INV-02 in this slice. Note: "Changed in how the dimming looks: seen items are still visibly dimmed, now with body text at least 4.5 to 1 in both themes instead of a faded whole card. The checks of the faded-card styling change in SLICE-008 AC-02 (A, B and C dimmed), AC-04 (the kept seen item dimmed), AC-05 (no item dimmed) and… (cut)"

## Plan

Tasks, in the plan's order:

- T01 [test] One shared module owns the 'feed:v1' key. Move the 'blockedStorage()' helper (a storage whose 'getItem' and 'setItem' throw a 'SecurityError') out of 'src/features/seen/ac05-no-memory.test.tsx' into 'src/test/blockedStorage.ts' and import it there instead (that test is otherwise unchanged and stays… (cut) (done)
- T02 [impl] Add 'src/lib/storage.ts' with 'FEED_KEY', 'FORGET_AFTER_MS', 'isRecord', 'isTime' (strings of at most 40 characters only), 'readStored', 'writeStored' and 'browserStorage', each guarded so it never throws. Move the four copies onto it: 'features/offline/storage.ts', 'features/position/storage.ts',… (cut) (done)
- T03 [test] The visit store, unit level, against '@/features/visits/storage' with 'localStorage' cleared before each test. 'createVisitStore(localStorage).begin(NOW)' on an empty phone returns '{ today: 1, week: 1, averageMinutes: 0 }' and stores 'visits: [{ at: NOW.toISOString(), ms: null }]', keeping every o… (cut) (done)
- T04 [impl] Add the visit store: 'createVisitStore(storage: Storage | null): VisitStore' with 'begin(now: Date): VisitStats | null' and 'finish(now: Date): void', 'VisitStats' '{ today, week, averageMinutes }', and 'formatVisitStats(stats): string', built on '@/lib/storage' ('readStored', 'writeStored', 'isRec… (cut) (done)
- T05 [test] AC-02 Visit stats count up, through 'App' with 'visitStore={createVisitStore(localStorage)}', 'now' a hand-moved clock starting at 'NOW', and a 'fetchFeedFile' spy serving a two-item fixture feed. Given 'feed:v1.visits' holds today's two finished visits (08:00 for 4 min, 09:00 for 6 min) and three… (cut) (done)
- T06 [test] AC-03 No memory hides the stats, through 'App', one case each for 'createVisitStore(null)', 'createVisitStore(blockedStorage())' (from '@/test/blockedStorage') and a store over a storage whose 'setItem' throws 'QuotaExceededError': the feed's cards are shown, there is no footer ('queryByRole("conte… (cut) (done)
- T07 [test] Visit records over every limit, through 'App' (CLAUDE.md "Bound what comes from outside"). 'feed:v1.visits' is seeded with 5,000 entries: 4,997 finished visits today at 08:00 lasting 60000 ms, then one today at 08:30 with 'ms: 1e308', one whose 'at' is a valid time padded with spaces to 100,000 cha… (cut) (done)
- T08 [test] SLICE-003's offline rules with visits recorded: in 'src/features/offline/matrix.test.tsx', R2 now checks the saved copy is unchanged ('JSON.parse(localStorage.getItem(KEY)).savedFeed' equals the one stored before) instead of the whole key, and that 'feed:v1.visits' holds one visit started at 'NOW';… (cut) (done)
- T09 [impl] Show the stats: 'VisitStats' ('{ visitStore, now }') calls 'visitStore.begin(now())' once on mount and shows 'formatVisitStats(stats)' in a '&lt;footer>' with 'text-muted-foreground mt-6 text-center text-xs', or renders nothing when 'begin' returned null; on 'visibilitychange' to 'hidden' and on 'wind… (cut) (done)
- T10 [test] AC-01 Dark mode follows the phone. Vitest, new 'src/features/theme/ac01-theme-color.test.ts' reading 'web/index.html' and 'web/src/index.css' as text: 'index.html' has exactly two '&lt;meta name="theme-color">' tags, one with 'content="#ffffff"' and 'media="(prefers-color-scheme: light)"' and one with… (cut) (done)
- T11 [test] AC-04 Seen items stay dimmed but readable. Playwright, in 'e2e/theme.spec.ts', once per colour scheme ('light', 'dark'): 'feed:v1.seen' is seeded through 'page.addInitScript' with the fixture's first item seen one hour before the clock; on opening Feed that card is below the 'Seen · 1' divider, its… (cut) (done)
- T12 [test] One table-driven Playwright test of the decision matrix, 'e2e/visits.spec.ts', parameterized over all 4 cases of rules R1 to R3 (R1-1, R2-1, R3-1, R3-2), against the built site with 'feed-ac02.json' and the clock installed. "Phone in dark mode" is 'page.emulateMedia({ colorScheme: "dark" | "light"… (cut) (done)
- T13 [impl] Dark theme colour and readable dimming. 'index.html': the one theme-color tag becomes two, '&lt;meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)" />' and '&lt;meta name="theme-color" content="#​0a0a0a" media="(prefers-color-scheme: dark)" />'. 'FeedPage.tsx' line 259: 'seen &… (cut) (done)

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

- ADR-0003 (digest `a035bfb5b74e35971ba1a6bb67565f7968ecf0eb49996667318e52fd2571a309`), by James (Feed owner) at 2026-12-03T02:05:22+00:00: "Allow the exception: visit records are kept for the current week only (cleared after the latest Monday, 8 days at most) so the footer can show this week's visits; everything else is still cleared at 72 hours, and visit records never leave the phone. Approved in chat on 2026-12-03."

## Verification

### Run 1 of 1: PASS

Review loop 0, at commit `bf71d3479b1e199fb806320913d003c07678356c`, recorded 2026-12-05T21:13:56+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/ac01-dark-theme.png (SHA-256 `c5dd890b30594741bc91a89e3a6e0ac638027050632bacbb573e03b9ca008c5e`); evidence/run2.log (SHA-256 `819254cd2d6d857ceff6be8745691e2b7d71a568ec4d210d590eb3f42abdec78`).
- AC-02 (scenario): pass. Evidence: evidence/ac02-footer-dark.png (SHA-256 `da2e11b237658172332373da42ed7ae0ebcdb84a76d0a88ace2dce0bf67ec9a0`); evidence/run2.log (SHA-256 `819254cd2d6d857ceff6be8745691e2b7d71a568ec4d210d590eb3f42abdec78`).
- AC-03 (scenario): pass. Evidence: evidence/ac03-nomemory-dark.png (SHA-256 `163088039646a7f67e3e406833024e457d16c9651af70e27bdd9e55fcb918c7e`); evidence/run2.log (SHA-256 `819254cd2d6d857ceff6be8745691e2b7d71a568ec4d210d590eb3f42abdec78`).
- AC-04 (scenario): pass. Evidence: evidence/ac04-seen-dark.png (SHA-256 `6e76238f3a79dab687c5dead77ffe8482fcc21910215d9ec050a39d419a44072`); evidence/ac04-seen-light.png (SHA-256 `d8864c66238410b6e3bb7314699c3a6a063f851147bab4f0535ce350ab777ee8`); evidence/run2.log (SHA-256 `819254cd2d6d857ceff6be8745691e2b7d71a568ec4d210d590eb3f42abdec78`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/neighbour1-cards.png (SHA-256 `675e78a90f8df2205d0eabfbfaa4e1c50183cb56a27cea0d4a63de1233cf108f`); evidence/run2.log (SHA-256 `819254cd2d6d857ceff6be8745691e2b7d71a568ec4d210d590eb3f42abdec78`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/run2.log (SHA-256 `819254cd2d6d857ceff6be8745691e2b7d71a568ec4d210d590eb3f42abdec78`).
- R1 (matrix rule): pass. Evidence: evidence/ac02-footer-dark.png (SHA-256 `da2e11b237658172332373da42ed7ae0ebcdb84a76d0a88ace2dce0bf67ec9a0`); evidence/run2.log (SHA-256 `819254cd2d6d857ceff6be8745691e2b7d71a568ec4d210d590eb3f42abdec78`).
- R2 (matrix rule): pass. Evidence: evidence/r2-light-footer.png (SHA-256 `a454fc5583daf2c8309e9bc5fbb0cf6fcc2b7748116918688e31068e9582e096`); evidence/run2.log (SHA-256 `819254cd2d6d857ceff6be8745691e2b7d71a568ec4d210d590eb3f42abdec78`).
- R3 (matrix rule): pass. Evidence: evidence/r3-nomemory-light.png (SHA-256 `f5829525f8dfc01d76c96a5c36bddd9c4d7447aadbc44b6c013b719026ab28a5`); evidence/run2.log (SHA-256 `819254cd2d6d857ceff6be8745691e2b7d71a568ec4d210d590eb3f42abdec78`).

Shipped scenarios of neighbouring slices proven again, read at commit `2282c0ff9b48c04df6e430f7b24bf306c2f0cbc6`:

- NEIGHBOUR-1: SLICE-002 AC-01 "The reader sees readable cards on a phone" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-002 AC-02 "Tapping a card opens the original" (this slice depends on it): pass.

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `16eb6c67bc50c1a46ddd01bb3db359d4b61350b27b5d70b344bd28bfe2d31cd5`)
- evidence/driver.py (SHA-256 `6b468e251fd46671936a2ad41e169532d3c74d3f4461a74e3f43f967597aef22`)
- evidence/explore.js (SHA-256 `9170b12637ebe8e668b3b90c3d572c7c5257dead08bc1bc8509d8559706338c1`)
- evidence/explore.log (SHA-256 `708b1d721e739e73b047facaa300ed2dbe95195de6e7a7e64866a2321f84d613`)
- evidence/run1.log (SHA-256 `3efa61777d8742dc480a24455a2ad840f292ef16c9e6296a808bf4d9199588c6`)
- evidence/test-suite.log (SHA-256 `7272275ac1ea1602dbc64bde6432edd35ce03382d4516a800f59c96a8eb89b52`)
- evidence/verify016.js (SHA-256 `5d851194c7d1199d108ba79257bf676de7389d666b16d34d132e81b98c7c30e0`)
- evidence/videos-ac02-dark/&lt;email> (SHA-256 `e1f4353e337b55ddf1d4354c91b1ae97bf5b84d48f380bafd101efb646d8a570`)
- evidence/videos-ac02-dark/&lt;email> (SHA-256 `08d70a384a224057adb0af477919e6aeee7b416cbff19cd0bb69f2275b4aa6c6`)
- evidence/videos-ac04-dark/&lt;email> (SHA-256 `f498c636a0c94d15cb74e7daf7a5d5fb1b5a8cb3388ee591d375abad116aeadd`)
- evidence/videos-ac04-dark/&lt;email> (SHA-256 `f93e2069d13e2d25018bf5aeda46e6f0f2bcd8fb6885bf8d3bcbc0f150e6d62b`)
- evidence/videos-r2-light/&lt;email> (SHA-256 `bedcb7d560bde4b88d69a7343955306cbe150db330457a7eb58e4bb93691d48b`)
- evidence/videos-r2-light/&lt;email> (SHA-256 `53601d92e3cdd1be3ca4cd8630b66f940149bbfa15ae10aa3c4536a2dc549560`)

## Review

### Round 1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `bf71d3479b1e199fb806320913d003c07678356c`; decided 2026-12-05T21:16:11+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, important: **New e2e specs copy the fixture and clock scaffolding instead of sharing it** CLAUDE.md 'Reuse before you copy' asks that test scaffolding be shared rather than copied. The change adds web/e2e/colours.ts for colour helpers, but theme.spec.ts (lines 10 and 19, and again around line 58, so twice in one file) and visits.spec.ts (lines 11 and 34) each repeat the START constant, the readFileSync of e2e/fixtures/feed-ac02.json and the page.route fulfilment of **/data/feed.json. The older seen, topics, offline and position specs already carry the same copy, so this change takes it from four copies to six or seven. A small helper next to colours.ts (for example one that routes… (cut) File: web/e2e/theme.spec.ts:19.
- architecture, note, nit: **Older copies of blockedStorage() are left beside the new shared one** The helper moves to web/src/test/blockedStorage.ts and is used by the new visit tests, but copies remain in features/seen/storage.test.ts, features/topics/storage.test.ts, features/position/storage.test.ts and features/position/ac04-no-memory.test.tsx. The plan says it leaves them as outside the slice and that is a fair call; they predate this change. Worth a follow-up ticket to point them at the shared helper. File: no file.
- architecture, note, nit: **seen/storage.ts keeps a local readStored next to an aliased shared one** seen/storage.ts imports the shared reader as readFeedV1 while keeping its own readStored that wraps it. This works, but a reader sees two functions with almost the same name in one file. Renaming the local wrapper (for example readMemory) would make the two layers clearer. File: no file.
- architecture, note, nit: **.feed-seen h2 ties the dimming rule to FeedCard's heading level** index.css styles .feed-seen h2, so the seen-card dimming depends on FeedCard.tsx rendering its title as an h2 (line 35). If LOCAL-015 or a later change alters that tag, the title silently stops dimming. The Playwright AC-04 test would catch it, so the risk is small; a data attribute or class on the title would remove the coupling. File: no file.
- product, note, important: **Seen cards are dimmed by the title only; the summary and meta line are not dimmed** The builder's reading of 'visibly dimmed but readable' (INV-02, AC-04) is a softer title (.feed-seen h2 in web/src/index.css line 100) and nothing else. The verifier's own observation in evidence/summary.json AC-04 and run2.log says the seen summary colour equals the unseen summary colour in both themes (6.94:1 dark, 4.74:1 light). In light mode the seen title (4.74:1) is the same colour as every card's summary, so the cue is the title weight of grey, not the whole card as SLICE-008/FR-03 shipped. The screenshot ac04-seen-light.png shows it is noticeable and the e2e test requires a 1.5 contra… (cut) Cites: INV-02. File: web/src/index.css:100.
- product, note, important: **Offline opens now count as visits, which changes what SLICE-003 R2 and R3 tests compare** FR-02 says a visit is recorded whenever the reader opens Feed, so the offline matrix tests were narrowed from comparing the whole feed:v1 key to the saved copy plus one visit (web/src/features/offline/matrix.test.tsx). That is consistent with the plan and the spec, and the saved-copy assertions are kept, but it is a change to shipped test strictness that a reader should be aware of. The spec's effects list names only SLICE-008/FR-03, not SLICE-003. Cites: FR-02. File: web/src/features/offline/matrix.test.tsx.
- product, note, nit: **Vitest finds the footer by role contentinfo, which a real browser does not give a footer inside main** ac02-visit-stats.test.tsx and ac03-no-memory.test.tsx use getByRole('contentinfo'); jsdom maps it, but in a browser a footer inside main is not a landmark (the Playwright specs say so and use the tag). The tests pass but assert on a role a screen-reader user would not get. Cosmetic for this slice; no requirement asks for a landmark. File: web/src/features/visits/ac02-visit-stats.test.tsx:88.
- product, note, nit: **AC-01 evidence note calls the card colour the body background** evidence/summary.json AC-01 says body background oklch(0.145) (rgb 23,23,23), but rgb 23,23,23 is the card colour oklch(0.205); the page background is #​0a0a0a. The contrast numbers are measured against the card, which is right for card text, and the Playwright test checks the theme-color tag against the real body colour, so the conclusion stands. Only the label is wrong. File: no file.
- security, note, important: **Read-modify-write of the shared feed:v1 key can lose visit records across tabs** createVisitStore.begin and finish read the whole feed:v1 object, change the visits field and write it all back. Two open tabs of Feed (or a visibilitychange racing another feature's write) can overwrite each other's change, so a visit's length or a start can be lost, and the stats can undercount. This is the same pattern the other stores already use, state stays consistent and nothing is exposed, so it is not a blocker; it is worth knowing that the footer numbers are best-effort with several tabs. File: web/src/features/visits/storage.ts:87.
- security, note, nit: **A visit whose hidden event never fires keeps a null length for good** If the browser kills the page without visibilitychange or pagehide, the record keeps ms null until it ages out at Monday. It is correctly left out of the average, so the effect is only a slightly different average; no change needed unless the owner wants it counted. File: web/src/features/visits/storage.ts:106.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 9.

Overrides the builder recorded, each with its reason:

- T04, test-amended: web/src/features/visits/storage.test.ts: T03's average test seeded its records at 20:00 on Nov 30 + index days, so the 4th and 5th fell on Thursday 3 Dec 20:00 and Friday 4 Dec, after NOW (Thursday 10:00); the store correctly drops records dated later than now, so the test's own week count was wrong. Only the seeded dates changed, to 01:00 to 05:00 on Monday 30 Nov; every assertion is unchanged.
- T12, red-not-attributed: make test stops at the red Vitest run from T10 and T11 before Playwright starts, so its output never names web/e2e/visits.spec.ts. Run alone with npm run build then npm run e2e -- e2e/visits.spec.ts, all 4 cases (R1-1, R2-1, R3-1, R3-2) fail at e2e/visits.spec.ts:69 because the page has no theme-color meta tag with media (prefers-color-scheme: dark) or (prefers-color-scheme: light); the behaviour is missing, not a broken test.

## Commits

- Approved by review: `bf71d3479b1e199fb806320913d003c07678356c`
- Brought up to date with the main branch (at `b21446d6f5d7f312d7bcb3c5f0cb20234423834e`) and tested again: `d66bab1a85b55df874451aedfb85d69f0ed77f10`
- This record was added on top of: `d66bab1a85b55df874451aedfb85d69f0ed77f10`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
