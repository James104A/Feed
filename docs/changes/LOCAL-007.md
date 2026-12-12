# Change record: LOCAL-007

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-007
- Title: SLICE-007: The feed reshuffles by what is good and fresh
- Slice: SLICE-007, revision 2
- Epic: EPIC-002
- Spec: specs/slices/SLICE-007-the-feed-reshuffles-by-what-is-good-and.md
- Risk tier: Medium
- App type: cli

## Why

> # Intent: The feed reshuffles by what is good and fresh
>
> - **Ticket:** LOCAL-007 (local)
> - **Slice:** SLICE-007 at specs/slices/SLICE-007-the-feed-reshuffles-by-what-is-good-and.md
> - **Mode:** Interactive (Product Studio, approved by a product manager)
> - **PRD:** PRD-01 (sha256 &lt;redacted>), lines 70-76
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** A purely newest-first feed buries the best things and surfaces filler.
> - **Who it is for:** Reader
> - **Success looks like:** The best fresh items lead the feed, and the order changes as news ages.
>
> ## Goal ancestry
>
> - **Goal:** Each visit leads with something new and ends naturally within a few minutes.
> - **Epic:** EPIC-002: The best stuff rises to the top
> - **Ticket:** LOCAL-007: The feed reshuffles by what is good and fresh
> - **Slice:** SLICE-007: The feed is ordered by quality and freshness.
>
> ## Constraints
>
> - Boosts are capped so popularity alone cannot dominate (INV-01).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Ordinary product behavior.
>
> ## Deferred work
>
> - Putting unseen items first on the reader's phone (SLICE-008)
> - Season-aware and game-day ranking (SLICE-019)

## Effects on shipped behaviour

Shipped rules read at commit `08de3f0dd6d3288444fed3710d1834bdb690c600`.

- SLICE-001/FR-02: replaced, by FR-06 in this slice. Note: "The reader decided ranked order replaces newest first, as the epics planned ("freshness order until AI ranking lands")."
- SLICE-001/INV-01: kept, proven again by AC-07. Note: "The feed still holds at most 60 items."
- SLICE-002/FR-01: kept, proven again by AC-01. Note: "Cards still follow the feed file's order, which is now rank order."

## Plan

Tasks, in the plan's order:

- T01 [test] The source list gives the quality floor ('settings.quality_floor', 35 when absent, 50 when set), each source's small adjustment ('prior: 0.1', 0.0 when absent) and each source's kind ('kind: hn', '"feed"' when absent); an existing source list without these keys still loads unchanged — 'engine/tests… (cut) (done)
- T02 [impl] Read the three keys: '_Settings.quality_floor: int = 35' and 'Config.quality_floor: int = 35'; '_RawSource.prior: float = 0.0'; 'Source.prior: float = 0.0' and 'Source.kind: str = "feed"' (taken from the raw 'kind' when set) — 'engine/src/feed_engine/config.py' (FR-08) (done)
- T03 [test] Unit tests of the pure ranking module, all with an injected 'now': 'freshness' is '1/(1 + age_h/8)^1.4' (age 0 → 1.0; 8 h → 2^-1.4) and a future time counts as age 0; 'rank_items' with judging on gives 'hot = (score/100) × freshness × (1 + engagement_boost + coverage_boost)' (FR-01); a score of 34… (cut) (done)
- T04 [test] AC-04 Boosts are capped: an item with points a billion times its kind's median, covered by 10 sources, has an engagement boost of exactly 0.5 and a coverage boost of exactly 0.3, and its rank is quality × freshness × 1.8 — 'engine/tests/test_slice007_scenarios.py' (AC-04, INV-01) (done)
- T05 [test] AC-05 Same inputs, same order: 20 items with mixed scores, ages, engagement and coverage, ranked twice at the same 'now' (the second time from a reversed list), give identical orders and identical rank values — 'engine/tests/test_slice007_scenarios.py' (AC-05, INV-02) (done)
- T06 [test] AC-10 Engagement is compared within one kind of source: a Hacker News item with 300 points, another with 30 (both 'kind: hn') and a blog item with no engagement, all scored 70 and posted 1 hour ago; the 300-point item's engagement boost is larger than the 30-point item's and the blog item's is 0 —… (cut) (done)
- T07 [impl] Add the pure ranking module: 'freshness', 'coverage_boost', 'engagement_boosts' (per kind) and 'rank_items(items, *, now, scores, priors, kinds, quality_floor, max_items) -> list[Ranked]', where 'scores' is None in "AI off" mode and otherwise maps an item id to its usable score, and 'Ranked' holds… (cut) (done)
- T08 [test] One table-driven test of the decision matrix through 'run_refresh' with a stand-in judge (ADR-0004), parameterized over all 8 cases of rules R1 to R4 (R1-1, R2-1, R3-1, R3-2, R3-3, R3-4, R4-1, R4-2). Each case puts one item under test, posted 1 hour ago, next to a reference item scored 60 posted 2… (cut) (done)
- T09 [test] AC-01 Fresh good items lead: through 'run_refresh' with a stand-in judge, A scored 80 posted 1 hour ago and B scored 80 posted 8 hours ago, one source, no engagement; A comes before B and each 'rank_score' is 0.8 × its freshness — 'engine/tests/test_slice007_scenarios.py' (AC-01, FR-01, FR-04) (done)
- T10 [test] AC-02 Quality beats a small freshness gap: A scored 90 posted 3 hours ago comes before B scored 40 posted 2 hours ago — 'engine/tests/test_slice007_scenarios.py' (AC-02, FR-01) (done)
- T11 [test] AC-03 Below-floor items are left out: with a floor of 35, an item scored 20 is not in the feed and 'item_count' does not count it, while an item scored 80 is — 'engine/tests/test_slice007_scenarios.py' (AC-03, FR-02) (done)
- T12 [test] AC-06 AI off still orders by freshness: state holds a score of 20 for an item from an earlier refresh and the refresh has no judge; the item is in the feed with 'rank_score' 0.5 × freshness, ordered among other items by freshness and boosts, and the feed reports 'ai: off' — 'engine/tests/test_slice… (cut) (done)
- T13 [test] AC-07 The bottom keeps the best 60, not the newest 60: 75 eligible items where the 10 newest (posted 10 to 55 minutes ago) are scored 36 and the other 65 (posted 1 to 7 hours ago) are scored 90, judged by a stand-in in one refresh; the feed holds exactly 60 items, non-increasing in 'rank_score', no… (cut) (done)
- T14 [test] AC-08 An unscored item is ranked like AI off: judging is on, the stand-in gives A no result and B a score of 20, both posted 1 hour ago; A is in the feed with 'rank_score' 0.5 × freshness(1 h) and B is not — 'engine/tests/test_slice007_scenarios.py' (AC-08, FR-07) (done)
- T15 [test] AC-09 Source adjustments default to 0: through 'feed-engine refresh' in sample-feeds mode with no API key (AI off), a written 'feeds.yaml' gives source "Example Blog" 'prior: 0.1' and source "Example Daily" none, each with one item posted 1 hour ago, with source ids chosen so that the tie-break alo… (cut) (done)
- T16 [impl] Rank on every refresh: 'select_items' takes 'max_items: int | None' and no longer cuts when it is None; 'run_refresh' selects every eligible item (newest first, so the judging limits keep favouring new items), judges them, collects each item's usable score from 'judging.state' (None for every item… (cut) (done)
- T17 [docs] Document the optional per-source 'prior: N' (a small adjustment, 0 when absent) and 'kind: &lt;name>' (engagement is compared only within one kind) keys in the comment block at the top of the source list — 'feeds.yaml' (FR-08, FR-09) (done)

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

Review loop 0, at commit `f5713aeeed579f3f1a64c09ca03ecf48e1163b9f`, recorded 2026-11-27T03:32:09+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `f039f52e2e35ccc9d30851e9076769de68ada13cca90900a724f944291c44de0`); evidence/exit-codes.json (SHA-256 `041c799e07b378ea5650a4a00745e1abcf4953778972bccbe89629ad17e24487`).
- AC-02 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `f039f52e2e35ccc9d30851e9076769de68ada13cca90900a724f944291c44de0`); evidence/exit-codes.json (SHA-256 `041c799e07b378ea5650a4a00745e1abcf4953778972bccbe89629ad17e24487`).
- AC-03 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `f039f52e2e35ccc9d30851e9076769de68ada13cca90900a724f944291c44de0`); evidence/exit-codes.json (SHA-256 `041c799e07b378ea5650a4a00745e1abcf4953778972bccbe89629ad17e24487`).
- AC-04 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `f039f52e2e35ccc9d30851e9076769de68ada13cca90900a724f944291c44de0`); evidence/exit-codes.json (SHA-256 `041c799e07b378ea5650a4a00745e1abcf4953778972bccbe89629ad17e24487`).
- AC-05 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `f039f52e2e35ccc9d30851e9076769de68ada13cca90900a724f944291c44de0`); evidence/exit-codes.json (SHA-256 `041c799e07b378ea5650a4a00745e1abcf4953778972bccbe89629ad17e24487`).
- AC-06 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `f039f52e2e35ccc9d30851e9076769de68ada13cca90900a724f944291c44de0`); evidence/exit-codes.json (SHA-256 `041c799e07b378ea5650a4a00745e1abcf4953778972bccbe89629ad17e24487`).
- AC-07 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `f039f52e2e35ccc9d30851e9076769de68ada13cca90900a724f944291c44de0`); evidence/exit-codes.json (SHA-256 `041c799e07b378ea5650a4a00745e1abcf4953778972bccbe89629ad17e24487`).
- AC-08 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `f039f52e2e35ccc9d30851e9076769de68ada13cca90900a724f944291c44de0`); evidence/exit-codes.json (SHA-256 `041c799e07b378ea5650a4a00745e1abcf4953778972bccbe89629ad17e24487`).
- AC-09 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `f039f52e2e35ccc9d30851e9076769de68ada13cca90900a724f944291c44de0`); evidence/exit-codes.json (SHA-256 `041c799e07b378ea5650a4a00745e1abcf4953778972bccbe89629ad17e24487`).
- AC-10 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `f039f52e2e35ccc9d30851e9076769de68ada13cca90900a724f944291c44de0`); evidence/exit-codes.json (SHA-256 `041c799e07b378ea5650a4a00745e1abcf4953778972bccbe89629ad17e24487`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/consumer-run.log (SHA-256 `f039f52e2e35ccc9d30851e9076769de68ada13cca90900a724f944291c44de0`); evidence/exit-codes.json (SHA-256 `041c799e07b378ea5650a4a00745e1abcf4953778972bccbe89629ad17e24487`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/consumer-run.log (SHA-256 `f039f52e2e35ccc9d30851e9076769de68ada13cca90900a724f944291c44de0`); evidence/exit-codes.json (SHA-256 `041c799e07b378ea5650a4a00745e1abcf4953778972bccbe89629ad17e24487`).
- R1 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `f039f52e2e35ccc9d30851e9076769de68ada13cca90900a724f944291c44de0`); evidence/exit-codes.json (SHA-256 `041c799e07b378ea5650a4a00745e1abcf4953778972bccbe89629ad17e24487`).
- R2 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `f039f52e2e35ccc9d30851e9076769de68ada13cca90900a724f944291c44de0`); evidence/exit-codes.json (SHA-256 `041c799e07b378ea5650a4a00745e1abcf4953778972bccbe89629ad17e24487`).
- R3 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `f039f52e2e35ccc9d30851e9076769de68ada13cca90900a724f944291c44de0`); evidence/exit-codes.json (SHA-256 `041c799e07b378ea5650a4a00745e1abcf4953778972bccbe89629ad17e24487`).
- R4 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `f039f52e2e35ccc9d30851e9076769de68ada13cca90900a724f944291c44de0`); evidence/exit-codes.json (SHA-256 `041c799e07b378ea5650a4a00745e1abcf4953778972bccbe89629ad17e24487`).

Shipped scenarios of neighbouring slices proven again, read at commit `1fdc72cdbf80feb754171840200550a80470e60f`:

- NEIGHBOUR-1: SLICE-006 AC-01 "A new item is judged and shows its reason" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-005 AC-01 "The same link from two sources appears once" (a recently shipped slice of the same epic): pass.

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `9ef753fbaad53bbc4ee4af430983604387087c8215da1f769c1a703675905f20`)
- evidence/driver.py (SHA-256 `f9a615e564c64f93d517daa2b41ad3ac0e1099b2f05d35a081cf11153a10cffb`)
- evidence/help.log (SHA-256 `adf323377d5edccfc9e3fb412b04d5eb4fb1265f9008b0bd56ecc6142a465db0`)
- evidence/help.py (SHA-256 `60494892719ccc5a69f92f7fdd3ed8e1f03ed33189a39eec69dfc826594d6528`)
- evidence/test-suite.log (SHA-256 `42d6eb7271f19e9c06571a4c39fa54a010a9b5a1ddbed5ed26eb2ded7e8a0bff`)

## Review

### Round 1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `f5713aeeed579f3f1a64c09ca03ecf48e1163b9f`; decided 2026-11-30T02:46:47+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, important: **New numeric settings are not range- or finite-checked, unlike the project's other settings** 'window_hours' and 'max_items' go through '_whole_number' with explicit bounds and have their own test file (test_settings_ranges.py). The new 'settings.quality_floor' (an int) and a source's 'prior' (a float) are read straight by pydantic with no bound. A floor above 100 silently empties the feed when judging is on, and a 'prior' of '.nan' or '.inf' (valid YAML floats that pydantic's float accepts) would give a NaN or infinite rank, which breaks the tuple sort that INV-02 relies on and could not be written as valid JSON. The plan chose this on purpose (the spec sets no bound and adds no refu… (cut) File: engine/src/feed_engine/config.py:56.
- architecture, note, nit: **The default source kind 'feed' is defined in two places** config.py sets 'Source.kind' to "feed" (and 'source.kind or "feed"' in load_config), while rank.py defines its own '_DEFAULT_KIND = "feed"' for sources missing from the kinds mapping. They agree today, but a change to one would silently split engagement groups. Importing one constant from config.py would keep a single source of truth. File: engine/src/feed_engine/rank.py:111.
- product, note, important: **AI-off ranking can disagree with the feed's own AI status** refresh.py treats 'AI off' as 'judging.judge is None' and then ignores every stored score (scores=None), but the feed's status.ai comes from judge_items, where ai_on stays True when no new item is left unjudged. The verifier saw exactly this in evidence/consumer-run.log (AC-06 and R3 runs without a key): 'ai status: on' while the items were ranked at 0.5 x freshness and an item with stored score 95 ranked below a never-scored one, and cards still show the stored 'why'. The spec (FR-03, FR-05, AC-06) does not say whether status.ai or the missing judge defines 'AI off', so the built behaviour i… (cut) Cites: FR-03. File: engine/src/feed_engine/refresh.py:71.
- product, note, important: **Kept effect on SLICE-002/FR-01 is proven only at the engine, not on the cards** The spec's effects table keeps SLICE-002/FR-01 ('cards follow the feed file's order') through AC-01, but AC-01's test and evidence check the order of items in feed.json only; they would still pass if the web app re-sorted its cards. I could not call it a blocker: this ticket changes no web code, the web has no sort of its own (grep of web/src finds none outside tests), and the shipped web tests (features/seen/order.test.ts and the scenario tests, 203 passing in evidence/test-suite.log) already assert that cards follow feed order. Still, no test written for this slice ties rank order to card o… (cut) Cites: SLICE-002/FR-01. File: engine/tests/test_slice007_scenarios.py:175.
- product, note, nit: **prior and quality_floor are not range-checked** Source.prior is any float and quality_floor any int. A prior of -0.6 gives a negative quality that sinks the item below everything, and a large prior can outrank a scored item of 100, though the spec calls the adjustment 'small'. A bound (for example prior between -0.5 and 0.5, floor between 0 and 100) with a clear config error would match 'small' and the fail-loudly style of load_config. File: engine/src/feed_engine/config.py:65.
- product, note, nit: **feeds.yaml comment reuses 'kind' for two meanings** The comment block above says 'kind: reddit' selects the Reddit adapter, and the new line says 'kind: &lt;name>' groups sources for engagement comparison (e.g. 'kind: hn'). load_config only acts on 'reddit', so any other value is just a grouping label; saying so in one line would stop a reader from expecting 'kind: hn' to switch on an adapter. File: feeds.yaml:10.
- security, note, important: **Judging now sees every eligible item, so the AI-off status can trip more often** refresh.py now passes all eligible items (max_items=None) to judge_items instead of the 60 newest. Cost stays bounded because judge_items still caps new items at min(ai.max_items_per_run, ai.max_items_per_day - items_scored) and only sends new items, so ADR-0007's hard caps hold. But judge_items sets ai_on = (len(to_send) == len(new)); with a larger candidate set, more refreshes will have new items left unjudged by the cap and report the feed as AI off (and, per spec FR-03/FR-05 wording, not the same as judging being off). I could not determine from the diff whether the web app turns that sta… (cut) File: engine/src/feed_engine/refresh.py:56.
- security, note, nit: **Source prior and quality_floor are not range-checked** config.py reads prior as a bare float and quality_floor as a bare int from feeds.yaml. A YAML .nan or a very large or negative prior would make rank values NaN or negative and could break the sort order (INV-02) or the feed's rank_score. The file is the reader's own trusted configuration, so this is robustness only; a bound such as -0.5 to 0.5 for prior and 0 to 100 for quality_floor with a clear load error would be tidier. File: engine/src/feed_engine/config.py:27.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 13.

Overrides the builder recorded, each with its reason:

- None.

## Commits

- Approved by review: `f5713aeeed579f3f1a64c09ca03ecf48e1163b9f`
- Brought up to date with the main branch (at `ebacb301b61f4449b0cf99fa1d152f98f0beb0ca`) and tested again: `199a36c210d647c6773188e505bb97d4621169bf`
- This record was added on top of: `199a36c210d647c6773188e505bb97d4621169bf`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
