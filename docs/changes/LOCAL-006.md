# Change record: LOCAL-006

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-006
- Title: SLICE-006: Each new item gets a one-line reason to read it
- Slice: SLICE-006, revision 1
- Epic: EPIC-002
- Spec: specs/slices/SLICE-006-each-new-item-gets-a-one-line-reason.md
- Risk tier: Medium
- App type: library

## Why

> # Intent: Each new item gets a one-line reason to read it
>
> - **Ticket:** LOCAL-006 (local)
> - **Slice:** SLICE-006 at specs/slices/SLICE-006-each-new-item-gets-a-one-line-reason.md
> - **Mode:** Interactive (Product Studio, approved by a product manager)
> - **PRD:** PRD-01 (sha256 &lt;redacted>), lines 62-69
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** Fresh items are not the same as worthwhile items; the reader needs to know why to tap.
> - **Who it is for:** Reader
> - **Success looks like:** Each new item shows a one-line reason, and judging costs stay under the monthly budget.
>
> ## Goal ancestry
>
> - **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
> - **Epic:** EPIC-002: The best stuff rises to the top
> - **Ticket:** LOCAL-006: Each new item gets a one-line reason to read it
> - **Slice:** SLICE-006: Each new item is judged once and gets a one-line reason.
>
> ## Constraints
>
> - The whole product must cost under $5 a month (INV-02).
> - Paywalled publishers' text is limited to their teaser (INV-04).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** It spends a capped amount on an outside service but handles no payments, sign-in or personal data.
>
> ## Deferred work
>
> - Ordering the feed by quality and freshness (SLICE-007)
> - Thumbs up and down feedback that tunes judging (SLICE-018)

## Effects on shipped behaviour

Shipped rules read at commit `f95bb5d5d500119c2ad43e2686431656b22a110a`.

- None: this slice changes no shipped behaviour.

## Plan

Tasks, in the plan's order:

- T01 [test] The judging settings are read from the source list: a 'feeds.yaml' with 'ai: {model: claude-haiku-5-5, max_items_per_run: 150, max_items_per_day: 600}' gives 'config.ai.model', 'config.ai.max_items_per_run' and 'config.ai.max_items_per_day' with those values; other values (such as 2 and 3) are carr… (cut) (done)
- T02 [impl] Add a frozen 'AiSettings' model ('model: str = "claude-haiku-5-5"', 'max_items_per_run: int = 150', 'max_items_per_day: int = 600') to 'Config' as 'ai', read from an optional 'ai:' block of the raw source list; nothing else in loading changes — 'engine/src/feed_engine/config.py' (INV-02) (done)
- T03 [test] The state store: 'load_state(path)' returns an empty state (no items, a zero budget, no last refresh) when the file is missing, is not JSON, or does not match the schema; 'save_state(state, path)' creates parent folders, writes atomically and the file validates against 'contracts/data/engine-state.… (cut) (done)
- T04 [impl] The state store as plain dataclasses plus 'load_state', 'save_state' (reusing the atomic JSON writer 'write_feed' in 'build.py'), 'prune' and 'budget_for'; a missing or unusable file reads as empty — 'engine/src/feed_engine/state.py' (INV-01, INV-02) (done)
- T05 [test] Judging new items, with a stand-in 'Judge' that records each batch and answers from a table: 60 new items are sent as batches of 25, 25 and 10 with the reader's interests text on every call (FR-01); items already in state are never sent (INV-01); a paywalled item's payload is exactly '{id, title, t… (cut) (done)
- T06 [test] The Claude judge's request, with a stand-in client object whose 'messages.parse' records its keyword arguments and returns a canned response: it calls 'messages.parse' with 'model' from 'config.ai.model', 'output_format=ScoreBatch', 'output_config={"effort": "low"}', no 'tools', a 'system' block ho… (cut) (done)
- T07 [impl] Scoring: Pydantic 'ScoreItem'/'ScoreBatch' output models; a 'Judge' protocol ('judge(batch, interests) -> JudgeAnswer(scores, input_tokens, output_tokens)') raising 'JudgeUnavailable' or 'JudgeDeclined'; 'ClaudeJudge' over an injected 'anthropic.Anthropic' client as T06 describes; 'make_judge(api_k… (cut) (done)
- T08 [test] Decision matrix R1 to R4, one table-driven test over all 8 cases of 'decision_matrix.cases' (R1-1, R1-2, R1-3, R1-4, R2-1, R2-2, R3-1, R4-1), each calling 'run_refresh(config, fetcher, now, judging=...)' on one new or already-judged item. "Already judged: Yes" puts the item in state with score 70 a… (cut) (done)
- T09 [test] AC-01 A new item is judged and shows its reason: a new item "Steelers sign a new kicker" and a stand-in that scores it 82 with the reason "Roster move you care about"; after a refresh its feed item's 'why' is "Roster move you care about" and state holds score 82 for it — 'engine/tests/test_slice006… (cut) (done)
- T10 [test] AC-02 A judged item is never judged again: two refreshes over the same state file; the stand-in receives the item once, and the second refresh's feed item keeps the stored reason — 'engine/tests/test_slice006_scenarios.py' (AC-02, INV-01) (done)
- T11 [test] AC-03 No key means AI off, not a broken feed: through 'main(["refresh", ...])' in a 'tmp_path' workspace holding 'feeds.yaml', 'interests.md' and sample feeds, with 'ANTHROPIC_API_KEY' unset; exit code 0, 'feed.json' is written with every item's 'summary' equal to its teaser, no 'why', and 'status.… (cut) (done)
- T12 [test] AC-04 The daily limit stops judging: a per-day limit of 600 with 600 already scored today; a refresh finds 20 new items; the stand-in is never called, no item has a 'why', and 'status.ai' is "off" — 'engine/tests/test_slice006_scenarios.py' (AC-04, INV-02, FR-03) (done)
- T13 [test] AC-05 Paywalled items are judged from the teaser only: a paywalled source's item with the teaser "A short teaser."; the stand-in receives for it exactly '{"id": &lt;id>, "title": &lt;title>, "teaser": "A short teaser."}' and no other field — 'engine/tests/test_slice006_scenarios.py' (AC-05, INV-04) (done)
- T14 [test] AC-06 Usage is recorded every refresh: a refresh judges 25 items with a stand-in reporting 12 000 input and 3 000 output tokens; 'last_refresh' has 'items_judged' 25, those token &lt;redacted> and 'est_usd' equal to 12 000 × 0.10 / 1e6 + 3 000 × 0.50 / 1e6; the day's budget adds the same amounts to wh… (cut) (done)
- T15 [test] AC-07 A bad result for one item does not stop the others: the stand-in returns results for 2 of 3 items; 2 feed items carry reasons and the third has no 'why' and its teaser as 'summary'; 'status.ai' stays "on" — 'engine/tests/test_slice006_scenarios.py' (AC-07, FR-05) (done)
- T16 [test] AC-08 Checks never use the real service: an autouse fixture in 'conftest.py' removes 'ANTHROPIC_API_KEY' from the environment, replaces 'anthropic.Anthropic' with a stand-in client class (deterministic answers: quality 50, reason "Stand-in reason"; it records each instance) and makes 'httpx.Client.… (cut) (done)
- T17 [impl] Wire judging into the refresh: 'run_refresh(config, fetcher, now, judging: Judging | None = None)' (a 'Judging' holds the judge or None, the interests text and the state) judges the selected items with 'judge_items' before building, and with no 'judging' treats every new item as unjudged for want o… (cut) (done)
- T18 [test] The card shows the reason: rendering '&lt;App>' with an injected 'fetchFeedFile' and fixed 'now', a non-paywalled item with 'why' "Roster move you care about" shows that text on its card as plain text (AC-01); a 'why' holding '&lt;b>bold&lt;/b>' is shown as those characters, never as markup (INV-03 with SLI… (cut) (done)
- T19 [impl] Show the reason on the card: 'FeedItem' gains 'why?: string | null' and 'isItem' accepts a string, null or missing 'why'; 'FeedCard' renders a non-empty 'why' of a non-paywalled item as React text in a muted line between the title and the summary — 'web/src/features/feed/feed.ts', 'web/src/features… (cut) (done)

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

Review loop 0, at commit `ea5cc9f6053531f7f209349acc70131c6654728b`, recorded 2026-11-25T15:09:25+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `254642676e6c8501ede5e3ead1a7ec872bf60ba8b383c5813bd8219d4ce455f7`).
- AC-02 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `254642676e6c8501ede5e3ead1a7ec872bf60ba8b383c5813bd8219d4ce455f7`).
- AC-03 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `254642676e6c8501ede5e3ead1a7ec872bf60ba8b383c5813bd8219d4ce455f7`).
- AC-04 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `254642676e6c8501ede5e3ead1a7ec872bf60ba8b383c5813bd8219d4ce455f7`).
- AC-05 (scenario): pass. Evidence: evidence/previous-1/api-surface.txt (SHA-256 `9d4a577231a0e83164ae67c57c3d6bbdc49c176edd61c533217f657cb544f6b8`); evidence/previous-1/consumer-run.log (SHA-256 `254642676e6c8501ede5e3ead1a7ec872bf60ba8b383c5813bd8219d4ce455f7`).
- AC-06 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `254642676e6c8501ede5e3ead1a7ec872bf60ba8b383c5813bd8219d4ce455f7`).
- AC-07 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `254642676e6c8501ede5e3ead1a7ec872bf60ba8b383c5813bd8219d4ce455f7`).
- AC-08 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `254642676e6c8501ede5e3ead1a7ec872bf60ba8b383c5813bd8219d4ce455f7`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `254642676e6c8501ede5e3ead1a7ec872bf60ba8b383c5813bd8219d4ce455f7`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `254642676e6c8501ede5e3ead1a7ec872bf60ba8b383c5813bd8219d4ce455f7`).
- R1 (matrix rule): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `254642676e6c8501ede5e3ead1a7ec872bf60ba8b383c5813bd8219d4ce455f7`).
- R2 (matrix rule): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `254642676e6c8501ede5e3ead1a7ec872bf60ba8b383c5813bd8219d4ce455f7`).
- R3 (matrix rule): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `254642676e6c8501ede5e3ead1a7ec872bf60ba8b383c5813bd8219d4ce455f7`).
- R4 (matrix rule): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `254642676e6c8501ede5e3ead1a7ec872bf60ba8b383c5813bd8219d4ce455f7`).

Shipped scenarios of neighbouring slices proven again, read at commit `90f8da2d9a91c2c784a88f4313b9c5f75bac4ad2`:

- NEIGHBOUR-1: SLICE-001 AC-01 "Recent items from two sources become one newest-first feed" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-001 AC-02 "A broken source does not stop the feed" (this slice depends on it): pass.

Other evidence files from this run:

- evidence/previous-1/contract-check.log (SHA-256 `f2ae759379cfbe086948a02b815978a37f13f58f68457f752bb62c5667015cc9`)
- evidence/previous-1/driver.py (SHA-256 `55edd26b09249a50e197dd04a51870e4931aea5f0130bd90dbd67fbc0d3fe315`)
- evidence/previous-1/scratch/NEIGHBOUR-1/feed.json (SHA-256 `c2851569a205ec11def236c9b2ff83ff21b32e568069f6328d1b6a0937d55649`)
- evidence/previous-1/scratch/NEIGHBOUR-1/feeds.yaml (SHA-256 `db44505821a577b47765894e2cabeb07331c5862aab0b6089f1cab5fda54e90f`)
- evidence/previous-1/scratch/NEIGHBOUR-1/feeds/broken-feed.xml (SHA-256 `2b66ea442283d06e7c35135de67ba49586a9ad6781cb5e8b9b43f5eeb146a158`)
- evidence/previous-1/scratch/NEIGHBOUR-1/feeds/example-blog.xml (SHA-256 `6824d75982bd01291f5e2fb1d0e1ab10041bf6464dbeab3fa87de5c0d8862fa4`)
- evidence/previous-1/scratch/NEIGHBOUR-1/feeds/example-sports.xml (SHA-256 `287cb814b9df4b0246094665892b4f723d050b2261e51d95ea45ec952d02da39`)
- evidence/previous-1/scratch/NEIGHBOUR-1/state/items.json (SHA-256 `97f4a1581b62f0eb7e2e5eed767e293f70fc1ba932ab1e950dac56bc23ce542b`)
- evidence/previous-1/scratch/NEIGHBOUR-2/feed.json (SHA-256 `5d871f875bbbd40c930757c814a77cb1939debf0855fb833475b0f7da2bfd002`)
- evidence/previous-1/scratch/NEIGHBOUR-2/feeds.yaml (SHA-256 `bd28b1009289a2228c477f5798d5702bd52fdcfa6f31b9db0453bdb1e1f0d1d8`)
- evidence/previous-1/scratch/NEIGHBOUR-2/feeds/broken-feed.xml (SHA-256 `2b66ea442283d06e7c35135de67ba49586a9ad6781cb5e8b9b43f5eeb146a158`)
- evidence/previous-1/scratch/NEIGHBOUR-2/feeds/example-blog.xml (SHA-256 `6824d75982bd01291f5e2fb1d0e1ab10041bf6464dbeab3fa87de5c0d8862fa4`)
- evidence/previous-1/scratch/NEIGHBOUR-2/feeds/example-sports.xml (SHA-256 `287cb814b9df4b0246094665892b4f723d050b2261e51d95ea45ec952d02da39`)
- evidence/previous-1/scratch/NEIGHBOUR-2/state/items.json (SHA-256 `97f4a1581b62f0eb7e2e5eed767e293f70fc1ba932ab1e950dac56bc23ce542b`)
- evidence/previous-1/scratch/ac01/feeds.yaml (SHA-256 `12a3d0f091be84c037048ce908be2b2fd11aa01731a16e56d589d7f1fe151d2e`)
- evidence/previous-1/scratch/ac01/feeds/src-one.xml (SHA-256 `cc1723bd83dc0df0429775285c52f02dc39928dec95d980ab9547f3bf5cecd82`)
- evidence/previous-1/scratch/ac01/interests.md (SHA-256 `8dc440dbf98c99f6c3d2509aaa581b845deeb50a09c225d0dd2701ea9853a874`)
- evidence/previous-1/scratch/ac02/feeds.yaml (SHA-256 `12a3d0f091be84c037048ce908be2b2fd11aa01731a16e56d589d7f1fe151d2e`)
- evidence/previous-1/scratch/ac02/feeds/src-one.xml (SHA-256 `9a260fbbf9b0d5ddc72e3d735a0e825c3e0eb91edddb73f9eecc09c87845c6fe`)
- evidence/previous-1/scratch/ac02/interests.md (SHA-256 `8dc440dbf98c99f6c3d2509aaa581b845deeb50a09c225d0dd2701ea9853a874`)
- evidence/previous-1/scratch/ac03/feed.json (SHA-256 `c5779e42e308cf18aaef152234194bbc980677aec2b3cc81afd50d72008e051f`)
- evidence/previous-1/scratch/ac03/feeds.yaml (SHA-256 `12a3d0f091be84c037048ce908be2b2fd11aa01731a16e56d589d7f1fe151d2e`)
- evidence/previous-1/scratch/ac03/feeds/src-one.xml (SHA-256 `ff69640dafc9646da9199e858c44fe44a29130709f22f1f2293d79fd4bd535f9`)
- evidence/previous-1/scratch/ac03/interests.md (SHA-256 `8dc440dbf98c99f6c3d2509aaa581b845deeb50a09c225d0dd2701ea9853a874`)
- evidence/previous-1/scratch/ac03/state/items.json (SHA-256 `97f4a1581b62f0eb7e2e5eed767e293f70fc1ba932ab1e950dac56bc23ce542b`)
- evidence/previous-1/scratch/ac04/feeds.yaml (SHA-256 `12a3d0f091be84c037048ce908be2b2fd11aa01731a16e56d589d7f1fe151d2e`)
- evidence/previous-1/scratch/ac04/feeds/src-one.xml (SHA-256 `9a60e5816d85a6cbbdc0b401390ba7bfe1866017478ec6cfe1073fb9682d9e23`)
- evidence/previous-1/scratch/ac04/interests.md (SHA-256 `8dc440dbf98c99f6c3d2509aaa581b845deeb50a09c225d0dd2701ea9853a874`)
- evidence/previous-1/scratch/ac05/feeds.yaml (SHA-256 `07c0d29cc6b52f48d3fcf5ca93a808135da58b8d86d5f3a89841af5411df4b8f`)
- evidence/previous-1/scratch/ac05/feeds/src-one.xml (SHA-256 `ed647e2bb8ce23634d2b315ac52203eb16ffceaa6503a53974977f1844f9d7dc`)
- evidence/previous-1/scratch/ac05/interests.md (SHA-256 `8dc440dbf98c99f6c3d2509aaa581b845deeb50a09c225d0dd2701ea9853a874`)
- evidence/previous-1/scratch/ac06/feeds.yaml (SHA-256 `12a3d0f091be84c037048ce908be2b2fd11aa01731a16e56d589d7f1fe151d2e`)
- evidence/previous-1/scratch/ac06/feeds/src-one.xml (SHA-256 `1a44b896542a47bd7e7da2e16441b664832d2a52b2cdad075dd3ca0c0441e2bc`)
- evidence/previous-1/scratch/ac06/interests.md (SHA-256 `8dc440dbf98c99f6c3d2509aaa581b845deeb50a09c225d0dd2701ea9853a874`)
- evidence/previous-1/scratch/ac07/feeds.yaml (SHA-256 `12a3d0f091be84c037048ce908be2b2fd11aa01731a16e56d589d7f1fe151d2e`)
- evidence/previous-1/scratch/ac07/feeds/src-one.xml (SHA-256 `92d64f38aa7f7114885d8d0c9fb854b26a90eb1eadeb5f99e8933eabbe919aae`)
- evidence/previous-1/scratch/ac07/interests.md (SHA-256 `8dc440dbf98c99f6c3d2509aaa581b845deeb50a09c225d0dd2701ea9853a874`)
- evidence/previous-1/scratch/ac08/feed.json (SHA-256 `211d4c85eec76d11892563699525cb113de12ebd046138ae9a02a5020027b211`)
- evidence/previous-1/scratch/ac08/feeds.yaml (SHA-256 `12a3d0f091be84c037048ce908be2b2fd11aa01731a16e56d589d7f1fe151d2e`)
- evidence/previous-1/scratch/ac08/feeds/src-one.xml (SHA-256 `535082a2205fbb6ba8ac8384286f3598d8c94b215d189c9d96f824ac93ff4a05`)
- evidence/previous-1/scratch/ac08/interests.md (SHA-256 `8dc440dbf98c99f6c3d2509aaa581b845deeb50a09c225d0dd2701ea9853a874`)
- evidence/previous-1/scratch/ac08/state/items.json (SHA-256 `b5a293a5c99248707a3c0c1d8532323167305aa46f8a417fef4c0625a7700771`)
- evidence/previous-1/scratch/m-R1-1/feeds.yaml (SHA-256 `12a3d0f091be84c037048ce908be2b2fd11aa01731a16e56d589d7f1fe151d2e`)
- evidence/previous-1/scratch/m-R1-1/feeds/src-one.xml (SHA-256 `171b5e3a5eee3a5ae57994ee430ddf29f23e082808a44fa5fd853a850ad83f0d`)
- evidence/previous-1/scratch/m-R1-1/interests.md (SHA-256 `8dc440dbf98c99f6c3d2509aaa581b845deeb50a09c225d0dd2701ea9853a874`)
- evidence/previous-1/scratch/m-R1-2/feeds.yaml (SHA-256 `12a3d0f091be84c037048ce908be2b2fd11aa01731a16e56d589d7f1fe151d2e`)
- evidence/previous-1/scratch/m-R1-2/feeds/src-one.xml (SHA-256 `171b5e3a5eee3a5ae57994ee430ddf29f23e082808a44fa5fd853a850ad83f0d`)
- evidence/previous-1/scratch/m-R1-2/interests.md (SHA-256 `8dc440dbf98c99f6c3d2509aaa581b845deeb50a09c225d0dd2701ea9853a874`)
- evidence/previous-1/scratch/m-R1-3/feeds.yaml (SHA-256 `12a3d0f091be84c037048ce908be2b2fd11aa01731a16e56d589d7f1fe151d2e`)
- evidence/previous-1/scratch/m-R1-3/feeds/src-one.xml (SHA-256 `171b5e3a5eee3a5ae57994ee430ddf29f23e082808a44fa5fd853a850ad83f0d`)
- evidence/previous-1/scratch/m-R1-3/interests.md (SHA-256 `8dc440dbf98c99f6c3d2509aaa581b845deeb50a09c225d0dd2701ea9853a874`)
- evidence/previous-1/scratch/m-R1-4/feeds.yaml (SHA-256 `12a3d0f091be84c037048ce908be2b2fd11aa01731a16e56d589d7f1fe151d2e`)
- evidence/previous-1/scratch/m-R1-4/feeds/src-one.xml (SHA-256 `171b5e3a5eee3a5ae57994ee430ddf29f23e082808a44fa5fd853a850ad83f0d`)
- evidence/previous-1/scratch/m-R1-4/interests.md (SHA-256 `8dc440dbf98c99f6c3d2509aaa581b845deeb50a09c225d0dd2701ea9853a874`)
- evidence/previous-1/scratch/m-R2-1/feeds.yaml (SHA-256 `12a3d0f091be84c037048ce908be2b2fd11aa01731a16e56d589d7f1fe151d2e`)
- evidence/previous-1/scratch/m-R2-1/feeds/src-one.xml (SHA-256 `171b5e3a5eee3a5ae57994ee430ddf29f23e082808a44fa5fd853a850ad83f0d`)
- evidence/previous-1/scratch/m-R2-1/interests.md (SHA-256 `8dc440dbf98c99f6c3d2509aaa581b845deeb50a09c225d0dd2701ea9853a874`)
- evidence/previous-1/scratch/m-R2-2/feeds.yaml (SHA-256 `12a3d0f091be84c037048ce908be2b2fd11aa01731a16e56d589d7f1fe151d2e`)
- evidence/previous-1/scratch/m-R2-2/feeds/src-one.xml (SHA-256 `171b5e3a5eee3a5ae57994ee430ddf29f23e082808a44fa5fd853a850ad83f0d`)
- evidence/previous-1/scratch/m-R2-2/interests.md (SHA-256 `8dc440dbf98c99f6c3d2509aaa581b845deeb50a09c225d0dd2701ea9853a874`)
- evidence/previous-1/scratch/m-R3-1/feeds.yaml (SHA-256 `12a3d0f091be84c037048ce908be2b2fd11aa01731a16e56d589d7f1fe151d2e`)
- evidence/previous-1/scratch/m-R3-1/feeds/src-one.xml (SHA-256 `171b5e3a5eee3a5ae57994ee430ddf29f23e082808a44fa5fd853a850ad83f0d`)
- evidence/previous-1/scratch/m-R3-1/interests.md (SHA-256 `8dc440dbf98c99f6c3d2509aaa581b845deeb50a09c225d0dd2701ea9853a874`)
- evidence/previous-1/scratch/m-R4-1/feeds.yaml (SHA-256 `12a3d0f091be84c037048ce908be2b2fd11aa01731a16e56d589d7f1fe151d2e`)
- evidence/previous-1/scratch/m-R4-1/feeds/src-one.xml (SHA-256 `171b5e3a5eee3a5ae57994ee430ddf29f23e082808a44fa5fd853a850ad83f0d`)
- evidence/previous-1/scratch/m-R4-1/interests.md (SHA-256 `8dc440dbf98c99f6c3d2509aaa581b845deeb50a09c225d0dd2701ea9853a874`)
- evidence/previous-1/surface.py (SHA-256 `89627d9b3ef1893d334c3850df98322c3b8df93251b406c8a9e7f4c56d20db06`)
- evidence/previous-1/test-suite.log (SHA-256 `560b29847fa65b1222a8552b540f8b68404c9640f623292106fa7325772599d9`)

### Run 2 of 2: PASS

Review loop 0, at commit `d8d4ab8aae73144c8599d5d6d909231e4d2ba574`, recorded 2026-11-26T17:15:13+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `89ccf09f8e2da483a0fd08a6e53e6b8bcb1ee19e84e0b441b9610e7061c405ab`).
- AC-02 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `89ccf09f8e2da483a0fd08a6e53e6b8bcb1ee19e84e0b441b9610e7061c405ab`).
- AC-03 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `89ccf09f8e2da483a0fd08a6e53e6b8bcb1ee19e84e0b441b9610e7061c405ab`).
- AC-04 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `89ccf09f8e2da483a0fd08a6e53e6b8bcb1ee19e84e0b441b9610e7061c405ab`).
- AC-05 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `89ccf09f8e2da483a0fd08a6e53e6b8bcb1ee19e84e0b441b9610e7061c405ab`).
- AC-06 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `89ccf09f8e2da483a0fd08a6e53e6b8bcb1ee19e84e0b441b9610e7061c405ab`).
- AC-07 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `89ccf09f8e2da483a0fd08a6e53e6b8bcb1ee19e84e0b441b9610e7061c405ab`).
- AC-08 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `89ccf09f8e2da483a0fd08a6e53e6b8bcb1ee19e84e0b441b9610e7061c405ab`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/consumer-run.log (SHA-256 `89ccf09f8e2da483a0fd08a6e53e6b8bcb1ee19e84e0b441b9610e7061c405ab`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/consumer-run.log (SHA-256 `89ccf09f8e2da483a0fd08a6e53e6b8bcb1ee19e84e0b441b9610e7061c405ab`).
- R1 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `89ccf09f8e2da483a0fd08a6e53e6b8bcb1ee19e84e0b441b9610e7061c405ab`).
- R2 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `89ccf09f8e2da483a0fd08a6e53e6b8bcb1ee19e84e0b441b9610e7061c405ab`).
- R3 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `89ccf09f8e2da483a0fd08a6e53e6b8bcb1ee19e84e0b441b9610e7061c405ab`).
- R4 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `89ccf09f8e2da483a0fd08a6e53e6b8bcb1ee19e84e0b441b9610e7061c405ab`).

Shipped scenarios of neighbouring slices proven again, read at commit `85f0bf7028114c81e707e9119149e73ad7667428`:

- NEIGHBOUR-1: SLICE-001 AC-01 "Recent items from two sources become one newest-first feed" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-005 AC-01 "The same link from two sources appears once" (a recently shipped slice of the same epic): pass.

Other evidence files from this run:

- evidence/api-surface.txt (SHA-256 `a362bcd6915ff0928c9ff192e6b500957eabff9bb2f0f81fe2f95763a10579ec`)
- evidence/contract-check.log (SHA-256 `e9dd17212ec630609cbc372a2ec44cb3b2e34f92de66397af5e9803440ea843a`)
- evidence/driver.py (SHA-256 `fc28f2e5761540bc42477922e6c57c9de3d944598f098d42042ef60af3d8dad4`)
- evidence/surface.py (SHA-256 `8c689cff663a7cca1c816ff3371894e9e57fc0d045cc1c1cbd5c20b8f7895b99`)
- evidence/test-suite.log (SHA-256 `8ad0da016f0d96e1cfad58f52bf2ca48a48789c97790adde7efc76179b25a650`)

## Review

### Round 1: VOID

Risk tier Medium; 2 approvals, 2 needed; reviewed commit `ea5cc9f6053531f7f209349acc70131c6654728b`; decided 2026-11-26T16:57:47+00:00.
This round's APPROVED was voided at 2026-11-26T17:12:23+00:00: The branch changed after it was approved. The branch was at `d8d4ab8aae73144c8599d5d6d909231e4d2ba574`.

Votes:

- architecture: APPROVE
- product: REJECT
- security: APPROVE

Findings:

- architecture, note, important: **An existing CLI test now writes state into the source tree** cli._refresh saves state beside --config, so the SLICE-001 scenario that runs main(['refresh', '--config', 'engine/tests/fixtures/sources.yaml', ...]) now creates engine/tests/fixtures/state/items.json inside the checkout. The builder recorded this as a files-outside-plan deviation and hid the folder with a .gitignore entry (reason is sound: the file must not be committed). It is still a test with a side effect in the repository that leaves state behind between runs, and the build report says engine/tests/test_cli.py passes in the whole suite but not on its own; I could not determine whether… (cut) File: .gitignore:42.
- architecture, note, nit: **Unreachable no-judge branch in _ask** judge_items sets to_send to an empty list when judge is None, so the loop body never runs without a judge and the 'if judge is None: raise JudgeUnavailable' in _ask can never execute; it exists only to narrow the type for mypy. Passing a non-optional Judge into the loop (for example by returning early or narrowing in judge_items) would drop the dead branch. File: engine/src/feed_engine/score.py:164.
- architecture, note, nit: **state.py depends on the feed builder for its atomic writer** state.save_state reuses write_feed from build.py (as the plan says), so the state store imports the feed-building module only for a generic atomic JSON write, and the 140 limit now appears in three places (score.MAX_REASON_CHARS, state.Reason, the schemas). Moving the writer to a small shared module would keep the dependency direction clean; not needed for this slice. File: engine/src/feed_engine/state.py:17.
- architecture, note, nit: **72-hour prune is shorter than the longest allowed window** ADR-0003 fixes the prune at 72 hours and the default window is 36, so INV-01 holds today. If a source list sets a window_hours above 72 (a later ticket allows up to 168), an item still published could be pruned from state and sent for judging again. Worth remembering when that setting is widened; nothing to change here. File: engine/src/feed_engine/state.py:20.
- product, blocker: **The note "AI off" required by FR-03 is never published or shown** FR-03 says that when the key is missing, the service fails or declines, or a limit is reached, the system SHALL publish the feed with teasers as summaries "and the note \"AI off\""; R2, R3, AC-03 and AC-04 all expect the status to say "AI off". The built code only sets the enum status.ai to "off" (build.py line 45). The string "AI off" appears in no code path: feed.schema.json already has status.ai_note for this purpose, but nothing sets it, and the new matrix test asserts the opposite (test_slice006_decision_matrix.py: assert "ai_note" not in feed["status"]). The web StatusLine.tsx never rea… (cut) Cites: FR-03. File: engine/src/feed_engine/build.py:45.
- product, note, important: **A paywalled item is judged and gets a reason that no card ever shows** FeedCard.tsx hides 'why' when item.paywalled, and a test asserts it (slice006-why.test.tsx, 'a paywalled card with a reason shows only its teaser'). The plan states this follows SLICE-002 INV-04 and asks reviewers to flag it. FR-02 says the reason is shown on its card and the intent says each new item shows a one-line reason, so paywalled items cost judging budget (INV-02) for a reason the reader never sees. The spec's effects section says None, so the conflict with shipped behaviour was not recorded as a decision by the product manager. I could not decide which rule wins; the product manager… (cut) File: web/src/features/feed/FeedCard.tsx:26.
- product, note, important: **Judging that was paid for can be forgotten, so items are sent again** In cli._refresh a failed feed write returns before save_state runs, and a failed state write is only a stderr warning. In both cases the items judged in this refresh are not remembered, so the next refresh sends them again, which INV-01 forbids and which spends the per-day budget twice. The plan accepts this for a state file that cannot be written, and the 'failed call is not recorded' decision is reasoned, but neither case has a test showing the effect is bounded. Consider saving state before the feed write, or recording this limit in the spec. File: engine/src/feed_engine/cli.py:83.
- product, note, nit: **The card showing the reason is proved only by the test suite log** AC-01 says the card shows the reason. The verifier's consumer-run.log shows the reason in feed.json but not on a rendered card; that part rests on slice006-why.test.tsx passing in test-suite.log. The tests do assert the exact text, so this is acceptable for a library app type. File: evidence/consumer-run.log.
- product, note, nit: **FR-05 says unjudged 'for this refresh' but the item is never retried** An item with no usable result is stored with null score and reason and is never sent again (INV-01), so it stays unjudged for its whole 72 hours rather than for this refresh only. The plan states this reading; a reader of FR-05 could expect a retry on the next refresh. File: engine/src/feed_engine/score.py:222.
- security, note, important, security, medium impact: **A batch the engine cannot use is retried every refresh and its tokens are never counted** In ClaudeJudge.judge a response with no parsed output (for example stop_reason max_tokens, or a ValidationError from parse) raises JudgeUnavailable and discards response.usage. In judge_items the JudgeUnavailable branch does 'continue' before tokens are added and before the items are stored, so budget.items_scored, budget.input_tokens, est_usd and last_refresh all stay at zero for a call that may have been billed. The same items are new again on the next refresh and are sent again, every 30 minutes. If a batch keeps failing this way, INV-01 is broken in practice and the per-day cap (INV-02, A… (cut) Cites: ADR-0007. File: engine/src/feed_engine/score.py:208.
- security, note, important, security, low impact: **No explicit timeout or retry limit on the judging client** make_judge builds 'anthropic.Anthropic(api_key=&lt;redacted> with the SDK defaults, which allow a long per-request timeout and automatic retries. A hung service can hold one batch for a very long time, and a refresh may send up to six batches, which can outlast the 30 minute schedule. The spec and ADR-0007 say a failing service must switch the run to AI off instead of failing the refresh; the checklist asks that timeouts are covered. Setting a modest 'timeout' and 'max_retries' on the client would bound this. Not tested, since the stand-in replaces the constructor. Cites: FR-03. File: engine/src/feed_engine/score.py:120.
- security, note, important, security, low impact: **A failed state write lets the same items be judged again and resets the day's count** In cli._refresh the feed is written first, then save_state; if save_state raises OSError the CLI prints one line to stderr and still exits 0, and if the feed write fails the CLI returns before the state is saved at all. In both cases the judging cost has been spent but the judged items and the day's budget are not remembered, so the next refresh judges them again (INV-01) and the per-day count starts from the old value (INV-02). load_state also reads a corrupt or invalid state file as empty, which has the same effect once (the module docstring says as much). Consider saving the state before t… (cut) Cites: INV-01. File: engine/src/feed_engine/cli.py.
- security, note, important, security, low impact: **The model's reason is whitespace-collapsed but not converted to plain text in the engine** _usable runs the reason through one_line only. ADR-0006 asks the engine to convert model and feed text to plain text, and the judging contract describes 'why' as plain text. A reason such as '&lt;b>x&lt;/b>' or one containing an HTML entity or a link is stored and published as written. The web card renders it as text (the INV-03 web test proves markup is shown as characters), so this is not exploitable today, but any later consumer that does not escape would be. Running the reason through to_plain_text (capped at 140) before the length check would make the engine enforce what the rubric only reques… (cut) Cites: ADR-0006. File: engine/src/feed_engine/score.py:153.
- security, note, nit: **The reason a batch failed is thrown away** JudgeUnavailable carries a one-line message (and the declined case another), but judge_items catches both without logging or recording it. The feed correctly shows AI off, yet an operator looking at a scheduled run cannot tell a missing key from an API error or a refusal. Printing the message to stderr once per failed batch would help diagnosis; make sure the message never includes the key. File: engine/src/feed_engine/score.py:210.

Security scan: nothing flagged.

### Round 1.1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `d8d4ab8aae73144c8599d5d6d909231e4d2ba574`; decided 2026-11-26T17:17:26+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, important: **CLI contract does not describe the refresh command's new inputs and outputs** 'refresh' now reads ANTHROPIC_API_KEY, reads &lt;folder of --config>/interests.md, and reads and writes &lt;folder of --config>/state/items.json, with a stderr warning when the state file cannot be written. contracts/cli/feed-engine-refresh.schema.json describes none of this: its x-arguments say only that settings are read from --config, and its x-exit-codes say 0 means the feed file was written. The plan deliberately left this contract unchanged (nothing is removed or re-meant, so it is not a blocker), but the new behavior is only documented in the engine-state schema description and in code. A si… (cut) File: contracts/cli/feed-engine-refresh.schema.json:1.
- architecture, note, important: **load_state accepts a state file with a timezone-less judged_at, and prune then raises** The state schema requires 'judged_at' to be a date-time with an offset, but the pydantic loader in state.py (plain 'datetime', not an aware type) accepts a naive value such as "2026-11-25T10:00:00". 'prune' then compares it with the aware 'now' ('item.judged_at >= oldest') and raises TypeError, which '_refresh' does not catch, so a hand-edited or corrupted data-branch file would crash the refresh instead of reading as empty as the plan and ADR-0003 intend. The engine itself always writes aware timestamps, so this needs a manual edit to trigger. Using pydantic's AwareDatetime for judged_at and… (cut) File: engine/src/feed_engine/state.py:33.
- architecture, note, nit: **Dead 'judge is None' branch in _ask** judge_items sends nothing when the judge is None ('to_send = new[:room] if judge is not None else []'), so the loop never reaches '_ask' with a None judge and the 'raise JudgeUnavailable("There is no judge")' line cannot run. It exists only to narrow the type for mypy; passing a non-optional Judge to '_ask', or narrowing in judge_items, would remove it. File: engine/src/feed_engine/score.py:164.
- architecture, note, nit: **The 140-character limit is defined twice** score.py has MAX_REASON_CHARS = 140 and state.py has 'Reason = Annotated[str, Field(min_length=1, max_length=140)]'. They must stay equal (the engine-state and judging schemas also say 140); one of the modules could import the other's constant. File: engine/src/feed_engine/state.py:24.
- architecture, note, nit: **state.py depends on the feed builder for the atomic writer** save_state reuses 'write_feed' from build.py, as the plan says, so the state store imports the feed-building module just to write JSON. A neutral home for the atomic JSON writer would keep state independent of build. Optional. File: engine/src/feed_engine/state.py:17.
- architecture, note, nit: **JudgingOutcome usage fields are only read by tests** Production code reads only 'reasons' and 'ai_on' from JudgingOutcome; items_judged, input_tokens, output_tokens and est_usd duplicate what is stored in state.last_refresh and are used only by tests. Small, and the plan names them, so keep or trim as preferred. File: engine/src/feed_engine/score.py:124.
- product, note, important: **"AI off" is published only as the machine value status.ai = "off"; the words never reach the reader** FR-03, R2, R3, AC-03 and AC-04 say the feed carries the note "AI off" / the status says "AI off". The change sets only status.ai to "off" (build.py) and deliberately leaves ai_note unset; no code, test assertion or evidence line contains the string "AI off", and the web app renders nothing for status.ai (no match in web/src). The verifier accepted status.ai "off" as 'the contract form'. I did not make this a blocker because the spec lists no effects on shipped behaviour, SLICE-002 FR-05 fixes the status-line wording, and the shipped SLICE-001 matrix test (engine/tests/test_decision_matrix.py:… (cut) Cites: FR-03. File: engine/src/feed_engine/build.py:52.
- product, note, important: **Paywalled cards never show their reason, though paywalled items are judged and paid for** FR-02 says the system shows the reason on the item's card, and AC-05 and INV-04 have paywalled items judged from the teaser. FeedCard.tsx hides 'why' when item.paywalled, to keep SLICE-002 INV-04 (a paywalled card shows no more than the teaser). The plan states this openly, and the spec's 'Effects on shipped behaviour: None' means the conflict was never raised with the product manager. Judging spend on paywalled items therefore produces nothing the reader sees, and the intent (know why to tap) is not met for them. Not a builder defect; it needs a PM decision on whether a model-written reason… (cut) Cites: FR-02. File: web/src/features/feed/FeedCard.tsx:28.
- product, note, important: **An unusable or declined result is never retried, and the next refresh reports AI on while the item has no reason** FR-05 says an item with no usable result is unjudged 'for this refresh'; FR-03 says each unjudged item gets AI off. judge_items records such items (and items of a declined batch) in state with null score and why, so they are treated as judged forever (INV-01 reading, set out in the plan). On the following refresh they have no reason but count as already judged, so status.ai is "on" and nothing is retried. That is consistent with INV-01 as the plan reads it, but the reader gets permanently reason-less cards under an 'on' status. Worth the PM knowing before merge; no test or scenario covers the… (cut) Cites: FR-05. File: engine/src/feed_engine/score.py:195.
- product, note, nit: **The card showing the reason is proven only by the Vitest log, not by the verifier's evidence** AC-01 says the card shows the reason. The verifier's consumer-run.log checks feed.json's why and explicitly says card rendering was not exercised; the card is covered by web/src/features/feed/slice006-why.test.tsx (6 tests, passing in test-suite.log). Likewise NEIGHBOUR-2 shows also_covered_by data but not the rendered '+1 sources' text. Acceptable for a library-type slice, but the evidence alone would not change if FeedCard stopped rendering why. File: evidence/consumer-run.log.
- product, note, nit: **R2 matrix cases check the stored state but no case asserts the daily budget is left unchanged when the limit is reached** The matrix test asserts last_refresh.items_judged is 0 for R2/R3 but not that budget.items_scored stays at its limit; consumer-run.log does show 'budget unchanged at 600' for AC-04, so the behaviour is evidenced, only the unit test is looser. File: engine/tests/test_slice006_decision_matrix.py:106.
- security, note, important: **Failed or declined calls are not counted against the cost caps, and the client has no explicit timeout** In judge_items, a batch whose call raises JudgeUnavailable is skipped with 'continue': its items are not recorded, 'budget.items_scored' is not raised, and any tokens the service billed are lost. The same applies to a declined batch (JudgeDeclined carries no usage) and to the 'parsed_output is None' branch of ClaudeJudge.judge (for example a max_tokens stop), which discards 'response.usage'. So a persistently failing batch is sent again on every 30-minute refresh, up to ai.max_items_per_run each time, without ever reaching ai.max_items_per_day, and FR-04's recorded usage and cost under-report… (cut) Cites: INV-02. File: engine/src/feed_engine/score.py:208.
- security, note, important: **A state file that cannot be read or saved silently resets the memory of judged items and the daily budget** load_state returns an empty state for a missing, unreadable, invalid or wrong-version file, which also resets the daily budget to zero, and cli._refresh prints a warning but still exits 0 when save_state fails. Either way the next refresh judges the same items again and the per-day limit starts from zero, which defeats INV-01 and INV-02 for that day. This is documented in the state module's docstring as accepted, and it is bounded by the per-refresh limit, so it is a note. A refresh that cannot save its state should arguably exit non-zero so the scheduled run is visibly failing, and the day's… (cut) Cites: INV-01. File: engine/src/feed_engine/cli.py:84.
- security, note, nit: **Model reason is whitespace-collapsed but not converted to plain text in the engine** _usable runs the reason through one_line only, so markup such as &lt;b>x&lt;/b> is stored and published as typed. The card renders it as text (the web test asserts this), so it is inert, but ADR-0006 and the judging schema say the engine publishes plain text. Passing the reason through to_plain_text before the length check would make the engine hold the line too. File: engine/src/feed_engine/score.py:157.
- security, note, nit: **The reason a call failed is dropped without being logged** judge_items catches JudgeUnavailable and discards its one-line message, so a run whose key is invalid or whose service is down shows only status.ai off, with nothing in the log saying why. FR-03 allows publishing AI off, but an operator has no way to tell a missing key from an outage. Printing the one-line reason to stderr (never the key) would help. File: engine/src/feed_engine/score.py:208.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 14.

Overrides the builder recorded, each with its reason:

- T19, files-outside-plan: .gitignore: .gitignore: the engine now saves state/items.json beside the source list, so the existing SLICE-001 scenario run on engine/tests/fixtures/sources.yaml leaves engine/tests/fixtures/state/items.json behind; it is a generated test artifact that must not be committed

## Commits

- Approved by review: `d8d4ab8aae73144c8599d5d6d909231e4d2ba574`
- Brought up to date with the main branch (at `ba842c643489fa3170988f9daafd3a28bf863252`) and tested again: `b2d09f832769c9bd573c80a9c2d05dbbb8085ecf`
- This record was added on top of: `b2d09f832769c9bd573c80a9c2d05dbbb8085ecf`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
