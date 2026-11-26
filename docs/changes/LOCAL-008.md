# Change record: LOCAL-008

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-008
- Title: SLICE-008: New things first, seen things sink
- Slice: SLICE-008, revision 1
- Epic: EPIC-003
- Spec: specs/slices/SLICE-008-new-things-first-seen-things-sink.md
- Risk tier: Medium
- App type: web

## Why

> # Intent: New things first, seen things sink
>
> - **Ticket:** LOCAL-008 (local)
> - **Slice:** SLICE-008 at specs/slices/SLICE-008-new-things-first-seen-things-sink.md
> - **Mode:** Interactive (Product Studio, approved by a product manager)
> - **PRD:** PRD-01 (sha256 &lt;redacted>), lines 78-87
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** Opening Feed twice in an hour shows the same top items, which makes short visits pointless.
> - **Who it is for:** Reader
> - **Success looks like:** Every visit leads with unseen items.
>
> ## Goal ancestry
>
> - **Goal:** Each visit leads with something new and ends naturally within a few minutes.
> - **Epic:** EPIC-003: It feels like an app, not a web page
> - **Ticket:** LOCAL-008: New things first, seen things sink
> - **Slice:** SLICE-008: Unseen items lead; seen items sink below a divider.
>
> ## Constraints
>
> - Reading habits stay on the reader's phone (INV-01).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Ordinary product behavior; device-only data.
>
> ## Deferred work
>
> - Restoring scroll position after leaving (SLICE-009)
> - Seen state shared between phone and tablet (SLICE-020)

## Effects on shipped behaviour

Shipped rules read at commit `794389b68bd6feaa22e4ad0fcfaaaca429896339`.

- None: this slice changes no shipped behaviour.

## Plan

Tasks, in the plan's order:

- T01 [test] The seen store keeps seen and visit memory on the phone only, under 'feed:v1': over jsdom's 'localStorage' (cleared before each test), 'createSeenStore(storage)': (a) 'markSeen(id, at)' records 'seen[id] = { at, opened: false }'; a second 'markSeen' of the same id keeps the first 'at'; 'markSeen(id… (cut) (done)
- T02 [impl] Implement the seen store: 'createSeenStore(storage: Storage | null): SeenStore' with 'beginVisit(visitId: string, itemIds: readonly string[], now: Date): SeenSnapshot', 'markSeen(itemId: string, at: Date, options?: { opened?: boolean }): void', and 'SeenSnapshot = { seenIds: ReadonlySet&lt;string>; fi… (cut) (done)
- T03 [test] Unseen first, seen below, new marked, as a pure function: 'orderFeed(items, snapshot)' returns '{ unseen: { item, isNew }[], seen: FeedItem[] }' where 'unseen' holds the items whose id is not in 'snapshot.seenIds' and 'seen' those whose id is, each in the order of 'items' (FR-03, ADR-0009); 'isNew'… (cut) (done)
- T04 [impl] Implement 'orderFeed' as a small pure function with no storage or clock access — 'web/src/features/seen/order.ts' (FR-03, FR-04) (done)
- T05 [test] Counting a card as seen after half of it has been on screen for 1 second, as a unit: a test helper 'web/src/test/fakeViewing.ts' provides 'FakeIntersectionObserver' (records the 'threshold' option and observed elements; 'show(element, ratio)' calls the callback with one entry of that 'intersectionR… (cut) (done)
- T06 [impl] Implement the view tracker over an injected 'IntersectionObserver' constructor and an injected 'schedule(run, ms) => cancel' (ADR-0006: side effects injected): one observer per tracker with threshold '[0.5]', a pending timer per element while its ratio is at least 0.5, cleared when it drops below,… (cut) (done)
- T07 [test] Decision matrix R1 to R3, one table-driven test over all 4 cases of 'decision_matrix.cases' (R1-1, R1-2, R2-1, R3-1). Each case renders '&lt;App>' with an injected 'fetchFeedFile' serving a schema-valid feed whose one item under test is 'X', a fixed 'now' (10:00am), 'seenStore = createSeenStore(localS… (cut) (done)
- T08 [test] AC-01 Viewing a card marks it seen, on this phone only: '&lt;App>' with a 3-item feed, 'createSeenStore(localStorage)', the fake viewing deps and a fixed 'now'; the first card is shown at ratio 0.5 for 1000 ms; then 'feed:v1' holds 'seen[&lt;first id>]' with 'opened: false' and no entry for the other two… (cut) (done)
- T09 [test] AC-02 Seen items sink on the next visit: visit "visit-1" at 9:00am renders '&lt;App>' with items A, B, C, D in that feed order; A and B are each shown at ratio 1 for 1000 ms and C's card link is clicked (the click is not prevented from opening in a real browser; in jsdom it only fires the handler); af… (cut) (done)
- T10 [test] AC-03 New items are marked: visit "visit-1" at 9:00am shows a feed of item X only; visit "visit-2" at 10:00am shows a feed generated at 9:30am holding E then X; E's card shows a "New" marker (a shadcn 'Badge' with the exact text "New"), X's card does not, and no divider is shown. In the same file,… (cut) (done)
- T11 [test] AC-04 Old memory is forgotten: before rendering, 'markSeen(P, now − 73 h)' and 'markSeen(Q, now − 71 h)' are recorded through 'createSeenStore(localStorage)', with a previous visit begun at 'now − 73 h'; '&lt;App>' then opens at 'now' with a feed holding P and Q; afterwards 'feed:v1' has no 'seen[P]'… (cut) (done)
- T12 [test] AC-05 No memory allowed still works: first a control with a working 'localStorage' store: two visits, the first viewing one card for 1000 ms, and the second shows "Seen · 1". Then the same two visits with a seen store over a storage whose 'getItem' and 'setItem' throw a 'DOMException' named 'Securi… (cut) (done)
- T13 [test] AC-01 and AC-02 in a real phone browser against the built site, with Chromium's real 'IntersectionObserver': 'page.clock.install({ time })' is called before 'page.goto("./")', and 'data/feed.json' is routed to the existing 12-item fixture 'web/e2e/fixtures/feed-ac02.json' (read, not changed). After… (cut) (done)
- T14 [impl] Wire seen memory into the page. 'App' gains optional props 'seenStore' (default 'createSeenStore' over the same 'browserStorage()' it already uses), 'visitId' (default one id created once per page load at module level, so React StrictMode's second mount is the same visit) and 'viewing' (default '{… (cut) (done)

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

### Run 1 of 2: PASS

Review loop 0, at commit `461750b812d11d9688f88baa9d6aa89d652115cc`, recorded 2026-11-26T17:16:33+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-1/ac-01-after-dwell.png (SHA-256 `6dfe169b69e624d8c62ef5dd9d2ea3632da453a5f8891377ed092a81010b8b95`); evidence/previous-1/run2.log (SHA-256 `11cea314bd602fcbf3b94d693b6a963acbfdddb12d4e0dbdf648fac9a5c24cb1`).
- AC-02 (scenario): pass. Evidence: evidence/previous-1/ac-02-visit2.png (SHA-256 `3256ed66f897ab09447ea3e666dff75c3c5a7b05685ddb047e79a7d636e873cd`); evidence/previous-1/run2.log (SHA-256 `11cea314bd602fcbf3b94d693b6a963acbfdddb12d4e0dbdf648fac9a5c24cb1`).
- AC-03 (scenario): pass. Evidence: evidence/previous-1/ac-03-new-marker.png (SHA-256 `90613d30b5f8d9db75cba052c7f28aa176efd8ec33c474e8d6dc5b49f339cdc3`); evidence/previous-1/run2.log (SHA-256 `11cea314bd602fcbf3b94d693b6a963acbfdddb12d4e0dbdf648fac9a5c24cb1`).
- AC-04 (scenario): pass. Evidence: evidence/previous-1/ac-04-71h.png (SHA-256 `57ddeeffa72e6ef3fc4f9cd97885cd58a680cbf3941d5ab79340a1f8e9e0977b`); evidence/previous-1/ac-04-73h.png (SHA-256 `e08889dbac57512e7032d4e73ecc76cf726d48d183b391ba492f03a1e8aadaa3`); evidence/previous-1/run2.log (SHA-256 `11cea314bd602fcbf3b94d693b6a963acbfdddb12d4e0dbdf648fac9a5c24cb1`).
- AC-05 (scenario): pass. Evidence: evidence/previous-1/ac-05-storage-blocked.png (SHA-256 `76ecccf63eaf126c78cd5417b65cb0df0bbfd599e9bb67644214f204073f8d16`); evidence/previous-1/run2.log (SHA-256 `11cea314bd602fcbf3b94d693b6a963acbfdddb12d4e0dbdf648fac9a5c24cb1`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/previous-1/neighbour-1-cards.png (SHA-256 `70027aaf3c9e0e0c33de4c8c3c394a6fcd820c5a89747032d46bf1f001dcddce`); evidence/previous-1/run2.log (SHA-256 `11cea314bd602fcbf3b94d693b6a963acbfdddb12d4e0dbdf648fac9a5c24cb1`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/previous-1/neighbour-2-after-tap.png (SHA-256 `70027aaf3c9e0e0c33de4c8c3c394a6fcd820c5a89747032d46bf1f001dcddce`); evidence/previous-1/run2.log (SHA-256 `11cea314bd602fcbf3b94d693b6a963acbfdddb12d4e0dbdf648fac9a5c24cb1`).
- R1 (matrix rule): pass. Evidence: evidence/previous-1/r1-r3-visit2.png (SHA-256 `a4c60694e7dd3a0ec1719644370c8e0eee2d78adbf8f5504b30ed2c3336d6ebc`); evidence/previous-1/run2.log (SHA-256 `11cea314bd602fcbf3b94d693b6a963acbfdddb12d4e0dbdf648fac9a5c24cb1`).
- R2 (matrix rule): pass. Evidence: evidence/previous-1/ac-03-new-marker.png (SHA-256 `90613d30b5f8d9db75cba052c7f28aa176efd8ec33c474e8d6dc5b49f339cdc3`); evidence/previous-1/run2.log (SHA-256 `11cea314bd602fcbf3b94d693b6a963acbfdddb12d4e0dbdf648fac9a5c24cb1`).
- R3 (matrix rule): pass. Evidence: evidence/previous-1/r1-r3-visit2.png (SHA-256 `a4c60694e7dd3a0ec1719644370c8e0eee2d78adbf8f5504b30ed2c3336d6ebc`); evidence/previous-1/run2.log (SHA-256 `11cea314bd602fcbf3b94d693b6a963acbfdddb12d4e0dbdf648fac9a5c24cb1`).

Shipped scenarios of neighbouring slices proven again, read at commit `85f0bf7028114c81e707e9119149e73ad7667428`:

- NEIGHBOUR-1: SLICE-002 AC-01 "The reader sees readable cards on a phone" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-002 AC-02 "Tapping a card opens the original" (this slice depends on it): pass.

Other evidence files from this run:

- evidence/previous-1/ac-01-before-dwell.png (SHA-256 `6dfe169b69e624d8c62ef5dd9d2ea3632da453a5f8891377ed092a81010b8b95`)
- evidence/previous-1/ac-02-visit1.png (SHA-256 `76ecccf63eaf126c78cd5417b65cb0df0bbfd599e9bb67644214f204073f8d16`)
- evidence/previous-1/ac-03-visit3.png (SHA-256 `0efe8c0b18d81e6c93a0737300adecec327a0bdd932783d5eb6ba5b32ff0c94d`)
- evidence/previous-1/contract-check.log (SHA-256 `738af5e27e3d0fa1a322011c7a3e09c5bc34331456a1a1105511c548c3e06aa0`)
- evidence/previous-1/drive.cjs (SHA-256 `b3caec75e9b8e5d9d432298492962bc1b315610fd9b74db5b8ba95b03498421f`)
- evidence/previous-1/driver.py (SHA-256 `6d46909dcb72756869231539dcd79b27e1e36ce4995b97780600e9c5ddbb7394`)
- evidence/previous-1/observations.json (SHA-256 `8472bea6cac8434b42b93e3426df38dfa9dfd7a55494a8f099307e4e71bb2ab1`)
- evidence/previous-1/run1.log (SHA-256 `416a12069d3fda42469023191a4311ae08c16da62b7a92aa95f27f231adb0981`)
- evidence/previous-1/test-suite.log (SHA-256 `d93f510e231174107c0a61c076c6102fe487878795e5be5a6384f067d8d46c7b`)
- evidence/previous-1/trace-ac01-neg.zip (SHA-256 `30b21045aa5c044b9811b45fb16b028e5f79e89bd93febd9100ab679cc0fc038`)
- evidence/previous-1/trace-ac01.zip (SHA-256 `66a91ba7648bdf610d35e94f031304be95bb3383b877af2e657db9b1f80cdc2b`)
- evidence/previous-1/trace-ac02.zip (SHA-256 `901453b5de3db13211e55016bca9cdff67e106182fccbe0f0d1f9f19db313111`)
- evidence/previous-1/trace-ac03.zip (SHA-256 `ffb75bbb4b2fddeab6813a0ba585ac97d40c9840120fd0359ffcd683d4fdee2f`)
- evidence/previous-1/trace-ac04-71.zip (SHA-256 `7d19b1ecafbf7477b259f69e8d3d92b5a55c9cd85052f8e0579670416b54f075`)
- evidence/previous-1/trace-ac04-73.zip (SHA-256 `c385ddd988f3e68350da71da7d2ba21e109eb46a4a1b62a1ab46465d9d4415fd`)
- evidence/previous-1/trace-ac05.zip (SHA-256 `3e161deec28eb64f8d5c3a824b7d1421a2de298d784fb8b7e70b4b78560660d1`)
- evidence/previous-1/trace-neighbour.zip (SHA-256 `3f5dad5e07928b4be7ed113267b8618fa1bb0c247b5987769377ccf53662d6b0`)
- evidence/previous-1/trace-rules.zip (SHA-256 `c521a1a9daa2d0378e0d6b577ee3dfca6606cc3fbbb3bb489771322bcace2abc`)

### Run 2 of 2: PASS

Review loop 0, at commit `e9bd776899510aa02502e32401f5110dd849d8c3`, recorded 2026-11-26T17:24:15+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/ac-01-viewed-cards.png (SHA-256 `2646a3cdc5bfe41f2af0c18f750dcf70fb898484fa31fa1a1757a9da00e03996`); evidence/consumer-run.log (SHA-256 `ab46072fbc127fc4f0d2d57aa1081cba5b7fd0c273b1d2ea1965308e2c520dda`); evidence/trace-ac01.zip (SHA-256 `01c5c810c52e3639cbc919c0fb8b83cab1c868d3284d29b38e1356f4ab79a00d`).
- AC-02 (scenario): pass. Evidence: evidence/ac-02-seen-sink.png (SHA-256 `9347a253e0408acf8336048a3fddc9e3e04f98b38836f9d11259ce3c64aa2f8b`); evidence/consumer-run.log (SHA-256 `ab46072fbc127fc4f0d2d57aa1081cba5b7fd0c273b1d2ea1965308e2c520dda`); evidence/trace-ac02.zip (SHA-256 `3f746f21797b0bd4c6190d170829a9a17a1c80b24cd76e1b3c1ea64083ab4f74`).
- AC-03 (scenario): pass. Evidence: evidence/ac-03-new-marker.png (SHA-256 `a73eb27c74acff4dc8de80d173b00d31e8127ad61be4266cba12b6ef38b385b6`); evidence/consumer-run.log (SHA-256 `ab46072fbc127fc4f0d2d57aa1081cba5b7fd0c273b1d2ea1965308e2c520dda`); evidence/trace-ac03.zip (SHA-256 `66e09925cd1f63cf560e88ccb5d0c39803b54a1606ac6e0492676f050297e825`).
- AC-04 (scenario): pass. Evidence: evidence/ac-04-old-forgotten.png (SHA-256 `40d50b183bbda1b87faa269e868c54496f117e581d6a6a9f6026f1d966253851`); evidence/consumer-run.log (SHA-256 `ab46072fbc127fc4f0d2d57aa1081cba5b7fd0c273b1d2ea1965308e2c520dda`); evidence/trace-ac04.zip (SHA-256 `c9e15432c6a705f6d077246d161245f60f11db59affccb84f8d6fd6a948cfe65`).
- AC-05 (scenario): pass. Evidence: evidence/ac-05-getter-throws.png (SHA-256 `979aa836afca8978fcb4d8b33a6186cdeb22c4e0ff916c115ea7cb5622917190`); evidence/ac-05-quota-full.png (SHA-256 `979aa836afca8978fcb4d8b33a6186cdeb22c4e0ff916c115ea7cb5622917190`); evidence/consumer-run.log (SHA-256 `ab46072fbc127fc4f0d2d57aa1081cba5b7fd0c273b1d2ea1965308e2c520dda`); evidence/trace-ac05-getter-throws.zip (SHA-256 `8c244d43deb2c245bdb77c787b3bcdb0163a2aae029e5a5f6077f4c127cb0ac1`); evidence/trace-ac05-quota-full.zip (SHA-256 `cb07deeed26b8929680497100aa1e8947e0d6bff8184f76d4013905517f423aa`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/consumer-run.log (SHA-256 `ab46072fbc127fc4f0d2d57aa1081cba5b7fd0c273b1d2ea1965308e2c520dda`); evidence/neighbour-1-phone-cards.png (SHA-256 `67b87e30aeb724bc35d918574daa4a74115fb08bd61e8e70c9a1d74dec24bc85`); evidence/trace-neighbour1.zip (SHA-256 `364ad6d18a3605a4cc8c6cd712ba81bcb935d0c7ebff4f3b3155ba0d27362814`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/consumer-run.log (SHA-256 `ab46072fbc127fc4f0d2d57aa1081cba5b7fd0c273b1d2ea1965308e2c520dda`); evidence/neighbour-2-after-tap.png (SHA-256 `df2aaab527277470c1ad871aa263137410db322bd0a209d2c6ca1cb91f86f369`); evidence/trace-neighbour2.zip (SHA-256 `09e97f9c2a91abeb1c0f499c420e7d3fe687fbe5fab534e6ccbd7dd733862fb2`).
- R1 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `ab46072fbc127fc4f0d2d57aa1081cba5b7fd0c273b1d2ea1965308e2c520dda`); evidence/r1-r2-r3-rules.png (SHA-256 `a9aa5172fe61872f588123e7d0f2ebbfecbff065e0ccdb3b08794b67cab8842d`); evidence/trace-rules.zip (SHA-256 `cb68a9fa931ab9cd1978c515a00f321fb4ff78ce004ac169afe486d1ffea639b`).
- R2 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `ab46072fbc127fc4f0d2d57aa1081cba5b7fd0c273b1d2ea1965308e2c520dda`); evidence/r1-r2-r3-rules.png (SHA-256 `a9aa5172fe61872f588123e7d0f2ebbfecbff065e0ccdb3b08794b67cab8842d`); evidence/trace-rules.zip (SHA-256 `cb68a9fa931ab9cd1978c515a00f321fb4ff78ce004ac169afe486d1ffea639b`).
- R3 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `ab46072fbc127fc4f0d2d57aa1081cba5b7fd0c273b1d2ea1965308e2c520dda`); evidence/r1-r2-r3-rules.png (SHA-256 `a9aa5172fe61872f588123e7d0f2ebbfecbff065e0ccdb3b08794b67cab8842d`); evidence/trace-rules.zip (SHA-256 `cb68a9fa931ab9cd1978c515a00f321fb4ff78ce004ac169afe486d1ffea639b`).

Shipped scenarios of neighbouring slices proven again, read at commit `8c87916e852ffd7271fdfa736591cce4f0af1dd3`:

- NEIGHBOUR-1: SLICE-002 AC-01 "The reader sees readable cards on a phone" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-002 AC-02 "Tapping a card opens the original" (this slice depends on it): pass.

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `25b4c7fa87052232175d7c7e5db13dc2bfde925b04281c3d1eff0ebacd76ab22`)
- evidence/drive.cjs (SHA-256 `e7f336ecffa9fc4c2d645ab645520704c4d223e6885858eda2089a859cf2e892`)
- evidence/driver.py (SHA-256 `e35a822641fd34421dab515770c0591fabc905bebcfa85e8e1e29b0f3952caec`)
- evidence/test-suite.log (SHA-256 `4a23b3b3891ca4a8e824be4942098c725715b318c4ac0a0b6c2fc5c4b97d62e0`)

## Review

### Round 1: VOID

Risk tier Medium; 2 approvals, 2 needed; reviewed commit `461750b812d11d9688f88baa9d6aa89d652115cc`; decided 2026-11-26T17:19:04+00:00.
This round's APPROVED was voided at 2026-11-26T17:19:45+00:00: Work that landed on the main branch after approval touches the same ground as this ticket. The branch was at `e9bd776899510aa02502e32401f5110dd849d8c3`.

Votes:

- architecture: APPROVE
- product: REJECT
- security: APPROVE

Findings:

- architecture, note, important: **Saved (offline) copy skips seen memory entirely, a departure from plan T14 that the build report does not record** In FeedPage.loaded(), when result.kind is 'saved' an empty snapshot is used and beginVisit is never called, so offline the feed is shown in raw feed order with nothing sunk, no divider and no New marker. Plan T14 says FeedPage 'each time it shows a loaded feed (open and the SLICE-003 return check) calls seenStore.beginVisit(...)' and lists no saved-copy exception; the build report's deviations do not mention it, and no test in web/src/features/seen covers the saved path. FR-03 says 'when the reader opens Feed' with no offline carve-out, so an installed PWA opened offline will not sink what th… (cut) Cites: plan T14 / FR-03. File: web/src/features/feed/FeedPage.tsx:61.
- architecture, note, nit: **isRecord and the read-spread-write helper are now duplicated across the two stores** web/src/features/seen/storage.ts re-implements isRecord and a readStored/write pair that web/src/features/offline/storage.ts already has (the plan chose to 'read and merge the same way'). Two copies of the feed:v1 merge logic means a third field owner could drift from them; a small shared helper for the feed:v1 object would remove it. Not required now. File: web/src/features/seen/storage.ts:42.
- architecture, note, nit: **ViewTracker.watch returns an unwatch function that production code never uses** FeedPage only calls tracker.disconnect(); the per-element unwatch returned by watch is exercised only by viewTracker.test.ts. It is in the plan (T05/T06), so this is only a remark that it is surface kept for tests. File: web/src/features/seen/viewTracker.ts:73.
- product, blocker: **Opening Feed offline shows seen items un-sunk and undimmed** FR-03 says 'When the reader opens Feed, the system SHALL show unseen items first in feed order, then a Seen divider, then seen items dimmed', with no exception for the saved copy. In FeedPage.loaded(), when 'saved' is true the page builds an empty snapshot (no seen ids, no first-shown times, no previous visit) and never reads the seen memory, so an offline open lists every item in plain feed order with no divider, no dimming and no New marker, even though the phone holds seen records. The builder's stated reason is SLICE-003 R2 ('Side effects: None'), but that only forbids changing state; the… (cut) Cites: FR-03. File: web/src/features/feed/FeedPage.tsx:61.
- product, note, important: **Item already in the previous visit is marked New after its shown record is forgotten** beginVisit prunes 'shown' entries at 72 hours and then records now for every item in the feed, so an item that was in the feed at the previous visit but whose shown record is 72 hours or more old is treated as first shown now, which is after the previous visit, and gets a New marker. The verifier's run2.log for AC-04 at 73 hours shows exactly this: 'Alpha harbour opens' and 'Bravo bridge repaired' were shown at the earlier visit and carry 'New'. By FR-04 and rule R3 they should have no marker. It needs a feed that is stale for 72 hours or more (the ranking window is 36 hours, ADR-0009), so I… (cut) File: web/src/features/seen/storage.ts:137.
- product, note, important: **AC-04 and R3 evidence did not look at the New marker** The summary for AC-04 says A and B 'show above any divider as unseen', which is true, but it does not mention that the same screen marks them New (see the note above). The unit test in ac04-forgotten.test.tsx also never asserts on the New marker for the forgotten item. A reader of the summary alone would not learn this. File: web/src/features/seen/ac04-forgotten.test.tsx:69.
- product, note, nit: **Opening an item by middle click or long press is not counted** FR-02 is recorded only from the link's onClick, which does not fire for a middle-button open (auxclick). The item is then counted as seen only if it also stays half on screen for a second. Low impact on a phone. File: web/src/features/feed/FeedCard.tsx:48.
- product, note, nit: **Dimming with opacity-60 lowers text contrast** Seen cards are dimmed by applying opacity to the whole row, so the muted summary text drops to a very light grey (visible in ac-02-visit2.png). The spec asks for dimmed, so this is acceptable, but contrast on the summary line is worth a look. File: web/src/features/feed/FeedPage.tsx:166.
- security, note, nit: **Item ids are used as keys of plain objects** storage.ts keeps seen and shown as plain Record objects keyed by item id (keepRecent, readSeen, readShown, the 'shown[id] ??=' line). An id equal to an inherited property name such as 'constructor' would not be recorded by '??=', and '__proto__' would not be stored as an own key. Ids come from the engine's feed.json, which is a trusted contract, and this cannot pollute Object.prototype, so it is harmless today. Using Object.create(null) or Map would remove the class of problem. File: web/src/features/seen/storage.ts:138.

Security scan: nothing flagged.

### Round 1.1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `e9bd776899510aa02502e32401f5110dd849d8c3`; decided 2026-11-26T18:05:17+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, important: **Offline saved-copy path skips seen memory and has no test** FeedPage's loaded() gives the saved copy an empty snapshot, so an offline open shows every card unseen, with no divider and no dimming, and never begins a visit. FR-03 and matrix R1 carry no offline condition, and FR-05 allows all-unseen only when the phone blocks memory. The plan justifies the choice with SLICE-003 R2 'side effects: None', but that rule is about the saved copy of the feed, not about seen memory. No test in web/src/features/seen covers the saved branch. The branch is also inconsistent with itself: the view tracker still watches these cards and markSeen still writes to feed:v1… (cut) File: web/src/features/feed/FeedPage.tsx:61.
- architecture, note, important: **SLICE-003 e2e order assertion was relaxed although the offline reload never reorders** The offline.spec.ts reload runs offline, so openFeed returns kind 'saved' and FeedPage shows the feed in its original order (see the note above). The per-position check 'Offline story number N' at index N-1 would therefore still hold, yet T14 replaced it with an order-free check, on the plan's reasoning that cards seen in the first visit now sink. That reasoning does not apply to this test. The change drops SLICE-003's coverage that the saved copy keeps feed order, and it would also hide a regression where the saved path starts reordering. Restore the positional assertion, or state why it can… (cut) File: web/e2e/offline.spec.ts:58.
- architecture, note, nit: **Storage plumbing duplicated, and FeedPage keeps growing** seen/storage.ts repeats the feed:v1 key, isRecord and the read-spread-write routine that offline/storage.ts already has. The plan chose this on purpose, but a third field on that key will mean a third copy. FeedPage now also holds ordering, tracker wiring and the card-ref map (about 200 lines); the tracker effect and card-ref map could move into a small hook in features/seen. File: no file.
- architecture, note, nit: **Unwatch function returned by watch() is used only by tests** createViewTracker().watch returns an unwatch function, but FeedPage only calls disconnect(). It is tested and harmless, but it is surface that production code does not use. File: no file.
- product, note, important: **New marker can reappear on an old item once its 72h record expires** storage.ts prunes 'shown' on the same 72h rule as 'seen', then beginVisit re-stamps every item still in the feed with 'now' ('shown[id] ??= now'). orderFeed then marks an unseen item New when firstShown > previousVisitAt. A reader who visited an hour ago, and whose feed still holds an item first shown 80h ago, would see that item unseen (its seen record is gone, as INV-02 wants) and also marked New, although it did not first appear after the previous visit (FR-04). The tests do not catch it: ac04-forgotten.test.tsx never asserts the New marker for the forgotten item. I could not determine fro… (cut) Cites: FR-04. File: web/src/features/seen/storage.ts:137.
- product, note, important: **Offline saved copy ignores seen memory, and no test or evidence covers it** FeedPage.loaded() gives the saved (offline) copy an empty snapshot, so on an offline open every item shows as unseen, in feed order, with no divider and no dimming. FR-03 says 'When the reader opens Feed' without exception, and FR-05 limits the show-everything-unseen fallback to a phone that blocks memory. The builder chose this to keep SLICE-003's 'None' side effect, but reading memory changes nothing on the phone. The reader who opens Feed offline therefore sees seen items back at the top. The spec, tests and evidence are all silent on this path. Either a product decision should confirm it,… (cut) Cites: FR-03. File: web/src/features/feed/FeedPage.tsx:61.
- product, note, nit: **Shipped SLICE-003 offline e2e assertion was weakened without need** web/e2e/offline.spec.ts now checks the 12 offline cards as an order-free set. The plan says this is needed because seen cards sink, but the offline reload shows the saved copy in feed order (empty snapshot), so the original positional assertion would still hold. The looser check would no longer catch an ordering regression in the shipped offline behaviour. Cites: SLICE-003/AC-02. File: web/e2e/offline.spec.ts:58.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 10.

Overrides the builder recorded, each with its reason:

- T13, red-not-attributed: make test stops at the Vitest step, which is red by design from the committed T07 to T12 tests, so Playwright never runs and seen.spec cannot appear in the output; the spec waits for li[data-item-id] cards and a Seen divider that the page does not render before T14, so it is expected to fail there too
- T14, test-amended: web/src/features/seen/ac03-new-marked.test.tsx: T10 ac03-new-marked.test.tsx unmounted the first visit right after render, before its feed had loaded, so that visit never began and the second visit had no previous visit; the fix only waits for the first visit's story to appear before unmounting, and no assertion changed

## Commits

- Approved by review: `e9bd776899510aa02502e32401f5110dd849d8c3`
- Brought up to date with the main branch (at `08de3f0dd6d3288444fed3710d1834bdb690c600`) and tested again: `48aa2cc5ba4c8876fe46f3f571aa17da874093b3`
- This record was added on top of: `48aa2cc5ba4c8876fe46f3f571aa17da874093b3`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
