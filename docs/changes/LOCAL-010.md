# Change record: LOCAL-010

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-010
- Title: SLICE-010: Narrow the feed to one topic
- Slice: SLICE-010, revision 2
- Epic: EPIC-003
- Spec: specs/slices/SLICE-010-narrow-the-feed-to-one-topic.md
- Risk tier: Medium
- App type: web

## Why

> # Intent: Narrow the feed to one topic
>
> - **Ticket:** LOCAL-010 (local)
> - **Slice:** SLICE-010 at specs/slices/SLICE-010-narrow-the-feed-to-one-topic.md
> - **Mode:** Interactive (Product Studio, approved by a product manager)
> - **PRD:** PRD-01 (sha256 &lt;redacted>), lines 92-96
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** Sometimes the reader wants only one interest, like Steelers news.
> - **Who it is for:** Reader
> - **Success looks like:** The reader can narrow to one topic in one tap and it is remembered.
>
> ## Goal ancestry
>
> - **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
> - **Epic:** EPIC-003: It feels like an app, not a web page
> - **Ticket:** LOCAL-010: Narrow the feed to one topic
> - **Slice:** SLICE-010: Topic chips filter the feed and remember the choice.
>
> ## Constraints
>
> - None.
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Presentation-only filtering of data already on the page. (Product proposed Low; product-sourced work is reviewed at Medium or above.)
>
> ## Deferred work
>
> - Per-source filters and keyword mutes (SLICE-017)

## Effects on shipped behaviour

Shipped rules read at commit `85f0bf7028114c81e707e9119149e73ad7667428`.

- None: this slice changes no shipped behaviour.

## Plan

Tasks, in the plan's order:

- T01 [test] The topic store remembers one choice on the phone, under 'feed:v1': over jsdom's 'localStorage' (cleared before each test), 'createTopicStore(storage)': (a) with nothing stored, 'remembered(now)' returns 'null' ("All"); (b) 'remember("nfl", at)' then 'remembered(at + 1 h)' returns '"nfl"'; 'remembe… (cut) (done)
- T02 [impl] Implement the topic store: 'createTopicStore(storage: Storage | null): TopicStore' with 'remembered(now: Date): string | null' and 'remember(topicId: string | null, at: Date): void'. It reads, spreads and writes back the whole 'feed:v1' object the same way 'web/src/features/seen/storage.ts' does, c… (cut) (done)
- T03 [test] Chips, choice and narrowing as pure functions: (a) 'topicChips(feed)' returns one '{ id, label, count }' per topic that has at least one item, in the order of 'feed.topics', 'count' being the number of items with that topic; a topic in 'feed.topics' with no items has no chip (INV-01); an item whose… (cut) (done)
- T04 [impl] Implement 'topicChips', 'chooseTopic' and 'narrowFeed' as small pure functions with no storage or clock access — 'web/src/features/topics/chips.ts' (FR-01, FR-02, FR-03, FR-04, FR-05, INV-01) (done)
- T05 [test] The chip row as a component: '&lt;TopicChips chips={...} chosen={...} onChoose={fn} />' with chips NFL 5 and AI 3: (a) renders, in this order, a chip named exactly "All", then "NFL 5", then "AI 3" (label and count as one text, separated by one space); (b) INV-02: exactly one chip has 'aria-checked="tr… (cut) (done)
- T06 [impl] Implement 'TopicChips' on the vendored shadcn 'ToggleGroup'/'ToggleGroupItem' ('type="single"', 'variant="outline"', 'size="sm"', 'spacing={2}') inside a 'div' with 'overflow-x-auto' and a 'role="group"' labelled "Topics"; 'onValueChange' ignores the empty value so a chip can never be un-chosen, an… (cut) (done)
- T07 [test] Decision matrix R1 to R3, one table-driven test over all 4 cases of 'decision_matrix.cases' (R1-1, R1-2, R2-1, R3-1). Each case renders '&lt;App>' with an injected 'fetchFeedFile' serving a schema-valid feed, a fixed 'now', 'topicStore = createTopicStore(localStorage)' (cleared before each case), and… (cut) (done)
- T08 [test] AC-01 Tapping a chip narrows the feed: given a feed with 5 NFL items and 3 AI items (topics NFL and AI), the chip row reads "All", "NFL 5", "AI 3"; when "NFL 5" is clicked, exactly the 5 NFL cards show ('li[data-item-id]' count 5, in feed order) and the end message follows the last card. A second t… (cut) (done)
- T09 [test] AC-02 All restores everything: with the same 5 NFL + 3 AI feed, the reader clicks "NFL 5" (5 cards shown), then clicks "All"; all 8 cards show in feed order and "All" is the one chosen chip — 'web/src/features/topics/ac02-all-restores.test.tsx' (AC-02, FR-03) (done)
- T10 [test] AC-03 The choice is remembered: visit one renders '&lt;App>' and the reader clicks "AI 3", then unmounts; visit two renders '&lt;App>' again with the same 'topicStore' over the same 'localStorage' an hour later; before any click the "AI 3" chip is the one with 'aria-checked="true"' and only the 3 AI card… (cut) (done)
- T11 [test] AC-04 An empty remembered topic falls back to All: before rendering, 'remember("wheel-of-time", now − 1 h)' is recorded through 'createTopicStore(localStorage)'; '&lt;App>' opens with a feed whose 'topics' include Wheel of Time but whose items are all NFL or AI; no chip named with "Wheel of Time" show… (cut) (done)
- T12 [test] AC-01 and AC-03 in a real phone browser against the built site (iPhone 13 profile): 'data/feed.json' is routed to the existing 12-item fixture 'web/e2e/fixtures/feed-ac02.json' (read, not changed) and 'page.clock.install({ time })' is called before 'page.goto("./")'. The chip row shows "All" first… (cut) (done)
- T13 [impl] Wire topic chips into the page. 'App' gains an optional prop 'topicStore' (default 'createTopicStore' over the same 'browserStorage()' it already uses) and passes it to 'FeedPage'. 'FeedPage' keeps the chosen topic ('string | null') in state; each time it shows a loaded feed (open, the saved copy,… (cut) (done)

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

### Run 1 of 3: PASS

Review loop 0, at commit `14404e7b5df0fc15191463d251677c7a33081424`, recorded 2026-11-27T03:09:24+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-1/ac-01-nfl-only.png (SHA-256 `56430b293afdb4805331ab2fe2999a36bdcc42939e3c1c2043cb2626107d05a2`); evidence/previous-1/run1.log (SHA-256 `f50d3cbc196a09ea84388242217eda62127e44ff169e66d427ceeaf6dff701a3`).
- AC-02 (scenario): pass. Evidence: evidence/previous-1/ac-02-all.png (SHA-256 `3651bce7fb187ddbbf1199a1ac483c93c347990b77007ecb4caef85687199bfc`); evidence/previous-1/run1.log (SHA-256 `f50d3cbc196a09ea84388242217eda62127e44ff169e66d427ceeaf6dff701a3`).
- AC-03 (scenario): pass. Evidence: evidence/previous-1/ac-03-remembered-ai.png (SHA-256 `d6bc1c95bb1a6d882c6b6cd67339fd5c8cbfce4c28cb2ce9bd8dda79bd620c28`); evidence/previous-1/run1.log (SHA-256 `f50d3cbc196a09ea84388242217eda62127e44ff169e66d427ceeaf6dff701a3`).
- AC-04 (scenario): pass. Evidence: evidence/previous-1/ac-04-fallback-all.png (SHA-256 `3651bce7fb187ddbbf1199a1ac483c93c347990b77007ecb4caef85687199bfc`); evidence/previous-1/run1.log (SHA-256 `f50d3cbc196a09ea84388242217eda62127e44ff169e66d427ceeaf6dff701a3`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/previous-1/neighbour-1-seen.png (SHA-256 `c08156663149365389c81da2a0e790ef2c8d394807ecf0279027ebc20ba19f0f`); evidence/previous-1/run1.log (SHA-256 `f50d3cbc196a09ea84388242217eda62127e44ff169e66d427ceeaf6dff701a3`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/previous-1/neighbour-2-cards-390.png (SHA-256 `5f313b24e76d39d6343e69574e1f7cbc2e9df05f0bd6720b6eb180d7f7c41fe3`); evidence/previous-1/run1.log (SHA-256 `f50d3cbc196a09ea84388242217eda62127e44ff169e66d427ceeaf6dff701a3`).
- R1 (matrix rule): pass. Evidence: evidence/previous-1/run1.log (SHA-256 `f50d3cbc196a09ea84388242217eda62127e44ff169e66d427ceeaf6dff701a3`).
- R2 (matrix rule): pass. Evidence: evidence/previous-1/run1.log (SHA-256 `f50d3cbc196a09ea84388242217eda62127e44ff169e66d427ceeaf6dff701a3`).
- R3 (matrix rule): pass. Evidence: evidence/previous-1/run1.log (SHA-256 `f50d3cbc196a09ea84388242217eda62127e44ff169e66d427ceeaf6dff701a3`).

Shipped scenarios of neighbouring slices proven again, read at commit `0d4c55d920b22ad3857b158d4a307af04c833190`:

- NEIGHBOUR-1: SLICE-008 AC-01 "Viewing a card marks it seen" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-002 AC-01 "The reader sees readable cards on a phone" (this slice depends on it): pass.

Other evidence files from this run:

- evidence/previous-1/ac-01-before.png (SHA-256 `3651bce7fb187ddbbf1199a1ac483c93c347990b77007ecb4caef85687199bfc`)
- evidence/previous-1/browser.js (SHA-256 `5ec069d06c1eae8d1d7cfc6c9947e6243cbb79e285ba99e4b340e8ac9a1ced84`)
- evidence/previous-1/contract-check.log (SHA-256 `542c8c12fe08210be50e381d4db3b058a960d72af22d948e563ff9fde15cbf49`)
- evidence/previous-1/driver.py (SHA-256 `07d147444b8adbe8a367d5044ef05c09a31869ee604b68950d1033a6bec7b2e7`)
- evidence/previous-1/site/assets/main-kSRqNdqP.css (SHA-256 `c3d7ba9f912ae67f7d9181fbdeaeff5833a3a8bf70fc9434e493352144a22264`)
- evidence/previous-1/site/assets/main-nnySNLcQ.js (SHA-256 `429c95d66b74b33c738cdd6ff69e145504069e0a7d7d6fbad0dcabf2027f6d43`)
- evidence/previous-1/site/icons/icon-192.png (SHA-256 `0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38`)
- evidence/previous-1/site/icons/icon-512.png (SHA-256 `3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed`)
- evidence/previous-1/site/index.html (SHA-256 `4d2504686d1bf794da7732751bdbf176d779645d6d48cf42ee8aac495eef7b5c`)
- evidence/previous-1/site/manifest.webmanifest (SHA-256 `f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810`)
- evidence/previous-1/site/sw.js (SHA-256 `4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b`)
- evidence/previous-1/test-suite.log (SHA-256 `55d92931ea2aea1e1ab154da6028e9fa4050808bbd105aefc18ee11902b0fdb4`)
- evidence/previous-1/video-ac01-ac02/&lt;email> (SHA-256 `0f81ae3b937a592bceb7f702ea7c133246d03f3ececd0377ab737461d2083571`)
- evidence/previous-1/video-ac03/&lt;email> (SHA-256 `7fb36732c9761cf15c4f5736ec42b1ad21e320ba214967d271af9f5714f30108`)
- evidence/previous-1/video-ac03/&lt;email> (SHA-256 `6547eb6452ac02e213a11e3da5a9d346d79a3a89ad51bea766ba9e7ff72f0e9c`)
- evidence/previous-1/video-ac04/&lt;email> (SHA-256 `c17e5bfce859d9bc00cb64b2bee5f63accf0e27904c53c75681b4a6b46f34018`)
- evidence/previous-1/video-ac04/&lt;email> (SHA-256 `f8b6b26d58f0fd0ac9d08787fb686a846a1c863ef332eef0120b68f36726dab0`)
- evidence/previous-1/video-n1/&lt;email> (SHA-256 `70fee259aba9bf935efd6ca576751aa46064fb3d1b2b2628f6e2571186f38f0a`)
- evidence/previous-1/video-n2/&lt;email> (SHA-256 `28207fb6d723c36ac8492c45b8350c3315379425bccf240e691d3c650afcbefc`)

### Run 2 of 3: PASS

Review loop 1, at commit `8805b59bcebe5cb8d01d6e293f498f9cae674ead`, recorded 2026-11-30T03:03:59+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-2/ac-01-nfl-only.png (SHA-256 `65fd76e08f681af701b331dce8f70b9199246e1ba9993835d67f035e5fda0a7a`); evidence/previous-2/browser-run.log (SHA-256 `7afc85f38051baeeb38362c2459af52e0742a7b57867a7f0d3b8d568f6365097`).
- AC-02 (scenario): pass. Evidence: evidence/previous-2/ac-02-all.png (SHA-256 `7c8f9f796067fc5501d802c2e7b4f29d0d213287708689e7053815a02d58f1ac`); evidence/previous-2/browser-run.log (SHA-256 `7afc85f38051baeeb38362c2459af52e0742a7b57867a7f0d3b8d568f6365097`).
- AC-03 (scenario): pass. Evidence: evidence/previous-2/ac-03-remembered-ai.png (SHA-256 `c0765b1b970b575e3d5c0cb9bf1b8a6ef706da95ac6437a3bcd99996c0024c0c`); evidence/previous-2/browser-run.log (SHA-256 `7afc85f38051baeeb38362c2459af52e0742a7b57867a7f0d3b8d568f6365097`).
- AC-04 (scenario): pass. Evidence: evidence/previous-2/ac-04-r3-fallback-all.png (SHA-256 `7c8f9f796067fc5501d802c2e7b4f29d0d213287708689e7053815a02d58f1ac`); evidence/previous-2/browser-run.log (SHA-256 `7afc85f38051baeeb38362c2459af52e0742a7b57867a7f0d3b8d568f6365097`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/previous-2/browser-run.log (SHA-256 `7afc85f38051baeeb38362c2459af52e0742a7b57867a7f0d3b8d568f6365097`); evidence/previous-2/neighbour-1-viewed.png (SHA-256 `7c8f9f796067fc5501d802c2e7b4f29d0d213287708689e7053815a02d58f1ac`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/previous-2/browser-run.log (SHA-256 `7afc85f38051baeeb38362c2459af52e0742a7b57867a7f0d3b8d568f6365097`); evidence/previous-2/neighbour-2-cards.png (SHA-256 `ef25a7b5cd632f9e6a59b4235011122daab82918ff3b3716bd5c3203cdb888ca`).
- R1 (matrix rule): pass. Evidence: evidence/previous-2/ac-02-all.png (SHA-256 `7c8f9f796067fc5501d802c2e7b4f29d0d213287708689e7053815a02d58f1ac`); evidence/previous-2/browser-run.log (SHA-256 `7afc85f38051baeeb38362c2459af52e0742a7b57867a7f0d3b8d568f6365097`).
- R2 (matrix rule): pass. Evidence: evidence/previous-2/browser-run.log (SHA-256 `7afc85f38051baeeb38362c2459af52e0742a7b57867a7f0d3b8d568f6365097`); evidence/previous-2/r2-ai-only.png (SHA-256 `c0765b1b970b575e3d5c0cb9bf1b8a6ef706da95ac6437a3bcd99996c0024c0c`).
- R3 (matrix rule): pass. Evidence: evidence/previous-2/ac-04-r3-fallback-all.png (SHA-256 `7c8f9f796067fc5501d802c2e7b4f29d0d213287708689e7053815a02d58f1ac`); evidence/previous-2/browser-run.log (SHA-256 `7afc85f38051baeeb38362c2459af52e0742a7b57867a7f0d3b8d568f6365097`).

Shipped scenarios of neighbouring slices proven again, read at commit `54fb58493878d8caf800c87f42cec0a1f0db6e10`:

- NEIGHBOUR-1: SLICE-008 AC-01 "Viewing a card marks it seen" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-002 AC-01 "The reader sees readable cards on a phone" (this slice depends on it): pass.

Other evidence files from this run:

- evidence/previous-2/ac-01-before-all-chosen.png (SHA-256 `7c8f9f796067fc5501d802c2e7b4f29d0d213287708689e7053815a02d58f1ac`)
- evidence/previous-2/browser.cjs (SHA-256 `7999f8198b00d77debebf852b31749d19c626799e013ebc7f9a6eb64cd2aa2d1`)
- evidence/previous-2/contract-check.log (SHA-256 `b9c660f70b1cc6262bb4ff703e4892c90f3a7dbab526d5035f29f3c6b82aa338`)
- evidence/previous-2/driver.py (SHA-256 `bfe5b16489f40414359098f6e17b7ea3cfe09e79e9b5ecb06d63c9fdeb172beb`)
- evidence/previous-2/neighbour-1-after-reload.png (SHA-256 `9b8c601f03de39d343c74198915000aa8ef1cc474cd89b91f6531f61a5259e42`)
- evidence/previous-2/&lt;email> (SHA-256 `0e308a943617bf9d4a03e1300e92bb30756eb6118b132d64e80156420dc0b5b3`)
- evidence/previous-2/&lt;email> (SHA-256 `b51c8280e4548208ab5c7f92efe18627487447d8430536049f6108ac09b7a10d`)
- evidence/previous-2/&lt;email> (SHA-256 `ed3a6ac1b90ba45894970e9ef772b12a0d05ceb68cf195934318bed88f8b8c10`)
- evidence/previous-2/&lt;email> (SHA-256 `e04ce6abc8ed90333da9864ee3f0553245f97c8a1900e92ca85074e457fd5c70`)
- evidence/previous-2/&lt;email> (SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`)
- evidence/previous-2/&lt;email> (SHA-256 `13321c2668f0f4ac49c334a2ff0eab833c0b1b6b536b00e0858c42fead53d6c5`)
- evidence/previous-2/&lt;email> (SHA-256 `dac4344943d7d7b197f461149fe2848e40ca5dd5e978cb3823263ea0f041cc10`)
- evidence/previous-2/test-suite.log (SHA-256 `12c59e988465e5f0c16cdb54083b27eb60ea1b6cbecd53558535dae53e526fa3`)

### Run 3 of 3: PASS

Review loop 1, at commit `6674c72110dc30a6838d8684932b8bc7be9a31b0`, recorded 2026-11-30T14:41:00+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/ac-01-nfl-end.png (SHA-256 `4f3902d9ca0db8c51a6e899ddb7f8e13441b39177b981184e592437db1d1433e`); evidence/consumer-run.log (SHA-256 `89f601fac6374d217f8d61cd72643d209bff20b98c577a93e004642b30e0ec13`).
- AC-02 (scenario): pass. Evidence: evidence/ac-02-all.png (SHA-256 `bfdb2e6e32279bd322006485f29052192f1b8d5ff353a39879ce3bf96385fad3`); evidence/consumer-run.log (SHA-256 `89f601fac6374d217f8d61cd72643d209bff20b98c577a93e004642b30e0ec13`).
- AC-03 (scenario): pass. Evidence: evidence/ac-03-remembered-ai.png (SHA-256 `e9fbb78023a23fec6465ee7793f1757a64b7fce0a1d1c59759675bc80fa21f7f`); evidence/consumer-run.log (SHA-256 `89f601fac6374d217f8d61cd72643d209bff20b98c577a93e004642b30e0ec13`).
- AC-04 (scenario): pass. Evidence: evidence/ac-04-fallback-all.png (SHA-256 `62cc7645807392f0fc048625c09799a2860ddb8444b8ffac319faa8d72129e04`); evidence/consumer-run.log (SHA-256 `89f601fac6374d217f8d61cd72643d209bff20b98c577a93e004642b30e0ec13`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/neighbour-1-seen-after-reload.png (SHA-256 `4e1b3a9c907bc7bd7ccc73c7ff226e74e638db88e6725edcaa6e560f8f872df3`); evidence/scroll-seen-run.log (SHA-256 `5f26678a0348072abfe2571966115a9e2d5d2a4764e5dc8662d474367f155bca`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/consumer-run.log (SHA-256 `89f601fac6374d217f8d61cd72643d209bff20b98c577a93e004642b30e0ec13`); evidence/neighbour-2-cards.png (SHA-256 `c34c91022d4cfa38f43a7ea804dfb762c224bd423950aa101c0b99cca1d2b1d3`).
- R1 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `89f601fac6374d217f8d61cd72643d209bff20b98c577a93e004642b30e0ec13`); evidence/r1-all-remembered.png (SHA-256 `6fbd9d0cbb3f8417f2439aac5a8779fe482c98c41477d62ec1ec95ec9e5f15a8`).
- R2 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `89f601fac6374d217f8d61cd72643d209bff20b98c577a93e004642b30e0ec13`); evidence/r2-ai-only.png (SHA-256 `e9fbb78023a23fec6465ee7793f1757a64b7fce0a1d1c59759675bc80fa21f7f`).
- R3 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `89f601fac6374d217f8d61cd72643d209bff20b98c577a93e004642b30e0ec13`); evidence/r3-no-empty-chip.png (SHA-256 `62cc7645807392f0fc048625c09799a2860ddb8444b8ffac319faa8d72129e04`).

Shipped scenarios of neighbouring slices proven again, read at commit `6ec532374a151f6a7f1514788d5d9805d82525a6`:

- NEIGHBOUR-1: SLICE-008 AC-01 "Viewing a card marks it seen" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-002 AC-01 "The reader sees readable cards on a phone" (this slice depends on it): pass.

Other evidence files from this run:

- evidence/ac-01-before.png (SHA-256 `bfdb2e6e32279bd322006485f29052192f1b8d5ff353a39879ce3bf96385fad3`)
- evidence/ac-01-nfl-top.png (SHA-256 `78879edb9cb1e4ff7148ec4f5902e1d800ef25c1ef9aac6ec04eaa4e4715be3b`)
- evidence/contract-check.log (SHA-256 `df4827d3e1780ccaba6fcd8c0b03a15bef981293a0da2924dbb895bd7316a1fb`)
- evidence/drive.cjs (SHA-256 `21c27d6183cbfa984f7674573e65dc868d41432f4e2ba673ad19b07166dd4efc`)
- evidence/drive2.cjs (SHA-256 `d7ee30ce959220f8b0f332dc69b876b8aaccec21b60f4397e095e589155979c7`)
- evidence/drive3.cjs (SHA-256 `e24cb69f25d6524684fba8e8f7559c635bc01ae9efdea4e653d43619228421c6`)
- evidence/driver.py (SHA-256 `2b35d3f7a2c71d50200ba1a36d4b0c0af69ae33f59cb65b6c81cd32e692775b9`)
- evidence/driver2.py (SHA-256 `9a97780eed0b6655466ab2bdbe1fb8785dbefef129a306942bfe1be8c2a5f5db`)
- evidence/driver3.py (SHA-256 `b76a24b4eb21f68e8c26127bb9961d1a4aeb1f50ffe5f20bf294c5442c66e773`)
- evidence/flow-trace.zip (SHA-256 `bd286a0de653eaf53c23d8b4acec6cb39b6a4b7699544a4992dc1e264cb8fe64`)
- evidence/&lt;email> (SHA-256 `e10ee8ddeeccd2f440ed2cb9c4be3dd7a866116aabc498f402b4b999e4f8a5e5`)
- evidence/s009b-after-reload.png (SHA-256 `76f7060a69b3be85dcddd4c8c4a0968aaf4638605371ff203b12b57fee27e4c6`)
- evidence/s009b-before-reload.png (SHA-256 `30c44b9afb47965bd0bfa73c471146d34bdb05d58009d639425b29d4237d35e4`)
- evidence/s009c-deep-nodwell-after.png (SHA-256 `30c44b9afb47965bd0bfa73c471146d34bdb05d58009d639425b29d4237d35e4`)
- evidence/s009c-deep-nodwell-before.png (SHA-256 `30c44b9afb47965bd0bfa73c471146d34bdb05d58009d639425b29d4237d35e4`)
- evidence/s009c-deep-seen-after.png (SHA-256 `76f7060a69b3be85dcddd4c8c4a0968aaf4638605371ff203b12b57fee27e4c6`)
- evidence/s009c-deep-seen-before.png (SHA-256 `30c44b9afb47965bd0bfa73c471146d34bdb05d58009d639425b29d4237d35e4`)
- evidence/s009c-mid-nodwell-after.png (SHA-256 `a736084292e57896f58d2556d1bc1a3bba4370fdbd2ad89273aa42274eff7775`)
- evidence/s009c-mid-nodwell-before.png (SHA-256 `a736084292e57896f58d2556d1bc1a3bba4370fdbd2ad89273aa42274eff7775`)
- evidence/s009c-mid-seen-top-after.png (SHA-256 `ab70ecfb564eeb8c7c6143fc7a2fea1fcd1b0e7019ed516c7c9f57e8d5d8041f`)
- evidence/s009c-mid-seen-top-before.png (SHA-256 `a736084292e57896f58d2556d1bc1a3bba4370fdbd2ad89273aa42274eff7775`)
- evidence/scroll-restore-run.log (SHA-256 `3e4428fec87b3f2737e16220b64a2e7db275d72c66abf81b2fc3da963cc50716`)
- evidence/slice009-after-reload.png (SHA-256 `76f7060a69b3be85dcddd4c8c4a0968aaf4638605371ff203b12b57fee27e4c6`)
- evidence/slice009-before-reload.png (SHA-256 `30c44b9afb47965bd0bfa73c471146d34bdb05d58009d639425b29d4237d35e4`)
- evidence/test-suite.log (SHA-256 `fe66353877fa9531bc75a1cc224b16e1403166688be2419e5bdae4dafc5ce4a2`)

## Review

### Round 1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `14404e7b5df0fc15191463d251677c7a33081424`; decided 2026-11-27T03:29:35+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, nit: **narrowFeed runs twice per render** FeedPage computes narrowFeed(state.ordered, state.chosen) in the shown useMemo for the view tracker and again as 'narrowed' after the early returns. The second call could reuse the memoised value (shown is non-null once phase is loaded). Cheap at this size; only a tidiness point. File: web/src/features/feed/FeedPage.tsx:182.
- architecture, note, nit: **Third copy of the feed:v1 read helper** topics/storage.ts readStored/isRecord/isTime repeat the same helpers in seen/storage.ts and offline/storage.ts. The plan asked for the same pattern and the copies are small, so this is accepted; a shared feed:v1 accessor would be a sensible follow-up if a fourth feature stores state there. File: web/src/features/topics/storage.ts:22.
- product, note, important: **Opening a fresh feed renews the remembered choice, a behaviour the spec does not describe** FeedPage.tsx (open path, around line 91) calls topicStore.remember(next.chosen, now()) when a fresh feed opens on a remembered topic. This is not in FR-04 or the decision matrix; the plan justifies it as the way to keep 'remembered from the last visit' true under ADR-0003's 72-hour pruning, and flags it for reviewers. It does not break any spec requirement, and the behaviour is small and reasoned, so it is not a blocker. A product owner should know that a reader who opens Feed at least every 3 days keeps the choice indefinitely, while one away for 72 hours or more opens on All. No test or evi… (cut) File: web/src/features/feed/FeedPage.tsx:91.
- product, note, nit: **AC-01 screenshot is cropped before the end message** evidence/ac-01-nfl-only.png shows the chip row and four of the five NFL cards but not the fifth card or the end message. The 'end message visible' claim rests on the OBSERVED-OK line in run1.log, which is a real DOM check, and ac-03-remembered-ai.png does show the end message. Consider a full-page capture for AC-01. File: no file.
- product, note, nit: **"All" has no count, a reading of FR-01 the plan chose** FR-01 says each chip is 'labelled with its item count', but AC-01 and AC-02 name the chips "NFL 5" and "All", so the plan reads the count as applying to topic chips only. The behaviour matches the scenarios and the accepted default. Mentioned only so the product owner can confirm the reading. File: no file.

Security scan: nothing flagged.

### Round 2: VOID

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `8805b59bcebe5cb8d01d6e293f498f9cae674ead`; decided 2026-11-30T14:16:17+00:00.
This round's APPROVED was voided at 2026-11-30T14:36:54+00:00: The branch changed after it was approved. The branch was at `6674c72110dc30a6838d8684932b8bc7be9a31b0`.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, nit: **narrowFeed is computed twice per render** FeedPage computes narrowFeed(state.ordered, state.chosen) in the 'shown' useMemo and again as 'narrowed' after the early returns. Once the phase is loaded the second call could reuse 'shown'. Cheap at this size and already noted in round 1; tidiness only. File: web/src/features/feed/FeedPage.tsx:182.
- product, note, important: **Renewal of the remembered topic on a fresh open is still untested** Carried over from round 1 and not changed since: FeedPage.tsx line 91 calls topicStore.remember(next.chosen, now()) when a fresh feed opens on a remembered topic. This extends FR-04 beyond what the spec says, and no test or evidence run exercises that write (ac03-remembered.test.tsx only covers the 73-hour expiry; storage.test.ts covers renewal at the store level, not the page's call). If the line were deleted every test would still pass. Consider a page-level test that opens on a remembered topic and asserts the stored time moved to now. File: web/src/features/feed/FeedPage.tsx:91.
- product, note, nit: **One recording in the evidence folder is empty** evidence/&lt;email> is 0 bytes (its SHA-256 is that of an empty file). The scenarios are proven by browser-run.log and the screenshots, so nothing depends on it, but an empty recording listed as evidence is noise. File: evidence/summary.json.
- product, note, nit: **Several screenshots are byte-identical** ac-01-before-all-chosen.png, ac-02-all.png, ac-04-r3-fallback-all.png and neighbour-1-viewed.png share one SHA-256 because each shows the same All view of 8 cards. That is a true picture for those states, but the AC-04 screenshot alone cannot tell a fallback from a plain open; the claim rests on the browser-run.log line (stored wheel-of-time choice, wotChipCount 0, All checked). File: evidence/summary.json.

Security scan: nothing flagged.

### Round 2.1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `6674c72110dc30a6838d8684932b8bc7be9a31b0`; decided 2026-11-30T14:42:12+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, important: **The page-level renewal of the remembered topic on open has no test** FeedPage.tsx calls topicStore.remember(next.chosen, now()) when a fresh feed opens on a remembered topic. The plan relies on this to keep FR-04 true under ADR-0003's 72-hour pruning. Only the store-level renewal is tested (storage.test.ts, 'remembering the same topic again later renews the choice'). No AC test checks that opening the page rewrites the choice's time, and none checks that the saved-copy path does not. If the call is dropped or moved, a reader who opens Feed every 2 days would silently lose their topic on day 3 with no failing test. Suggest one test in ac03-remembered.test.tsx:… (cut) File: web/src/features/feed/FeedPage.tsx:113.
- architecture, note, nit: **narrowFeed is computed twice per render** FeedPage computes narrowFeed(state.ordered, state.chosen) in the 'shown' useMemo for the view tracker, and again as 'narrowed' after the early returns (line 244). Once the phase is 'loaded', 'narrowed' could reuse the memoised value. It is cheap at this size and only a tidiness point. File: web/src/features/feed/FeedPage.tsx:244.
- architecture, note, nit: **Third copy of the feed:v1 read helpers** readStored, isRecord and isTime in topics/storage.ts repeat the helpers in seen/storage.ts and offline/storage.ts. The plan asked for the same pattern, so this is accepted. A shared feed:v1 accessor would be a sensible follow-up before a fourth feature stores state under that key. File: web/src/features/topics/storage.ts:22.
- product, note, important: **Verifier's own consumer run records a SLICE-009 restore check as FAIL** evidence/consumer-run.log line 36 shows 'CHECK SLICE-009 FAIL' (top card AI story 4 before reload, AI story 9 after) and exits with code 2, while summary.json says PASS because the slice's own scenarios and neighbours all pass. The same pattern appears in scroll-seen-run.log case deep-seen (cards seen during the dwell sink below the divider on reload, so the anchor card and the top card differ). This is the shipped SLICE-009/SLICE-008 interaction on 'All', not something this ticket's diff introduces and not a SLICE-010 requirement, so it does not block here. A reader should know before mergin… (cut) File: evidence/consumer-run.log:36.
- product, note, nit: **No test or evidence for position restore combined with a narrowed topic** After the merge, a remembered scroll anchor whose item is outside the chosen topic makes findRow return undefined, so the page stays at the top (reasonable, and neither spec defines it). Nothing exercises that combination, so a later change could alter it unnoticed. Optional follow-up. File: web/src/features/feed/FeedPage.tsx:170.

Security scan: nothing flagged.

## Build

Revision 1 was the last build. Tests seen failing before their code was written: 9.

Overrides the builder recorded, each with its reason:

- T12, red-not-attributed: make test stops at the Vitest step, which is red because the T07 to T11 component tests (committed, awaiting T13) fail; the Playwright run that holds topics.spec.ts is never reached, so its output cannot name the file

## Commits

- Approved by review: `6674c72110dc30a6838d8684932b8bc7be9a31b0`
- Brought up to date with the main branch (at `6ec532374a151f6a7f1514788d5d9805d82525a6`) and tested again: `10bf364ae6b7662bf8173b38cc2efa396d1f2282`
- This record was added on top of: `10bf364ae6b7662bf8173b38cc2efa396d1f2282`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
