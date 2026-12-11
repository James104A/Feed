# Change record: LOCAL-014

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. Each evidence file is named here with its SHA-256. The files themselves are kept after cleanup, in the project's local archive (`.factory/archive/`), only when the project keeps archives or a person decided something on this ticket; a file that was kept can be checked against its hash here.

## Ticket

- Ticket: LOCAL-014
- Title: SLICE-014: Config mistakes cannot break my feed
- Slice: SLICE-014, revision 3
- Epic: EPIC-004
- Spec: specs/slices/SLICE-014-config-mistakes-cannot-break-my-feed.md
- Risk tier: High
- App type: cli

## Why

> # Intent: Config mistakes cannot break my feed
>
> - **Ticket:** LOCAL-014 (local)
> - **Slice:** SLICE-014 at specs/slices/SLICE-014-config-mistakes-cannot-break-my-feed.md
> - **Mode:** Interactive (Product Studio, approved by a product manager)
> - **PRD:** PRD-01 (sha256 &lt;redacted>), lines 117-122
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** Editing settings on an iPad keyboard invites typos that could break every refresh.
> - **Who it is for:** Reader
> - **Success looks like:** A typo is named in plain English and never empties the feed.
>
> ## Goal ancestry
>
> - **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
> - **Epic:** EPIC-004: Reddit, safely
> - **Ticket:** LOCAL-014: Config mistakes cannot break my feed
> - **Slice:** SLICE-014: Settings are checked, refreshes fall back, links are checked weekly.
>
> ## Constraints
>
> - Broken settings must never empty the feed (INV-01).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Ordinary product behavior.
>
> ## Deferred work
>
> - Editing settings from inside the page (SLICE-023)

## Effects on shipped behaviour

Shipped rules read at commit `a61a063d9c6bde703a3f2356ad3b5c75f47bdf67`.

- SLICE-002/FR-05: changed, by FR-02 in this slice. Note: "The status line ends with " · Using last good config" while the last good settings are in use."
- SLICE-026/FR-01: changed, by FR-02 in this slice. Note: "Refused only when no last good settings exist; otherwise the refresh uses the last good settings."
- SLICE-026/FR-02: changed, by FR-02 in this slice. Note: "Refused only when no last good settings exist; otherwise the refresh uses the last good settings."
- SLICE-026/FR-03: changed, by FR-02 in this slice. Note: "Refused only when no last good settings exist; otherwise the refresh uses the last good settings."
- SLICE-026/R1: changed, by R2 in this slice. Note: "Refused only when no last good settings exist (R3); otherwise the refresh uses the last good settings."
- SLICE-026/R2: changed, by R2 in this slice. Note: "Refused only when no last good settings exist (R3); otherwise the refresh uses the last good settings."
- SLICE-026/R3: changed, by R2 in this slice. Note: "Refused only when no last good settings exist (R3); otherwise the refresh uses the last good settings."

## Plan

Tasks, in the plan's order:

- T01 [test] The working memory keeps the last good settings. Using 'save_state' and 'load_state' in a tmp folder: (done)
- T02 [impl] In 'state.py': (done)
- T03 [test] The settings check names each problem in plain English. In a tmp folder with 'feeds.yaml' and 'interests.md', call 'config_problems(path)' and assert the exact list of lines from 'contracts/cli/feed-engine-check-config.schema.json' 'x-problems': (done)
- T04 [test] The check command and AC-01. Run 'main(["check-config", "--config", &lt;path>])': (done)
- T05 [impl] The settings check, in a new module, with 'config.py' untouched. (done)
- T06 [test] A change to the source list or the interests file runs the check. Parse '.github/workflows/check-config.yml' with 'load_workflow' and assert: (done)
- T07 [impl] Create the workflow 'name: check-config', triggered on 'push' and 'pull_request' with 'paths: [feeds.yaml, interests.md]', with 'permissions: contents: read' and one job 'check' on 'ubuntu-latest' with these steps: (done)
- T08 [test] One table-driven test runs the 6 cases of 'decision_matrix.cases' (R1-1, R1-2, R2-1, R2-2, R3-1, R4-1; rules R1 to R4). (done)
- T09 [test] AC-03 Good settings become the fallback. In a folder with a valid 'feeds.yaml' and 'interests.md' and no state, a 9:00 refresh exits 0. 'state/items.json' then validates against the changed contract, and its 'last_good_config' is '{"saved_at": "2026-11-24T14:00:00+00:00", "feeds": &lt;feeds.yaml text>… (cut) (done)
- T10 [test] AC-02 Broken settings fall back across workflow runs, through the merged SLICE-032 hand-over, with no change to the workflow or the script. Follow the steps of 'test_slice032_scenarios.py' AC-04: (done)
- T11 [test] AC-05 A missing interests file falls back with its source list. (done)
- T12 [test] AC-06 A missing interests file with no last good settings still publishes. A valid source list, no state, and a dummy key. Parametrized over the spec's case, interests.md absent, and over a blank interests.md, which FR-02 counts the same. (done)
- T13 [test] The bounds on settings, through the CLI (CLAUDE.md, "Bound what comes from outside"): (done)
- T14 [impl] Fall back to the last good settings, in a new module plus a small change to 'refresh'. (done)
- T15 [test] The page shows the fallback at the end of the status line. Render 'StatusLine' directly, as 'features/status/StatusLine.test.tsx' does, with a 'makeFeed' fixture built at 2:04pm local with 42 items and 27 sources: (done)
- T16 [impl] Show the mark on the page. (done)
- T17 [test] The link check, as functions. 'check_links(config, fetcher)' with 'fake_fetcher' and a 'Config' of feed, 'hn' and 'reddit' sources: (done)
- T18 [test] The link check command and AC-04. Run 'main(["check-links", "--config", ..., "--sample-feeds", &lt;dir>, "--summary", &lt;file>])': (done)
- T19 [impl] 'link_check.py': (done)
- T20 [test] The weekly and on-demand link check workflow. Parse '.github/workflows/validate-feeds.yml' and assert: (done)
- T21 [impl] Create the workflow 'name: validate-feeds', with 'on: schedule: - cron: "17 13 * * 1"' (Mondays 13:17 UTC, morning in Eastern time) and 'workflow_dispatch:'. It has 'permissions: contents: read' and one job 'check-links' with 'timeout-minutes: 60'. The job has the same three pinned setup steps as T… (cut) (done)
- R1-T01 [test] Reproduce the crash on a source list YAML reads but cannot build: an impossible date, an over-limit integer and deep nesting give one plain line from check-config, and the refresh falls back or refuses (FR-01, FR-02) — 'engine/tests/test_slice014_check_config_cli.py' (done)
- R1-T02 [impl] Report a source list YAML cannot build (ValueError, RecursionError) as a plain not-valid-YAML line in check-config, and as a broken source list in the refresh's loader (FR-01, FR-02) — 'engine/src/feed_engine/config_check.py', 'engine/src/feed_engine/config.py' (done)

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

Review loop 0, at commit `3315f430c9fa2bdea48c37cc445dff6771eebb7a`, recorded 2026-12-08T01:51:42+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-1/check-config.log (SHA-256 `a66a3f6455785af2fbbff1432efea23dca968d4a76b107f70115baf6b4f6ed87`).
- AC-02 (scenario): pass. Evidence: evidence/previous-1/page-ac02-fallback.png (SHA-256 `1ee93cae8b1f1f2df8ccfd3348faf8f31b3eb0f2fdb68d8acd0ecd01c4865e50`); evidence/previous-1/page-run.log (SHA-256 `0452f6b5d74e8ebddba2cbfca7ed012438166d38a8eaaa9e230df91cb5b58c3a`); evidence/previous-1/refresh-cases.log (SHA-256 `710770aaaaaee7b9a4718158ab9310e4ffdceded4744f2a3cc79e790a5f85bba`).
- AC-03 (scenario): pass. Evidence: evidence/previous-1/refresh-cases.log (SHA-256 `710770aaaaaee7b9a4718158ab9310e4ffdceded4744f2a3cc79e790a5f85bba`).
- AC-04 (scenario): pass. Evidence: evidence/previous-1/check-links.log (SHA-256 `7921d6fab6a0a6320a954434ab5febab5a878f62de90dbdab1c646d42a0dc44e`).
- AC-05 (scenario): pass. Evidence: evidence/previous-1/refresh-cases.log (SHA-256 `710770aaaaaee7b9a4718158ab9310e4ffdceded4744f2a3cc79e790a5f85bba`).
- AC-06 (scenario): pass. Evidence: evidence/previous-1/refresh-cases.log (SHA-256 `710770aaaaaee7b9a4718158ab9310e4ffdceded4744f2a3cc79e790a5f85bba`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/previous-1/refresh-cases.log (SHA-256 `710770aaaaaee7b9a4718158ab9310e4ffdceded4744f2a3cc79e790a5f85bba`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/previous-1/neighbour2-page.png (SHA-256 `4a024e250a8ef609f80452ef0efa1255cb51ae3dc5700f382650770f92eb8dcf`); evidence/previous-1/neighbour2.log (SHA-256 `427a7d36401affd3cabf70c19917777b03ad25ef0c448fc3f9a0d7f5a3231ad2`).
- R1 (matrix rule): pass. Evidence: evidence/previous-1/refresh-cases.log (SHA-256 `710770aaaaaee7b9a4718158ab9310e4ffdceded4744f2a3cc79e790a5f85bba`).
- R2 (matrix rule): pass. Evidence: evidence/previous-1/page-run.log (SHA-256 `0452f6b5d74e8ebddba2cbfca7ed012438166d38a8eaaa9e230df91cb5b58c3a`); evidence/previous-1/refresh-cases.log (SHA-256 `710770aaaaaee7b9a4718158ab9310e4ffdceded4744f2a3cc79e790a5f85bba`).
- R3 (matrix rule): pass. Evidence: evidence/previous-1/refresh-cases.log (SHA-256 `710770aaaaaee7b9a4718158ab9310e4ffdceded4744f2a3cc79e790a5f85bba`).
- R4 (matrix rule): pass. Evidence: evidence/previous-1/refresh-cases.log (SHA-256 `710770aaaaaee7b9a4718158ab9310e4ffdceded4744f2a3cc79e790a5f85bba`).

Shipped scenarios of neighbouring slices proven again, read at commit `cfb101d59d5fd2dfbe53e77e6a440de80bce5ed3`:

- NEIGHBOUR-1: SLICE-001 AC-02 "A broken source does not stop the feed" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-013 AC-01 "A link post opens the article" (a recently shipped slice of the same epic): pass.

Other evidence files from this run:

- evidence/previous-1/common.py (SHA-256 `2d5904dd216b17ef17e68fc24fdb6c499e3931b60616d022511f022d5c8aaf27`)
- evidence/previous-1/contract-check.log (SHA-256 `5342073e120311557854a235d53c62b4d0b4941434a78fc4079682f367391b82`)
- evidence/previous-1/d1_check_config.py (SHA-256 `99162b217acfec6474bc05a09b961f3de5feb50e6917a3cbebd95d19764b7742`)
- evidence/previous-1/d2_refresh.py (SHA-256 `a248172d9f5674a523000e216991c8fc2182f56d369475333a1b86221351cb5e`)
- evidence/previous-1/d3_links.py (SHA-256 `83b63ce2a1e003303995c583cd658a4d02512b92c357c267fa478fcf3ffc33a5`)
- evidence/previous-1/d4_workflow_state.py (SHA-256 `a04dbac1be0f57f4301ba82b79b8f820d5df24d517d64f06b2860c9e58782e33`)
- evidence/previous-1/d4b_state_bad.py (SHA-256 `4c1857d636ffcbe9d52950401e05d10aeaf11c3301f434a3f21539bdd7a33421`)
- evidence/previous-1/d5_page.py (SHA-256 `e996e7bde269d9bfc60a13596e9c085538037548fa2e514fc6d545467f9e4b60`)
- evidence/previous-1/d6_neighbour2.py (SHA-256 `dbcdee970a60e780ca8ba0b4ca17fb281821cb9a9014957b2a28f41cdc5a09cc`)
- evidence/previous-1/exit-codes.json (SHA-256 `8df9d756e9434bde02f5150986ef73ea605d07bb20eaab108b36ef249bdce147`)
- evidence/previous-1/page-r4-ai-off.png (SHA-256 `066c5579d2a16e3bcaaac1719a3cc4da3c5c5c766cfd2abc25913aeb36b85b9b`)
- evidence/previous-1/sandbox/ac02/feeds.yaml (SHA-256 `ce009b304e9b71e7c7157d1b8ad7a2dd7545aac3f28d90ae140a8181e1b8b7f4`)
- evidence/previous-1/sandbox/ac02/interests.md (SHA-256 `77acb7d895b13ecf93e6600e564ca31a6a8238ed8e99af1f118164c9e3da32d5`)
- evidence/previous-1/sandbox/ac02/samples/new-news.xml (SHA-256 `0f990ac6f69c519a6c5ffa3cfe49a2c069ab5c1ae6279ac7ff0b52200e890656`)
- evidence/previous-1/sandbox/ac02/samples/old-blog.xml (SHA-256 `0b50d99a08b7eb9baa3a8cd38a578d720b3282376b394192aca9f2ba029d8cae`)
- evidence/previous-1/sandbox/ac02/samples1030/new-news.xml (SHA-256 `7d516cf1c130d841eefb5142777a5653c2e761ae16500353b6e0f282a380d917`)
- evidence/previous-1/sandbox/ac02/samples1030/old-blog.xml (SHA-256 `ff8b17d87f22d08ddae45f5292a04cb67e152f1ebcd4f8394253c7945dc787c0`)
- evidence/previous-1/sandbox/ac02/site/data/feed.json (SHA-256 `a5731a6daf0b0f86d4d8c2f01d1c28cbd5a0226b1ba7cde18b4e6b2e27b870c1`)
- evidence/previous-1/sandbox/ac02/state/items.json (SHA-256 `cab1ba262f1075711859dc430e234b96f5ca223340de797f77598c5f7e62d8ab`)
- evidence/previous-1/sandbox/ac05/feeds.yaml (SHA-256 `f50d27607ed27065e9725d4b5904bd4f4c91d5be93e8b6133f7b45feeba4ff2e`)
- evidence/previous-1/sandbox/ac05/samples/new-news.xml (SHA-256 `0f990ac6f69c519a6c5ffa3cfe49a2c069ab5c1ae6279ac7ff0b52200e890656`)
- evidence/previous-1/sandbox/ac05/samples/old-blog.xml (SHA-256 `0b50d99a08b7eb9baa3a8cd38a578d720b3282376b394192aca9f2ba029d8cae`)
- evidence/previous-1/sandbox/ac05/samples1030/new-news.xml (SHA-256 `7d516cf1c130d841eefb5142777a5653c2e761ae16500353b6e0f282a380d917`)
- evidence/previous-1/sandbox/ac05/samples1030/old-blog.xml (SHA-256 `ff8b17d87f22d08ddae45f5292a04cb67e152f1ebcd4f8394253c7945dc787c0`)
- evidence/previous-1/sandbox/ac05/site/data/feed.json (SHA-256 `a5731a6daf0b0f86d4d8c2f01d1c28cbd5a0226b1ba7cde18b4e6b2e27b870c1`)
- evidence/previous-1/sandbox/ac05/state/items.json (SHA-256 `cab1ba262f1075711859dc430e234b96f5ca223340de797f77598c5f7e62d8ab`)
- evidence/previous-1/sandbox/cc-ac01/feeds.yaml (SHA-256 `4446817f58634e041f4f36d3575829d7d5b40ce9e2fbe2633ecd5132aafae842`)
- evidence/previous-1/sandbox/cc-ac01/interests.md (SHA-256 `bf508043b950148b30928130d791ab93e4039c9d90c860535e1e493879fd0d30`)
- evidence/previous-1/sandbox/cc-feeds-big/feeds.yaml (SHA-256 `4cd2e3b8bfe989e73f1a3dc00e787636e2967d6935f52d4a8b219f720870255b`)
- evidence/previous-1/sandbox/cc-feeds-big/interests.md (SHA-256 `bf508043b950148b30928130d791ab93e4039c9d90c860535e1e493879fd0d30`)
- evidence/previous-1/sandbox/cc-int-big/feeds.yaml (SHA-256 `c9a85c98bfa8afa7e4442e6beb331d95026423722445e89084efd83fa810189e`)
- evidence/previous-1/sandbox/cc-int-big/interests.md (SHA-256 `5108afd0c5e3aa707e391d4fa1e30f110c985660740494df85552d3823be63b5`)
- evidence/previous-1/sandbox/cc-int-bin/feeds.yaml (SHA-256 `c9a85c98bfa8afa7e4442e6beb331d95026423722445e89084efd83fa810189e`)
- evidence/previous-1/sandbox/cc-int-bin/interests.md (SHA-256 `328f0c637abff269e8d4c9f2f27dedc8f89fdf2471534aee6bcbc72f3f791ad1`)
- evidence/previous-1/sandbox/cc-int-blank/feeds.yaml (SHA-256 `c9a85c98bfa8afa7e4442e6beb331d95026423722445e89084efd83fa810189e`)
- evidence/previous-1/sandbox/cc-int-blank/interests.md (SHA-256 `66a58570b6314327b26c6a82a008e8e5375d3d4994a91af626fd167fcbaa39b4`)
- evidence/previous-1/sandbox/cc-int-dir/feeds.yaml (SHA-256 `c9a85c98bfa8afa7e4442e6beb331d95026423722445e89084efd83fa810189e`)
- evidence/previous-1/sandbox/cc-int-missing/feeds.yaml (SHA-256 `c9a85c98bfa8afa7e4442e6beb331d95026423722445e89084efd83fa810189e`)
- evidence/previous-1/sandbox/cc-many/feeds.yaml (SHA-256 `2277091c4e13fd48acc8bc085710c6ed6b0e97a9c9c44de3cdf42b1a6e9d1fb2`)
- evidence/previous-1/sandbox/cc-many/interests.md (SHA-256 `0aad7da77d2ed59c396c99a74e49f3a4524dcdbcb5163251b1433d640247aeb4`)
- evidence/previous-1/sandbox/cc-range/feeds.yaml (SHA-256 `c4a1d85733adf4a81aad2c7ebb0fba49a259f83fdc7bd4b42616977dbfcca719`)
- evidence/previous-1/sandbox/cc-range/interests.md (SHA-256 `bf508043b950148b30928130d791ab93e4039c9d90c860535e1e493879fd0d30`)
- evidence/previous-1/sandbox/cc-valid/feeds.yaml (SHA-256 `c9a85c98bfa8afa7e4442e6beb331d95026423722445e89084efd83fa810189e`)
- evidence/previous-1/sandbox/cc-valid/interests.md (SHA-256 `bf508043b950148b30928130d791ab93e4039c9d90c860535e1e493879fd0d30`)
- evidence/previous-1/sandbox/cc-yaml/feeds.yaml (SHA-256 `7dd8e6e4f61534f9f93f8e103e3500c11a779ba8d8225672bebb1b51d6a6ef71`)
- evidence/previous-1/sandbox/cc-yaml/interests.md (SHA-256 `bf508043b950148b30928130d791ab93e4039c9d90c860535e1e493879fd0d30`)
- evidence/previous-1/sandbox/links-205/feeds.yaml (SHA-256 `6eab82dc8805032104e4bf1617baf4fde0ca7942fca68b9056011a65b2b26454`)
- evidence/previous-1/sandbox/links-205/interests.md (SHA-256 `73cb3858a687a8494ca3323053016282f3dad39d42cf62ca4e79dda2aac7d9ac`)
- evidence/previous-1/sandbox/links-205/report.md (SHA-256 `0b8b012aa737d848184e78574119027553a4688f6ee3126569676124de9e8814`)
- evidence/previous-1/sandbox/links-27/feeds.yaml (SHA-256 `a97f25ae51d8da1a6ed13d0e73455cf71bfe3728d5b6add258a6fe623d62fb68`)
- evidence/previous-1/sandbox/links-27/interests.md (SHA-256 `73cb3858a687a8494ca3323053016282f3dad39d42cf62ca4e79dda2aac7d9ac`)
- evidence/previous-1/sandbox/links-27/report.md (SHA-256 `d380ea3ccdbd3af7cf83c64729bfa9fefc5a27251241e3163e2dddd15493b3c3`)
- evidence/previous-1/sandbox/links-allgood/feeds.yaml (SHA-256 `83aa0866d2a4bfd3b9e8d10e0e4186b195a1ec7d808794040da32bf7b6e446f3`)
- evidence/previous-1/sandbox/links-allgood/interests.md (SHA-256 `73cb3858a687a8494ca3323053016282f3dad39d42cf62ca4e79dda2aac7d9ac`)
- evidence/previous-1/sandbox/links-allgood/report.md (SHA-256 `d623634082e3f7871e5275c8719b6dc2e9d2f09457531fedfcbcb8ed2fc80354`)
- evidence/previous-1/sandbox/links-hostile/feeds.yaml (SHA-256 `92f7e4492ad4ce8f023f0d8fa0cc875ff2f481e4b288ceb5fa4ca7b04147981b`)
- evidence/previous-1/sandbox/links-hostile/interests.md (SHA-256 `73cb3858a687a8494ca3323053016282f3dad39d42cf62ca4e79dda2aac7d9ac`)
- evidence/previous-1/sandbox/links-hostile/report.md (SHA-256 `736994b4ef46084c63a967776ff832bad2589f522c8fea7867f9df2cd1206af2`)
- evidence/previous-1/sandbox/links-mixed/feeds.yaml (SHA-256 `70cdaf032fcc4f6857c968aa476f3355ec5c2b80d8bfbb58fe90861b7faba101`)
- evidence/previous-1/sandbox/links-mixed/interests.md (SHA-256 `73cb3858a687a8494ca3323053016282f3dad39d42cf62ca4e79dda2aac7d9ac`)
- evidence/previous-1/sandbox/links-mixed/report.md (SHA-256 `beb1c88cebfc0d5134943d60919f03f1aaf39214a0f2a253648b0954920980de`)
- evidence/previous-1/sandbox/links-refused/feeds.yaml (SHA-256 `7dd8e6e4f61534f9f93f8e103e3500c11a779ba8d8225672bebb1b51d6a6ef71`)
- evidence/previous-1/sandbox/links-refused/interests.md (SHA-256 `73cb3858a687a8494ca3323053016282f3dad39d42cf62ca4e79dda2aac7d9ac`)
- evidence/previous-1/sandbox/neighbour1/feeds.yaml (SHA-256 `9e48c3de2ce15b65dede0b319d3e1fcd4f36eea39292414d89da4a646e7afad0`)
- evidence/previous-1/sandbox/neighbour1/interests.md (SHA-256 `77acb7d895b13ecf93e6600e564ca31a6a8238ed8e99af1f118164c9e3da32d5`)
- evidence/previous-1/sandbox/neighbour1/samples/broken-feed.xml (SHA-256 `2b66ea442283d06e7c35135de67ba49586a9ad6781cb5e8b9b43f5eeb146a158`)
- evidence/previous-1/sandbox/neighbour1/samples/example-blog.xml (SHA-256 `6824d75982bd01291f5e2fb1d0e1ab10041bf6464dbeab3fa87de5c0d8862fa4`)
- evidence/previous-1/sandbox/neighbour1/site/data/feed.json (SHA-256 `ad5d28cb71312b485725662259123a36df85fca41bc01ef8c3bf5ba2be01657a`)
- evidence/previous-1/sandbox/neighbour1/state/items.json (SHA-256 `e876e76d781a1981b1499b32c30ac45f9ce0e20fd5f74da3963aad896113659c`)
- evidence/previous-1/sandbox/nolink-refresh/feeds.yaml (SHA-256 `3bd7fe3052c26e9a6b761f894106fbbbc0d84da6897483d89c5dfab8434765ca`)
- evidence/previous-1/sandbox/nolink-refresh/interests.md (SHA-256 `ede946333f3d3793e2bebd9f619de27b0188498c194ecb1961bbd97ef407d980`)
- evidence/previous-1/sandbox/nolink-refresh/samples/old-blog.xml (SHA-256 `6d4586ecad8ec903f52d3d6220e036e6e0507a720fb95b12a15ec8182294ae8a`)
- evidence/previous-1/sandbox/r1-first/feeds.yaml (SHA-256 `f50d27607ed27065e9725d4b5904bd4f4c91d5be93e8b6133f7b45feeba4ff2e`)
- evidence/previous-1/sandbox/r1-first/interests.md (SHA-256 `eed70cc00f5b4231aabd9bb92f7ea453942b39c5c0478267ea2e4b5cc3de813a`)
- evidence/previous-1/sandbox/r1-first/samples/new-news.xml (SHA-256 `0f990ac6f69c519a6c5ffa3cfe49a2c069ab5c1ae6279ac7ff0b52200e890656`)
- evidence/previous-1/sandbox/r1-first/samples/old-blog.xml (SHA-256 `0b50d99a08b7eb9baa3a8cd38a578d720b3282376b394192aca9f2ba029d8cae`)
- evidence/previous-1/sandbox/r1-first/samples1030/new-news.xml (SHA-256 `7d516cf1c130d841eefb5142777a5653c2e761ae16500353b6e0f282a380d917`)
- evidence/previous-1/sandbox/r1-first/samples1030/old-blog.xml (SHA-256 `ff8b17d87f22d08ddae45f5292a04cb67e152f1ebcd4f8394253c7945dc787c0`)
- evidence/previous-1/sandbox/r1-first/site/data/feed.json (SHA-256 `d6407e16dd6b205d08bd7b080070fd91600569af7db56d566d204512eebae5b0`)
- evidence/previous-1/sandbox/r1-first/state/items.json (SHA-256 `1ea895dfd7c83b7e49999755603d7a27c2e811ba485e9255e0d603a21a772ef0`)
- evidence/previous-1/sandbox/r2-int-blank/feeds.yaml (SHA-256 `f50d27607ed27065e9725d4b5904bd4f4c91d5be93e8b6133f7b45feeba4ff2e`)
- evidence/previous-1/sandbox/r2-int-blank/interests.md (SHA-256 `087587b1201473b45aa498c854e205a6a4e4d041b666a18abcbccaf6df1d2661`)
- evidence/previous-1/sandbox/r2-int-blank/samples/new-news.xml (SHA-256 `0f990ac6f69c519a6c5ffa3cfe49a2c069ab5c1ae6279ac7ff0b52200e890656`)
- evidence/previous-1/sandbox/r2-int-blank/samples/old-blog.xml (SHA-256 `0b50d99a08b7eb9baa3a8cd38a578d720b3282376b394192aca9f2ba029d8cae`)
- evidence/previous-1/sandbox/r2-int-blank/samples1030/new-news.xml (SHA-256 `7d516cf1c130d841eefb5142777a5653c2e761ae16500353b6e0f282a380d917`)
- evidence/previous-1/sandbox/r2-int-blank/samples1030/old-blog.xml (SHA-256 `ff8b17d87f22d08ddae45f5292a04cb67e152f1ebcd4f8394253c7945dc787c0`)
- evidence/previous-1/sandbox/r2-int-blank/site/data/feed.json (SHA-256 `a5731a6daf0b0f86d4d8c2f01d1c28cbd5a0226b1ba7cde18b4e6b2e27b870c1`)
- evidence/previous-1/sandbox/r2-int-blank/state/items.json (SHA-256 `cab1ba262f1075711859dc430e234b96f5ca223340de797f77598c5f7e62d8ab`)
- evidence/previous-1/sandbox/r2-int-over-100KB/feeds.yaml (SHA-256 `f50d27607ed27065e9725d4b5904bd4f4c91d5be93e8b6133f7b45feeba4ff2e`)
- evidence/previous-1/sandbox/r2-int-over-100KB/interests.md (SHA-256 `af3464f3756443c62ad2b6b37847368b0d7761304c97d420d772bbb42ffa25bf`)
- evidence/previous-1/sandbox/r2-int-over-100KB/samples/new-news.xml (SHA-256 `0f990ac6f69c519a6c5ffa3cfe49a2c069ab5c1ae6279ac7ff0b52200e890656`)
- evidence/previous-1/sandbox/r2-int-over-100KB/samples/old-blog.xml (SHA-256 `0b50d99a08b7eb9baa3a8cd38a578d720b3282376b394192aca9f2ba029d8cae`)
- evidence/previous-1/sandbox/r2-int-over-100KB/samples1030/new-news.xml (SHA-256 `7d516cf1c130d841eefb5142777a5653c2e761ae16500353b6e0f282a380d917`)
- evidence/previous-1/sandbox/r2-int-over-100KB/samples1030/old-blog.xml (SHA-256 `ff8b17d87f22d08ddae45f5292a04cb67e152f1ebcd4f8394253c7945dc787c0`)
- evidence/previous-1/sandbox/r2-int-over-100KB/site/data/feed.json (SHA-256 `a5731a6daf0b0f86d4d8c2f01d1c28cbd5a0226b1ba7cde18b4e6b2e27b870c1`)
- evidence/previous-1/sandbox/r2-int-over-100KB/state/items.json (SHA-256 `cab1ba262f1075711859dc430e234b96f5ca223340de797f77598c5f7e62d8ab`)
- evidence/previous-1/sandbox/r2-int-unreadable-bytes/feeds.yaml (SHA-256 `f50d27607ed27065e9725d4b5904bd4f4c91d5be93e8b6133f7b45feeba4ff2e`)
- evidence/previous-1/sandbox/r2-int-unreadable-bytes/interests.md (SHA-256 `328f0c637abff269e8d4c9f2f27dedc8f89fdf2471534aee6bcbc72f3f791ad1`)
- evidence/previous-1/sandbox/r2-int-unreadable-bytes/samples/new-news.xml (SHA-256 `0f990ac6f69c519a6c5ffa3cfe49a2c069ab5c1ae6279ac7ff0b52200e890656`)
- evidence/previous-1/sandbox/r2-int-unreadable-bytes/samples/old-blog.xml (SHA-256 `0b50d99a08b7eb9baa3a8cd38a578d720b3282376b394192aca9f2ba029d8cae`)
- evidence/previous-1/sandbox/r2-int-unreadable-bytes/samples1030/new-news.xml (SHA-256 `7d516cf1c130d841eefb5142777a5653c2e761ae16500353b6e0f282a380d917`)
- evidence/previous-1/sandbox/r2-int-unreadable-bytes/samples1030/old-blog.xml (SHA-256 `ff8b17d87f22d08ddae45f5292a04cb67e152f1ebcd4f8394253c7945dc787c0`)
- evidence/previous-1/sandbox/r2-int-unreadable-bytes/site/data/feed.json (SHA-256 `a5731a6daf0b0f86d4d8c2f01d1c28cbd5a0226b1ba7cde18b4e6b2e27b870c1`)
- evidence/previous-1/sandbox/r2-int-unreadable-bytes/state/items.json (SHA-256 `cab1ba262f1075711859dc430e234b96f5ca223340de797f77598c5f7e62d8ab`)
- evidence/previous-1/sandbox/r2-yaml/feeds.yaml (SHA-256 `7dd8e6e4f61534f9f93f8e103e3500c11a779ba8d8225672bebb1b51d6a6ef71`)
- evidence/previous-1/sandbox/r2-yaml/interests.md (SHA-256 `77acb7d895b13ecf93e6600e564ca31a6a8238ed8e99af1f118164c9e3da32d5`)
- evidence/previous-1/sandbox/r2-yaml/samples/new-news.xml (SHA-256 `0f990ac6f69c519a6c5ffa3cfe49a2c069ab5c1ae6279ac7ff0b52200e890656`)
- evidence/previous-1/sandbox/r2-yaml/samples/old-blog.xml (SHA-256 `0b50d99a08b7eb9baa3a8cd38a578d720b3282376b394192aca9f2ba029d8cae`)
- evidence/previous-1/sandbox/r2-yaml/samples1030/new-news.xml (SHA-256 `7d516cf1c130d841eefb5142777a5653c2e761ae16500353b6e0f282a380d917`)
- evidence/previous-1/sandbox/r2-yaml/samples1030/old-blog.xml (SHA-256 `ff8b17d87f22d08ddae45f5292a04cb67e152f1ebcd4f8394253c7945dc787c0`)
- evidence/previous-1/sandbox/r2-yaml/site/data/feed.json (SHA-256 `a5731a6daf0b0f86d4d8c2f01d1c28cbd5a0226b1ba7cde18b4e6b2e27b870c1`)
- evidence/previous-1/sandbox/r2-yaml/state/items.json (SHA-256 `cab1ba262f1075711859dc430e234b96f5ca223340de797f77598c5f7e62d8ab`)
- evidence/previous-1/sandbox/r3-yaml/feeds.yaml (SHA-256 `7dd8e6e4f61534f9f93f8e103e3500c11a779ba8d8225672bebb1b51d6a6ef71`)
- evidence/previous-1/sandbox/r3-yaml/interests.md (SHA-256 `77acb7d895b13ecf93e6600e564ca31a6a8238ed8e99af1f118164c9e3da32d5`)
- evidence/previous-1/sandbox/r3-yaml/samples/new-news.xml (SHA-256 `0f990ac6f69c519a6c5ffa3cfe49a2c069ab5c1ae6279ac7ff0b52200e890656`)
- evidence/previous-1/sandbox/r3-yaml/samples/old-blog.xml (SHA-256 `0b50d99a08b7eb9baa3a8cd38a578d720b3282376b394192aca9f2ba029d8cae`)
- evidence/previous-1/sandbox/r3-yaml/site/data/feed.json (SHA-256 `bfd6092bc1bb418c221f687686b04ea67e71ad1a3402688758c2ce1fca96b00c`)
- evidence/previous-1/sandbox/r3/feeds.yaml (SHA-256 `ce009b304e9b71e7c7157d1b8ad7a2dd7545aac3f28d90ae140a8181e1b8b7f4`)
- evidence/previous-1/sandbox/r3/interests.md (SHA-256 `77acb7d895b13ecf93e6600e564ca31a6a8238ed8e99af1f118164c9e3da32d5`)
- evidence/previous-1/sandbox/r3/samples/new-news.xml (SHA-256 `0f990ac6f69c519a6c5ffa3cfe49a2c069ab5c1ae6279ac7ff0b52200e890656`)
- evidence/previous-1/sandbox/r3/samples/old-blog.xml (SHA-256 `0b50d99a08b7eb9baa3a8cd38a578d720b3282376b394192aca9f2ba029d8cae`)
- evidence/previous-1/sandbox/r3/site/data/feed.json (SHA-256 `bfd6092bc1bb418c221f687686b04ea67e71ad1a3402688758c2ce1fca96b00c`)
- evidence/previous-1/sandbox/r4-blank/feeds.yaml (SHA-256 `cdad1823b0f189541eb57dd9341a159c75824586f20e7bc079c95b8547bc23fe`)
- evidence/previous-1/sandbox/r4-blank/interests.md (SHA-256 `79189c943471b9370b9de3831708afb992faf39352fe02f1b27b7330af75ca65`)
- evidence/previous-1/sandbox/r4-blank/samples/new-news.xml (SHA-256 `0f990ac6f69c519a6c5ffa3cfe49a2c069ab5c1ae6279ac7ff0b52200e890656`)
- evidence/previous-1/sandbox/r4-blank/samples/old-blog.xml (SHA-256 `0b50d99a08b7eb9baa3a8cd38a578d720b3282376b394192aca9f2ba029d8cae`)
- evidence/previous-1/sandbox/r4-blank/site/data/feed.json (SHA-256 `660394fbda0b315b9ec017fc526d74eb172a69a3ab12f7334a104ad120504fea`)
- evidence/previous-1/sandbox/r4-blank/state/items.json (SHA-256 `0824fcc9e40509b94103a2440f8e5656a6c366416b2afe1e66283614a140898f`)
- evidence/previous-1/sandbox/r4-control/feeds.yaml (SHA-256 `cdad1823b0f189541eb57dd9341a159c75824586f20e7bc079c95b8547bc23fe`)
- evidence/previous-1/sandbox/r4-control/interests.md (SHA-256 `77acb7d895b13ecf93e6600e564ca31a6a8238ed8e99af1f118164c9e3da32d5`)
- evidence/previous-1/sandbox/r4-control/samples/new-news.xml (SHA-256 `0f990ac6f69c519a6c5ffa3cfe49a2c069ab5c1ae6279ac7ff0b52200e890656`)
- evidence/previous-1/sandbox/r4-control/samples/old-blog.xml (SHA-256 `0b50d99a08b7eb9baa3a8cd38a578d720b3282376b394192aca9f2ba029d8cae`)
- evidence/previous-1/sandbox/r4-control/site/data/feed.json (SHA-256 `aa34faecf4a197f388d153b3843398daa95cfcaf5d1d2bc419ddedd9b1243f41`)
- evidence/previous-1/sandbox/r4-control/state/items.json (SHA-256 `b9b93b6153add9024f8136cef649f8d871a5dc8b1cb305ae902283141567f978`)
- evidence/previous-1/sandbox/r4-missing/feeds.yaml (SHA-256 `cdad1823b0f189541eb57dd9341a159c75824586f20e7bc079c95b8547bc23fe`)
- evidence/previous-1/sandbox/r4-missing/samples/new-news.xml (SHA-256 `0f990ac6f69c519a6c5ffa3cfe49a2c069ab5c1ae6279ac7ff0b52200e890656`)
- evidence/previous-1/sandbox/r4-missing/samples/old-blog.xml (SHA-256 `0b50d99a08b7eb9baa3a8cd38a578d720b3282376b394192aca9f2ba029d8cae`)
- evidence/previous-1/sandbox/r4-missing/site/data/feed.json (SHA-256 `660394fbda0b315b9ec017fc526d74eb172a69a3ab12f7334a104ad120504fea`)
- evidence/previous-1/sandbox/r4-missing/state/items.json (SHA-256 `0824fcc9e40509b94103a2440f8e5656a6c366416b2afe1e66283614a140898f`)
- evidence/previous-1/sandbox/r4-nokey/feeds.yaml (SHA-256 `cdad1823b0f189541eb57dd9341a159c75824586f20e7bc079c95b8547bc23fe`)
- evidence/previous-1/sandbox/r4-nokey/samples/new-news.xml (SHA-256 `0f990ac6f69c519a6c5ffa3cfe49a2c069ab5c1ae6279ac7ff0b52200e890656`)
- evidence/previous-1/sandbox/r4-nokey/samples/old-blog.xml (SHA-256 `0b50d99a08b7eb9baa3a8cd38a578d720b3282376b394192aca9f2ba029d8cae`)
- evidence/previous-1/sandbox/r4-nokey/site/data/feed.json (SHA-256 `660394fbda0b315b9ec017fc526d74eb172a69a3ab12f7334a104ad120504fea`)
- evidence/previous-1/sandbox/r4-nokey/state/items.json (SHA-256 `0824fcc9e40509b94103a2440f8e5656a6c366416b2afe1e66283614a140898f`)
- evidence/previous-1/sandbox/r4-over-100KB/feeds.yaml (SHA-256 `cdad1823b0f189541eb57dd9341a159c75824586f20e7bc079c95b8547bc23fe`)
- evidence/previous-1/sandbox/r4-over-100KB/interests.md (SHA-256 `0e59f45110852ec5ce4cbe70c584660d50e2dd0130f6dfefe7f2413c636fed29`)
- evidence/previous-1/sandbox/r4-over-100KB/samples/new-news.xml (SHA-256 `0f990ac6f69c519a6c5ffa3cfe49a2c069ab5c1ae6279ac7ff0b52200e890656`)
- evidence/previous-1/sandbox/r4-over-100KB/samples/old-blog.xml (SHA-256 `0b50d99a08b7eb9baa3a8cd38a578d720b3282376b394192aca9f2ba029d8cae`)
- evidence/previous-1/sandbox/r4-over-100KB/site/data/feed.json (SHA-256 `660394fbda0b315b9ec017fc526d74eb172a69a3ab12f7334a104ad120504fea`)
- evidence/previous-1/sandbox/r4-over-100KB/state/items.json (SHA-256 `0824fcc9e40509b94103a2440f8e5656a6c366416b2afe1e66283614a140898f`)
- evidence/previous-1/sandbox/r4-unreadable-bytes/feeds.yaml (SHA-256 `cdad1823b0f189541eb57dd9341a159c75824586f20e7bc079c95b8547bc23fe`)
- evidence/previous-1/sandbox/r4-unreadable-bytes/interests.md (SHA-256 `328f0c637abff269e8d4c9f2f27dedc8f89fdf2471534aee6bcbc72f3f791ad1`)
- evidence/previous-1/sandbox/r4-unreadable-bytes/samples/new-news.xml (SHA-256 `0f990ac6f69c519a6c5ffa3cfe49a2c069ab5c1ae6279ac7ff0b52200e890656`)
- evidence/previous-1/sandbox/r4-unreadable-bytes/samples/old-blog.xml (SHA-256 `0b50d99a08b7eb9baa3a8cd38a578d720b3282376b394192aca9f2ba029d8cae`)
- evidence/previous-1/sandbox/r4-unreadable-bytes/site/data/feed.json (SHA-256 `660394fbda0b315b9ec017fc526d74eb172a69a3ab12f7334a104ad120504fea`)
- evidence/previous-1/sandbox/r4-unreadable-bytes/state/items.json (SHA-256 `0824fcc9e40509b94103a2440f8e5656a6c366416b2afe1e66283614a140898f`)
- evidence/previous-1/sandbox/state-bad/art-blank-interests/items.json (SHA-256 `98492f77193e005282a5659f48bfac935c4fc1ad5e020020e1ebc9b5325af5d1`)
- evidence/previous-1/sandbox/state-bad/art-control-valid/items.json (SHA-256 `e239244f3e801967965112866487afa51ea068de58873d30013f5550f75e3b90`)
- evidence/previous-1/sandbox/state-bad/art-extra-key/items.json (SHA-256 `b0211abaf9b64c8e7892f2ab57cbb1e96308bb098c8e6cf04c88ab79df62e214`)
- evidence/previous-1/sandbox/state-bad/art-missing-saved-at/items.json (SHA-256 `dc38b05dbb874e1b9a90c34f85e891db320183d1db337de58121c9a788fcf740`)
- evidence/previous-1/sandbox/state-bad/art-oversize-interests/items.json (SHA-256 `70caecb59999dddf8ef806db205b9f6a1d05df5dcb0dd70babf386f73492d784`)
- evidence/previous-1/sandbox/state-bad/feeds.yaml (SHA-256 `3bd7fe3052c26e9a6b761f894106fbbbc0d84da6897483d89c5dfab8434765ca`)
- evidence/previous-1/sandbox/state-bad/interests.md (SHA-256 `c71f5b69ad48866dfed36233b8d5b80af64bb8ce0d116894a9080545a14f347a`)
- evidence/previous-1/sandbox/state-bad/restored/control-valid.json (SHA-256 `e239244f3e801967965112866487afa51ea068de58873d30013f5550f75e3b90`)
- evidence/previous-1/sandbox/state-bad/samples/old-blog.xml (SHA-256 `6d4586ecad8ec903f52d3d6220e036e6e0507a720fb95b12a15ec8182294ae8a`)
- evidence/previous-1/sandbox/state-bad/site/data/feed.json (SHA-256 `571ca0aab971adf62b0fc11fb86668f91cbbec5eda5b80ac1c7e35d8ae8ef309`)
- evidence/previous-1/sandbox/state-bad/state/items.json (SHA-256 `a62d3af0ac7922ec55d4de5e4af11458017caa10463ac33572a9fb0fa3b448c5`)
- evidence/previous-1/sandbox/state-corrupt/feeds.yaml (SHA-256 `4baec9a0c2eaa154edf73cda733b29aa3178d162d53049b443ee6e62b7fce6de`)
- evidence/previous-1/sandbox/state-corrupt/interests.md (SHA-256 `c71f5b69ad48866dfed36233b8d5b80af64bb8ce0d116894a9080545a14f347a`)
- evidence/previous-1/sandbox/state-corrupt/samples/old-blog.xml (SHA-256 `6d4586ecad8ec903f52d3d6220e036e6e0507a720fb95b12a15ec8182294ae8a`)
- evidence/previous-1/sandbox/state-corrupt/state/items.json (SHA-256 `5b903feac1c1cb89f68cc85712c40abe550a2973564fda451b540348f429aac2`)
- evidence/previous-1/sandbox/state-cycle-2/feeds.yaml (SHA-256 `54d129bd744233a37363c4a7749201e67daad58cf2d3c3e1b67d1f74b549ef25`)
- evidence/previous-1/sandbox/state-cycle-2/interests.md (SHA-256 `ede946333f3d3793e2bebd9f619de27b0188498c194ecb1961bbd97ef407d980`)
- evidence/previous-1/sandbox/state-cycle-2/samples/old-blog.xml (SHA-256 `6d4586ecad8ec903f52d3d6220e036e6e0507a720fb95b12a15ec8182294ae8a`)
- evidence/previous-1/sandbox/state-cycle-2/site/data/feed.json (SHA-256 `571ca0aab971adf62b0fc11fb86668f91cbbec5eda5b80ac1c7e35d8ae8ef309`)
- evidence/previous-1/sandbox/state-cycle-2/state/items.json (SHA-256 `2fe3cf22f15c7be327ddb11d16519988e786d5c09db68f9148dcfcf05dcadfd9`)
- evidence/previous-1/sandbox/state-cycle/artifact-bad/state/items.json (SHA-256 `e65e91f60fcdb83545f6d4e41beb972de3d6fece9dc3a487be0b9340d4be0ad8`)
- evidence/previous-1/sandbox/state-cycle/artifact-big/state/items.json (SHA-256 `70caecb59999dddf8ef806db205b9f6a1d05df5dcb0dd70babf386f73492d784`)
- evidence/previous-1/sandbox/state-cycle/artifact/items.json (SHA-256 `415e0e26992c0d5a7ec40200e8fbb0886b6400d795d3312340fca65c40894c63`)
- evidence/previous-1/sandbox/state-cycle/feeds.yaml (SHA-256 `cdad1823b0f189541eb57dd9341a159c75824586f20e7bc079c95b8547bc23fe`)
- evidence/previous-1/sandbox/state-cycle/interests.md (SHA-256 `ede946333f3d3793e2bebd9f619de27b0188498c194ecb1961bbd97ef407d980`)
- evidence/previous-1/sandbox/state-cycle/restored/items.json (SHA-256 `415e0e26992c0d5a7ec40200e8fbb0886b6400d795d3312340fca65c40894c63`)
- evidence/previous-1/sandbox/state-cycle/samples/old-blog.xml (SHA-256 `6d4586ecad8ec903f52d3d6220e036e6e0507a720fb95b12a15ec8182294ae8a`)
- evidence/previous-1/sandbox/state-cycle/site/data/feed.json (SHA-256 `3424c1118351d8c1d52631b0e8e4bf3a84e1d7a7343f8b86aa2a99cf8e95f76f`)
- evidence/previous-1/sandbox/state-cycle/state/items.json (SHA-256 `415e0e26992c0d5a7ec40200e8fbb0886b6400d795d3312340fca65c40894c63`)
- evidence/previous-1/shot.js (SHA-256 `6342b5237cb0b8eebfb68c183c65adeb00f07d652777c88c29aa8faaf63302af`)
- evidence/previous-1/site-ac02/assets/main-BGCzdm1i.js (SHA-256 `76f077736ece94912635949959139e7c3a39c0606596bcce297533beffdfd6b3`)
- evidence/previous-1/site-ac02/assets/main-CRkldgsi.css (SHA-256 `b0330f600912a458acde8f422c68d35251ea5a590c326b09ac6391dbfb2b362a`)
- evidence/previous-1/site-ac02/data/feed.json (SHA-256 `a5731a6daf0b0f86d4d8c2f01d1c28cbd5a0226b1ba7cde18b4e6b2e27b870c1`)
- evidence/previous-1/site-ac02/icons/icon-192.png (SHA-256 `0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38`)
- evidence/previous-1/site-ac02/icons/icon-512.png (SHA-256 `3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed`)
- evidence/previous-1/site-ac02/index.html (SHA-256 `a9050957f44a6619684c1a9d66f01fef7d07d8999aa1f5996fb02e9092b38ebb`)
- evidence/previous-1/site-ac02/manifest.webmanifest (SHA-256 `f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810`)
- evidence/previous-1/site-ac02/sw.js (SHA-256 `4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b`)
- evidence/previous-1/site-neighbour2/assets/main-BGCzdm1i.js (SHA-256 `76f077736ece94912635949959139e7c3a39c0606596bcce297533beffdfd6b3`)
- evidence/previous-1/site-neighbour2/assets/main-CRkldgsi.css (SHA-256 `b0330f600912a458acde8f422c68d35251ea5a590c326b09ac6391dbfb2b362a`)
- evidence/previous-1/site-neighbour2/data/feed.json (SHA-256 `0874970d81d30d5b0a8721e216387876c4fe14dde9bab34009025d9fb77178b5`)
- evidence/previous-1/site-neighbour2/icons/icon-192.png (SHA-256 `0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38`)
- evidence/previous-1/site-neighbour2/icons/icon-512.png (SHA-256 `3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed`)
- evidence/previous-1/site-neighbour2/index.html (SHA-256 `a9050957f44a6619684c1a9d66f01fef7d07d8999aa1f5996fb02e9092b38ebb`)
- evidence/previous-1/site-neighbour2/manifest.webmanifest (SHA-256 `f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810`)
- evidence/previous-1/site-neighbour2/sw.js (SHA-256 `4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b`)
- evidence/previous-1/site-r4-blank/assets/main-BGCzdm1i.js (SHA-256 `76f077736ece94912635949959139e7c3a39c0606596bcce297533beffdfd6b3`)
- evidence/previous-1/site-r4-blank/assets/main-CRkldgsi.css (SHA-256 `b0330f600912a458acde8f422c68d35251ea5a590c326b09ac6391dbfb2b362a`)
- evidence/previous-1/site-r4-blank/data/feed.json (SHA-256 `660394fbda0b315b9ec017fc526d74eb172a69a3ab12f7334a104ad120504fea`)
- evidence/previous-1/site-r4-blank/icons/icon-192.png (SHA-256 `0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38`)
- evidence/previous-1/site-r4-blank/icons/icon-512.png (SHA-256 `3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed`)
- evidence/previous-1/site-r4-blank/index.html (SHA-256 `a9050957f44a6619684c1a9d66f01fef7d07d8999aa1f5996fb02e9092b38ebb`)
- evidence/previous-1/site-r4-blank/manifest.webmanifest (SHA-256 `f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810`)
- evidence/previous-1/site-r4-blank/sw.js (SHA-256 `4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b`)
- evidence/previous-1/state-bad.log (SHA-256 `7bbf449646b10136d0afebf2c63735153f08f2507fb1ff7e2564182de1bf00e2`)
- evidence/previous-1/tap.js (SHA-256 `03e7e369b39a5973431e78ae7b0fe95daf8d2007e24e16b18116b17c24bdfceb`)
- evidence/previous-1/test-suite.log (SHA-256 `901afd9dd732a17672b05974db538de43b1c1148a615202289aa9d94e903c35e`)
- evidence/previous-1/workflow-state.log (SHA-256 `48e1eecec71df8188598505db9cbf75c0240facd7d83cfbfa10b8d627776434f`)

### Run 2 of 2: PASS

Review loop 1, at commit `02a83f12f201e7d3ecb7282e519a20775a8dde46`, recorded 2026-12-11T02:22:16+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/checks/AC-01/01-feed-engine.log (SHA-256 `a582f2cf3f46282be6acda16deef6c389fc5e14e5583cc54037acae6ab5356d3`); evidence/checks/AC-01/02-feed-engine.log (SHA-256 `bc11727ac071475f8e2666c6699cf9301e3b5e28606a11f03903fce0e5008666`); evidence/checks/AC-01/03-feed-engine.log (SHA-256 `31f2757bf08175dc538f0a1b7abc232892d1849842aff586cb33fae2e9e1e060`); evidence/checks/AC-01/04-feed-engine.log (SHA-256 `534dbe1de1a5ccc0703b2b9ee171496264bd1dcf8073900dd155da5bea73a953`); evidence/checks/AC-01/05-feed-engine.log (SHA-256 `2e0838f88bfbd8f24518998811aecfed02a3ed8d71fc7749ea7cbd85a3add4d9`); evidence/checks/AC-01/driver.sh (SHA-256 `0e45006933173cd753a668ff5b01689cd4ef122822a2f2371919b5ecbd17c277`); evidence/checks/AC-01/exit-codes.json (SHA-256 `1df9013ab1a43a6888e41862ae18526f84e3904ff1c836ba96623e55e129f0eb`); evidence/checks/AC-01/observed.txt (SHA-256 `f03d11eaf30cc7a788747bd7eb21d6e926aafcd0318c876e69580ec49998eaaf`); evidence/checks/AC-01/run.log (SHA-256 `f1935fe9f82be22e59502cdcf8e34e0686abea8642b12de1a791a1dd6bc7747d`); evidence/checks/AC-01/work/base.yaml (SHA-256 `477a43a8b71b459d4ae926d91769457952f99cc07c67abcf755eaf1505c00583`); evidence/checks/AC-01/work/bigint.yaml (SHA-256 `001cee9f399875995de65676d419a132daa3942edab012d2963957722cced220`); evidence/checks/AC-01/work/date.yaml (SHA-256 `35aa1b4afb1d9a8726a3f05a75a2656cc3f08e946b0d098dcbf5b8fafabd46e2`); evidence/checks/AC-01/work/deep.yaml (SHA-256 `6cd5b5521297cc7bc40b4705ea74f07172f42ce60113d2af88dc45c1ae27017e`); evidence/checks/AC-01/work/deep2.yaml (SHA-256 `caab40fde1ce17f5c5d29f923329891e438ab3110d90e1cf438be7039e514a3e`); evidence/checks/AC-01/work/feeds.yaml (SHA-256 `477a43a8b71b459d4ae926d91769457952f99cc07c67abcf755eaf1505c00583`); evidence/checks/AC-01/work/interests.md (SHA-256 `a7a587b38917a354a0efd06bb2e34cceb60fd6b6f9d358059aac6b765f970e16`).
- AC-02 (scenario): pass. Evidence: evidence/checks/AC-02/01-feed-engine.log (SHA-256 `c029a3ece977c7ce869c48f22be542b9d2db45c6c3fd892307e4c77c39e8802c`); evidence/checks/AC-02/02-feed-engine.log (SHA-256 `0e5641f5d64c22a487940f61b9298f0311839aaa3106b5e19ae0097a0761f993`); evidence/checks/AC-02/03-feed-engine.log (SHA-256 `13f42039ecf95b1613ae0946e7ed1e64d19427755a8a70c2267a42d4ff177914`); evidence/checks/AC-02/04-feed-engine.log (SHA-256 `7e8095a79ab394cbf8d87c16556c5a43f603a864b81a763cb93b082a9804ae30`); evidence/checks/AC-02/driver.sh (SHA-256 `347d70da91f34e6d65ef1a77b66b7798dac9803e6649985987b441a8577e9d06`); evidence/checks/AC-02/exit-codes.json (SHA-256 `ae0116bf1b33d6646a102f7cee6ccecb840da0ba30bb1937732f3a7f13b269f4`); evidence/checks/AC-02/feed-after-1030.json (SHA-256 `81980cf48a869a73f86d32ad30aeacb5a3db69de9c5c218b1c9ebcc421c21317`); evidence/checks/AC-02/observed.txt (SHA-256 `448721e1e6248f0df5f68004cdfca4d2cd7fad508fb49d6e5f94d8d45a7e357a`); evidence/checks/AC-02/run.log (SHA-256 `3d5d44d1cc3fda4c75cec9e966bc380ba0ac4290e15b17be62d7bf1f710629a4`); evidence/checks/AC-02/summary-deep.txt (SHA-256 `faf24f37c0df9a762fd959aa07b723b26e0f28c9886a6ab625b9a8df5dd43cac`); evidence/checks/AC-02/summary.txt (SHA-256 `f126e6a85629d89d3793a792871a7df00fd5cb803108ff9c29d1d86cab529c33`); evidence/checks/AC-02/work/ai-requests.log (SHA-256 `d4171fd4ebcf3ba4721589c25913292636d494ea69dd0cc133e92655f7264ff4`); evidence/checks/AC-02/work/feeds.yaml (SHA-256 `6cd5b5521297cc7bc40b4705ea74f07172f42ce60113d2af88dc45c1ae27017e`); evidence/checks/AC-02/work/good-9am.yaml (SHA-256 `5216816066dac057ac50346d11a2a21e66269abb367d64b0793c0c21e1a705d6`); evidence/checks/AC-02/work/interests.md (SHA-256 `0f2c48d573f6171deaad5ff37cff80cdf96ddffe31446719ffda49c88bd73a9d`); evidence/checks/AC-02/work/out/feed.json (SHA-256 `81980cf48a869a73f86d32ad30aeacb5a3db69de9c5c218b1c9ebcc421c21317`); evidence/checks/AC-02/work/out/feed2.json (SHA-256 `77007fd2da20b6417b73427d7d843e5a0a654b88f991fb600a472f0a0609d9af`); evidence/checks/AC-02/work/s/src-nine.xml (SHA-256 `b3353b1b2e0ebfa2715aa9984587b9baaea8b18270f9840014175a4b4ce718e4`); evidence/checks/AC-02/work/s/src-ten.xml (SHA-256 `5c7a3941b4ff80445009004a62e32099dd286843b5e52dd31843f2fbeb66fdb3`); evidence/checks/AC-02/work/state/items.json (SHA-256 `d8fc042a200e6a869a09c4d68bb71c96e600ea02d978dfa2cb095b4b56eb742f`).
- AC-03 (scenario): pass. Evidence: evidence/checks/AC-03/01-feed-engine.log (SHA-256 `3dd6e1b153b5f4cc8466e9aa1644eb6bf9e0b31a24ec2c57b8288d2b85495806`); evidence/checks/AC-03/driver.sh (SHA-256 `48e3bbfc6044ba97f1b090f7bbbfdd53a9472ea7f1217553c4ba6c092ba529eb`); evidence/checks/AC-03/exit-codes.json (SHA-256 `7ae27b66c738ba6df69a5401b0c4f24f5200684521ed28b935ae6245c312a8b1`); evidence/checks/AC-03/observed.txt (SHA-256 `4962a22ea1ba37bfa966cf8421a11be800a94e25c79a0a831f5451dcca539bf3`); evidence/checks/AC-03/run.log (SHA-256 `2bb1ba7c31874f86d7ec4a9a3b9c1e1115e6325667ecfbebb00a675dc2ac1364`); evidence/checks/AC-03/summary.txt (SHA-256 `358c0dfebade5d73da7742a19c7e8d5b09694c117a0d0b9b13a53534a77c322b`); evidence/checks/AC-03/work/ai-requests.log (SHA-256 `3acddb06b694d8422ca9a34e2fef2223a69f79750715c67fe75c37d2bf6c7edf`); evidence/checks/AC-03/work/feeds.yaml (SHA-256 `31e58a9cea5c5b6beafd358c2615e2838bb116e7622c3686b04155e0f0ddbd17`); evidence/checks/AC-03/work/interests.md (SHA-256 `c53c61442360e6453e53f217b9cac7a10de5c6d51ece698340652b88e8e6516c`); evidence/checks/AC-03/work/out/feed.json (SHA-256 `355df11f6b2240f7bdfe92e4c67ca19b538833733a1ade0811a80662cb5e8fd3`); evidence/checks/AC-03/work/s/src-a.xml (SHA-256 `5f7a7e4107712afc6f9d8d1e0c475a4ccbe73dbc59c6e9ca8339fb46289b7c78`); evidence/checks/AC-03/work/state/items.json (SHA-256 `412e9efb3b3d348f1463638e3caf037bb5c858201bbd22e4504244cfd53225ef`).
- AC-04 (scenario): pass. Evidence: evidence/checks/AC-04/01-feed-engine.log (SHA-256 `1eb3a687b6609d444e0da005d54c63762da96c0abde9d4de009995d4c777127b`); evidence/checks/AC-04/driver.sh (SHA-256 `8019c323efda83a3153e27ebf3cd3d58ea6dad636885024bd305b0380490c725`); evidence/checks/AC-04/exit-codes.json (SHA-256 `79eff0f2efe0267f38749c9493ac8cf5b45bade96ff37f03efa6bbd589c2d1e1`); evidence/checks/AC-04/observed.txt (SHA-256 `c74174f0c44a8e4c989dc93b441552bac8b8b2e5ee407b1db2660abd1bb7ca8c`); evidence/checks/AC-04/report.md (SHA-256 `184ca1e5de6719753b2614e290230d26e80dcdf739877a1d44b774af89293995`); evidence/checks/AC-04/run.log (SHA-256 `79b47838e1911e5c1685d0fd483a0f09e2ce0ae1363dafbf1d8915b546eaaddc`); evidence/checks/AC-04/work/feeds.yaml (SHA-256 `ac53ee22be675ad95f0673b339cd3c46ffcc6bb6852f574d6e1e9685e3ef6f37`); evidence/checks/AC-04/work/interests.md (SHA-256 `7fd3aa0d7e4fc85b259acae66df289d38d29f866f7c9e20d59178a66ea7239cd`); evidence/checks/AC-04/work/srv/f1.xml (SHA-256 `2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824`); evidence/checks/AC-04/work/srv/f10.xml (SHA-256 `2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824`); evidence/checks/AC-04/work/srv/f11.xml (SHA-256 `2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824`); evidence/checks/AC-04/work/srv/f12.xml (SHA-256 `2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824`); evidence/checks/AC-04/work/srv/f13.xml (SHA-256 `2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824`); evidence/checks/AC-04/work/srv/f14.xml (SHA-256 `2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824`); evidence/checks/AC-04/work/srv/f15.xml (SHA-256 `2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824`); evidence/checks/AC-04/work/srv/f16.xml (SHA-256 `2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824`); evidence/checks/AC-04/work/srv/f17.xml (SHA-256 `2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824`); evidence/checks/AC-04/work/srv/f18.xml (SHA-256 `2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824`); evidence/checks/AC-04/work/srv/f2.xml (SHA-256 `2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824`); evidence/checks/AC-04/work/srv/f20.xml (SHA-256 `2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824`).
- AC-05 (scenario): pass. Evidence: evidence/checks/AC-05/01-feed-engine.log (SHA-256 `66431151ef15614c7ce74f38de9d9decb1f1966a4bbbc975b74c9527b061ca00`); evidence/checks/AC-05/02-feed-engine.log (SHA-256 `85a824a71cc92d9d4982abe57a800f519ac8c5c35d5d7cd2763b94003e466a80`); evidence/checks/AC-05/03-feed-engine.log (SHA-256 `f97a34a64b98c6f92096a2f76b27368727a6e30d716cf37ed111a92fd2fcd49f`); evidence/checks/AC-05/driver.sh (SHA-256 `0640a3d00931e867ea1c2975811b6665fb264596498949511f8e4b74db937228`); evidence/checks/AC-05/exit-codes.json (SHA-256 `6c4bd60e481725ceafb7af25cb360bc5fe275aa6ed3165e9725f0c7e9de1834c`); evidence/checks/AC-05/observed.txt (SHA-256 `6916db46ef54845cb2849fadd031a08f4d65e1d2078a3587bd68074487583933`); evidence/checks/AC-05/run.log (SHA-256 `42a3b454f56f8f77f4f8a7658007dd0897f494f83a6e2a39514757328d55f6ef`); evidence/checks/AC-05/summary.txt (SHA-256 `a7c6d09ff6b200599a4d93f67c9b8763298de5ddc74221c9c89a0fecb445989f`); evidence/checks/AC-05/work/ai-requests-before.log (SHA-256 `5c765e64712a8dd906556bb598820cb76e559be56cf747a25ef11243376107b0`); evidence/checks/AC-05/work/ai-requests.log (SHA-256 `d4171fd4ebcf3ba4721589c25913292636d494ea69dd0cc133e92655f7264ff4`); evidence/checks/AC-05/work/feeds.yaml (SHA-256 `1a36a1aa09a3305f60ab8d2e6da7e4b3890584fb7cae81ea7279139036df4d3d`); evidence/checks/AC-05/work/out/feed.json (SHA-256 `81980cf48a869a73f86d32ad30aeacb5a3db69de9c5c218b1c9ebcc421c21317`); evidence/checks/AC-05/work/s/src-nine.xml (SHA-256 `b3353b1b2e0ebfa2715aa9984587b9baaea8b18270f9840014175a4b4ce718e4`); evidence/checks/AC-05/work/s/src-ten.xml (SHA-256 `e7185bd9bef58f96118f2b653047f7e77e55497e585c548445dc90d8f51bc45e`); evidence/checks/AC-05/work/state/items.json (SHA-256 `e8a5216b7ffb4835adff2833032034827f683d8ee856527a8c31b10ee195abe5`).
- AC-06 (scenario): pass. Evidence: evidence/checks/AC-06/01-feed-engine.log (SHA-256 `c74a5dd982d59bac584f54162313f96e2279794cc134001a81890ab20cf98a49`); evidence/checks/AC-06/driver.sh (SHA-256 `f098b5ec5a1e6d674f0e1922c2f93ffd1572430d3e2380504b231552ab144da9`); evidence/checks/AC-06/exit-codes.json (SHA-256 `e8acaacfdf5cbb444f6d0043da7a8dbfda186372566469de92973cab73f6c61f`); evidence/checks/AC-06/observed.txt (SHA-256 `ecd38fd90ddb74f00d582f0b711309ba6f58f240a7d1831bbdcfa24c48dd8210`); evidence/checks/AC-06/run.log (SHA-256 `3000c4015fa18cb33f2ab6b01be0ac82338ef681723398459d91e9002e4dd663`); evidence/checks/AC-06/summary.txt (SHA-256 `2404acbcdaf9608fb0fa7c0649a668815fd5dada33d6638179acd841c1650eb3`); evidence/checks/AC-06/work/feeds.yaml (SHA-256 `31e58a9cea5c5b6beafd358c2615e2838bb116e7622c3686b04155e0f0ddbd17`); evidence/checks/AC-06/work/out/feed.json (SHA-256 `c31da64ac489fa895fcc266652761b2d06a0ffeadf91fc0c3eb3f883aa1b8bd4`); evidence/checks/AC-06/work/s/src-a.xml (SHA-256 `5f7a7e4107712afc6f9d8d1e0c475a4ccbe73dbc59c6e9ca8339fb46289b7c78`); evidence/checks/AC-06/work/state/items.json (SHA-256 `3ee1efd6891327439f69fb2345bdb37fa4cf2aa9732e36b53c76e64f55e372b0`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/checks/NEIGHBOUR-1/01-feed-engine.log (SHA-256 `7b314887437fd257c6384ebc9df9795f22db600b076528b272b575ac7b881530`); evidence/checks/NEIGHBOUR-1/driver.sh (SHA-256 `322428d04105beb885b2660ec571c126c63ef4cd55016d16dbec95753ed57217`); evidence/checks/NEIGHBOUR-1/exit-codes.json (SHA-256 `023c65e4939ef9f758303d28b9a63c0d81ee1d560973d5a62a2139fb76cbd25a`); evidence/checks/NEIGHBOUR-1/observed.txt (SHA-256 `eb3d73475f71d08c70a70b019fc813aaaead9e94b649fc75b0c70209f5640d8b`); evidence/checks/NEIGHBOUR-1/run.log (SHA-256 `7540578d86735660a21ca80bb1ae29ad98b8ba3f004a6c3dbc6793bfd0471905`); evidence/checks/NEIGHBOUR-1/summary.txt (SHA-256 `ff79dd7689107998ec9c18aee625aef7ec2e22f3f11fa506f65f7d5efc9b5e69`); evidence/checks/NEIGHBOUR-1/work/feeds.yaml (SHA-256 `58166eee1a8666cc5ad0182084237c82a2df980b3573c470c71531272fd1eb2c`); evidence/checks/NEIGHBOUR-1/work/interests.md (SHA-256 `7fd3aa0d7e4fc85b259acae66df289d38d29f866f7c9e20d59178a66ea7239cd`); evidence/checks/NEIGHBOUR-1/work/out/feed.json (SHA-256 `d5196f11ad22981abde5cb47304b537d2703392df228aa24042022fa39d9b5c9`); evidence/checks/NEIGHBOUR-1/work/s/broken-feed.xml (SHA-256 `75d8f3562d4f562d6793dc75fe8b74bfe79e9d24f56e65a4de55b78363c2fa89`); evidence/checks/NEIGHBOUR-1/work/s/example-blog.xml (SHA-256 `2a781afe80037b6a88450f267c1bc427dc84a14e46613a2c1830cf3d9da24a2b`); evidence/checks/NEIGHBOUR-1/work/state/items.json (SHA-256 `708b2297f84ee77c5275b71678fb4918e8381fd5d5b109acd90a93be93813790`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/checks/NEIGHBOUR-2/01-feed.png (SHA-256 `cec05fb78e03454d58522fb554f6f5f82581e4ef026f3d9a7340801210a1c100`); evidence/checks/NEIGHBOUR-2/02-after-tap.png (SHA-256 `78e509dcb416822b1186da0ace072947969b9e4d64803abc826187aff90d5f08`); evidence/checks/NEIGHBOUR-2/03-node.log (SHA-256 `3bb580551d75c73b1582c9a0d2f64af519f64a39175778f92b0c5000bbd222c2`); evidence/checks/NEIGHBOUR-2/browser.txt (SHA-256 `3bb580551d75c73b1582c9a0d2f64af519f64a39175778f92b0c5000bbd222c2`); evidence/checks/NEIGHBOUR-2/driver.sh (SHA-256 `f3f706b534af77fd46a523adb36b34c3c679a7f84cbc91bbda9efb8bae403e81`); evidence/checks/NEIGHBOUR-2/exit-codes.json (SHA-256 `e5c57d7574377d78fb9170a5cefd1c3cb1fd9b325fbcc319401069f581dead08`); evidence/checks/NEIGHBOUR-2/observed.txt (SHA-256 `86d76c1022c95c1b719b1775e6c0ec7442d4a2cfc8be66aa7e2df3975e16ccfe`); evidence/checks/NEIGHBOUR-2/run.log (SHA-256 `5ce5b36a04f8bb05b19ddebf39163a603f39973f6a6678ba799abf39adae1d3c`); evidence/checks/NEIGHBOUR-2/shot.cjs (SHA-256 `f10e5e7063e540055079c90d4fbebe38aefe55bbef2361afa279474e09120225`); evidence/checks/NEIGHBOUR-2/work/site/assets/main-BGCzdm1i.js (SHA-256 `76f077736ece94912635949959139e7c3a39c0606596bcce297533beffdfd6b3`); evidence/checks/NEIGHBOUR-2/work/site/assets/main-CRkldgsi.css (SHA-256 `b0330f600912a458acde8f422c68d35251ea5a590c326b09ac6391dbfb2b362a`); evidence/checks/NEIGHBOUR-2/work/site/data/feed.json (SHA-256 `c83bf9d9a698b72db6ac380a5e15febce5ea6c1697eb93a599e787e6ea9f0f3e`); evidence/checks/NEIGHBOUR-2/work/site/icons/icon-192.png (SHA-256 `0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38`); evidence/checks/NEIGHBOUR-2/work/site/icons/icon-512.png (SHA-256 `3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed`); evidence/checks/NEIGHBOUR-2/work/site/index.html (SHA-256 `a9050957f44a6619684c1a9d66f01fef7d07d8999aa1f5996fb02e9092b38ebb`); evidence/checks/NEIGHBOUR-2/work/site/manifest.webmanifest (SHA-256 `f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810`); evidence/checks/NEIGHBOUR-2/work/site/sw.js (SHA-256 `4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b`).
- R1 (matrix rule): pass. Evidence: evidence/checks/R1/tests.log (SHA-256 `76b96291ec45ea9945c8521fd990f676207bb987a6b201a79ee68a88ff15803c`).
- R2 (matrix rule): pass. Evidence: evidence/checks/R2/tests.log (SHA-256 `9319c763c49d8bbb3c1f66b5ab728edbbafe14cd7699d02f1f31a911852f0dbd`).
- R3 (matrix rule): pass. Evidence: evidence/checks/R3/tests.log (SHA-256 `2168517281a10511de115f1f44d1fba6f2a578cbe90823f0336348ee417bd5f9`).
- R4 (matrix rule): pass. Evidence: evidence/checks/R4/tests.log (SHA-256 `9706aaba3616c97a37e82ab204a0f8b63fea7fff68b9d96954766989dc37140c`).

Shipped scenarios of neighbouring slices proven again, read at commit `fe84837d52b6f363aceba7f8061514a89876f11c`:

- NEIGHBOUR-1: SLICE-001 AC-02 "A broken source does not stop the feed" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-013 AC-01 "A link post opens the article" (a recently shipped slice of the same epic): pass.

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `4205858606ac75f6e4495ba4b9f9164256d12d0100bdc2c063544969035ae909`)
- evidence/fakeai.py (SHA-256 `0798931dfc20aa9eb6af0fae25fbb555c81fb22f8bdc00a5c093c78fcdf6c3cc`)
- evidence/setup.sh (SHA-256 `636f7058f1be6606abe40843e5d8b9066863c530d2f2c8a1f91000246c6b052c`)
- evidence/test-suite.log (SHA-256 `c75e1b3adeb092690b78ce07feee5947b0e7637587f42f1604a72a595a675960`)
- evidence/tests-run.log (SHA-256 `c75e1b3adeb092690b78ce07feee5947b0e7637587f42f1604a72a595a675960`)

## Review

### Round 1: REJECTED

Risk tier High; 2 approvals, 3 needed; reviewed commit `3315f430c9fa2bdea48c37cc445dff6771eebb7a`; decided 2026-12-08T01:56:03+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: REJECT

Findings:

- architecture, note, important: **Stored settings are bounded in characters, but the contract says the byte bound is re-checked on read-back** The engine-state contract says of last_good_config.feeds that 'Its UTF-8 encoding is at most 100000 bytes; this bound is checked before the text is kept and again when it is read back'. The interests field says the same. On read-back, _last_good_of validates through SettingsText and InterestsText (Field(max_length=MAX_SETTINGS_BYTES)), and that counts characters, not bytes. The schema's maxLength counts characters too. So a stored text of 100,000 multi-byte characters (up to about 400 KB per field) is accepted and used, although the contract says it is not. When a pair is kept, the bound is c… (cut) Cites: contracts/data/engine-state.schema.json last_good_config.feeds description. File: engine/src/feed_engine/state.py:31.
- architecture, note, important: **Test helpers shared between new test files live in test modules, not in conftest.py or shared_scaffolding.py** The plan's test conventions say 'A helper two new test files need goes in conftest.py (or shared_scaffolding.py), never copied'. test_slice014_scenarios.py imports feeds_yaml, write_samples, write_settings, refresh, read_feed, read_state, judged_with and others from test_slice014_decision_matrix.py. test_slice014_check_config_cli.py and test_slice014_decision_matrix.py import BASE, BOUND, BROKEN_SOURCE_LISTS, BROKEN_INTERESTS, INTERESTS and settings_in from test_slice014_config_check.py. test_slice014_check_links_cli.py imports ENTRY, NOT_A_FEED and UNREADABLE from test_slice014_link_check.py… (cut) Cites: plan.md test conventions; CLAUDE.md 'Reuse before you copy'. File: engine/tests/test_slice014_scenarios.py.
- architecture, note, nit: **check-config's own walk restates load_config's rules and can short-circuit it** _names_no_sources and the missing-url walk in _located restate rules that config.load_config already applies: reddit sources without a subreddit are skipped, and any other source must have a url. When _names_no_sources returns True, _source_list_problems returns before calling load_config. So if the loader's rule changes, check-config can report 'names no sources' for a list the refresh accepts. The final load_config call guards only the opposite direction. Consider calling load_config first and using the walk only to place line numbers, or adding a test that ties the two rules together. Cites: CLAUDE.md 'Reuse before you copy'. File: engine/src/feed_engine/config_check.py:174.
- architecture, note, nit: **config_check reaches into private names of config.py** config_check imports _RawConfig and _whole_number from feed_engine.config. The plan sanctions calling _whole_number, but two modules now depend on these underscore names. If they are part of what config.py offers, giving them public names (or a small public function that returns the raw model's errors) would make the dependency visible. File: engine/src/feed_engine/config_check.py:18.
- architecture, note, nit: **The check-config contract says it judges validity exactly as the refresh does, but an oversized source list differs** The description of feed-engine-check-config.schema.json says the source list 'is valid when the refresh's loader accepts it'. Yet check-config reports a source list over 100,000 bytes as 'source-list-too-large', while the refresh loads it and runs with it, only not keeping it (plan decision; &lt;redacted>). The behavior follows the plan. Only the contract's summary sentence overstates the agreement. A note in that sentence would keep the contract self-consistent. File: contracts/cli/feed-engine-check-config.schema.json:5.
- architecture, note, nit: **LinkFetcher nearly duplicates HttpFetcher.fetch** LinkFetcher.fetch is HttpFetcher.fetch plus total_seconds=TIMEOUT_SECONDS and the injected clock. HttpFetcher already takes a client and a clock. The plan names LinkFetcher, so this is acceptable. A total_seconds option on HttpFetcher would remove the second fetcher class. File: engine/src/feed_engine/link_check.py:49.
- product, note, nit: **check-config and refresh disagree on a source list over 100,000 bytes** config_check._source_list_problems reports a source list over MAX_SETTINGS_BYTES as a problem: exit 1, and the check-config workflow marks the change failed. The refresh, through choose_settings, treats the same file as valid settings. It builds the feed from it, without the fallback mark, and only declines to keep it as last good (&lt;redacted>). The plan chose this on purpose and the real file is about 4 KB, so the reader is unlikely to hit it. But the description in contracts/cli/feed-engine-check-config.schema.json says the check 'judges validity exactly as the refresh does (FR-02)', and for… (cut) File: engine/src/feed_engine/config_check.py:160.
- product, note, nit: **Links beyond the 200-link bound are counted as failing in the report** check_links lists every feed link after the 200th under 'failing' with 'Not checked: only the first 200 links are checked', so the report headline '&lt;w> working, &lt;f> failing, of &lt;n> links' counts links that were never tried as failures. FR-04 asks the report to say which links work and which fail; an unchecked link is neither. The contract documents this, and the real list has 18 links, so it only matters for a hostile or very large list. A separate 'not checked' count would keep the headline honest. File: engine/src/feed_engine/link_check.py:73.
- security, blocker, security, low impact: **check-config crashes with a traceback on source lists that YAML parses but cannot construct** _source_list_problems wraps get_single_node/construct_document in 'except yaml.YAMLError' only. PyYAML's SafeConstructor raises a plain ValueError, which is not a YAMLError, for two kinds of value. The first is a date-shaped scalar with an impossible date, such as a day out of range for its month or a month of 13, because datetime.date() refuses it. The second is a decimal integer over Python 3.12's 4300-digit int-conversion limit, which fits easily within the 100000-byte bound, for example as window_hours. Nothing in config_problems, _check_config or main catches the error (pyproject maps fe… (cut) Cites: FR-01. File: engine/src/feed_engine/config_check.py:166.
- security, note, important, security, low impact: **Refresh reads feeds.yaml unbounded and counts an over-100000-byte list as valid, unlike check-config** choose_settings calls load_config(config_path) first. load_config uses path.read_text with no size limit (this was already the case before this ticket). So a source list over MAX_SETTINGS_BYTES is read whole and, if it parses, used as valid current settings: there is no fallback and no ' · Using last good config'. Only later does read_settings_text return too-large, so keep is None and the pair is not saved. check-config, however, reports the same file as 'the source list is larger than 100000 bytes' and fails. The check-config contract claims it 'judges validity exactly as the refresh does (… (cut) File: engine/src/feed_engine/last_good.py:51.
- security, note, important, security, low impact: **last_good_config read-back bound counts characters, not UTF-8 bytes as the state contract says** SettingsText and InterestsText use pydantic max_length=MAX_SETTINGS_BYTES, which counts characters. The engine-state schema's description says the UTF-8 encoding is at most 100000 bytes and that 'this bound is checked before the text is kept and again when it is read back'. On read-back, a tampered or hand-edited state file can hold up to about 400000 bytes per field (multi-byte characters) and still load. The save path is correctly byte-bounded through read_settings_text. The impact is small because only the refresh workflow writes the data branch. Either check len(text.encode('utf-8')) in a… (cut) File: engine/src/feed_engine/state.py:30.
- security, note, important, security, low impact: **YAML anchors and aliases get past the 100000-byte settings bound** The byte bound limits the text, not what it expands to. A source list can define one topic whose sources key is an alias to a long list of aliased sources, then repeat that topic by alias thousands of times. SafeLoader builds shared references cheaply. But _RawConfig.model_validate, the new _located walk (topics x sources) and load_config's Source construction each visit every expanded element, roughly the product of the two counts, which can mean CPU and memory far beyond what 100 KB suggests. This was already true of load_config in the refresh before this ticket. The new check-config and fa… (cut) File: engine/src/feed_engine/config_check.py:128.

Security scan: nothing flagged.

### Round 2: APPROVED

Risk tier High; 3 approvals, 3 needed; reviewed commit `02a83f12f201e7d3ecb7282e519a20775a8dde46`; decided 2026-12-11T02:24:01+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, nit: **The new refresh-fallback tests sit in the check-config CLI test file and import 15 helpers from another test module** The delta adds &lt;redacted> and &lt;redacted> to test_slice014_check_config_cli.py. Both test the refresh, not check-config. To run, they import MARK, NEW_INTERESTS, NINE, OLD_FEEDS, OLD_INTERESTS, OLD_NINE_TITLES, TEN_THIRTY, RssBuilder, good_pair_at, read_feed, read_state, refresh, snapshot, write_samples and write_settings from test_slice014_decision_matrix.py. This widens what round 1 already noted: the plan's test conventions say a helper that two new test files need goes in conftest.py or shared_scaffolding.py. Nothing is copied, so this does not block. Two fixes would help: put the two refr… (cut) File: engine/tests/test_slice014_check_config_cli.py:66.
- product, note, important: **Unbuildable-value errors always say 'line 1', not the line or field at fault** _source_list_problems falls back to line 1 when the error has no problem_mark, and a plain ValueError from construct_document never has one. The evidence shows the result. In evidence/checks/AC-01/work/date.yaml the impossible date is on line 16, but 02-feed-engine.log reports 'date.yaml line 1: this is not valid YAML (day is out of range for month)'. In 03-feed-engine.log the over-limit integer is also reported at line 1, and the reason is Python's own text ('use sys.set_int_max_str_digits() to increase the limit'), which is not plain English for the reader and points them at the wrong fix.… (cut) Cites: FR-01. File: engine/src/feed_engine/config_check.py:170.
- product, note, nit: **R3 refusal text changes for source lists that raise a plain ValueError** _read_yaml now wraps a ValueError as 'The source list &lt;path> is not valid YAML: &lt;error>'. In the shipped cli._refresh, a raw ValueError (an impossible date, an over-limit integer, or a non-UTF-8 file, which raises UnicodeDecodeError, a ValueError subclass) was refused with exit 2 and the bare error text. With no last good settings (R3: 'refused as shipped, with its shipped message'), these rare inputs now get the new prefixed text. For a non-UTF-8 file, that text calls it 'not valid YAML', although check-config says 'cannot be read (it is not valid UTF-8)'. The new text is clearer and the exi… (cut) Cites: R3. File: engine/src/feed_engine/config.py:105.
- security, note, important, security, low impact: **An unbuildable value is always reported at line 1, not at its own line** In _source_list_problems the line comes from error.problem_mark. A ValueError from the constructor (impossible date, integer over 4300 digits) has no problem_mark, and neither does a RecursionError, so the message always says 'line 1'. For the test case where window_hours on a later line holds 2026-02-30, the line reads '&lt;path> line 1: this is not valid YAML (day is out of range for month)'. That names neither the right line nor the field, so FR-01's 'naming the line or field' is only partly met for these inputs. This is not exploitable: the check still fails closed with one line and no trace… (cut) File: engine/src/feed_engine/config_check.py:170.

Approved by a person: James (Feed owner), recorded 2026-12-11T02:24:27+00:00. Their note: "Approved in chat on 2026-12-11 after the 3/3 panel (round 2)."

Security scan: nothing flagged.

## Build

Revision 1 was the last build. Tests seen failing before their code was written: 15.

Overrides the builder recorded, each with its reason:

- T14, test-amended: engine/tests/test_slice014_decision_matrix.py: write_samples in test_slice014_decision_matrix.py gave the 9:00 and 10:30 entries of old-blog the same links (numbered), and item ids are a hash of the link, so no item was new at 10:30 and no judging request could be made; the R2 and AC-05 assertions that the requests carry the 9:00 interests could never hold. The edit only makes each link include the title slug; no assertion was changed.

## Commits

- Approved by review: `02a83f12f201e7d3ecb7282e519a20775a8dde46`
- Brought up to date with the main branch (at `fe84837d52b6f363aceba7f8061514a89876f11c`) and tested again: `9f8468eefba9fa3d41fe474f703492d6148bf3f6`
- This record was added on top of: `9f8468eefba9fa3d41fe474f703492d6148bf3f6`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.

## For MACH

Facts for release qualification, read by MACH from the main branch. Do not edit: a record changed after it landed no longer counts.

<!-- mach:change-record version=2 -->
```json
{
 "blockers": [],
 "blockers_recorded": 0,
 "commits": {
  "approved": "02a83f12f201e7d3ecb7282e519a20775a8dde46",
  "base": "9f8468eefba9fa3d41fe474f703492d6148bf3f6",
  "revalidated": "9f8468eefba9fa3d41fe474f703492d6148bf3f6"
 },
 "contracts": [
  "contracts/cli/feed-engine-check-config.schema.json",
  "contracts/cli/feed-engine-check-links.schema.json",
  "contracts/data/engine-state.schema.json"
 ],
 "depends_on": [
  "SLICE-001"
 ],
 "epic_id": "EPIC-004",
 "issue": null,
 "review": {
  "blockers": 0,
  "exceptions": [],
  "head": "02a83f12f201e7d3ecb7282e519a20775a8dde46",
  "human_approval": {
   "by": "James (Feed owner)",
   "recorded_at": "2026-12-11T02:24:27+00:00"
  },
  "human_approval_required": true,
  "outcome": "APPROVED",
  "risk": "High",
  "round": 2
 },
 "revision": 3,
 "slice_id": "SLICE-014",
 "spec": {
  "path": "specs/slices/SLICE-014-config-mistakes-cannot-break-my-feed.md",
  "sha256": "aabea2545f2d7d1d435b5a3da4a8da5ea634f8f9c2ce2f52bdb26b914938545c"
 },
 "ticket_id": "LOCAL-014",
 "verification": {
  "checks": {
   "AC-01": {
    "evidence": [
     "checks/AC-01/01-feed-engine.log",
     "checks/AC-01/02-feed-engine.log",
     "checks/AC-01/03-feed-engine.log",
     "checks/AC-01/04-feed-engine.log",
     "checks/AC-01/05-feed-engine.log",
     "checks/AC-01/driver.sh",
     "checks/AC-01/exit-codes.json",
     "checks/AC-01/observed.txt",
     "checks/AC-01/run.log",
     "checks/AC-01/work/base.yaml",
     "checks/AC-01/work/bigint.yaml",
     "checks/AC-01/work/date.yaml",
     "checks/AC-01/work/deep.yaml",
     "checks/AC-01/work/deep2.yaml",
     "checks/AC-01/work/feeds.yaml",
     "checks/AC-01/work/interests.md"
    ],
    "note": "check-config on a source list whose source typo-blog has no url exited 1 with stdout empty and one stderr line: 'work/feeds.yaml line 16: source typo-blog is missing its link (url)' (line 16 is that entry), no traceback. Round-1 revision also driven: an impossible date (2026-02-30) gave 'line 1: th…",
    "result": "pass"
   },
   "AC-02": {
    "evidence": [
     "checks/AC-02/01-feed-engine.log",
     "checks/AC-02/02-feed-engine.log",
     "checks/AC-02/03-feed-engine.log",
     "checks/AC-02/04-feed-engine.log",
     "checks/AC-02/driver.sh",
     "checks/AC-02/exit-codes.json",
     "checks/AC-02/feed-after-1030.json",
     "checks/AC-02/observed.txt",
     "checks/AC-02/run.log",
     "checks/AC-02/summary-deep.txt",
     "checks/AC-02/summary.txt",
     "checks/AC-02/work/ai-requests.log",
     "checks/AC-02/work/feeds.yaml",
     "checks/AC-02/work/good-9am.yaml",
     "checks/AC-02/work/interests.md",
     "checks/AC-02/work/out/feed.json",
     "checks/AC-02/work/out/feed2.json",
     "checks/AC-02/work/s/src-nine.xml",
     "checks/AC-02/work/s/src-ten.xml",
     "checks/AC-02/work/state/items.json"
    ],
    "note": "9:00 refresh with source src-nine and interests NINE-AM-INTERESTS, local AI stand-in. Then a source list with a link-less source and an extra source, saved at 10:00 (check-config exit 1); a new 10:15 story added to src-nine. 10:30 refresh exit 0: feed holds 'Ten fifteen story' and 'Nine am story' f…",
    "result": "pass"
   },
   "AC-03": {
    "evidence": [
     "checks/AC-03/01-feed-engine.log",
     "checks/AC-03/driver.sh",
     "checks/AC-03/exit-codes.json",
     "checks/AC-03/observed.txt",
     "checks/AC-03/run.log",
     "checks/AC-03/summary.txt",
     "checks/AC-03/work/ai-requests.log",
     "checks/AC-03/work/feeds.yaml",
     "checks/AC-03/work/interests.md",
     "checks/AC-03/work/out/feed.json",
     "checks/AC-03/work/s/src-a.xml",
     "checks/AC-03/work/state/items.json"
    ],
    "note": "A valid source list and interests file, refresh exit 0: state/items.json last_good_config exists (keys feeds, interests, saved_at) and its feeds and interests equal the files word for word (summary.txt).",
    "result": "pass"
   },
   "AC-04": {
    "evidence": [
     "checks/AC-04/01-feed-engine.log",
     "checks/AC-04/driver.sh",
     "checks/AC-04/exit-codes.json",
     "checks/AC-04/observed.txt",
     "checks/AC-04/report.md",
     "checks/AC-04/run.log",
     "checks/AC-04/work/feeds.yaml",
     "checks/AC-04/work/interests.md",
     "checks/AC-04/work/srv/f1.xml",
     "checks/AC-04/work/srv/f10.xml",
     "checks/AC-04/work/srv/f11.xml",
     "checks/AC-04/work/srv/f12.xml",
     "checks/AC-04/work/srv/f13.xml",
     "checks/AC-04/work/srv/f14.xml",
     "checks/AC-04/work/srv/f15.xml",
     "checks/AC-04/work/srv/f16.xml",
     "checks/AC-04/work/srv/f17.xml",
     "checks/AC-04/work/srv/f18.xml",
     "checks/AC-04/work/srv/f2.xml",
     "checks/AC-04/work/srv/f20.xml"
    ],
    "note": "27 source links on a local HTTP server, two of them (src-5, src-19) answering 404. check-links exited 1 and its report.md says '25 working, 2 failing, of 27 links', listing src-5 and src-19 as failing ('The source answered with HTTP status 404') and the 25 others as working. stdout JSON agrees: che…",
    "result": "pass"
   },
   "AC-05": {
    "evidence": [
     "checks/AC-05/01-feed-engine.log",
     "checks/AC-05/02-feed-engine.log",
     "checks/AC-05/03-feed-engine.log",
     "checks/AC-05/driver.sh",
     "checks/AC-05/exit-codes.json",
     "checks/AC-05/observed.txt",
     "checks/AC-05/run.log",
     "checks/AC-05/summary.txt",
     "checks/AC-05/work/ai-requests-before.log",
     "checks/AC-05/work/ai-requests.log",
     "checks/AC-05/work/feeds.yaml",
     "checks/AC-05/work/out/feed.json",
     "checks/AC-05/work/s/src-nine.xml",
     "checks/AC-05/work/s/src-ten.xml",
     "checks/AC-05/work/state/items.json"
    ],
    "note": "9:00 refresh with the NINE-AM list and interests, then at 10:00 the interests file deleted and the source list edited (new valid source src-ten with a story); check-config exit 1. 10:30 refresh exit 0: feed holds 'Ten fifteen story' and 'Nine am story' from the 9:00 list only, nothing from src-ten,…",
    "result": "pass"
   },
   "AC-06": {
    "evidence": [
     "checks/AC-06/01-feed-engine.log",
     "checks/AC-06/driver.sh",
     "checks/AC-06/exit-codes.json",
     "checks/AC-06/observed.txt",
     "checks/AC-06/run.log",
     "checks/AC-06/summary.txt",
     "checks/AC-06/work/feeds.yaml",
     "checks/AC-06/work/out/feed.json",
     "checks/AC-06/work/s/src-a.xml",
     "checks/AC-06/work/state/items.json"
    ],
    "note": "A valid source list, no interests file, no state. Refresh exit 0 with nothing on stderr: feed published with 1 item, status.ai 'off', no config_note, no judging request reached the AI stand-in, and state/items.json has no last_good_config (summary.txt).",
    "result": "pass"
   },
   "NEIGHBOUR-1": {
    "evidence": [
     "checks/NEIGHBOUR-1/01-feed-engine.log",
     "checks/NEIGHBOUR-1/driver.sh",
     "checks/NEIGHBOUR-1/exit-codes.json",
     "checks/NEIGHBOUR-1/observed.txt",
     "checks/NEIGHBOUR-1/run.log",
     "checks/NEIGHBOUR-1/summary.txt",
     "checks/NEIGHBOUR-1/work/feeds.yaml",
     "checks/NEIGHBOUR-1/work/interests.md",
     "checks/NEIGHBOUR-1/work/out/feed.json",
     "checks/NEIGHBOUR-1/work/s/broken-feed.xml",
     "checks/NEIGHBOUR-1/work/s/example-blog.xml",
     "checks/NEIGHBOUR-1/work/state/items.json"
    ],
    "note": "Source list with example-blog (valid sample) and broken-feed (sample is undecodable binary). Refresh exit 0: feed holds 'Example Blog post'; sources_failing lists broken-feed with the one-line reason 'The source did not return a readable RSS or Atom feed'. Side observation, not a failure: a sample…",
    "result": "pass"
   },
   "NEIGHBOUR-2": {
    "evidence": [
     "checks/NEIGHBOUR-2/01-feed.png",
     "checks/NEIGHBOUR-2/02-after-tap.png",
     "checks/NEIGHBOUR-2/03-node.log",
     "checks/NEIGHBOUR-2/browser.txt",
     "checks/NEIGHBOUR-2/driver.sh",
     "checks/NEIGHBOUR-2/exit-codes.json",
     "checks/NEIGHBOUR-2/observed.txt",
     "checks/NEIGHBOUR-2/run.log",
     "checks/NEIGHBOUR-2/shot.cjs",
     "checks/NEIGHBOUR-2/work/site/assets/main-BGCzdm1i.js",
     "checks/NEIGHBOUR-2/work/site/assets/main-CRkldgsi.css",
     "checks/NEIGHBOUR-2/work/site/data/feed.json",
     "checks/NEIGHBOUR-2/work/site/icons/icon-192.png",
     "checks/NEIGHBOUR-2/work/site/icons/icon-512.png",
     "checks/NEIGHBOUR-2/work/site/index.html",
     "checks/NEIGHBOUR-2/work/site/manifest.webmanifest",
     "checks/NEIGHBOUR-2/work/site/sw.js"
    ],
    "note": "Built web app (the suite's dist) served locally with a synthetic feed holding a link post whose url is https://example.com/trade and whose thread_url is a reddit.com address. The card has an a[href=https://example.com/trade] link with target _blank and no reddit.com link href; clicking it opened ht…",
    "result": "pass"
   },
   "R1": {
    "evidence": [
     "checks/R1/tests.log"
    ],
    "note": "test_slice014_decision_matrix.py test_decision_matrix_cases R1-1 and R1-2 set up valid settings with and without last good settings, and assert the feed is built from the current settings, no config_note, and last_good_config equals the current pair. Part of a suite that passed (564 web tests, engi…",
    "result": "pass"
   },
   "R2": {
    "evidence": [
     "checks/R2/tests.log"
    ],
    "note": "test_decision_matrix_cases R2 cases (every broken source list variant and every broken interests variant, with a 9:00 pair) assert the feed comes from the old source only, the old interests are what the judge received, config_note equals 'Using last good config', stderr empty, and last good stays t…",
    "result": "pass"
   },
   "R3": {
    "evidence": [
     "checks/R3/tests.log"
    ],
    "note": "test_decision_matrix_cases R3 cases (four broken source list variants, no last good) assert exit 2, empty stdout, the shipped one-line message on stderr, the folder snapshot unchanged, the earlier feed file kept and no state created. The CLI test for deeply nested lists with no last good settings a…",
    "result": "pass"
   },
   "R4": {
    "evidence": [
     "checks/R4/tests.log"
    ],
    "note": "test_decision_matrix_cases R4 cases (each broken interests variant, no last good) assert exit 0, empty stderr, feed from the current source list, status.ai 'off', no config_note, no judging request, and no last_good_config in state. Driven in AC-06 for the missing-file variant.",
    "result": "pass"
   }
  },
  "checks_recorded": 12,
  "evidence_files": [
   {
    "file": "checks/AC-01/01-feed-engine.log",
    "sha256": "a582f2cf3f46282be6acda16deef6c389fc5e14e5583cc54037acae6ab5356d3"
   },
   {
    "file": "checks/AC-01/02-feed-engine.log",
    "sha256": "bc11727ac071475f8e2666c6699cf9301e3b5e28606a11f03903fce0e5008666"
   },
   {
    "file": "checks/AC-01/03-feed-engine.log",
    "sha256": "31f2757bf08175dc538f0a1b7abc232892d1849842aff586cb33fae2e9e1e060"
   },
   {
    "file": "checks/AC-01/04-feed-engine.log",
    "sha256": "534dbe1de1a5ccc0703b2b9ee171496264bd1dcf8073900dd155da5bea73a953"
   },
   {
    "file": "checks/AC-01/05-feed-engine.log",
    "sha256": "2e0838f88bfbd8f24518998811aecfed02a3ed8d71fc7749ea7cbd85a3add4d9"
   },
   {
    "file": "checks/AC-01/driver.sh",
    "sha256": "0e45006933173cd753a668ff5b01689cd4ef122822a2f2371919b5ecbd17c277"
   },
   {
    "file": "checks/AC-01/exit-codes.json",
    "sha256": "1df9013ab1a43a6888e41862ae18526f84e3904ff1c836ba96623e55e129f0eb"
   },
   {
    "file": "checks/AC-01/observed.txt",
    "sha256": "f03d11eaf30cc7a788747bd7eb21d6e926aafcd0318c876e69580ec49998eaaf"
   },
   {
    "file": "checks/AC-01/run.log",
    "sha256": "f1935fe9f82be22e59502cdcf8e34e0686abea8642b12de1a791a1dd6bc7747d"
   },
   {
    "file": "checks/AC-01/work/base.yaml",
    "sha256": "477a43a8b71b459d4ae926d91769457952f99cc07c67abcf755eaf1505c00583"
   },
   {
    "file": "checks/AC-01/work/bigint.yaml",
    "sha256": "001cee9f399875995de65676d419a132daa3942edab012d2963957722cced220"
   },
   {
    "file": "checks/AC-01/work/date.yaml",
    "sha256": "35aa1b4afb1d9a8726a3f05a75a2656cc3f08e946b0d098dcbf5b8fafabd46e2"
   },
   {
    "file": "checks/AC-01/work/deep.yaml",
    "sha256": "6cd5b5521297cc7bc40b4705ea74f07172f42ce60113d2af88dc45c1ae27017e"
   },
   {
    "file": "checks/AC-01/work/deep2.yaml",
    "sha256": "caab40fde1ce17f5c5d29f923329891e438ab3110d90e1cf438be7039e514a3e"
   },
   {
    "file": "checks/AC-01/work/feeds.yaml",
    "sha256": "477a43a8b71b459d4ae926d91769457952f99cc07c67abcf755eaf1505c00583"
   },
   {
    "file": "checks/AC-01/work/interests.md",
    "sha256": "a7a587b38917a354a0efd06bb2e34cceb60fd6b6f9d358059aac6b765f970e16"
   },
   {
    "file": "checks/AC-02/01-feed-engine.log",
    "sha256": "c029a3ece977c7ce869c48f22be542b9d2db45c6c3fd892307e4c77c39e8802c"
   },
   {
    "file": "checks/AC-02/02-feed-engine.log",
    "sha256": "0e5641f5d64c22a487940f61b9298f0311839aaa3106b5e19ae0097a0761f993"
   },
   {
    "file": "checks/AC-02/03-feed-engine.log",
    "sha256": "13f42039ecf95b1613ae0946e7ed1e64d19427755a8a70c2267a42d4ff177914"
   },
   {
    "file": "checks/AC-02/04-feed-engine.log",
    "sha256": "7e8095a79ab394cbf8d87c16556c5a43f603a864b81a763cb93b082a9804ae30"
   },
   {
    "file": "checks/AC-02/driver.sh",
    "sha256": "347d70da91f34e6d65ef1a77b66b7798dac9803e6649985987b441a8577e9d06"
   },
   {
    "file": "checks/AC-02/exit-codes.json",
    "sha256": "ae0116bf1b33d6646a102f7cee6ccecb840da0ba30bb1937732f3a7f13b269f4"
   },
   {
    "file": "checks/AC-02/feed-after-1030.json",
    "sha256": "81980cf48a869a73f86d32ad30aeacb5a3db69de9c5c218b1c9ebcc421c21317"
   },
   {
    "file": "checks/AC-02/observed.txt",
    "sha256": "448721e1e6248f0df5f68004cdfca4d2cd7fad508fb49d6e5f94d8d45a7e357a"
   },
   {
    "file": "checks/AC-02/run.log",
    "sha256": "3d5d44d1cc3fda4c75cec9e966bc380ba0ac4290e15b17be62d7bf1f710629a4"
   },
   {
    "file": "checks/AC-02/summary-deep.txt",
    "sha256": "faf24f37c0df9a762fd959aa07b723b26e0f28c9886a6ab625b9a8df5dd43cac"
   },
   {
    "file": "checks/AC-02/summary.txt",
    "sha256": "f126e6a85629d89d3793a792871a7df00fd5cb803108ff9c29d1d86cab529c33"
   },
   {
    "file": "checks/AC-02/work/ai-requests.log",
    "sha256": "d4171fd4ebcf3ba4721589c25913292636d494ea69dd0cc133e92655f7264ff4"
   },
   {
    "file": "checks/AC-02/work/feeds.yaml",
    "sha256": "6cd5b5521297cc7bc40b4705ea74f07172f42ce60113d2af88dc45c1ae27017e"
   },
   {
    "file": "checks/AC-02/work/good-9am.yaml",
    "sha256": "5216816066dac057ac50346d11a2a21e66269abb367d64b0793c0c21e1a705d6"
   },
   {
    "file": "checks/AC-02/work/interests.md",
    "sha256": "0f2c48d573f6171deaad5ff37cff80cdf96ddffe31446719ffda49c88bd73a9d"
   },
   {
    "file": "checks/AC-02/work/out/feed.json",
    "sha256": "81980cf48a869a73f86d32ad30aeacb5a3db69de9c5c218b1c9ebcc421c21317"
   },
   {
    "file": "checks/AC-02/work/out/feed2.json",
    "sha256": "77007fd2da20b6417b73427d7d843e5a0a654b88f991fb600a472f0a0609d9af"
   },
   {
    "file": "checks/AC-02/work/s/src-nine.xml",
    "sha256": "b3353b1b2e0ebfa2715aa9984587b9baaea8b18270f9840014175a4b4ce718e4"
   },
   {
    "file": "checks/AC-02/work/s/src-ten.xml",
    "sha256": "5c7a3941b4ff80445009004a62e32099dd286843b5e52dd31843f2fbeb66fdb3"
   },
   {
    "file": "checks/AC-02/work/state/items.json",
    "sha256": "d8fc042a200e6a869a09c4d68bb71c96e600ea02d978dfa2cb095b4b56eb742f"
   },
   {
    "file": "checks/AC-03/01-feed-engine.log",
    "sha256": "3dd6e1b153b5f4cc8466e9aa1644eb6bf9e0b31a24ec2c57b8288d2b85495806"
   },
   {
    "file": "checks/AC-03/driver.sh",
    "sha256": "48e3bbfc6044ba97f1b090f7bbbfdd53a9472ea7f1217553c4ba6c092ba529eb"
   },
   {
    "file": "checks/AC-03/exit-codes.json",
    "sha256": "7ae27b66c738ba6df69a5401b0c4f24f5200684521ed28b935ae6245c312a8b1"
   },
   {
    "file": "checks/AC-03/observed.txt",
    "sha256": "4962a22ea1ba37bfa966cf8421a11be800a94e25c79a0a831f5451dcca539bf3"
   },
   {
    "file": "checks/AC-03/run.log",
    "sha256": "2bb1ba7c31874f86d7ec4a9a3b9c1e1115e6325667ecfbebb00a675dc2ac1364"
   },
   {
    "file": "checks/AC-03/summary.txt",
    "sha256": "358c0dfebade5d73da7742a19c7e8d5b09694c117a0d0b9b13a53534a77c322b"
   },
   {
    "file": "checks/AC-03/work/ai-requests.log",
    "sha256": "3acddb06b694d8422ca9a34e2fef2223a69f79750715c67fe75c37d2bf6c7edf"
   },
   {
    "file": "checks/AC-03/work/feeds.yaml",
    "sha256": "31e58a9cea5c5b6beafd358c2615e2838bb116e7622c3686b04155e0f0ddbd17"
   },
   {
    "file": "checks/AC-03/work/interests.md",
    "sha256": "c53c61442360e6453e53f217b9cac7a10de5c6d51ece698340652b88e8e6516c"
   },
   {
    "file": "checks/AC-03/work/out/feed.json",
    "sha256": "355df11f6b2240f7bdfe92e4c67ca19b538833733a1ade0811a80662cb5e8fd3"
   },
   {
    "file": "checks/AC-03/work/s/src-a.xml",
    "sha256": "5f7a7e4107712afc6f9d8d1e0c475a4ccbe73dbc59c6e9ca8339fb46289b7c78"
   },
   {
    "file": "checks/AC-03/work/state/items.json",
    "sha256": "412e9efb3b3d348f1463638e3caf037bb5c858201bbd22e4504244cfd53225ef"
   },
   {
    "file": "checks/AC-04/01-feed-engine.log",
    "sha256": "1eb3a687b6609d444e0da005d54c63762da96c0abde9d4de009995d4c777127b"
   },
   {
    "file": "checks/AC-04/driver.sh",
    "sha256": "8019c323efda83a3153e27ebf3cd3d58ea6dad636885024bd305b0380490c725"
   },
   {
    "file": "checks/AC-04/exit-codes.json",
    "sha256": "79eff0f2efe0267f38749c9493ac8cf5b45bade96ff37f03efa6bbd589c2d1e1"
   },
   {
    "file": "checks/AC-04/observed.txt",
    "sha256": "c74174f0c44a8e4c989dc93b441552bac8b8b2e5ee407b1db2660abd1bb7ca8c"
   },
   {
    "file": "checks/AC-04/report.md",
    "sha256": "184ca1e5de6719753b2614e290230d26e80dcdf739877a1d44b774af89293995"
   },
   {
    "file": "checks/AC-04/run.log",
    "sha256": "79b47838e1911e5c1685d0fd483a0f09e2ce0ae1363dafbf1d8915b546eaaddc"
   },
   {
    "file": "checks/AC-04/work/feeds.yaml",
    "sha256": "ac53ee22be675ad95f0673b339cd3c46ffcc6bb6852f574d6e1e9685e3ef6f37"
   },
   {
    "file": "checks/AC-04/work/interests.md",
    "sha256": "7fd3aa0d7e4fc85b259acae66df289d38d29f866f7c9e20d59178a66ea7239cd"
   },
   {
    "file": "checks/AC-04/work/srv/f1.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f10.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f11.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f12.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f13.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f14.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f15.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f16.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f17.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f18.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f2.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f20.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f21.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f22.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f23.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f24.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f25.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f26.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f27.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f3.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f4.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f6.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f7.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f8.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-04/work/srv/f9.xml",
    "sha256": "2eb60320f77b1c2b67a43ec6277c315467607aa332864d41480c732ff55b4824"
   },
   {
    "file": "checks/AC-05/01-feed-engine.log",
    "sha256": "66431151ef15614c7ce74f38de9d9decb1f1966a4bbbc975b74c9527b061ca00"
   },
   {
    "file": "checks/AC-05/02-feed-engine.log",
    "sha256": "85a824a71cc92d9d4982abe57a800f519ac8c5c35d5d7cd2763b94003e466a80"
   },
   {
    "file": "checks/AC-05/03-feed-engine.log",
    "sha256": "f97a34a64b98c6f92096a2f76b27368727a6e30d716cf37ed111a92fd2fcd49f"
   },
   {
    "file": "checks/AC-05/driver.sh",
    "sha256": "0640a3d00931e867ea1c2975811b6665fb264596498949511f8e4b74db937228"
   },
   {
    "file": "checks/AC-05/exit-codes.json",
    "sha256": "6c4bd60e481725ceafb7af25cb360bc5fe275aa6ed3165e9725f0c7e9de1834c"
   },
   {
    "file": "checks/AC-05/observed.txt",
    "sha256": "6916db46ef54845cb2849fadd031a08f4d65e1d2078a3587bd68074487583933"
   },
   {
    "file": "checks/AC-05/run.log",
    "sha256": "42a3b454f56f8f77f4f8a7658007dd0897f494f83a6e2a39514757328d55f6ef"
   },
   {
    "file": "checks/AC-05/summary.txt",
    "sha256": "a7c6d09ff6b200599a4d93f67c9b8763298de5ddc74221c9c89a0fecb445989f"
   },
   {
    "file": "checks/AC-05/work/ai-requests-before.log",
    "sha256": "5c765e64712a8dd906556bb598820cb76e559be56cf747a25ef11243376107b0"
   },
   {
    "file": "checks/AC-05/work/ai-requests.log",
    "sha256": "d4171fd4ebcf3ba4721589c25913292636d494ea69dd0cc133e92655f7264ff4"
   },
   {
    "file": "checks/AC-05/work/feeds.yaml",
    "sha256": "1a36a1aa09a3305f60ab8d2e6da7e4b3890584fb7cae81ea7279139036df4d3d"
   },
   {
    "file": "checks/AC-05/work/out/feed.json",
    "sha256": "81980cf48a869a73f86d32ad30aeacb5a3db69de9c5c218b1c9ebcc421c21317"
   },
   {
    "file": "checks/AC-05/work/s/src-nine.xml",
    "sha256": "b3353b1b2e0ebfa2715aa9984587b9baaea8b18270f9840014175a4b4ce718e4"
   },
   {
    "file": "checks/AC-05/work/s/src-ten.xml",
    "sha256": "e7185bd9bef58f96118f2b653047f7e77e55497e585c548445dc90d8f51bc45e"
   },
   {
    "file": "checks/AC-05/work/state/items.json",
    "sha256": "e8a5216b7ffb4835adff2833032034827f683d8ee856527a8c31b10ee195abe5"
   },
   {
    "file": "checks/AC-06/01-feed-engine.log",
    "sha256": "c74a5dd982d59bac584f54162313f96e2279794cc134001a81890ab20cf98a49"
   },
   {
    "file": "checks/AC-06/driver.sh",
    "sha256": "f098b5ec5a1e6d674f0e1922c2f93ffd1572430d3e2380504b231552ab144da9"
   },
   {
    "file": "checks/AC-06/exit-codes.json",
    "sha256": "e8acaacfdf5cbb444f6d0043da7a8dbfda186372566469de92973cab73f6c61f"
   },
   {
    "file": "checks/AC-06/observed.txt",
    "sha256": "ecd38fd90ddb74f00d582f0b711309ba6f58f240a7d1831bbdcfa24c48dd8210"
   },
   {
    "file": "checks/AC-06/run.log",
    "sha256": "3000c4015fa18cb33f2ab6b01be0ac82338ef681723398459d91e9002e4dd663"
   },
   {
    "file": "checks/AC-06/summary.txt",
    "sha256": "2404acbcdaf9608fb0fa7c0649a668815fd5dada33d6638179acd841c1650eb3"
   },
   {
    "file": "checks/AC-06/work/feeds.yaml",
    "sha256": "31e58a9cea5c5b6beafd358c2615e2838bb116e7622c3686b04155e0f0ddbd17"
   },
   {
    "file": "checks/AC-06/work/out/feed.json",
    "sha256": "c31da64ac489fa895fcc266652761b2d06a0ffeadf91fc0c3eb3f883aa1b8bd4"
   },
   {
    "file": "checks/AC-06/work/s/src-a.xml",
    "sha256": "5f7a7e4107712afc6f9d8d1e0c475a4ccbe73dbc59c6e9ca8339fb46289b7c78"
   },
   {
    "file": "checks/AC-06/work/state/items.json",
    "sha256": "3ee1efd6891327439f69fb2345bdb37fa4cf2aa9732e36b53c76e64f55e372b0"
   },
   {
    "file": "checks/NEIGHBOUR-1/01-feed-engine.log",
    "sha256": "7b314887437fd257c6384ebc9df9795f22db600b076528b272b575ac7b881530"
   },
   {
    "file": "checks/NEIGHBOUR-1/driver.sh",
    "sha256": "322428d04105beb885b2660ec571c126c63ef4cd55016d16dbec95753ed57217"
   },
   {
    "file": "checks/NEIGHBOUR-1/exit-codes.json",
    "sha256": "023c65e4939ef9f758303d28b9a63c0d81ee1d560973d5a62a2139fb76cbd25a"
   },
   {
    "file": "checks/NEIGHBOUR-1/observed.txt",
    "sha256": "eb3d73475f71d08c70a70b019fc813aaaead9e94b649fc75b0c70209f5640d8b"
   },
   {
    "file": "checks/NEIGHBOUR-1/run.log",
    "sha256": "7540578d86735660a21ca80bb1ae29ad98b8ba3f004a6c3dbc6793bfd0471905"
   },
   {
    "file": "checks/NEIGHBOUR-1/summary.txt",
    "sha256": "ff79dd7689107998ec9c18aee625aef7ec2e22f3f11fa506f65f7d5efc9b5e69"
   },
   {
    "file": "checks/NEIGHBOUR-1/work/feeds.yaml",
    "sha256": "58166eee1a8666cc5ad0182084237c82a2df980b3573c470c71531272fd1eb2c"
   },
   {
    "file": "checks/NEIGHBOUR-1/work/interests.md",
    "sha256": "7fd3aa0d7e4fc85b259acae66df289d38d29f866f7c9e20d59178a66ea7239cd"
   },
   {
    "file": "checks/NEIGHBOUR-1/work/out/feed.json",
    "sha256": "d5196f11ad22981abde5cb47304b537d2703392df228aa24042022fa39d9b5c9"
   },
   {
    "file": "checks/NEIGHBOUR-1/work/s/broken-feed.xml",
    "sha256": "75d8f3562d4f562d6793dc75fe8b74bfe79e9d24f56e65a4de55b78363c2fa89"
   },
   {
    "file": "checks/NEIGHBOUR-1/work/s/example-blog.xml",
    "sha256": "2a781afe80037b6a88450f267c1bc427dc84a14e46613a2c1830cf3d9da24a2b"
   },
   {
    "file": "checks/NEIGHBOUR-1/work/state/items.json",
    "sha256": "708b2297f84ee77c5275b71678fb4918e8381fd5d5b109acd90a93be93813790"
   },
   {
    "file": "checks/NEIGHBOUR-2/01-feed.png",
    "sha256": "cec05fb78e03454d58522fb554f6f5f82581e4ef026f3d9a7340801210a1c100"
   },
   {
    "file": "checks/NEIGHBOUR-2/02-after-tap.png",
    "sha256": "78e509dcb416822b1186da0ace072947969b9e4d64803abc826187aff90d5f08"
   },
   {
    "file": "checks/NEIGHBOUR-2/03-node.log",
    "sha256": "3bb580551d75c73b1582c9a0d2f64af519f64a39175778f92b0c5000bbd222c2"
   },
   {
    "file": "checks/NEIGHBOUR-2/browser.txt",
    "sha256": "3bb580551d75c73b1582c9a0d2f64af519f64a39175778f92b0c5000bbd222c2"
   },
   {
    "file": "checks/NEIGHBOUR-2/driver.sh",
    "sha256": "f3f706b534af77fd46a523adb36b34c3c679a7f84cbc91bbda9efb8bae403e81"
   },
   {
    "file": "checks/NEIGHBOUR-2/exit-codes.json",
    "sha256": "e5c57d7574377d78fb9170a5cefd1c3cb1fd9b325fbcc319401069f581dead08"
   },
   {
    "file": "checks/NEIGHBOUR-2/observed.txt",
    "sha256": "86d76c1022c95c1b719b1775e6c0ec7442d4a2cfc8be66aa7e2df3975e16ccfe"
   },
   {
    "file": "checks/NEIGHBOUR-2/run.log",
    "sha256": "5ce5b36a04f8bb05b19ddebf39163a603f39973f6a6678ba799abf39adae1d3c"
   },
   {
    "file": "checks/NEIGHBOUR-2/shot.cjs",
    "sha256": "f10e5e7063e540055079c90d4fbebe38aefe55bbef2361afa279474e09120225"
   },
   {
    "file": "checks/NEIGHBOUR-2/work/site/assets/main-BGCzdm1i.js",
    "sha256": "76f077736ece94912635949959139e7c3a39c0606596bcce297533beffdfd6b3"
   },
   {
    "file": "checks/NEIGHBOUR-2/work/site/assets/main-CRkldgsi.css",
    "sha256": "b0330f600912a458acde8f422c68d35251ea5a590c326b09ac6391dbfb2b362a"
   },
   {
    "file": "checks/NEIGHBOUR-2/work/site/data/feed.json",
    "sha256": "c83bf9d9a698b72db6ac380a5e15febce5ea6c1697eb93a599e787e6ea9f0f3e"
   },
   {
    "file": "checks/NEIGHBOUR-2/work/site/icons/icon-192.png",
    "sha256": "0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38"
   },
   {
    "file": "checks/NEIGHBOUR-2/work/site/icons/icon-512.png",
    "sha256": "3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed"
   },
   {
    "file": "checks/NEIGHBOUR-2/work/site/index.html",
    "sha256": "a9050957f44a6619684c1a9d66f01fef7d07d8999aa1f5996fb02e9092b38ebb"
   },
   {
    "file": "checks/NEIGHBOUR-2/work/site/manifest.webmanifest",
    "sha256": "f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810"
   },
   {
    "file": "checks/NEIGHBOUR-2/work/site/sw.js",
    "sha256": "4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b"
   },
   {
    "file": "checks/R1/tests.log",
    "sha256": "76b96291ec45ea9945c8521fd990f676207bb987a6b201a79ee68a88ff15803c"
   },
   {
    "file": "checks/R2/tests.log",
    "sha256": "9319c763c49d8bbb3c1f66b5ab728edbbafe14cd7699d02f1f31a911852f0dbd"
   },
   {
    "file": "checks/R3/tests.log",
    "sha256": "2168517281a10511de115f1f44d1fba6f2a578cbe90823f0336348ee417bd5f9"
   },
   {
    "file": "checks/R4/tests.log",
    "sha256": "9706aaba3616c97a37e82ab204a0f8b63fea7fff68b9d96954766989dc37140c"
   },
   {
    "file": "contract-check.log",
    "sha256": "4205858606ac75f6e4495ba4b9f9164256d12d0100bdc2c063544969035ae909"
   },
   {
    "file": "fakeai.py",
    "sha256": "0798931dfc20aa9eb6af0fae25fbb555c81fb22f8bdc00a5c093c78fcdf6c3cc"
   },
   {
    "file": "setup.sh",
    "sha256": "636f7058f1be6606abe40843e5d8b9066863c530d2f2c8a1f91000246c6b052c"
   },
   {
    "file": "test-suite.log",
    "sha256": "c75e1b3adeb092690b78ce07feee5947b0e7637587f42f1604a72a595a675960"
   },
   {
    "file": "tests-run.log",
    "sha256": "c75e1b3adeb092690b78ce07feee5947b0e7637587f42f1604a72a595a675960"
   }
  ],
  "head": "02a83f12f201e7d3ecb7282e519a20775a8dde46",
  "status": "PASS"
 },
 "version": 2
}
```
