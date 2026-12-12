# Change record: LOCAL-011

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-011
- Title: SLICE-011: I am told when the feed is broken or stale
- Slice: SLICE-011, revision 2
- Epic: EPIC-003
- Spec: specs/slices/SLICE-011-i-am-told-when-the-feed-is-broken.md
- Risk tier: Medium
- App type: web

## Why

> # Intent: I am told when the feed is broken or stale
>
> - **Ticket:** LOCAL-011 (local)
> - **Slice:** SLICE-011 at specs/slices/SLICE-011-i-am-told-when-the-feed-is-broken.md
> - **Mode:** Interactive (Product Studio, approved by a product manager)
> - **PRD:** PRD-01 (sha256 &lt;redacted>), lines 97-101
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** A feed that silently stops updating looks fine but goes stale.
> - **Who it is for:** Reader
> - **Success looks like:** The reader always knows when the feed is stale or a source is broken.
>
> ## Goal ancestry
>
> - **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
> - **Epic:** EPIC-003: It feels like an app, not a web page
> - **Ticket:** LOCAL-011: I am told when the feed is broken or stale
> - **Slice:** SLICE-011: A stale banner and a failing-sources list.
>
> ## Constraints
>
> - No banner overnight (INV-01).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Wording and display only. (Product proposed Low; product-sourced work is reviewed at Medium or above.)
>
> ## Deferred work
>
> - Alerts sent outside the page (SLICE-021)

## Effects on shipped behaviour

Shipped rules read at commit `45cec43e25aa6c68f395c80ab9e5df0fa155b21d`.

- None: this slice changes no shipped behaviour.

## Plan

Tasks, in the plan's order:

- T01 [test] Stale-banner logic as pure functions: 'staleBannerText(generatedAt: string, now: Date): string | null' returns '"Feed hasn't updated since &lt;time>"' or 'null'. Cases: (a) built '2026-11-30T09:00:00-05:00', now '13:00-05:00' → '"Feed hasn't updated since 9:00am"' (FR-01, AC-01's numbers); (b) "more t… (cut) (done)
- T02 [impl] Implement 'staleBannerText' with the browser's 'Intl.DateTimeFormat' in 'timeZone: "America/New_York"' ('formatToParts', 'hourCycle: "h23"' for the window so midnight is hour 0; 'hour: "numeric"', 'minute: "2-digit"', 'hour12: true' for the shown time, lowercased and joined without a space). Pure:… (cut) (done)
- T03 [test] Reading the failing sources: 'failingSources(list: unknown[]): { id: string; error: string }[]' returns one entry per element of 'feed.status.sources_failing' whose 'id' and 'error' are both text, in feed order, keeping 'id' exactly as written (for example '"steelers-depot"') and 'error' exactly as… (cut) (done)
- T04 [impl] Implement 'failingSources' as a small pure function (the page's 'Feed' type keeps 'sources_failing: unknown[]'; 'feed.ts' is not changed) — 'web/src/features/status/failingSources.ts' (FR-02) (done)
- T05 [test] The banner as a component: '&lt;StaleBanner generatedAt={...} now={...} />' (a) when stale by day renders one element with 'role="alert"' whose text is exactly '"Feed hasn't updated since 9:00am"' (FR-01); (b) when the feed is fresh by day, and when it is stale overnight, renders nothing at all ('cont… (cut) (done)
- T06 [impl] Implement 'StaleBanner' on the vendored shadcn 'Alert'/'AlertDescription' (default variant, not destructive), rendering 'staleBannerText(generatedAt, now)' as plain text, or 'null' — 'web/src/features/status/StaleBanner.tsx' (FR-01, INV-01) (done)
- T07 [test] The failing-sources list as a component: '&lt;FailingSourcesList id="..." sources={[...]} />' with two sources renders a '&lt;ul>' with that 'id' and one '&lt;li>' per source in the given order; each row shows the source id and its last error as two separate elements whose texts are exactly the id ('"steele… (cut) (done)
- T08 [impl] Implement 'FailingSourcesList': a plain '&lt;ul>' styled with the project's muted text tokens, rendering text only (no 'dangerouslySetInnerHTML') — 'web/src/features/status/FailingSourcesList.tsx' (FR-02) (done)
- T09 [test] The extended status line as a component: '&lt;StatusLine feed={...} now={() => NOW} />'. Test 1 (FR-01, INV-01): a feed 4 h old at 1:00pm Eastern renders the banner ('role="alert"', exact text) placed before the status line in document order; the same feed rendered at 4:00am Eastern renders no 'alert'… (cut) (done)
- T10 [test] Decision matrix R1 to R3, one table-driven test over all 4 cases of 'decision_matrix.cases' (R1-1, R1-2, R2-1, R3-1), run as a single 'test' that loops the cases (rendering '&lt;App>' and calling 'cleanup()' per case, each assertion labelled with its case ID), so it fails before T13. Each case renders… (cut) (done)
- T11 [test] AC-01 A stale daytime feed shows a banner: given a feed built at '2026-11-30T09:00:00-05:00' and 'now' '2026-11-30T13:00:00-05:00', when '&lt;App>' opens, the banner reads exactly '"Feed hasn't updated since 9:00am"' — 'web/src/features/status/ac01-stale-banner.test.tsx' (AC-01, FR-01) (done)
- T12 [test] AC-03 Failing sources can be listed: given a feed (fresh, so no banner) whose only failing source is '{ id: "steelers-depot", error: "Could not reach the site" }', when '&lt;App>' opens and the reader clicks the status-line button whose text ends in "· 1 failing", the list shows '"steelers-depot"' and… (cut) (done)
- T13 [impl] Extend the status line and wire the clock in. 'StatusLine' takes '{ feed, now }' ('now: () => Date') and renders, in order: '&lt;StaleBanner generatedAt={feed.generated_at} now={now()} />'; the status line, whose text is built exactly as today; when 'failingSources(feed.status.sources_failing)' is emp… (cut) (done)
- T14 [test] AC-02 No banner overnight (guard on T13, see Conventions): given a feed built at '2026-11-29T23:30:00-05:00' and 'now' '2026-11-30T04:00:00-05:00', when '&lt;App>' opens and the status line has rendered, no 'alert' role and no text containing "Feed hasn't updated" is in the document — 'web/src/feature… (cut) (done)
- T15 [test] AC-04 No failures, no count (guard on T13, see Conventions): given a feed with 'sources_failing: []', when '&lt;App>' opens, the status line reads exactly '' 'Updated ${formatClock(...)} · &lt;n> items · &lt;n> sources' '', has no "failing" text, is not a 'button', and no failing-sources list is in the docu… (cut) (done)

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

Review loop 0, at commit `0dcc351ff87ece0c51057936d930a4ac33427853`, recorded 2026-11-30T15:10:15+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/ac-01-stale-day.png (SHA-256 `4acf50043d0a900249b5e13b71725b7551bcb0a6dae7a407713b425a4f325878`); evidence/run.log (SHA-256 `45a4ec0e7a8dea8568e5c941629d8904811e5702f0515050e6eadb15b4c10ab9`).
- AC-02 (scenario): pass. Evidence: evidence/ac-02-overnight.png (SHA-256 `bfd127a7c073541f7651b5e045059e4be61f1e183911c8c5b2afc8a166ce0f6e`); evidence/run.log (SHA-256 `45a4ec0e7a8dea8568e5c941629d8904811e5702f0515050e6eadb15b4c10ab9`).
- AC-03 (scenario): pass. Evidence: evidence/ac-03-failing-before.png (SHA-256 `2c50081bbbd92adf740ee992f713c9470c6da000f3ee2953ef89d32fcbd4dbc4`); evidence/ac-03-failing.png (SHA-256 `216c544df430fb28fd612991b4a4d20639a6d5058542d63732da305ca56173c2`); evidence/run.log (SHA-256 `45a4ec0e7a8dea8568e5c941629d8904811e5702f0515050e6eadb15b4c10ab9`).
- AC-04 (scenario): pass. Evidence: evidence/ac-04-no-failures.png (SHA-256 `e200510e61e426d2c875bd4c0802f603c879d16da2eb2d71f95998d891325ec3`); evidence/run.log (SHA-256 `45a4ec0e7a8dea8568e5c941629d8904811e5702f0515050e6eadb15b4c10ab9`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/n1-cards.png (SHA-256 `b714df55a9c326ebbca75e78d5446b5d9f2d461aa4843f7a79f2d0f5fcd848cd`); evidence/run.log (SHA-256 `45a4ec0e7a8dea8568e5c941629d8904811e5702f0515050e6eadb15b4c10ab9`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/n2-chip-before.png (SHA-256 `2e07456519e1d671575c801a3c854d402cd1012d6f4e18327698a021dd3f45d6`); evidence/n2-chip.png (SHA-256 `5e39b9b3d3d0b5531ef05a3f6ba5878779002ff685001fde6b1435230a059456`); evidence/run.log (SHA-256 `45a4ec0e7a8dea8568e5c941629d8904811e5702f0515050e6eadb15b4c10ab9`).
- R1 (matrix rule): pass. Evidence: evidence/ac-02-overnight.png (SHA-256 `bfd127a7c073541f7651b5e045059e4be61f1e183911c8c5b2afc8a166ce0f6e`); evidence/r1-overnight-fresh.png (SHA-256 `108d07079e7ac7bbf0d829a0f17519c83870231f8b325c29c902e4d9114c6bde`); evidence/run.log (SHA-256 `45a4ec0e7a8dea8568e5c941629d8904811e5702f0515050e6eadb15b4c10ab9`).
- R2 (matrix rule): pass. Evidence: evidence/r2-stale-day-0715.png (SHA-256 `16cc2f05fd9a9cc1bfcecd6aed4d563ec07292b4f806795f83246f269a9e375a`); evidence/run.log (SHA-256 `45a4ec0e7a8dea8568e5c941629d8904811e5702f0515050e6eadb15b4c10ab9`).
- R3 (matrix rule): pass. Evidence: evidence/r3-day-fresh.png (SHA-256 `dcc51edfbf46cc10248273694cd8d487cbe259cc1d00408cfe30630d60d2e81f`); evidence/run.log (SHA-256 `45a4ec0e7a8dea8568e5c941629d8904811e5702f0515050e6eadb15b4c10ab9`).

Shipped scenarios of neighbouring slices proven again, read at commit `513b5d54da6ee954f9a8bc6828e15068a5ae4139`:

- NEIGHBOUR-1: SLICE-002 AC-01 "The reader sees readable cards on a phone" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-010 AC-01 "Tapping a chip narrows the feed" (a recently shipped slice of the same epic): pass.

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `d0178ca65d00af5000862861967f33a1cf58a365a6abe383824a2a44443bfd13`)
- evidence/drive.js (SHA-256 `9ae7eb9728ce22774c2ecaf0af7fabb86b4122b72459225cc5df49b19dbfff90`)
- evidence/driver.py (SHA-256 `ae2680401bae087c66252f1ea818238a502625a9a77f9d2c29719cf48bfda6c6`)
- evidence/r2-stale-day-0715-LAtz.png (SHA-256 `c46b7fa8badeedf08e4099c78aad005ae051b14a71452c975e88d59fa0eb4525`)
- evidence/site/assets/main-BbG9PZFs.js (SHA-256 `a2af3f84b8c2dedf9a918efe18cb535ff882312b1303fd7cb639cb4ecce7b3d6`)
- evidence/site/assets/main-DzjUy-TW.css (SHA-256 `4ef574e13dc684d29decb9f7f16b03fd619a3f34952e74aa357d337361cb3f5e`)
- evidence/site/icons/icon-192.png (SHA-256 `0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38`)
- evidence/site/icons/icon-512.png (SHA-256 `3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed`)
- evidence/site/index.html (SHA-256 `c4a937380f150785b5a532083d7a31e3a8bb87ef80992315bfeb25dd4aa002f4`)
- evidence/site/manifest.webmanifest (SHA-256 `f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810`)
- evidence/site/sw.js (SHA-256 `4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b`)
- evidence/test-suite.log (SHA-256 `85340abcd9ebd576568fbc3989a9681532620ae9f7fce46c911a6138a485ce95`)
- evidence/video-ac-01-stale-day/&lt;email> (SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`)
- evidence/video-ac-01-stale-day/&lt;email> (SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`)
- evidence/video-ac-01-stale-day/&lt;email> (SHA-256 `de2177805deab66e41bcb71b3dbb968c31963cc5794f6595c9b530b999d23e54`)
- evidence/video-ac-01-stale-day/&lt;email> (SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`)
- evidence/video-ac-01-stale-day/&lt;email> (SHA-256 `c8adfc81466cf546514d2492083e135c5b0cb33ae30a339eb9c97b2faad8e37f`)
- evidence/video-ac-02-overnight/&lt;email> (SHA-256 `df07cb710713ac7b333535ebf109e3ea5fe3771386a495156bedf2853c3029a3`)
- evidence/video-ac-02-overnight/&lt;email> (SHA-256 `b29fbf249b94f387bbb2c5493805c05ac11e88711d3946e0d4bd470fdd9eb133`)
- evidence/video-ac-03-failing/&lt;email> (SHA-256 `6a1baf263a66a29e7d535059e790a385f84b2e9ee57fde25dcad8914c83f4589`)
- evidence/video-ac-03-failing/&lt;email> (SHA-256 `31b4aca141816ddf89ce374744d4e02005e34b7b8f35237a4aa89a42c8238951`)
- evidence/video-ac-04-no-failures/&lt;email> (SHA-256 `2acc6956b237f3b7016dc8c08bd2f09241157e318f7331ecd9bb529a77e50052`)
- evidence/video-ac-04-no-failures/&lt;email> (SHA-256 `53019f7928630b2d90b16939ea60cf92bbb0f5cdfa3204238cb875ba09992daa`)
- evidence/video-n1-cards/&lt;email> (SHA-256 `a2cc3e01730a253fa1137e566d4682a1e258385cddc2dd2f5dc1bd4139c44482`)
- evidence/video-n1-cards/&lt;email> (SHA-256 `28064701097e582401f6789f25b7601d69759b8f5902dbada35264a82c6ef762`)
- evidence/video-n2-chip/&lt;email> (SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`)
- evidence/video-n2-chip/&lt;email> (SHA-256 `3bcc3fd7272219188886a8f459c357d37275ccfb93252837e6641fd2f6477332`)
- evidence/video-r1-overnight-fresh/&lt;email> (SHA-256 `54468611bae1d1f46b12c00abad031053100f591a1b48d7d8e104ab2bcf07c60`)
- evidence/video-r1-overnight-fresh/&lt;email> (SHA-256 `6fab8763bc0f0fe55ea5047001feba84b84d011e296086e548ea03572d954928`)
- evidence/video-r2-stale-day-0715-LAtz/&lt;email> (SHA-256 `2f53f94f633d0a63887d1a685918c820407bfaa4635b60f3e2abb71163985284`)
- evidence/video-r2-stale-day-0715-LAtz/&lt;email> (SHA-256 `9dd761bd3f9d984876a358992279370857f4fcef65811d60191f5390acc9c538`)
- evidence/video-r2-stale-day-0715/&lt;email> (SHA-256 `172471a980a448fd4b36b2d06839d28cc13daecf24ae7d8193c7b9799be77755`)
- evidence/video-r2-stale-day-0715/&lt;email> (SHA-256 `4713c98efae0fbff5cbab7ef56e39ab0610a3dad7f539ff652a4179a66f21409`)
- evidence/video-r3-day-fresh/&lt;email> (SHA-256 `0139c4c10c67db5b22913602f7c59b55d72137bebdfdfda847dc7ed54459ab06`)
- evidence/video-r3-day-fresh/&lt;email> (SHA-256 `09595dc0b290538ca8433c78cf3339896c257db012dc339168f77b9db471e9b5`)

## Review

### Round 1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `0dcc351ff87ece0c51057936d930a4ac33427853`; decided 2026-12-02T01:29:00+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, nit: **List id is generated and passed but nothing points at it** StatusLine calls useId() and passes it to FailingSourcesList as 'id', but the Radix CollapsibleTrigger sets its own aria-controls to the CollapsibleContent's generated id, not to the inner &lt;ul>. So the id prop and the useId call are plumbing that no attribute refers to, and the AC-04 test reaches for 'document.querySelector("ul[id]")' to detect the list, which couples that test to this internal detail. Either drop the id prop and detect the list by role in the test, or put the id on CollapsibleContent so aria-controls and the id agree. File: web/src/features/feed/StatusLine.tsx:16.
- architecture, note, nit: **Two clock formatters with different zones side by side** staleness.ts adds easternClock (America/New_York) next to the existing formatClock (device-local) in feed/format.ts; both produce 'h:mma' strings. The plan accepts this and says the two agree on an Eastern phone, and the verifier saw them differ under an LA time zone (banner 7:15am, status line 4:15am). That is the intended behaviour, but the divergence is a maintenance trap: a short comment on easternClock naming formatClock as its local-time sibling would help the next reader. File: web/src/features/status/staleness.ts:25.
- architecture, note, nit: **Count and list can disagree for malformed entries** The status text counts sources_failing.length while the button and list use failingSources(), which drops entries without a text id and error. If every entry were malformed the line would say 'N failing' as plain text with nothing to tap, contradicting FR-02's 'tap the count'. The plan records this and the schema makes it unlikely, so this is only a heads-up. File: web/src/features/feed/StatusLine.tsx:18.
- architecture, note, nit: **Banner is judged only on render** The plan documents that no timer re-evaluates staleness, so a page left open past the 3-hour mark or past 6am shows no banner until its next render. The spec's scenarios are all 'opens Feed', so this is within scope; worth a follow-up slice if long-open sessions matter. File: web/src/features/status/StaleBanner.tsx:5.
- product, note, nit: **Banner time is Eastern while the status line time is device-local** The banner reads "since 7:15am" (Eastern) while the status line beside it reads "Updated 4:15am" for a device in Los Angeles; the verifier's r2-stale-day-0715-LAtz capture shows exactly this. The plan states the choice and the spec says only &lt;time> with an Eastern window, so this is not a defect, but a reader outside Eastern time sees two different times for one build. File: web/src/features/status/staleness.ts:40.
- product, note, nit: **Failing count and listed rows can differ for a malformed entry** The count in the status line is sources_failing.length, but failingSources() drops entries without a text id and error. With such an entry the line could say "2 failing" and the list show one row. The schema should prevent it and the plan names it, so only a nit; a test for the mismatch is not present. File: web/src/features/status/failingSources.ts:12.
- product, note, nit: **Neighbour evidence has an empty card count and several empty recordings** run.log n1-cards reports "cards": 0 although the body text and n1-cards.png show three cards (the selector evidently did not match), and several .webm files in evidence_files share the empty-file digest e3b0c442.... The screenshots still show the behaviour, so the NEIGHBOUR-1 pass holds, but the count field would not catch a broken card list. File: evidence/run.log:104.
- product, note, nit: **id passed to FailingSourcesList is not wired to the trigger** StatusLine passes useId() as the list's id, but the Radix trigger's aria-controls points at the CollapsibleContent's own id, so the ul id links nothing and is used only by tests. File: web/src/features/feed/StatusLine.tsx:38.
- security, note, nit: **FailingSourcesList id is not tied to the trigger** StatusLine creates listId with useId() and passes it as the id of the &lt;ul>, but nothing references it: the Radix CollapsibleTrigger sets its own aria-controls to the content wrapper's generated id. The id only exists so that ac04 can assert no ul[id] is present. It is harmless, but it is dead wiring that suggests an accessibility link that is not there. File: web/src/features/feed/StatusLine.tsx.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 8.

Overrides the builder recorded, each with its reason:

- T08, test-amended: web/src/features/status/FailingSourcesList.test.tsx: T07's committed test did not type-check under strict noUncheckedIndexedAccess (rows[0] and rows[1] are possibly undefined, TS2345), which fails the suite's type-check step; only the indexing was changed to a typed destructure, every assertion is unchanged
- T14, test-passed-first-run: T13 and the shipped SLICE-002 status line already give no banner overnight / no count without failures
- T15, test-passed-first-run: T13 and the shipped SLICE-002 status line already give no banner overnight / no count without failures

## Commits

- Approved by review: `0dcc351ff87ece0c51057936d930a4ac33427853`
- Brought up to date with the main branch (at `513b5d54da6ee954f9a8bc6828e15068a5ae4139`) and tested again: `fd0dd1c431997be5663ea50b34ed600a92888fe5`
- This record was added on top of: `fd0dd1c431997be5663ea50b34ed600a92888fe5`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
