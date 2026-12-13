# Change record: LOCAL-030

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. Each evidence file is named here with its SHA-256. The files themselves are kept after cleanup, in the project's local archive (`.factory/archive/`), only when the project keeps archives or a person decided something on this ticket; a file that was kept can be checked against its hash here.

## Ticket

- Ticket: LOCAL-030
- Title: Newsletters that turn away the refresh are read through the relay
- Slice: SLICE-039
- Spec: specs/slices/SLICE-039-newsletters-that-turn-away-the-refresh-are-read-through-the-relay.md
- Risk tier: High
- App type: cli

## Why

> # Intent: Newsletters that turn away the refresh are read through the relay
>
> - **Ticket:** LOCAL-030 (local)
> - **Slice:** SLICE-039 at specs/slices/SLICE-039-newsletters-that-turn-away-the-refresh-are-read-through-the-relay.md
> - **Mode:** Headless
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** The three substack.com newsletters the reader follows (stealing-signals, clouded-judgement, fintech-business-weekly) turn away every request from the refresh's GitHub servers, even with SLICE-036's feed-reader request, so they are missing from the feed; a probe from Vercel read all three.
> - **Who it is for:** The reader
> - **Success looks like:** After LOCAL-031 and this slice are merged and deployed, a live refresh shows items from all three newsletters and none of them is listed as failing, while every other source is read exactly as before.
>
> ## Goal ancestry
>
> - **Goal:** Not stated.
> - **Epic:** Not stated.
> - **Ticket:** LOCAL-030: Read the three substack.com newsletters through a feed relay on Vercel
> - **Slice:** SLICE-039: Each source marked relay: true is read through Feed's own relay on Vercel, which fetches only feeds on its fixed list, so the three newsletters appear again and failures keep today's one-line reasons.
>
> ## Constraints
>
> - ADR-0012 and ADR-0013 (accepted): one relay function in Feed's own Vercel project, a fixed list of exact links kept in the relay, no secrets, never an open proxy (INV-01, INV-02, INV-08).
> - ADR-0004: automated checks never use the network; every host and the relay are stand-ins in tests.
> - The engine's limits stand for relayed reads: 5,000,000 bytes and 15 seconds (INV-03, SLICE-026/INV-03).
> - One request per feed per refresh (SLICE-036/INV-03), kept by INV-07.
> - Settings read from the source list are bounded before use (INV-09), as CLAUDE.md requires.
> - The relay only works once LOCAL-031 has been merged and has deployed the "feed" project; this ticket is built after LOCAL-031 is merged.
>
> ## Risk
>
> - **Tier:** High
> - **Rule:** server-auth
> - **Reason:** The relay's fixed list is the permission check on a public server function: it alone decides what anyone on the internet can make Feed's site fetch, so a mistake turns it into an open proxy.
>
> ## Deferred work
>
> - Reading Reddit through the relay or by another route that Reddit does not turn away (SLICE-043)

## Effects on shipped behaviour

Shipped rules read at commit `1a4cfeec867876145e52cfb8be8265a783786ee2`.

- SLICE-001/FR-04: kept, proven again by AC-13. Note: "A relayed source that cannot be read is still left out with a one-line reason and the feed file is still written from the others."
- SLICE-014/FR-01: kept, proven again by AC-16. Note: "The new relay settings are checked like every other setting, in plain English naming the line."
- SLICE-014/FR-02: kept, proven again by AC-20. Note: "A source list with a broken relay setting is broken settings, so the last good settings are used."
- SLICE-014/FR-04: kept, proven again by AC-15. Note: "The weekly link check still reports which links work and which fail; relayed ones are checked through the relay."
- SLICE-026/FR-04: kept, proven again by AC-08. Note: "A relayed feed over 5 MB is listed with the same reason as a direct one."
- SLICE-026/INV-03: kept, proven again by AC-09. Note: "The refresh still reads no more than 5 MB of any answer, the relay's included."
- SLICE-035/INV-02: kept, proven again by AC-12. Note: "A relayed source's reason is still one line of at most 300 characters with no link and no error text."
- SLICE-036/FR-01: kept, proven again by AC-01. Note: "A relayed source is still asked for as a feed reader."
- SLICE-036/FR-04: kept, proven again by AC-05. Note: "A host that refuses through the relay is listed with the same reason."
- SLICE-036/FR-05: kept, proven again by AC-06. Note: "A page that is not a feed is listed with the same reason through the relay."
- SLICE-036/INV-01: kept, proven again by AC-01. Note: "The request to the relay carries the reader identity, and the relay asks the host with it too."
- SLICE-036/INV-02: kept, proven again by AC-02. Note: "The relay uses the same identity and feed formats for every feed, whatever the request or settings say."
- SLICE-036/INV-03: kept, proven again by AC-05. Note: "A relayed feed is asked for once per refresh, through the relay only."

## Plan

Tasks, in the plan's order:

- T01 [contract] Create the files and the empty signatures the Interfaces section names, exactly as written there and doing nothing yet (functions raise 'NotImplementedError' or answer a 500, 'HttpFetcher' and 'LinkFetcher' unchanged, 'relay-feeds.json' with an empty list and empty strings), plus the two shared tes… (cut) (done)
- T02 [test] The decision matrix: one table-driven test of rules R1 to R13, 112 cases: R1-1 to R1-28; R2-1 to R2-14; R3-1 to R3-7; R4-1; R5-1; R6-1; R7-1; R8-1; R9-1; R10-1; R11-1 to R11-28; R12-1 to R12-12; R13-1 to R13-16, each asserting its outcome, its exact message and its side effects, a refusal changing… (cut) (done)
- T03 [test] Scenario AC-01, A newsletter marked for the relay is read through it: one test of the whole journey, outside services simulated and time controlled — 'engine/tests/test_slice039_ac01_relayed_read.py' (AC-01, FR-01, FR-03, INV-07) (done)
- T04 [test] Scenario AC-02, The relay passes back an allowed feed unchanged and keeps nothing: one test of the whole journey, outside services simulated and time controlled; plus a check that the relay's identity and feed formats equal the engine's 'USER_AGENT' and 'FEED_ACCEPT' — 'web/src/relay/relay-ac02-pas… (cut) (done)
- T05 [test] Scenario AC-03, The relay refuses everything not on its list and asks no host: one test of the whole journey, outside services simulated and time controlled — 'web/src/relay/relay-ac03-refuses.test.ts' (AC-03, FR-05, INV-01, INV-02, INV-10) (done)
- T06 [test] Scenario AC-04, A relayed source whose link the relay refuses is listed with a clear reason: one test of the whole journey, outside services simulated and time controlled — 'engine/tests/&lt;redacted>.py' (AC-04, FR-06, INV-07) (done)
- T07 [test] Scenario AC-05, A host that still refuses through the relay keeps today's reason: one test of the whole journey, outside services simulated and time controlled — 'engine/tests/test_slice039_ac05_host_refused.py' (AC-05, FR-03, INV-07) (done)
- T08 [test] Scenario AC-06, A page that is not a feed passed back through the relay keeps today's reason: one test of the whole journey, outside services simulated and time controlled — 'engine/tests/test_slice039_ac06_not_a_feed.py' (AC-06, FR-03) (done)
- T09 [test] Scenario AC-07, The relay stops at 5 MB and at 15 seconds: one test of the whole journey, outside services simulated and time controlled with Vitest's fake timers — 'web/src/relay/relay-ac07-limits.test.ts' (AC-07, FR-07, FR-08, INV-03) (done)
- T10 [test] Scenario AC-08, The refresh lists a relayed feed over 5 MB or too slow with today's reasons: one test of the whole journey through the refresh command, outside services simulated and time controlled — 'engine/tests/test_slice039_ac08_cli_limits.py' (AC-08, FR-07, FR-08) (done)
- T11 [test] Scenario AC-09, The refresh never reads more than 5 MB from the relay itself: one test of the whole journey, outside services simulated and time controlled — 'engine/tests/&lt;redacted>.py' (AC-09, FR-03) (done)
- T12 [test] Scenario AC-10, The relay reports a host it cannot reach and a host that redirects too often: one test of the whole journey, outside services simulated and time controlled — 'web/src/relay/&lt;redacted>.test.ts' (AC-10, FR-09, FR-10, INV-11) (done)
- T13 [test] Scenario AC-11, The refresh lists unreachable and other relay failures with one-line reasons: one test of the whole journey, outside services simulated and time controlled — 'engine/tests/&lt;redacted>.py' (AC-11, FR-09, FR-10, INV-12) (done)
- T14 [test] Scenario AC-12, Text the relay sends never becomes a reason: one test of the whole journey, outside services simulated and time controlled — 'engine/tests/&lt;redacted>.py' (AC-12, FR-11, INV-12) (done)
- T15 [test] Scenario AC-13, When the relay is down the relayed sources fail and the rest of the feed appears: one test of the whole journey through the refresh command, outside services simulated and time controlled — 'engine/tests/&lt;redacted>.py' (AC-13, FR-11, INV-07) (done)
- T16 [test] Scenario AC-14, Sources without relay are read directly and the relay is not asked for them: one test of the whole journey, outside services simulated and time controlled — 'engine/tests/&lt;redacted>.py' (AC-14, FR-02) (done)
- T17 [test] Scenario AC-15, The weekly link check checks relayed sources through the relay: one test of the whole journey, outside services simulated and time controlled — 'engine/tests/test_slice039_ac15_link_check.py' (AC-15, FR-12) (done)
- T18 [test] Scenario AC-16, The settings check reports a relay setting that is not true or false: one test of the whole journey through 'config_problems', outside services simulated and time controlled — 'engine/tests/test_slice039_ac16_relay_flag.py' (AC-16, FR-13) (done)
- T19 [test] Scenario AC-17, The settings check reports a relayed source with no relay address: one test of the whole journey through 'config_problems', outside services simulated and time controlled — 'engine/tests/test_slice039_ac17_no_relay_url.py' (AC-17, FR-14) (done)
- T20 [test] Scenario AC-18, The settings check reports a relay address it will not use: one test of the whole journey through 'config_problems', outside services simulated and time controlled — 'engine/tests/&lt;redacted>.py' (AC-18, FR-15, INV-09) (done)
- T21 [test] Scenario AC-19, The settings check refuses the relay for a Reddit source: one test of the whole journey through 'config_problems', outside services simulated and time controlled — 'engine/tests/test_slice039_ac19_reddit_relay.py' (AC-19, FR-16) (done)
- T22 [test] Scenario AC-20, A refresh with a relay address it will not use keeps the last good settings: one test of the whole journey through the refresh command, outside services simulated and time controlled — 'engine/tests/&lt;redacted>.py' (AC-20, FR-14, INV-09) (done)
- T23 [test] Scenario AC-21, The project's checks fail when a relayed source is missing from the relay's list: one test of 'relay_list_problems' on written files — 'engine/tests/&lt;redacted>.py' (AC-21, FR-17) (done)
- T24 [test] Scenario AC-22, The project's checks fail when the relay's list holds a link no relayed source uses: one test of 'relay_list_problems' on written files — 'engine/tests/&lt;redacted>.py' (AC-22, FR-18) (done)
- T25 [test] Scenario AC-23, The three newsletters are relayed and the relay's list matches them exactly: one test that reads the project's own 'feeds.yaml' and 'web/src/relay/relay-feeds.json' — 'engine/tests/&lt;redacted>.py' (AC-23, FR-19, INV-02) (done)
- T26 [test] Scenario AC-24, Each publish of the site carries the relay: one workflow test in the style of the SLICE-030 and SLICE-032 workflow tests, reusing 'engine/tests/refresh_workflow.py' — 'engine/tests/&lt;redacted>.py' (AC-24, FR-20, INV-08) (done)
- T27 [impl] Relayed reads end to end: the relay answers exactly one listed link (GET, one 'url' parameter, at most 2,048 characters, exact match) by asking the host once with the fixed identity and feed formats and nothing from the caller, following at most 5 redirects to https addresses only, stopping at 5,00… (cut) (done)
- T28 [impl] Relay settings checked: 'relay' becomes a strict true-or-false setting, 'relay_url_problem' and 'relay_setting_problems' judge the relay settings, 'load_config' refuses a source list with any of them (so the refresh keeps the last good settings) and the settings check reports each at its line — 'en… (cut) (done)
- T29 [impl] The weekly link check reads relayed sources through the relay: 'LinkFetcher.fetch' calls 'read_source_feed' — 'engine/src/feed_engine/link_check.py' (FR-12, AC-15, after T27) (done)
- T30 [impl] The relay's list and the source list kept identical, and the three newsletters relayed: 'relay_list_problems' and 'allowed_feeds'; 'feeds.yaml' gains 'relay_url' in settings, 'relay: true' on stealing-signals, clouded-judgement and fintech-business-weekly, and a header comment line explaining 'rela… (cut) (done)
- T31 [impl] Each Vercel publish carries the relay: the Vercel publish job LOCAL-031 added deploys 'api/relay.ts' and the relay's source files from the checkout together with the built site, in the project "feed", with no stored value given to the relay; 'vercel.json' declares 'api/relay.ts' as a function with… (cut) (done)
- R1-T01 [test] Reproduce the AC-24 finding: the deployment the publish sends to Vercel must hold the relay as a function at /api/relay. Put the relay's entry (the committed handler .github/vercel/relay-handler.cjs, which turns Vercel's Node request into the relay's Web request) and the relay's sources in a bundle… (cut) (done)
- R1-T02 [impl] Ship the relay as a function in what Vercel deploys: add .github/vercel/relay-handler.cjs, add the script's bundle-relay subcommand (bundles the handler with api/relay.ts and the relay's sources with one pinned esbuild release into .vercel/output/functions/api/relay.func/index.js and writes its .vc… (cut) (done)
- R2-T01 [test] Test that the relay contract's failure bodies and header notes equal what the relay sends (FR-05, FR-07, FR-08, FR-10, INV-05) — 'engine/tests/&lt;redacted>.py' (done)
- R2-T02 [contract] Give the relay contract the relay's four fixed failure bodies and say a host's own 403, 502 or 504 carries no failure header (FR-05, FR-07, FR-08, FR-10, INV-05) — 'contracts/relay/feed-relay.openapi.yaml' (done)
- R3-T01 [test] Reproduce the gap: the check-config command (and so config_problems) prints the relay list's problems. In a tmp folder holding feeds.yaml, interests.md and web/src/relay/relay-feeds.json, run main(['check-config','--config',&lt;feeds.yaml>]): with net-interest relay: true and its link not on the list,… (cut) (done)
- R3-T02 [impl] Wire relay_list_problems into config_problems so check-config, and every project check built on it, prints the relay list's two messages: when the source list has no problems of its own and web/src/relay/relay-feeds.json exists beside it (under the source list's folder), append relay_list_problems'… (cut) (done)
- R4-T01 [test] The relay's own answers and the host's passed-back answers carry X-Content-Type-Options: nosniff and Content-Security-Policy: sandbox; default-src 'none' (INV-05, FR-04, FR-08) — 'web/src/relay/relay-headers.test.ts' (done)
- R4-T02 [impl] Add the two safety headers to every answer the relay gives (INV-05, FR-04) — 'web/src/relay/relay.ts' (done)
- R4-T03 [test] The deployment folder holds only .vercel, and the AC-24 publish test asserts on the bundled function, not on copies of the relay's sources (FR-20) — 'engine/tests/test_slice041_hosting.py', 'engine/tests/&lt;redacted>.py' (done)
- R4-T04 [impl] Drop the relay-file copy loop and its comment from prepare (FR-20) — '.github/scripts/vercel-publish.sh' (done)
- R4-T05 [refactor] One shared relayRequestFor helper in standInFeedHost.ts replaces the copies of the relay query in the relay tests (AC-02, AC-03, AC-07, AC-10) — 'web/src/relay/relay-ac02-passes-back.test.ts', 'web/src/relay/relay-ac03-refuses.test.ts', 'web/src/relay/relay-ac07-limits.test.ts', 'web/src/relay/&lt;red… (cut) (done)

Architecture decisions in force when it was planned:

- ADR-0001: Use Python 3.12 for the engine and strict TypeScript for the web app (digest `c1c9c38501d0fd5f830db73c95bf2914518b2df54f90e652b070d7efc70845cf`)
- ADR-0002: Build the web app with React, Vite, Tailwind CSS and the shadcn/ui design system as a static PWA (digest `0dae4bd841e09b23dc628fbd03d481a0ef67afbabb1a2517bb9071260ad6a8e1`)
- ADR-0003: Keep engine state as JSON on a data branch and personal state in browser storage; no database (digest `a035bfb5b74e35971ba1a6bb67565f7968ecf0eb49996667318e52fd2571a309`)
- ADR-0004: Test with pytest, Vitest + Testing Library and a Playwright phone smoke test, always against fixtures (digest `35cefca395637e53cbc636c27316167b1b5eb5640e61436087636c3a231dc6bd`)
- ADR-0005: Run the engine on a GitHub Actions schedule and publish the static site to GitHub Pages from a public repo (digest `31273ecb9c53ec2d3555e535723eec1e7dad7232fbdb7e4c404ffd233cc14ec2`)
- ADR-0006: Lint and format with ruff and ESLint/Prettier, type-check strictly, and treat all feed and model text as untrusted (digest `b7396998372f1e0b2b04d74177084036afffb15e29f741e49e90a7036ad4d6d5`)
- ADR-0007: Score and summarize each new item once with Claude Haiku 5.5 using structured outputs, within hard cost caps (digest `7b9109fe1d192570dc1bb39642a2c858a2441580f39832151203ccdb51c58768`)
- ADR-0008: Fetch Reddit through its official API with an RSS fallback, and never link into the Reddit app (digest `4e862881332d217659c4de601d8cfc163fc743b75a5f414750d9a5a4084877c6`)
- ADR-0009: Rank by quality x freshness with engagement and coverage boosts, and put unseen items first on the device (digest `67d8b372f73bef3b0c326d09a18a77c0c3d5d3e194c30fc5aaef86465d4677a3`)
- ADR-0010: Make feed.json, described by contracts/feed.schema.json, the only interface between engine and web app (digest `40cafb56743a631d7f0ac9b1fa8b4e09d29acec89ad9e032263995e4fddb9840`)
- ADR-0011: Validate web test fixtures against the feed.json schema with Ajv (digest `b91589992e131c2ee4f47aed144f6f53fb39622c1a2d09e220ccb65aa000cd18`)
- ADR-0012: Read feeds that block GitHub through a small relay on Vercel (digest `a0053846235412cdb11a82f9a557200639b0d50753e717fab76804245eca4668`)
- ADR-0013: Publish Feed on Vercel, and keep keys in Vercel server functions (digest `3998cca34e850d55d419539293928448893830b875b33ff10e490f0a55694c2e`)

Exceptions to an architecture decision, recorded by a person:

- None.

## Verification

### Run 1 of 5: FAIL_WITH_EVIDENCE

Review loop 0, at commit `7a3bf6652e204bf677734f77b1d940f5790ec937`, recorded 2026-12-12T20:20:59+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-1/checks/AC-01/01-sh.log (SHA-256 `5bf2e2803fa4c73ae6cbe12172dbecac6c60b150f2e1c982c65ced4201f92eeb`); evidence/previous-1/checks/AC-01/driver.sh (SHA-256 `a2e266e15b18dd4ae1e4735e6f27140c73b5ee383d882226d1026c810d5f97df`); evidence/previous-1/checks/AC-01/exit-codes.json (SHA-256 `112ee5df9d46b6377766cb6e79023b3304cc9dd350ac7e51d0d5409dcfb2bfcb`); evidence/previous-1/checks/AC-01/feed.json (SHA-256 `04bbf3adc5ef4b1d690afbcf23572d41c3c601deeafca4d2cff2b02786456107`); evidence/previous-1/checks/AC-01/observed.txt (SHA-256 `6d3b452c6876ed8ebbd0989b0db2e4a909f2a814ef67b98edf54a67b74a64741`); evidence/previous-1/checks/AC-01/run.log (SHA-256 `8c1c24a9d958663ec0a3dc34ac019de175095ba3a815db2a0af88ab3cb850ec5`); evidence/previous-1/checks/AC-01/standin-log.jsonl (SHA-256 `942a898e68217093b3ebd5a7cada31cc1faa1452c31e51efdcda483f48d4fa2e`); evidence/previous-1/checks/AC-01/work/feeds.yaml (SHA-256 `b183ad33b208bad5a1f0f60c137cf32ffb48d43e9e55ae3da0e26bda28570951`); evidence/previous-1/checks/AC-01/work/out/feed.json (SHA-256 `04bbf3adc5ef4b1d690afbcf23572d41c3c601deeafca4d2cff2b02786456107`); evidence/previous-1/checks/AC-01/work/scenario.json (SHA-256 `043ec55fdcdb60ec6edf6eb2ed41bde3a099cb3c697966fa0da2de9b1c9e08df`); evidence/previous-1/checks/AC-01/work/standin.jsonl (SHA-256 `942a898e68217093b3ebd5a7cada31cc1faa1452c31e51efdcda483f48d4fa2e`); evidence/previous-1/checks/AC-01/work/state/items.json (SHA-256 `9c1891a8da0eb319079d5672ecba11daec53ed3cf1c4a071d137ccaa106a3555`).
- AC-02 (scenario): pass. Evidence: evidence/previous-1/checks/AC-02/driver.sh (SHA-256 `a6fe9c555198ce7f8c73a1b2b2bf80033a3ad6850d90dd2a0aa6b541fec9e386`); evidence/previous-1/checks/AC-02/observed.txt (SHA-256 `e1df9aaf9c2ab1d01cb63dd1f83b166d8085c594d99098feea1f81d5e3103dd3`); evidence/previous-1/checks/AC-02/response-1-body.xml (SHA-256 `6687d077ad52096ad268bbaf24159ebba79f0d4bb9a2ca84319902db6c284e45`); evidence/previous-1/checks/AC-02/response-1-headers.txt (SHA-256 `46819e9f8e80d35af2142bf233c125185ab85dc177759259ecadd15c3c6ae3c9`); evidence/previous-1/checks/AC-02/response-2-body.xml (SHA-256 `6687d077ad52096ad268bbaf24159ebba79f0d4bb9a2ca84319902db6c284e45`); evidence/previous-1/checks/AC-02/response-2-headers.txt (SHA-256 `46819e9f8e80d35af2142bf233c125185ab85dc177759259ecadd15c3c6ae3c9`); evidence/previous-1/checks/AC-02/run.log (SHA-256 `fa552f327e39247953e1562fad4956eb43239be1360fd6875ad43ed368141361`); evidence/previous-1/checks/AC-02/standin-log.jsonl (SHA-256 `f035d34ff8ea63fedf8b33d5ec373923c64eefa93eb7c5acf9987953b40bbfe2`); evidence/previous-1/checks/AC-02/work/b1.txt (SHA-256 `6687d077ad52096ad268bbaf24159ebba79f0d4bb9a2ca84319902db6c284e45`); evidence/previous-1/checks/AC-02/work/b2.txt (SHA-256 `6687d077ad52096ad268bbaf24159ebba79f0d4bb9a2ca84319902db6c284e45`); evidence/previous-1/checks/AC-02/work/h1.txt (SHA-256 `46819e9f8e80d35af2142bf233c125185ab85dc177759259ecadd15c3c6ae3c9`); evidence/previous-1/checks/AC-02/work/h2.txt (SHA-256 `46819e9f8e80d35af2142bf233c125185ab85dc177759259ecadd15c3c6ae3c9`); evidence/previous-1/checks/AC-02/work/relay.mjs (SHA-256 `acdeca3560111fd2a09e54d25a681cb4645e85571358c4d02ad1fa713fb68b42`); evidence/previous-1/checks/AC-02/work/scenario.json (SHA-256 `9d4236d8e949de2da381852457d69aefcdd65e981d4d4eaed61e8ba3480f3dc2`); evidence/previous-1/checks/AC-02/work/standin.jsonl (SHA-256 `f035d34ff8ea63fedf8b33d5ec373923c64eefa93eb7c5acf9987953b40bbfe2`).
- AC-03 (scenario): pass. Evidence: evidence/previous-1/checks/AC-03/case-1-other-link.txt (SHA-256 `bfcc1bf8cab78bab7b15f98cbd5053d78341cc20ed187afd78cb3d9a30d4be97`); evidence/previous-1/checks/AC-03/case-2-extra-query.txt (SHA-256 `bfcc1bf8cab78bab7b15f98cbd5053d78341cc20ed187afd78cb3d9a30d4be97`); evidence/previous-1/checks/AC-03/case-3-upper-case-scheme.txt (SHA-256 `bfcc1bf8cab78bab7b15f98cbd5053d78341cc20ed187afd78cb3d9a30d4be97`); evidence/previous-1/checks/AC-03/case-4-no-link.txt (SHA-256 `bfcc1bf8cab78bab7b15f98cbd5053d78341cc20ed187afd78cb3d9a30d4be97`); evidence/previous-1/checks/AC-03/case-5-link-twice.txt (SHA-256 `bfcc1bf8cab78bab7b15f98cbd5053d78341cc20ed187afd78cb3d9a30d4be97`); evidence/previous-1/checks/AC-03/case-6-link-and-list.txt (SHA-256 `bfcc1bf8cab78bab7b15f98cbd5053d78341cc20ed187afd78cb3d9a30d4be97`); evidence/previous-1/checks/AC-03/case-7-post-with-data.txt (SHA-256 `bfcc1bf8cab78bab7b15f98cbd5053d78341cc20ed187afd78cb3d9a30d4be97`); evidence/previous-1/checks/AC-03/case-8-link-3000-chars.txt (SHA-256 `bfcc1bf8cab78bab7b15f98cbd5053d78341cc20ed187afd78cb3d9a30d4be97`); evidence/previous-1/checks/AC-03/driver.sh (SHA-256 `5d33d3ac943191cf2537078ea96e357d037405d07a8402d45a8818a1dd0327d0`); evidence/previous-1/checks/AC-03/observed.txt (SHA-256 `6360c9b9ccaaf3f4b62dbd35d2f4c628f4537fbd958910ee37e05e065fd9c119`); evidence/previous-1/checks/AC-03/run.log (SHA-256 `ba6195011330531afac3e69e48e6a4c44d9ea123fa6beee726c6385500c0e440`); evidence/previous-1/checks/AC-03/standin-request-count.txt (SHA-256 `69309c784cbf738d27b529f299f3e4d3e66a863181fb2a100c276a411ccd375d`); evidence/previous-1/checks/AC-03/work/b1.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/previous-1/checks/AC-03/work/b2.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/previous-1/checks/AC-03/work/b3.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/previous-1/checks/AC-03/work/b4.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/previous-1/checks/AC-03/work/b5.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/previous-1/checks/AC-03/work/b6.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/previous-1/checks/AC-03/work/b7.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/previous-1/checks/AC-03/work/b8.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`).
- AC-04 (scenario): pass. Evidence: evidence/previous-1/checks/AC-04/01-sh.log (SHA-256 `1f88eae35847f356e73a95d9d50c8016beb077fd62b9ba44ce0592a607d42a04`); evidence/previous-1/checks/AC-04/driver.sh (SHA-256 `6c8f6f33147756f709007bdd74bcf4146e64a27abe9a83003c80b71eae921691`); evidence/previous-1/checks/AC-04/exit-codes.json (SHA-256 `fe7699356364424ca4b024d860455e692738e8206294b8cab53dc73910bbf7ea`); evidence/previous-1/checks/AC-04/feed.json (SHA-256 `b21a0f50604dffd6828655a677fed99415529d3475fd28808fc81fb0a7944be2`); evidence/previous-1/checks/AC-04/observed.txt (SHA-256 `286a854d50fcbba04b8dd6ac914864eced434823bf4f7dfdb2f4a1f57cd87098`); evidence/previous-1/checks/AC-04/run.log (SHA-256 `9d456c66bb39f8c189f71a44dbf13cef23494efaa6e17a5563013d310d073c64`); evidence/previous-1/checks/AC-04/standin-log.jsonl (SHA-256 `3b320fa66c2b431273a517bcc668f3b34c33b20c232c4f544c340e0001b3560d`); evidence/previous-1/checks/AC-04/work/feeds.yaml (SHA-256 `2abace79037def9a6ab7eeae5ac9ef8e13251a657cf02d7374e45b6c4027e001`); evidence/previous-1/checks/AC-04/work/out/feed.json (SHA-256 `b21a0f50604dffd6828655a677fed99415529d3475fd28808fc81fb0a7944be2`); evidence/previous-1/checks/AC-04/work/scenario.json (SHA-256 `5f07067ce937da617e292c94cade0d5a7692661e33ad4f012f475e93e7ed019b`); evidence/previous-1/checks/AC-04/work/standin.jsonl (SHA-256 `3b320fa66c2b431273a517bcc668f3b34c33b20c232c4f544c340e0001b3560d`); evidence/previous-1/checks/AC-04/work/state/items.json (SHA-256 `ff38c87b10e9ad183a41ded73b37e9ce50e136a3c46b03a60cb8e8d44dd45732`).
- AC-05 (scenario): pass. Evidence: evidence/previous-1/checks/AC-05/01-sh.log (SHA-256 `659d60fcc741021d588b9ce2715e912eb10a89f5ae0477c5760e103cb0dacc7e`); evidence/previous-1/checks/AC-05/driver.sh (SHA-256 `3217e4e0467b1157aa9abf76db42f6bc6b036bccd2f675f08aca6e519d126aab`); evidence/previous-1/checks/AC-05/exit-codes.json (SHA-256 `509877af6753981f038be6c69b4e1f8676b5c339b247e48b8481d4a39da97dce`); evidence/previous-1/checks/AC-05/feed.json (SHA-256 `df8c6469acdd5acdcbc006117270f1cdd7fd89c6e267cfe8af16192b352b71dd`); evidence/previous-1/checks/AC-05/observed.txt (SHA-256 `7c9a3f9224c175b3a9ce92614a3f02801298df3881156bfc87a0034e20c6835f`); evidence/previous-1/checks/AC-05/run.log (SHA-256 `d84afa8d69c8762f93c0f3c27463524ce3cebe013413061e4c0c56dafdb4d391`); evidence/previous-1/checks/AC-05/standin-log.jsonl (SHA-256 `46b0596e44c16999e96d10de5047e405f8936968df5910436f97df6d187cf486`); evidence/previous-1/checks/AC-05/work/feeds.yaml (SHA-256 `e2c71395c1e1620d92ddc9234a6df98e6bce12cec2dc6697d491810b9bef92c4`); evidence/previous-1/checks/AC-05/work/out/feed.json (SHA-256 `df8c6469acdd5acdcbc006117270f1cdd7fd89c6e267cfe8af16192b352b71dd`); evidence/previous-1/checks/AC-05/work/scenario.json (SHA-256 `110890fa284b1443e6e9b4a0f3f15f7ec14a44ffa57602ac84282906299a8495`); evidence/previous-1/checks/AC-05/work/standin.jsonl (SHA-256 `46b0596e44c16999e96d10de5047e405f8936968df5910436f97df6d187cf486`); evidence/previous-1/checks/AC-05/work/state/items.json (SHA-256 `683afba61e297ca01767237480473daf57ea5719a4f1b79060d7b93a6cdda01f`).
- AC-06 (scenario): pass. Evidence: evidence/previous-1/checks/AC-06/01-sh.log (SHA-256 `bc9bc41d21fd6c1859390af323cc0c757b7dd869fa20aa55ee91277967af358c`); evidence/previous-1/checks/AC-06/driver.sh (SHA-256 `d3c11e2ec42867ff1e266c7f1ab673ce578f3bc5b9c546e0c65aadc7894adc95`); evidence/previous-1/checks/AC-06/exit-codes.json (SHA-256 `d95f5d32171aed69bc6b6f12defbda0ea49da7e4e54747639704fec8d848fbf7`); evidence/previous-1/checks/AC-06/feed.json (SHA-256 `dd4e31ac4fcd924f90b19959dd60311c06c15a1179a77de5554e061555953100`); evidence/previous-1/checks/AC-06/observed.txt (SHA-256 `de6f8be054c99c16ef69e3382f3a799866013fcfc60fe4b7b18aa11a852f284b`); evidence/previous-1/checks/AC-06/run.log (SHA-256 `38f27ec0ab04c08d42cc777ad4cf16458ed8e3eee306b8f0198e9ec376cd3025`); evidence/previous-1/checks/AC-06/standin-log.jsonl (SHA-256 `f8ea4c8c35ebe038da6b641c54b021e5ad9ebc628d078d68e5180975dbbff469`); evidence/previous-1/checks/AC-06/work/feeds.yaml (SHA-256 `38890c4b03ab6036e0a2c3e2e26a403b2ffb0c8cc2f1d47d0e95cad4e3ae4d5c`); evidence/previous-1/checks/AC-06/work/out/feed.json (SHA-256 `dd4e31ac4fcd924f90b19959dd60311c06c15a1179a77de5554e061555953100`); evidence/previous-1/checks/AC-06/work/scenario.json (SHA-256 `379ee63cf0716390c293ce574ac93e11913ae0067bb2ea66c2542f5422e5208a`); evidence/previous-1/checks/AC-06/work/standin.jsonl (SHA-256 `f8ea4c8c35ebe038da6b641c54b021e5ad9ebc628d078d68e5180975dbbff469`); evidence/previous-1/checks/AC-06/work/state/items.json (SHA-256 `a7b65f6eaefd1b3ecd31d33d54187414ec24dc7597d33f3ee782d4a0526c1a0d`).
- AC-07 (scenario): pass. Evidence: evidence/previous-1/checks/AC-07/b1.txt (SHA-256 `38bbefca7bac5197ee285d08c64b660bb818c103085b5cd63cfbc591c6186f4c`); evidence/previous-1/checks/AC-07/b2.txt (SHA-256 `7f673215266d91da854e511a3ee685fec3052f3efc866536f0cdef7eaac7bb19`); evidence/previous-1/checks/AC-07/driver.sh (SHA-256 `e70b2a7a7d05bdd7cd7d18103eb6f208744e6e32cd8e254897170d5a89616b96`); evidence/previous-1/checks/AC-07/h1.txt (SHA-256 `1c5d4ee8ecc75164ebcd63e2faa16e51ff51ab473f50165bb6c62078867da0ce`); evidence/previous-1/checks/AC-07/h2.txt (SHA-256 `62519cd4879dbdbb1f6d099c901a8b2f4d630674d70b97e046f6a232067b2dea`); evidence/previous-1/checks/AC-07/observed.txt (SHA-256 `0d8cc8b760c06ddcdc56111f1f53408eda9758c62b88fadbb09d34f95bc12e67`); evidence/previous-1/checks/AC-07/run.log (SHA-256 `42e9aac3f4b8b9a62cf70a7632e48f1c15e31318c1aa2a521d0e2b7b9f84858e`); evidence/previous-1/checks/AC-07/standin-log.jsonl (SHA-256 `0024aed1f9bf04e0c8dca0787282134a2dcc30a841dab93932e0c2407638be36`); evidence/previous-1/checks/AC-07/t1.txt (SHA-256 `8b472eea6b9018100e262396fbf423a8234d20f0a582aa41404e86d61995ecdc`); evidence/previous-1/checks/AC-07/t2.txt (SHA-256 `732f15d06289840860add3a4b87a760cc84f63b953d45c17dc4c52f99ce2da77`); evidence/previous-1/checks/AC-07/work/b1.txt (SHA-256 `38bbefca7bac5197ee285d08c64b660bb818c103085b5cd63cfbc591c6186f4c`); evidence/previous-1/checks/AC-07/work/b2.txt (SHA-256 `7f673215266d91da854e511a3ee685fec3052f3efc866536f0cdef7eaac7bb19`); evidence/previous-1/checks/AC-07/work/h1.txt (SHA-256 `1c5d4ee8ecc75164ebcd63e2faa16e51ff51ab473f50165bb6c62078867da0ce`); evidence/previous-1/checks/AC-07/work/h2.txt (SHA-256 `62519cd4879dbdbb1f6d099c901a8b2f4d630674d70b97e046f6a232067b2dea`); evidence/previous-1/checks/AC-07/work/relay.mjs (SHA-256 `acdeca3560111fd2a09e54d25a681cb4645e85571358c4d02ad1fa713fb68b42`); evidence/previous-1/checks/AC-07/work/scenario.json (SHA-256 `de260cc3c73e8f64f2aa1bc5627446bd8897cd6339fb0d1f0e4b5ea934ebe335`); evidence/previous-1/checks/AC-07/work/standin.jsonl (SHA-256 `0024aed1f9bf04e0c8dca0787282134a2dcc30a841dab93932e0c2407638be36`); evidence/previous-1/checks/AC-07/work/t1.txt (SHA-256 `8b472eea6b9018100e262396fbf423a8234d20f0a582aa41404e86d61995ecdc`); evidence/previous-1/checks/AC-07/work/t2.txt (SHA-256 `732f15d06289840860add3a4b87a760cc84f63b953d45c17dc4c52f99ce2da77`).
- AC-08 (scenario): pass. Evidence: evidence/previous-1/checks/AC-08/01-sh.log (SHA-256 `97ef91b79a1705624f4d62d1bbbb002ffb54a16e29bf26f52492346af75cd087`); evidence/previous-1/checks/AC-08/driver.sh (SHA-256 `0a9b78b379736f3b14af21eb0053a623668eaa03135a4a0c1e2ee5e188226e35`); evidence/previous-1/checks/AC-08/exit-codes.json (SHA-256 `9c9e2ff89b60b3e025d80bb8b32c973ebc17a30b3718cc94233dc9178be4ca53`); evidence/previous-1/checks/AC-08/feed.json (SHA-256 `ba41f2e0d54cacfed43a009d734803de2aa7c3dab89c978bfcd907cba67650b7`); evidence/previous-1/checks/AC-08/observed.txt (SHA-256 `85ced7f66e20dc9c0d0e0b6f5c86f9aea47e55c5e59b32ac284055afba48d56d`); evidence/previous-1/checks/AC-08/run.log (SHA-256 `60267395b0bb51f82c4a7b001144e5210a191f161d7262fb84b7bacef83f74f9`); evidence/previous-1/checks/AC-08/standin-log.jsonl (SHA-256 `bc0160219d195bf7f5fb6764edc172e694125aa5f8b95d6ed4ff934ceb13087c`); evidence/previous-1/checks/AC-08/work/feeds.yaml (SHA-256 `2bf1cbd0fb2de04a971c4c514a057451a7f9251ebbd2f715ac1d1f8a206c87fd`); evidence/previous-1/checks/AC-08/work/out/feed.json (SHA-256 `ba41f2e0d54cacfed43a009d734803de2aa7c3dab89c978bfcd907cba67650b7`); evidence/previous-1/checks/AC-08/work/scenario.json (SHA-256 `a22e69bbc0a00c223f243e47c72c4c3e927ce951e959d5e0fb0408114eba184f`); evidence/previous-1/checks/AC-08/work/standin.jsonl (SHA-256 `bc0160219d195bf7f5fb6764edc172e694125aa5f8b95d6ed4ff934ceb13087c`); evidence/previous-1/checks/AC-08/work/state/items.json (SHA-256 `deab3e749ef88474b6a9971e26693b5fe4e558b06db463e455f8a2d49aea43ce`).
- AC-09 (scenario): pass. Evidence: evidence/previous-1/checks/AC-09/01-sh.log (SHA-256 `502892ecd5035eae7ad7971189c493b849e3167ebdb4853ef4d13b8ab901e11f`); evidence/previous-1/checks/AC-09/driver.sh (SHA-256 `5af9fca52ff9533f03d0051db727a0b695f98b5bc4e84abcea81d660356dedcd`); evidence/previous-1/checks/AC-09/exit-codes.json (SHA-256 `dbafb4db18474e9273504564fa9a343459a47b2eb3f03fef083f9ea926a56a85`); evidence/previous-1/checks/AC-09/feed.json (SHA-256 `5303bc20bf39fba0cddc7dd1d04cc1425855ad99ddcec14f99881e1921894ed1`); evidence/previous-1/checks/AC-09/observed.txt (SHA-256 `c56f80d6d67dafafb7aea80603c0695bb7685a0e91c1cb19e0cd82650d331d47`); evidence/previous-1/checks/AC-09/run.log (SHA-256 `60d21a83258c2331c135bf57d5f33f3e06e4eaf1ce9d8594726a1984214a2d92`); evidence/previous-1/checks/AC-09/standin-log-after.jsonl (SHA-256 `984765b6bc594f2e078a2995b69680783f2d6586dd65ade53a21eeda172c3d59`); evidence/previous-1/checks/AC-09/standin-log.jsonl (SHA-256 `984765b6bc594f2e078a2995b69680783f2d6586dd65ade53a21eeda172c3d59`); evidence/previous-1/checks/AC-09/work/feeds.yaml (SHA-256 `4740819c42d1b4a945016fc359ff42117cf5a64d0d236497df9fe30117c2d53c`); evidence/previous-1/checks/AC-09/work/out/feed.json (SHA-256 `5303bc20bf39fba0cddc7dd1d04cc1425855ad99ddcec14f99881e1921894ed1`); evidence/previous-1/checks/AC-09/work/scenario.json (SHA-256 `59bc57abd6d4f87bc512a5fbecda06b1d0237ae36df8531ac516ced84052cfe1`); evidence/previous-1/checks/AC-09/work/standin.jsonl (SHA-256 `984765b6bc594f2e078a2995b69680783f2d6586dd65ade53a21eeda172c3d59`); evidence/previous-1/checks/AC-09/work/state/items.json (SHA-256 `056402390b843a5ce0743fe20f9fc00f392fe3b10d508b1286623c85996fd32f`).
- AC-10 (scenario): pass. Evidence: evidence/previous-1/checks/AC-10/b1.txt (SHA-256 `7c551671fddca69054bcdf0648fb14279c6a29b8c5cb0c5dc7f1beb3b4681fe0`); evidence/previous-1/checks/AC-10/b2.txt (SHA-256 `c3de9738c33d9c485e863a692d4f4de14e9fa83df06ec0930c3034f8c1ff55cf`); evidence/previous-1/checks/AC-10/driver.sh (SHA-256 `0a8916534cbbe22fc8f340663db9f9a3a6add66863874f5735b998caa3c982f7`); evidence/previous-1/checks/AC-10/h1.txt (SHA-256 `1d94cab779f0bbeeb02521d881910f23c388dde2e0a7d2dec79b16dc953ace17`); evidence/previous-1/checks/AC-10/h2.txt (SHA-256 `2ad36c5f76481358204ce7c1af841a0b54d474c1e024317ef4a85222533535de`); evidence/previous-1/checks/AC-10/observed.txt (SHA-256 `33b90b5b5c019c410ffb124f17b6e5ab898d0da9501fdb04415c07ea2a1a7309`); evidence/previous-1/checks/AC-10/run.log (SHA-256 `c2cba622c278ec5c08e493f8c54a110442e05cd103604eb1ab140f6d62b535e8`); evidence/previous-1/checks/AC-10/second-host-request-count.txt (SHA-256 `06e9d52c1720fca412803e3b07c4b228ff113e303f4c7ab94665319d832bbfb7`); evidence/previous-1/checks/AC-10/standin-log.jsonl (SHA-256 `b9ad6d04b4e304a9db344274732f3463c89758c6c1285d08be56ddf31c67787e`); evidence/previous-1/checks/AC-10/work/b1.txt (SHA-256 `7c551671fddca69054bcdf0648fb14279c6a29b8c5cb0c5dc7f1beb3b4681fe0`); evidence/previous-1/checks/AC-10/work/b2.txt (SHA-256 `c3de9738c33d9c485e863a692d4f4de14e9fa83df06ec0930c3034f8c1ff55cf`); evidence/previous-1/checks/AC-10/work/count.txt (SHA-256 `06e9d52c1720fca412803e3b07c4b228ff113e303f4c7ab94665319d832bbfb7`); evidence/previous-1/checks/AC-10/work/h1.txt (SHA-256 `1d94cab779f0bbeeb02521d881910f23c388dde2e0a7d2dec79b16dc953ace17`); evidence/previous-1/checks/AC-10/work/h2.txt (SHA-256 `2ad36c5f76481358204ce7c1af841a0b54d474c1e024317ef4a85222533535de`); evidence/previous-1/checks/AC-10/work/relay.mjs (SHA-256 `acdeca3560111fd2a09e54d25a681cb4645e85571358c4d02ad1fa713fb68b42`); evidence/previous-1/checks/AC-10/work/scenario.json (SHA-256 `ead01923c9f6b16a47a76d2683b84e0ca612e8393c026a98c3908532750aedbd`); evidence/previous-1/checks/AC-10/work/standin.jsonl (SHA-256 `b9ad6d04b4e304a9db344274732f3463c89758c6c1285d08be56ddf31c67787e`).
- AC-11 (scenario): pass. Evidence: evidence/previous-1/checks/AC-11/01-sh.log (SHA-256 `9dcc802105bb055d6642cd37a954739ac13de5ee995b4431e11203c793f156e3`); evidence/previous-1/checks/AC-11/driver.sh (SHA-256 `f5910a65f83d05d02dc61824a8e87f50f4e91e1ab0266925362f9b1095bb9525`); evidence/previous-1/checks/AC-11/exit-codes.json (SHA-256 `c0a412d05b0edf6958242ca0b9dced9402f297009856dd06c1649b61de6c0a34`); evidence/previous-1/checks/AC-11/feed.json (SHA-256 `53fd5c52667b83cca5e09713c7ccafb13300150cb29173fcd1cb0fff4376ce94`); evidence/previous-1/checks/AC-11/observed.txt (SHA-256 `648f7a6326068c7397884a7138fd71f3023abe743920d1df3bd54ce7fa17e9e0`); evidence/previous-1/checks/AC-11/run.log (SHA-256 `bc372337c1bb5724965127da1cdce2812a31b00954106554f008bb6cb64ac989`); evidence/previous-1/checks/AC-11/standin-log.jsonl (SHA-256 `392e68281f15de4f65a683b0e4a15e9d012f9d08312ec0487feb73691ce4068e`); evidence/previous-1/checks/AC-11/work/feeds.yaml (SHA-256 `2bf1cbd0fb2de04a971c4c514a057451a7f9251ebbd2f715ac1d1f8a206c87fd`); evidence/previous-1/checks/AC-11/work/out/feed.json (SHA-256 `53fd5c52667b83cca5e09713c7ccafb13300150cb29173fcd1cb0fff4376ce94`); evidence/previous-1/checks/AC-11/work/scenario.json (SHA-256 `cee0a9ad7e2b98a70fb93c2260f5a5b2bd8152cf6b32a22b5489ac19128b3f96`); evidence/previous-1/checks/AC-11/work/standin.jsonl (SHA-256 `392e68281f15de4f65a683b0e4a15e9d012f9d08312ec0487feb73691ce4068e`); evidence/previous-1/checks/AC-11/work/state/items.json (SHA-256 `2db7d71f4be309123c7e80b617693fc7c7c71e9629d44426d9f81a07ab4a3dfb`).
- AC-12 (scenario): pass. Evidence: evidence/previous-1/checks/AC-12/01-sh.log (SHA-256 `a57119b41281166d145a364df5b5a407a6cf713b1af001b065779f755af96114`); evidence/previous-1/checks/AC-12/driver.sh (SHA-256 `34bce8089b9943d3b165b63c9dab4477305651e8ff01622887dc054b2139c533`); evidence/previous-1/checks/AC-12/exit-codes.json (SHA-256 `881d95f8487c67570a20996b8a449bfab806179498290879394d763062bf1017`); evidence/previous-1/checks/AC-12/feed.json (SHA-256 `2d258f1063caf6da4106e1ed8033faf95afb9c958fa871518f89ee50a7d97bc5`); evidence/previous-1/checks/AC-12/observed.txt (SHA-256 `3494131bcabd6ca3d2859ecdb75b307edc1e470dbd2eb8b2bf484f25db237154`); evidence/previous-1/checks/AC-12/run.log (SHA-256 `522d3632ccabca6b7ab6696a407496a48c54f00636e5c22c8b32074990d91253`); evidence/previous-1/checks/AC-12/standin-log.jsonl (SHA-256 `7f5f4e599cda86ae30db956327e64090729a899589e43f2ec1d9eba172802245`); evidence/previous-1/checks/AC-12/work/feeds.yaml (SHA-256 `b183ad33b208bad5a1f0f60c137cf32ffb48d43e9e55ae3da0e26bda28570951`); evidence/previous-1/checks/AC-12/work/out/feed.json (SHA-256 `2d258f1063caf6da4106e1ed8033faf95afb9c958fa871518f89ee50a7d97bc5`); evidence/previous-1/checks/AC-12/work/scenario.json (SHA-256 `e2673fffcc3465128459fb73eabf3f94c03ce7e1fd5851ecc804345877a6399f`); evidence/previous-1/checks/AC-12/work/standin.jsonl (SHA-256 `7f5f4e599cda86ae30db956327e64090729a899589e43f2ec1d9eba172802245`); evidence/previous-1/checks/AC-12/work/state/items.json (SHA-256 `ed081a90026a331df09bdb2afb846c69876040bfff2c818e176de9eec1fcfb4b`).
- AC-13 (scenario): pass. Evidence: evidence/previous-1/checks/AC-13/01-sh.log (SHA-256 `705b676870a238f1ebb0283c8d576bbd77cf9eb255511ed266a2e4265daf19cf`); evidence/previous-1/checks/AC-13/driver.sh (SHA-256 `734b1165575edf99b2b1552f944065023c367d3a240958264d4ad8de82c4d17a`); evidence/previous-1/checks/AC-13/exit-codes.json (SHA-256 `133a66ccf49d8476a7f022361accec784fca0ed8e7a38925e76d4893fed78fc0`); evidence/previous-1/checks/AC-13/feed.json (SHA-256 `927c8ea6dba4a45ad67b798ae88770be57f1a6f365ef303cfd86bbd2f772d468`); evidence/previous-1/checks/AC-13/observed.txt (SHA-256 `05529727f856c87044683479ed8089fbcec7dd73510cbf9d9f92cbc527cfa435`); evidence/previous-1/checks/AC-13/run.log (SHA-256 `ae4a69add400674f84fe6263ff535678b8a9831975cc07fda1e31b06d433b48b`); evidence/previous-1/checks/AC-13/standin-log.jsonl (SHA-256 `62a34c831b1ed75cf2fd20665a1f073d459294509de4a1642a10dea83551c210`); evidence/previous-1/checks/AC-13/work/feeds.yaml (SHA-256 `ff7ba563254caeaf6f8bec41861b0c2f948fbe66f3b0fb48c21453339152e152`); evidence/previous-1/checks/AC-13/work/out/feed.json (SHA-256 `927c8ea6dba4a45ad67b798ae88770be57f1a6f365ef303cfd86bbd2f772d468`); evidence/previous-1/checks/AC-13/work/scenario.json (SHA-256 `1f13a794deb0ba1a4489402bcc6aecbec83244c0c11127639c13746cdf7d7596`); evidence/previous-1/checks/AC-13/work/standin.jsonl (SHA-256 `62a34c831b1ed75cf2fd20665a1f073d459294509de4a1642a10dea83551c210`); evidence/previous-1/checks/AC-13/work/state/items.json (SHA-256 `8996b3cc80fe2bc89c3cc67e75dbfa5f07aea4a7cb63cd9191c20bf852b03a42`).
- AC-14 (scenario): pass. Evidence: evidence/previous-1/checks/AC-14/01-sh.log (SHA-256 `e13b5a7c5ec89e618387b5e834f7902ae1a957ba62256b5e9865cafce59774f9`); evidence/previous-1/checks/AC-14/driver.sh (SHA-256 `ae85688e43b67fba4ab1f477a9c7f2d16b20a4831580b29161c7b0384917f955`); evidence/previous-1/checks/AC-14/exit-codes.json (SHA-256 `f728cb006e9acfb34f6bf28ec629ac9f80a90fa6da2cc1fc9eeb7544239fc9aa`); evidence/previous-1/checks/AC-14/feed.json (SHA-256 `4681054cb870a8ef749df820cf32dd417c64de0034cd0290718562c9aabec15e`); evidence/previous-1/checks/AC-14/observed.txt (SHA-256 `42021aa5f510233753acca0f52e98b83d2454567423ba047fbcd96f7c4cc8ea8`); evidence/previous-1/checks/AC-14/run.log (SHA-256 `632c989d84ef3ee5f481ba18da68a271fc93920149bba461da99b7498ead393c`); evidence/previous-1/checks/AC-14/standin-log.jsonl (SHA-256 `3fa7fcd10f9cc36a70c876c81b598e8d101efb631b4db90db30f2f2d8b914b30`); evidence/previous-1/checks/AC-14/work/feeds.yaml (SHA-256 `b03e150219e5caffe54be2d95104e11cacd1c7bda8308f4d240468f627d1303a`); evidence/previous-1/checks/AC-14/work/out/feed.json (SHA-256 `4681054cb870a8ef749df820cf32dd417c64de0034cd0290718562c9aabec15e`); evidence/previous-1/checks/AC-14/work/scenario.json (SHA-256 `105c0cecb7f51c5e63fd0315c9908562b954ed457a8b682a33abde7edfe29cd2`); evidence/previous-1/checks/AC-14/work/standin.jsonl (SHA-256 `3fa7fcd10f9cc36a70c876c81b598e8d101efb631b4db90db30f2f2d8b914b30`); evidence/previous-1/checks/AC-14/work/state/items.json (SHA-256 `f08fdc6f37c5ef84fb7eb351531b51e93181f188d31b0e44d85f4effd3763ef3`).
- AC-15 (scenario): pass. Evidence: evidence/previous-1/checks/AC-15/01-sh.log (SHA-256 `7d6bdcece97b879c524718993dce9e180acf224fb917d5dc4361651cb5454580`); evidence/previous-1/checks/AC-15/driver.sh (SHA-256 `67fb348074d88c7f39ee86c32d9424f66369a3191a6bfab97f5cede868a14814`); evidence/previous-1/checks/AC-15/exit-codes.json (SHA-256 `043727aa6d6934e9d04df3aa1fd0c7047aeb094624a284bc470542180bd63692`); evidence/previous-1/checks/AC-15/links-output.txt (SHA-256 `0014e471ae1792dcfd318fe61448094f8bfd5304406ae6178dd8367a9a066d46`); evidence/previous-1/checks/AC-15/observed.txt (SHA-256 `85d17c29823693f4d03fd58265c09ad4cb5cd02e6337b35245058623301b693b`); evidence/previous-1/checks/AC-15/run.log (SHA-256 `e75e000521b77ebf9033268f6bf1fd5b8c2dc0ff46689d35c7848f1cec6f455f`); evidence/previous-1/checks/AC-15/standin-log.jsonl (SHA-256 `30b791f8ef7bdcadeddeebce52a5450ebdf22b3de2af7819394118ea80801153`); evidence/previous-1/checks/AC-15/work/feeds.yaml (SHA-256 `d9104b2d12a910a589e0ee74118c618e89b4c313590edcd55cbee515feda2a2d`); evidence/previous-1/checks/AC-15/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-1/checks/AC-15/work/links.out (SHA-256 `0014e471ae1792dcfd318fe61448094f8bfd5304406ae6178dd8367a9a066d46`); evidence/previous-1/checks/AC-15/work/scenario.json (SHA-256 `d90a051c486140499c5495d9d67f92b993811d85fb00fda6839330d716b219b0`); evidence/previous-1/checks/AC-15/work/standin.jsonl (SHA-256 `30b791f8ef7bdcadeddeebce52a5450ebdf22b3de2af7819394118ea80801153`); evidence/previous-1/checks/AC-15/work/summary.md (SHA-256 `37d6a3e495ef9977cb9d21be6a5057b0e1fc913990a2c8fdd7c09d9cf0b56038`).
- AC-16 (scenario): pass. Evidence: evidence/previous-1/checks/AC-16/01-sh.log (SHA-256 `1772f539b56a5743cb1af499de1551bfc0222f5c0b9ba1a75e1087bc7f9a5d11`); evidence/previous-1/checks/AC-16/driver.sh (SHA-256 `ac8da580a2ab200bd4a971527d937f42bd7cc463b845f42723102bfa977b6d75`); evidence/previous-1/checks/AC-16/exit-codes.json (SHA-256 `acda4b76f5fd60b1b94601136c3ba335d75b8bdf6027b0db70b34b2195c009ae`); evidence/previous-1/checks/AC-16/observed.txt (SHA-256 `76c38e2f7537e31e9270b8f9476b6b6db7c0422d6122e16867a9ce5d479c9422`); evidence/previous-1/checks/AC-16/run.log (SHA-256 `ab5d0ac15aea474eef96c6d463f0429afde1e848c995cb10c7e43f9ea1b514b9`); evidence/previous-1/checks/AC-16/work/cc.out (SHA-256 `f773b1674b19190f1f51e465105a8e0b8eaeb4b379bc7c899e4e12c810b4a180`); evidence/previous-1/checks/AC-16/work/feeds.yaml (SHA-256 `6673cc53ff55e8f6c5823c3801721cea95a0de7f51b1febf173a71696d33c571`); evidence/previous-1/checks/AC-16/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`).
- AC-17 (scenario): pass. Evidence: evidence/previous-1/checks/AC-17/01-sh.log (SHA-256 `da0242cd721af2aa165da5df720038ed547d792f30f89f6445c3749179bb0299`); evidence/previous-1/checks/AC-17/driver.sh (SHA-256 `0038d38d9aa23214fbc9e8d11665beeab29a2646c498dd78f3d4fd0b5c6573f2`); evidence/previous-1/checks/AC-17/exit-codes.json (SHA-256 `8bf8814b3eec7859d2c1f16e27582701123e1353cca5f19528f561db3f8b5cfe`); evidence/previous-1/checks/AC-17/observed.txt (SHA-256 `e2fa639d7d23f59c944ef693022c7024b98686cf6f78061345fb765d0eb5e609`); evidence/previous-1/checks/AC-17/run.log (SHA-256 `ca46cd9a8f9e855ab7fd210039504e8d46c76bfd3d1a38bc39aef61b98f9d1f7`); evidence/previous-1/checks/AC-17/work/cc.out (SHA-256 `6c823ea1c8584515ffee0a9c9f4164ab12b8d2d3f979e86eb1edb9dd8386a237`); evidence/previous-1/checks/AC-17/work/feeds.yaml (SHA-256 `a855e3f2f92d06fea2a1308fe6d969528b9ae6d8eee369c405b80fa94cf213bc`); evidence/previous-1/checks/AC-17/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`).
- AC-18 (scenario): pass. Evidence: evidence/previous-1/checks/AC-18/01-sh.log (SHA-256 `da9505749ddc2e42ff9d31e53a58180c1b0eab91188e960de578d7490211a497`); evidence/previous-1/checks/AC-18/02-sh.log (SHA-256 `da9505749ddc2e42ff9d31e53a58180c1b0eab91188e960de578d7490211a497`); evidence/previous-1/checks/AC-18/03-sh.log (SHA-256 `ee77b09727f27a1a0b6cad9a88f2fb010dbc35557b7246dec26eb4cafe9f40f4`); evidence/previous-1/checks/AC-18/04-sh.log (SHA-256 `da9505749ddc2e42ff9d31e53a58180c1b0eab91188e960de578d7490211a497`); evidence/previous-1/checks/AC-18/05-sh.log (SHA-256 `da9505749ddc2e42ff9d31e53a58180c1b0eab91188e960de578d7490211a497`); evidence/previous-1/checks/AC-18/case-1-output.txt (SHA-256 `b48e901fe3c125fb14f8baaf8527b3d2dcbd598842b22af10f13093bcb931ffb`); evidence/previous-1/checks/AC-18/case-2-output.txt (SHA-256 `b48e901fe3c125fb14f8baaf8527b3d2dcbd598842b22af10f13093bcb931ffb`); evidence/previous-1/checks/AC-18/case-3-output.txt (SHA-256 `b48e901fe3c125fb14f8baaf8527b3d2dcbd598842b22af10f13093bcb931ffb`); evidence/previous-1/checks/AC-18/case-4-output.txt (SHA-256 `b48e901fe3c125fb14f8baaf8527b3d2dcbd598842b22af10f13093bcb931ffb`); evidence/previous-1/checks/AC-18/case-5-output.txt (SHA-256 `b48e901fe3c125fb14f8baaf8527b3d2dcbd598842b22af10f13093bcb931ffb`); evidence/previous-1/checks/AC-18/driver.sh (SHA-256 `a8aa0361670441cb8e6df252eae98cc3bcddf7ab561041ceb428d76cc588a0b6`); evidence/previous-1/checks/AC-18/exit-codes.json (SHA-256 `32552f8a9e08ce7bba250be436950ac004e071e48f869f68590d7401bab23d67`); evidence/previous-1/checks/AC-18/observed.txt (SHA-256 `1b0fdc309d04aa66c6703fe8557039e6b19c30768afb9b17c8368e5468ef96ce`); evidence/previous-1/checks/AC-18/run.log (SHA-256 `b9507f2749d74d42d45fe427f9007f34881e4e335581b821c895fe666e4455c4`); evidence/previous-1/checks/AC-18/work/cc.out (SHA-256 `b48e901fe3c125fb14f8baaf8527b3d2dcbd598842b22af10f13093bcb931ffb`); evidence/previous-1/checks/AC-18/work/feeds.yaml (SHA-256 `2c2f5dca6fe5264896199f8317b7c7b590ad97af6a3b8aaa7edea6e902a5a3f9`); evidence/previous-1/checks/AC-18/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`).
- AC-19 (scenario): pass. Evidence: evidence/previous-1/checks/AC-19/01-sh.log (SHA-256 `4922de5b3a3b83de360ac54d6aa525ad9d20b289402f548941f033fc98dc5dbd`); evidence/previous-1/checks/AC-19/driver.sh (SHA-256 `ef05e3bbcb514b9a463f83a61922b922dc5a9f897c641b17b8d3e02a6f755835`); evidence/previous-1/checks/AC-19/exit-codes.json (SHA-256 `ac9041641108b4ec011a8680f659232b30d97174053b7425ac97a9b590e73404`); evidence/previous-1/checks/AC-19/observed.txt (SHA-256 `53d1b92210108392c07e68c84c35f55fed169958082cea2cc4873efe05ad0daf`); evidence/previous-1/checks/AC-19/run.log (SHA-256 `cc4a2bbf946231fd62f18755f61c49d994fd5d6189eb255e0ad69fed60b7bc6b`); evidence/previous-1/checks/AC-19/work/cc.out (SHA-256 `ed049e3f63d7dc5cfcaabfaac305227521c9233f095e09d3da7702cbcfd83ffa`); evidence/previous-1/checks/AC-19/work/feeds.yaml (SHA-256 `432b9c3280df04bd8c3ab2a71e61acda321a217c8a3a1dbce457a1d01bb563ae`); evidence/previous-1/checks/AC-19/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`).
- AC-20 (scenario): pass. Evidence: evidence/previous-1/checks/AC-20/01-sh.log (SHA-256 `67617f4140d183a7ad51f768070737297407e9407d172f9b009aa70c7bd51c0f`); evidence/previous-1/checks/AC-20/02-sh.log (SHA-256 `defc9949df8575cb6826913a324362c6269e77c21184ee6a67b1cf717346fdba`); evidence/previous-1/checks/AC-20/driver.sh (SHA-256 `8fa773be08b65d64816ba54f6735e96c88a5f063f814194e3c7de4def7d35263`); evidence/previous-1/checks/AC-20/exit-codes.json (SHA-256 `1e676d51669b80a9badc1f727a95bb6ede848446857350766556bee2953c593d`); evidence/previous-1/checks/AC-20/feed.json (SHA-256 `021853304e303a1d4dfed6a3ce26008f2341b36aac0f9fa35ca1ade3dbc8a75c`); evidence/previous-1/checks/AC-20/first-feed.json (SHA-256 `58143c94f9d9abb8a3ee0e491fc6e5f672603a718a19a11d39879fa785e0323c`); evidence/previous-1/checks/AC-20/observed.txt (SHA-256 `357be66a3364617a9a3233df9cedab9492465e42001a5bcffa09fb5cec80e119`); evidence/previous-1/checks/AC-20/run.log (SHA-256 `910af9c96c7da37eede097a4d6680707065b83dd3ed8c6c5dd25b5f09de9c2de`); evidence/previous-1/checks/AC-20/second-feed.json (SHA-256 `021853304e303a1d4dfed6a3ce26008f2341b36aac0f9fa35ca1ade3dbc8a75c`); evidence/previous-1/checks/AC-20/standin-log.jsonl (SHA-256 `715d51d596b19747190bfc52807e0fbf1bc7a4e615d7a7f921d6159133c05b31`); evidence/previous-1/checks/AC-20/work/feeds.yaml (SHA-256 `d5b446730ade6d866c25e2a54b6aad8cea0d684589522019185244cfe6776876`); evidence/previous-1/checks/AC-20/work/first-feed.json (SHA-256 `58143c94f9d9abb8a3ee0e491fc6e5f672603a718a19a11d39879fa785e0323c`); evidence/previous-1/checks/AC-20/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-1/checks/AC-20/work/out/feed.json (SHA-256 `021853304e303a1d4dfed6a3ce26008f2341b36aac0f9fa35ca1ade3dbc8a75c`); evidence/previous-1/checks/AC-20/work/scenario.json (SHA-256 `5c9764724910e05d5a8c202c4159bba8661e1eb753d4cd9c6dc6c3e0fb435b97`); evidence/previous-1/checks/AC-20/work/standin.jsonl (SHA-256 `715d51d596b19747190bfc52807e0fbf1bc7a4e615d7a7f921d6159133c05b31`); evidence/previous-1/checks/AC-20/work/state/items.json (SHA-256 `6c8873eb529b0b20ee9503f4e57a3978c4001491906901a52783e23ffb33706b`).
- AC-21 (scenario): pass. Evidence: evidence/previous-1/checks/AC-21/01-sh.log (SHA-256 `60a1658f2dba6015cfd9b4e37482e7077474d9a29e86f3b4ed7658280c8f3f9e`); evidence/previous-1/checks/AC-21/driver.sh (SHA-256 `4c935660d829a6fd52afa430baeb578264358d178d0218ab15ed4f54c83f25df`); evidence/previous-1/checks/AC-21/edited-line.txt (SHA-256 `6cfde3b5ff98f1dc4e12a8472800a83dad18b4406c594a10b8c39633666d31b9`); evidence/previous-1/checks/AC-21/exit-codes.json (SHA-256 `fea157661b23d39dd6aa0a420c3c6a4eb44e93e8ba605818fde5f7ad8b701688`); evidence/previous-1/checks/AC-21/observed.txt (SHA-256 `8a91ca2ca42ccf83da2d7c079f7809c0600206b25ea575ef47a637e3b5aaa41c`); evidence/previous-1/checks/AC-21/project-check-output.txt (SHA-256 `1fc5426543ac1ea4e6e917f54671979df78cab81106ad8fb96d59fc090af2c7b`); evidence/previous-1/checks/AC-21/run.log (SHA-256 `12b41e10fa1a340ee9503621e878dfdcbffbaf3a42f00a002ed3a87967968154`); evidence/previous-1/checks/AC-21/work/cc.out (SHA-256 `1fc5426543ac1ea4e6e917f54671979df78cab81106ad8fb96d59fc090af2c7b`); evidence/previous-1/checks/AC-21/work/edit.txt (SHA-256 `6cfde3b5ff98f1dc4e12a8472800a83dad18b4406c594a10b8c39633666d31b9`); evidence/previous-1/checks/AC-21/work/proj/feeds.yaml (SHA-256 `5bdb597b7331064231f60b770fa71f22088841ac263e3b94cebc4dd0a50cec9b`); evidence/previous-1/checks/AC-21/work/proj/relay-feeds.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`).
- AC-22 (scenario): pass. Evidence: evidence/previous-1/checks/AC-22/01-sh.log (SHA-256 `c3b3c55f6e00da7cfda0a2e4d4815c35fe6e5bb05b3837f7b77b78ef52a63616`); evidence/previous-1/checks/AC-22/driver.sh (SHA-256 `6157d0a91c43c60c621d50d57e6d6c29449a4bbc2d97746ce3aee71057f2da4b`); evidence/previous-1/checks/AC-22/edited-list.json (SHA-256 `85226c6d2b353ec76c071c212730e7580bda35772c8fa5a49ea7c0d0a5d0764d`); evidence/previous-1/checks/AC-22/exit-codes.json (SHA-256 `35fbb3b41804736dfc1fb55f883928ca83143a616239aa2e0062b5cdafee60d3`); evidence/previous-1/checks/AC-22/observed.txt (SHA-256 `eaaede02bf862ee6faabeaf62ad145f76e7ac769746316e54cfdffbac4e63eb8`); evidence/previous-1/checks/AC-22/project-check-output.txt (SHA-256 `06885e8389f1564a5ad1c5b4e58288049ae5392cd26faef274fd4bf356db2773`); evidence/previous-1/checks/AC-22/run.log (SHA-256 `3b3a974b91d2316126aea4c5b0324493f7033a30d1e31056c369838582596e44`); evidence/previous-1/checks/AC-22/work/cc.out (SHA-256 `06885e8389f1564a5ad1c5b4e58288049ae5392cd26faef274fd4bf356db2773`); evidence/previous-1/checks/AC-22/work/proj/feeds.yaml (SHA-256 `2dcddb2030487594cb65550f80d95e9fa8fe59ae80f2a3189f267eba37155ea0`); evidence/previous-1/checks/AC-22/work/proj/relay-feeds.json (SHA-256 `85226c6d2b353ec76c071c212730e7580bda35772c8fa5a49ea7c0d0a5d0764d`).
- AC-23 (scenario): pass. Evidence: evidence/previous-1/checks/AC-23/01-sh.log (SHA-256 `6938436e40f2ccd4c174ac5dd5d3b7db6f33fa0e26eb7f9c9d27a63a4c980590`); evidence/previous-1/checks/AC-23/02-sh.log (SHA-256 `ec1758e9fef4481b43d7252f80a980f6d183ccc29119c67d5589772281bfa6dc`); evidence/previous-1/checks/AC-23/driver.sh (SHA-256 `1dd8bcdc2851a532b7d1c43e96eba2007a786d763008ea018cdc213b1cc9b806`); evidence/previous-1/checks/AC-23/exit-codes.json (SHA-256 `9850d04831cd2547412914449daeecfd9e7531690c0d3665309226964250fc2c`); evidence/previous-1/checks/AC-23/feeds-relay-lines.txt (SHA-256 `b43fcbabfa13a6d06a2e5cb5995288d3042919321c6a631d652e24fbe441fdee`); evidence/previous-1/checks/AC-23/observed.txt (SHA-256 `38261588db3e75f0d17981c1bfcd0a6c9239c6fcd8179b8c20c7e12f5286de57`); evidence/previous-1/checks/AC-23/relay-feeds.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`); evidence/previous-1/checks/AC-23/run.log (SHA-256 `48e7bf64e48da25552c9b969a4a5c5e445100cc83b8f6f8d678dd8ffe39fdf0c`); evidence/previous-1/checks/AC-23/work/cc.out (SHA-256 `bd82d51f87d976af876a2b8bb5611a43c1e017ca686e79fa5454a8fb6c69f44a`); evidence/previous-1/checks/AC-23/work/relay-lines.txt (SHA-256 `b43fcbabfa13a6d06a2e5cb5995288d3042919321c6a631d652e24fbe441fdee`); evidence/previous-1/checks/AC-23/work/rl.out (SHA-256 `ef01903b7a1e48d2634e81dda5ef02c53262c56f53fa5fd2db3df8edcdc6cb02`).
- AC-24 (scenario): fail. Ran 'vercel-publish.sh prepare' on a built site. The relay's files (api/relay.ts, web/src/relay/*, vercel.json) are copied beside .vercel/, not into it, and the deploy step runs 'vercel deploy --prebuilt' from OUT_DIR, which sends only .vercel/output. The prebuilt output holds only static files and… (cut) Evidence: evidence/previous-1/checks/AC-24/01-bash.log (SHA-256 `99da71eb43c0074a51db09de4079c9ab78224b5cfde0bb96afee0f77a66b9fed`); evidence/previous-1/checks/AC-24/02-sh.log (SHA-256 `497fd9eaf31b69b8ecaf1e1da25ed81def30dc8f485af68382aea0dd3d165ea5`); evidence/previous-1/checks/AC-24/deployed-api-relay.ts (SHA-256 `65a1a572e7f0d46f3610c984da5e65f20a777c69d95bd411e7cc26c3e9b43071`); evidence/previous-1/checks/AC-24/deployed-vercel.json (SHA-256 `6976f770faa6afed923ddb414cd06f4633477ae042067f676b6e4dc8fcbdccfe`); evidence/previous-1/checks/AC-24/deployment-files.txt (SHA-256 `dda3fc83794c5dec691385d46e2972df6f62e77db80b94a28aee2182e0f19be3`); evidence/previous-1/checks/AC-24/driver.sh (SHA-256 `0691d2dee588ae0e6a0b3599bf78fbf6c20f6369479854130a169b799bf49aee`); evidence/previous-1/checks/AC-24/exit-codes.json (SHA-256 `e6d3fa0e5baedbea050c9ddacc393aedce65d4739bedf6b9bbc735016cb7efee`); evidence/previous-1/checks/AC-24/how-the-publish-deploys.txt (SHA-256 `8c21609af493bdabcc88e792f99080f3931aea72b14f42893a0de05c201f0ea2`); evidence/previous-1/checks/AC-24/observed.txt (SHA-256 `d8b983d917f9bd1793dde0c48663fc9a590d18872657291e82bcc7d14b3437af`); evidence/previous-1/checks/AC-24/run.log (SHA-256 `ced485275e3d300ccf72ebd5a9bce99ca2e2a30537dba3326134b8d0e990f2d8`); evidence/previous-1/checks/AC-24/vercel-dir-files.txt (SHA-256 `558e4cb37c1f21eecabb191186b21179d5a73008a233c59780bfec0c5933bf56`); evidence/previous-1/checks/AC-24/work/deploy-cmd.txt (SHA-256 `8c21609af493bdabcc88e792f99080f3931aea72b14f42893a0de05c201f0ea2`); evidence/previous-1/checks/AC-24/work/deploy/.vercel/output/config.json (SHA-256 `02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84`); evidence/previous-1/checks/AC-24/work/deploy/.vercel/output/static/assets/app.js (SHA-256 `73cb3858a687a8494ca3323053016282f3dad39d42cf62ca4e79dda2aac7d9ac`); evidence/previous-1/checks/AC-24/work/deploy/.vercel/output/static/index.html (SHA-256 `944b292b2287c47e6387cdb33eda069b5f4c25443cd8a7dc98caf6266ea4da41`); evidence/previous-1/checks/AC-24/work/deploy/api/relay.ts (SHA-256 `65a1a572e7f0d46f3610c984da5e65f20a777c69d95bd411e7cc26c3e9b43071`); evidence/previous-1/checks/AC-24/work/deploy/vercel.json (SHA-256 `6976f770faa6afed923ddb414cd06f4633477ae042067f676b6e4dc8fcbdccfe`); evidence/previous-1/checks/AC-24/work/deploy/web/src/relay/relay-feeds.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`); evidence/previous-1/checks/AC-24/work/deploy/web/src/relay/relay.ts (SHA-256 `406d71b3f8a45ed0de16a4be8deda9e75ccc514d301e6f314004e18638db31b1`); evidence/previous-1/checks/AC-24/work/files.txt (SHA-256 `dda3fc83794c5dec691385d46e2972df6f62e77db80b94a28aee2182e0f19be3`).
- R1 (matrix rule): pass. Evidence: evidence/previous-1/checks/R1/tests.log (SHA-256 `765b8f502c32fdb566dc4ff6e80a0f731b86ef4b519f10d848ccbd23bc3d17e9`).
- R2 (matrix rule): pass. Evidence: evidence/previous-1/checks/R2/tests.log (SHA-256 `ad40d8c6222cef3783430c00fb1d532c20d22d80cd2e5b96593dddc846b45749`).
- R3 (matrix rule): pass. Evidence: evidence/previous-1/checks/R3/tests.log (SHA-256 `4ba3c40be557f0bb53a6c5915241bedd4b24ab0b41de7057e31f772954f310d8`).
- R4 (matrix rule): pass. Evidence: evidence/previous-1/checks/R4/tests.log (SHA-256 `9668d902871f6199df7ab204b6c557715475b4828adc79741d5f55b62a66e4d3`).
- R5 (matrix rule): pass. Evidence: evidence/previous-1/checks/R5/tests.log (SHA-256 `5c2d271cd81a361f58181c220a81df1794612282c394b2a7f1b85f5d0ed6fba0`).
- R6 (matrix rule): pass. Evidence: evidence/previous-1/checks/R6/tests.log (SHA-256 `288a4435f722fd672d7d7aba202db6cca05f6e22eb9234ecd1a25052daff892c`).
- R7 (matrix rule): pass. Evidence: evidence/previous-1/checks/R7/tests.log (SHA-256 `564565f94714e8bc250b8e45422ad7f624d594b22a9de1b46e907299ebfb8e59`).
- R8 (matrix rule): pass. Evidence: evidence/previous-1/checks/R8/tests.log (SHA-256 `57b82f7ee6d61238e8c658e57e3734450d60dd300de32b6d44c5f146a478fefe`).
- R9 (matrix rule): pass. Evidence: evidence/previous-1/checks/R9/tests.log (SHA-256 `b008d0fda4e3ad29a6c8342fe1aaaa5ce0450fae928297fcb6e108ddcd8fab91`).
- R10 (matrix rule): pass. Evidence: evidence/previous-1/checks/R10/tests.log (SHA-256 `6152b4ecd626ab5af6eacafd9913faefe20e828a61ead6cf18cc0b869daa5bc4`).
- R11 (matrix rule): pass. Evidence: evidence/previous-1/checks/R11/tests.log (SHA-256 `13f3f0a4638ae11ae4aca919902c9c0069e32a3b233ef32f1126d12d1dbb9b93`).
- R12 (matrix rule): pass. Evidence: evidence/previous-1/checks/R12/tests.log (SHA-256 `ef1916c0e58d2f0b88714ea7906834a864f34037c1e4f9d678babb40646af0f3`).
- R13 (matrix rule): pass. Evidence: evidence/previous-1/checks/R13/tests.log (SHA-256 `15d77860c98ee3b3d8cbd0c95f4c7d6c4452295a1d2dea0fcffeda362ee119d3`).

Failures recorded by the verifier:

- AC-24 (scenario): Ran 'vercel-publish.sh prepare' on a built site. The relay's files (api/relay.ts, web/src/relay/*, vercel.json) are copied beside .vercel/, not into it, and the deploy step runs 'vercel deploy --prebuilt' from OUT_DIR, which sends only .vercel/output. The prebuilt output holds onl… (cut)

Other evidence files from this run:

- evidence/previous-1/contract-check.log (SHA-256 `0701de3a4a709b473f4afa257c16765c7397fa19f867f39eeb1de86fee5d04c5`)
- evidence/previous-1/findings.md (SHA-256 `be6a6bec8d9eedbd9f598c78610ebec15ff550b7861c1efcf6bcec3d1b890c3d`)
- evidence/previous-1/shared/cert.pem (SHA-256 `55e9b62c9e0f265d286e9bc5e7fa4f8acfa7451dd7a621ea035b52adf09c8669`)
- evidence/previous-1/shared/key.pem (SHA-256 `f0136e4b6aa61fab91fa16a7f6c2a75fa1421319982665bb5744b50e6acf23d9`)
- evidence/previous-1/shared/pre/dnsmap.cjs (SHA-256 `57d47f105c9ae408e7b8413047b2feeae57452276f445bd0c57376d0229aed19`)
- evidence/previous-1/shared/pre/sitecustomize.py (SHA-256 `fd55f5d529a04f1933773154cfb8447fbe902a8d05ccebd5fe4a5b417f3eabea`)
- evidence/previous-1/shared/relay-server.mjs (SHA-256 `6ec60f88e309ada1b99711731d738b866a74b77f2e466255f4fafbc764f2646e`)
- evidence/previous-1/shared/setup.sh (SHA-256 `029680078c6c079101280d1bbabca3bdc71217be3ee6d67f507b38b68bda9f02`)
- evidence/previous-1/shared/standin.py (SHA-256 `ca7d72d0590d19aac8fe3c734c5b5ad2e1cacb44ca4b3bfb6e5f37f05d02998d`)
- evidence/previous-1/test-suite.log (SHA-256 `1599db5e91290a2336180c00179dbd30e4fececb6a988fbdb21e217eeb496d52`)
- evidence/previous-1/tests-run.log (SHA-256 `1599db5e91290a2336180c00179dbd30e4fececb6a988fbdb21e217eeb496d52`)

### Run 2 of 5: PASS

Review loop 1, at commit `f9ef0b5a2e0f68df9809d27202f426241759c8bf`, recorded 2026-12-12T20:39:03+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-2/checks/AC-01/01-env.log (SHA-256 `19be305977367740e73545ab790a0f73d3791623bc565cb8a0cb17df6b3191e1`); evidence/previous-2/checks/AC-01/02-cat.log (SHA-256 `3b86043c4dde5a68d5334e9c46cb5d4fe69527cb186a7d22502133d476399afa`); evidence/previous-2/checks/AC-01/driver.sh (SHA-256 `58762bfc984abdec0370491de7067fb98321825c380cf13b2cbeea92c384c066`); evidence/previous-2/checks/AC-01/exit-codes.json (SHA-256 `1a92347ced7130c9809f316406c0652c046b2f838fddf788224d04fa772cd847`); evidence/previous-2/checks/AC-01/feed.json (SHA-256 `1b71ee581fda4a79146fc02f58b9c9ede86c17fc5bbdb2c5f4e96b8662f2246a`); evidence/previous-2/checks/AC-01/feeds-used.yaml (SHA-256 `b8abc61ee0fe2744398809720800081f8bf8c7bf68d1e49ba8f70d7897f20b36`); evidence/previous-2/checks/AC-01/observed.txt (SHA-256 `1d626e98fc71a554e091ecb13fb5ff5df88f7b2406c5d3fa59e5ce7b2bb3d678`); evidence/previous-2/checks/AC-01/requests.jsonl (SHA-256 `580150d9ecc7001ac03e72091371d0bb0644bd945f262b295535fdf7d28522d8`); evidence/previous-2/checks/AC-01/run.log (SHA-256 `6f95d15eb160de7c27df3648304207d3b172b31e3f26fbd4e4c70ee2c7169060`); evidence/previous-2/checks/AC-01/work/feed.json (SHA-256 `1b71ee581fda4a79146fc02f58b9c9ede86c17fc5bbdb2c5f4e96b8662f2246a`); evidence/previous-2/checks/AC-01/work/feeds.yaml (SHA-256 `b8abc61ee0fe2744398809720800081f8bf8c7bf68d1e49ba8f70d7897f20b36`); evidence/previous-2/checks/AC-01/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-01/work/sources.txt (SHA-256 `ed2b41f86eb25fc02d3f623bf62bd72153f8579c60c6406f7f4bde7a2ad3b154`); evidence/previous-2/checks/AC-01/work/standin.json (SHA-256 `49824840ca5443f86b3097ac04ac75bc1ec1f2a858fcc54304238c5be2aa2813`); evidence/previous-2/checks/AC-01/work/state/items.json (SHA-256 `02fbb0f67365c7bf687cdbb49c7baf163b548dfd1f667d700c6f57895525b0cf`).
- AC-02 (scenario): pass. Evidence: evidence/previous-2/checks/AC-02/01-sh.log (SHA-256 `0ca90aaeb31f203bacbff2305170bb82ff74696c213b6699c15aff174c4c340c`); evidence/previous-2/checks/AC-02/02-sh.log (SHA-256 `6201b0a817631d422733a1086359593e3b6ed77c5372dd07235b67a908a30f49`); evidence/previous-2/checks/AC-02/03-cat.log (SHA-256 `e12efb4b1c9dfac451b71cc560f15334706128f3951911a8738695230d3c4c95`); evidence/previous-2/checks/AC-02/body-1.txt (SHA-256 `ccd984c2b89e35d2abe0a3e72bb9ac21a39933fff361f05bf7ec26f2d8f30bc9`); evidence/previous-2/checks/AC-02/body-2.txt (SHA-256 `ccd984c2b89e35d2abe0a3e72bb9ac21a39933fff361f05bf7ec26f2d8f30bc9`); evidence/previous-2/checks/AC-02/driver.sh (SHA-256 `8823302f99a42c2f502248d04ebeed08560a9e1f44ae17d1b503336a9d298519`); evidence/previous-2/checks/AC-02/exit-codes.json (SHA-256 `bd724029ddc5839155d36968d9f38727730161bcf0c7c5b33158bdbc8fb442eb`); evidence/previous-2/checks/AC-02/headers-1.txt (SHA-256 `48a6e0aa5df32b56ec85ae42ceaa40a1585b8f7850ad8dbe58a0e5a0b8b3913e`); evidence/previous-2/checks/AC-02/headers-2.txt (SHA-256 `2a0295432cb2e266fcafdea6403d65975df1991a3e9b8efd7c2abd041b24d73b`); evidence/previous-2/checks/AC-02/observed.txt (SHA-256 `ce9894355cd372811b0ad09da9144965be5f5b87abe5d3c7a288ec228467d44c`); evidence/previous-2/checks/AC-02/requests.jsonl (SHA-256 `20c7c49bafa5d6df19171c3a8a9778c3433b3474ece1b4884fb8b06f4d6877ea`); evidence/previous-2/checks/AC-02/run.log (SHA-256 `3ebc85d0778719c7d8f60daffa70b8eb265100016f8d0d39311b9c8ced88d47e`); evidence/previous-2/checks/AC-02/work/standin.json (SHA-256 `3d852cc82138c19c283579b5b0f5024ffd684e3d7cb492b3e95b08d0fd2d6252`).
- AC-03 (scenario): pass. Evidence: evidence/previous-2/checks/AC-03/01-sh.log (SHA-256 `6c21f40b5778b08cf3a1365b5a6e0fe49b175abfed11ef8d29cc7105773a915e`); evidence/previous-2/checks/AC-03/02-sh.log (SHA-256 `f0f4b23f5bb5282a8e44ceab2686f67afe96e542cd1ae3b995c36b1d78ec32fd`); evidence/previous-2/checks/AC-03/03-sh.log (SHA-256 `f79e053d01af65011265058f62d509451fa3c959ff7e6b9b81f5ed288addf320`); evidence/previous-2/checks/AC-03/04-sh.log (SHA-256 `95dfcdacb11f147bd2f9719d9ed0354ea7f4edde02e513043e3eb07b586d22db`); evidence/previous-2/checks/AC-03/05-sh.log (SHA-256 `8d19bb0f6f8ad3f08f1cc6aae7876023cb76c3a032defa047e253214074ab791`); evidence/previous-2/checks/AC-03/06-sh.log (SHA-256 `957b7baaff3cd6ec22af0d3098cb7817205299581af92720a1ac8a6e920ef375`); evidence/previous-2/checks/AC-03/07-sh.log (SHA-256 `2d3327665b0bf28c4276eb5c299c7ff76ac583dc1f5b5ba24d429503dfee443e`); evidence/previous-2/checks/AC-03/08-sh.log (SHA-256 `d5c9b7f2ffd3f2123e2531f5c7d4aac3f31c2042417fa34fa741e25ec0b7acb3`); evidence/previous-2/checks/AC-03/09-cat.log (SHA-256 `16759f7327814df7701b8903c470c62e85b4854738c65fc0d4d520d90629e401`); evidence/previous-2/checks/AC-03/b1.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/previous-2/checks/AC-03/b2.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/previous-2/checks/AC-03/b3.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/previous-2/checks/AC-03/b4.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/previous-2/checks/AC-03/b5.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/previous-2/checks/AC-03/b6.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/previous-2/checks/AC-03/b7.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/previous-2/checks/AC-03/b8.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/previous-2/checks/AC-03/driver.sh (SHA-256 `50add9daf19a691f8789f25b2fcd37a60dc9649ebd1b6f189f028258174cd36b`); evidence/previous-2/checks/AC-03/exit-codes.json (SHA-256 `f2ec9834f8e01b968d804774eb98301d2561f119d6b5145b75aa91e8056d1992`); evidence/previous-2/checks/AC-03/h1.txt (SHA-256 `e11f5c8b187a2b2a256b601d4101d73d10ef456f3d1dafd134bbe6b38550e92c`).
- AC-04 (scenario): pass. Evidence: evidence/previous-2/checks/AC-04/01-env.log (SHA-256 `7c51d98b20e307e91ad685b7880de8ee2b36a8a13c5234fb8976cfeb50960715`); evidence/previous-2/checks/AC-04/02-cat.log (SHA-256 `d0a1da513abb39b7beed4de80990c90473097ef6175c5e5a5febc1a3437c7f5b`); evidence/previous-2/checks/AC-04/03-cat.log (SHA-256 `234007ead41bd1eb909ffb3e3fbbad8b77ce155551a683f53a872216eeb8b0b6`); evidence/previous-2/checks/AC-04/04-python3.log (SHA-256 `fefc93326e421e2db38146200819187443c79cf162407386030acf3bc3fc2823`); evidence/previous-2/checks/AC-04/driver.sh (SHA-256 `944ddc995380bc207589acb326974d173075449e09d7ac4312dc874346c11546`); evidence/previous-2/checks/AC-04/exit-codes.json (SHA-256 `cd7e90fa4462b1f7a37391a4e8b42bcfc3d97c849151cbf84473b9148975c036`); evidence/previous-2/checks/AC-04/feed.json (SHA-256 `766954673a7f4844a84275df242250cb68d05b6e9dc07e5f695d1ab072b96f8a`); evidence/previous-2/checks/AC-04/feeds-used.yaml (SHA-256 `7d3223c973e40a6159680bffeea7b300c906cb97926fdb4c3c2c420cb47113a4`); evidence/previous-2/checks/AC-04/observed.txt (SHA-256 `aef05ce8e46ad83aeda8eaee475c367ed3fc3c5613cfd2ef4f8c7bfdeeb3bb92`); evidence/previous-2/checks/AC-04/requests.jsonl (SHA-256 `3970114ee9128abf246aa6619ba764fea98dd9dda2f81cf9e460de303698ea5d`); evidence/previous-2/checks/AC-04/run.log (SHA-256 `11dd1926d99512ee8400b6bd11b491ecfe1f4cea2f37bd77301670d6317a0da5`); evidence/previous-2/checks/AC-04/work/feed.json (SHA-256 `766954673a7f4844a84275df242250cb68d05b6e9dc07e5f695d1ab072b96f8a`); evidence/previous-2/checks/AC-04/work/feeds.yaml (SHA-256 `7d3223c973e40a6159680bffeea7b300c906cb97926fdb4c3c2c420cb47113a4`); evidence/previous-2/checks/AC-04/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-04/work/sources.txt (SHA-256 `bad6a003a0e729fb6e5836c5c9fc0de197e4f525b8206d712ce6ad5e0e871daf`); evidence/previous-2/checks/AC-04/work/standin.json (SHA-256 `4938310c18d0dede3382a7ac9bb59390652428b0950be69580f25738104a6b6b`); evidence/previous-2/checks/AC-04/work/state/items.json (SHA-256 `9f034b42d024f179dd9a9d6310bbfd9a0714dac72e61de71e2c46d29804bd117`).
- AC-05 (scenario): pass. Evidence: evidence/previous-2/checks/AC-05/01-env.log (SHA-256 `4afbd9063cd86154b17f5195fde13e95b3912f450047a9be262c8ba9dc56905d`); evidence/previous-2/checks/AC-05/02-cat.log (SHA-256 `e852596d894aff4434cacc3d6a386b0b70229203ea2b2cc832ca36eabfdb5af0`); evidence/previous-2/checks/AC-05/03-cat.log (SHA-256 `80d5944a3d5095cafc12bbee61264b8180b714cbb4c5f1189bbf5699e1d70bfa`); evidence/previous-2/checks/AC-05/driver.sh (SHA-256 `d73a023b02393af8150d2fdeba4d72d8247867554dda2494d6eea86a58ab9692`); evidence/previous-2/checks/AC-05/exit-codes.json (SHA-256 `72093af5ac426013c5960aad41c2a5b5c4c7950b9431b26aa4a6026c8a54a862`); evidence/previous-2/checks/AC-05/feed.json (SHA-256 `60b60a12009d390a1f1916280d4df4aeac44ad3d564090d49bb498b9ecd85156`); evidence/previous-2/checks/AC-05/feeds-used.yaml (SHA-256 `f29315ae61992b6a723db43f1171ea3c3fee151a313934e21491aa63600800d0`); evidence/previous-2/checks/AC-05/observed.txt (SHA-256 `158bed498052b6dd51a0eadf84c8d1af61f1e5f8248438d2512473b13ff0a189`); evidence/previous-2/checks/AC-05/requests.jsonl (SHA-256 `ff9ee9459c0cedaa9d6f54d713d183a1763df09a668fc812680e5542fd7b9547`); evidence/previous-2/checks/AC-05/run.log (SHA-256 `9664ab5af0a9938180e06f1de32f9955ae51bdbd77922dd099ff8744142f7feb`); evidence/previous-2/checks/AC-05/work/feed.json (SHA-256 `60b60a12009d390a1f1916280d4df4aeac44ad3d564090d49bb498b9ecd85156`); evidence/previous-2/checks/AC-05/work/feeds.yaml (SHA-256 `f29315ae61992b6a723db43f1171ea3c3fee151a313934e21491aa63600800d0`); evidence/previous-2/checks/AC-05/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-05/work/sources.txt (SHA-256 `fbf61f5384c2b0248cdc1a898421a689458ef8cfda20de92afca0d68aa550c39`); evidence/previous-2/checks/AC-05/work/standin.json (SHA-256 `5f21faf6316a5b0a731b61cfc8f893c4b617e19d08c4d0722be66409d693311b`); evidence/previous-2/checks/AC-05/work/state/items.json (SHA-256 `66304171e8e4b5a8098170f091128c72620a39a3ec886956fb63bdb1db86a59f`).
- AC-06 (scenario): pass. Evidence: evidence/previous-2/checks/AC-06/01-env.log (SHA-256 `88cc6e8f4626492d5adfba9650fbf389bf0a82be1ea3b5bf7fa9b5ae1708bb4f`); evidence/previous-2/checks/AC-06/02-cat.log (SHA-256 `9d1253b6dd89ca4890abd1e093dead87449698429d5405756729406350850d09`); evidence/previous-2/checks/AC-06/03-cat.log (SHA-256 `a7ef86f73d94ef7c1d898ae7a5e3da36f833f63cba0c5035c1084235b09e5551`); evidence/previous-2/checks/AC-06/driver.sh (SHA-256 `a8ed0c6dc6458a55398bc248f7d47eb913b5d59ae3967fea9f31ecc25b78220b`); evidence/previous-2/checks/AC-06/exit-codes.json (SHA-256 `4f0d5d193cbf7c8dd6af7ccdee3e475d4638f7e6f59f62dd6a9fc63534243e2e`); evidence/previous-2/checks/AC-06/feed.json (SHA-256 `15e60f9a437bf66f47b3d24723122cc42e8c551043080d4e12b6f270d63b271b`); evidence/previous-2/checks/AC-06/feeds-used.yaml (SHA-256 `37397ebbbd7d85bf40b8e9a352eccef7ee728387ce04046b97504a2dbc9a90f1`); evidence/previous-2/checks/AC-06/observed.txt (SHA-256 `628a6cc4ce39683a26fd2df65246da5bf04c4105d7fbaf6c9d1a878a34e21cff`); evidence/previous-2/checks/AC-06/requests.jsonl (SHA-256 `4011a1ed8e7c06daefdc42f7d3b750331e44168121f2686731d05d0d391e1d70`); evidence/previous-2/checks/AC-06/run.log (SHA-256 `e8761198203921548e3a93f6d99612526d678501e0b78611a5a458a817fb4b14`); evidence/previous-2/checks/AC-06/work/feed.json (SHA-256 `15e60f9a437bf66f47b3d24723122cc42e8c551043080d4e12b6f270d63b271b`); evidence/previous-2/checks/AC-06/work/feeds.yaml (SHA-256 `37397ebbbd7d85bf40b8e9a352eccef7ee728387ce04046b97504a2dbc9a90f1`); evidence/previous-2/checks/AC-06/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-06/work/sources.txt (SHA-256 `96ce4aaaeb1ebae9e71277b6f95d49cc5503dc7ee50d6907efde1501c2173530`); evidence/previous-2/checks/AC-06/work/standin.json (SHA-256 `5db18f8f4b6a7ca5d1a03da1eed9a0fc8363875d960b6be162ef535f01db30b6`); evidence/previous-2/checks/AC-06/work/state/items.json (SHA-256 `91a4e992f7e8ef74334011777538743957ecf53c4f73459e65814762eebf7d02`).
- AC-07 (scenario): pass. Evidence: evidence/previous-2/checks/AC-07/01-sh.log (SHA-256 `35f4ab3aa638d4eb6adcfa50d3e154e6336240401bbe8560f9a607dd2b1c8fea`); evidence/previous-2/checks/AC-07/02-sh.log (SHA-256 `7a79f4b3ce2077da7cc085b3029970072d0015deeb0c732fe093e06a28bfe3ab`); evidence/previous-2/checks/AC-07/03-sh.log (SHA-256 `61b419a2262236e184173738923ee64599dda7dfe8402d4176431d8eb9a55642`); evidence/previous-2/checks/AC-07/04-grep.log (SHA-256 `2cfb6beb093d87fe473f4996396cc5238d574c20df23e5fb2bc7923b6bb4ed40`); evidence/previous-2/checks/AC-07/b-big.txt (SHA-256 `38bbefca7bac5197ee285d08c64b660bb818c103085b5cd63cfbc591c6186f4c`); evidence/previous-2/checks/AC-07/b-slow.txt (SHA-256 `7f673215266d91da854e511a3ee685fec3052f3efc866536f0cdef7eaac7bb19`); evidence/previous-2/checks/AC-07/driver.sh (SHA-256 `11256aabdd2994c1944bbec96b3de66fb7e1095d023ed6cfc9121ce0b59ee4e2`); evidence/previous-2/checks/AC-07/exit-codes.json (SHA-256 `e8e53c65e39d892606930a57f3c6e8fbb6eeab0a6e9afb6d491af28068038403`); evidence/previous-2/checks/AC-07/h-big.txt (SHA-256 `735448aa652c0a49c8833541e52cd04da088dc940735bd19a27a183fb33f933f`); evidence/previous-2/checks/AC-07/h-slow.txt (SHA-256 `eeadf82816f017887ab8a192749e5bd3dadb8cbd37a5b222c0c17f8de8c3bff5`); evidence/previous-2/checks/AC-07/observed.txt (SHA-256 `e4f3780bc18cf4e333826cb334d25021f292a945097ba1932a9899be0d2d94a1`); evidence/previous-2/checks/AC-07/requests.jsonl (SHA-256 `89c8eeb17ad246354ee542ab726e865a0268df6ca8d139670ff4b6fd08236fb3`); evidence/previous-2/checks/AC-07/run.log (SHA-256 `b6e5225b52e46154fa8558b7849557a8b6d1ca6d2f82f1cd8374ea81cda2d50c`); evidence/previous-2/checks/AC-07/t-big.txt (SHA-256 `76749bb4b1ffda98af8ae4c967385d48899c6d91ade7644d3b3229b2bb09c8d4`); evidence/previous-2/checks/AC-07/t-slow.txt (SHA-256 `363c6e6cb64348ed0ad2149f4b1e26ad91abad0f2aef0d31b3ec1850ad5a94a9`); evidence/previous-2/checks/AC-07/work/standin.json (SHA-256 `fd90252ba0bd1c169583f1c379fa70ea5013ba65125569bb92fa55a305a73427`).
- AC-08 (scenario): pass. Evidence: evidence/previous-2/checks/AC-08/01-env.log (SHA-256 `de2f33fb6938de20b8abb46ef5456a2da70712ac289630240c3d21fb1f0750bf`); evidence/previous-2/checks/AC-08/02-cat.log (SHA-256 `cfa2702c538ada9355d3fb3770c21be5016b9857b54f6712d1d1e4743e5fdc0c`); evidence/previous-2/checks/AC-08/03-cat.log (SHA-256 `2723612bb4543585bd8a7b8628acdb0adfa319877639026bcf960647d6ceb07a`); evidence/previous-2/checks/AC-08/driver.sh (SHA-256 `37d47efe17db4d029f8745949be7d52614ea5b5a71833170386e9852e7a67b6a`); evidence/previous-2/checks/AC-08/exit-codes.json (SHA-256 `3bf36eab26c5c751b0bb21fc42603a26ef0ad00a74c40438e697726b11f2a177`); evidence/previous-2/checks/AC-08/feed.json (SHA-256 `94a5d0924f25d42f507e6178ca2f9d70d13d1a4f73ab825ab44eef614f76c821`); evidence/previous-2/checks/AC-08/feeds-used.yaml (SHA-256 `7591d02b2ff8b5c07ba675d507d6f169bb3b2d19cd133c11b89c5c20350f68f4`); evidence/previous-2/checks/AC-08/observed.txt (SHA-256 `839a2d27b2c36bfce366d53a7242049c0a479b7403064949ab34994b5f8741d9`); evidence/previous-2/checks/AC-08/requests.jsonl (SHA-256 `6d38adcdb966fc9c4ef033c48b1b1198be889237baa359aa5fac8331b4870a72`); evidence/previous-2/checks/AC-08/run.log (SHA-256 `aa79a3805202029b96bdd4b114f121c8e8088d6d827b349d030919deb86fbd4e`); evidence/previous-2/checks/AC-08/work/feed.json (SHA-256 `94a5d0924f25d42f507e6178ca2f9d70d13d1a4f73ab825ab44eef614f76c821`); evidence/previous-2/checks/AC-08/work/feeds.yaml (SHA-256 `7591d02b2ff8b5c07ba675d507d6f169bb3b2d19cd133c11b89c5c20350f68f4`); evidence/previous-2/checks/AC-08/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-08/work/sources.txt (SHA-256 `e3365e4700b9012b4cc4c9ba8f3b409026c3e756e25469807255319b7b38455a`); evidence/previous-2/checks/AC-08/work/standin.json (SHA-256 `56a78dcb034eaedddac53c15812637dd70c6ab2c6265cc4f9183a6b0130510e9`); evidence/previous-2/checks/AC-08/work/state/items.json (SHA-256 `c0297c73992af1e25f77a97eae4ea38768ce2a278e413d83c55d30b7d5d3aaae`).
- AC-09 (scenario): pass. Evidence: evidence/previous-2/checks/AC-09/01-env.log (SHA-256 `df32ef7ba89660c6adf7ab26d02dcebcf6016ac9d203c9cf12e53ae42f40738c`); evidence/previous-2/checks/AC-09/02-cat.log (SHA-256 `721ccf9e53cb689e3574b3af1fcd519d2d0f734e2125e78ff50872696dd85ebe`); evidence/previous-2/checks/AC-09/03-cat.log (SHA-256 `9e29cecf93e7702420f32f5df31f1b6297c358605eec1399c18824cd0ccf9b97`); evidence/previous-2/checks/AC-09/04-python3.log (SHA-256 `75979f803f910165b0e7ae5e80c8b8177f8a60bf1438088340776eea4723893f`); evidence/previous-2/checks/AC-09/05-grep.log (SHA-256 `a570dcf9c105ae9cc7cdf74be5a43775107901325c6823fd8ec8a73253ab5340`); evidence/previous-2/checks/AC-09/driver.sh (SHA-256 `0f292e94976d23842fa65d1fc9d72d70880a757d28b3174722e9457a5468d4f3`); evidence/previous-2/checks/AC-09/exit-codes.json (SHA-256 `e416a8c5de8713d17b00b4adf41ddac2b42345e6997b9ebe487dc141b84ac934`); evidence/previous-2/checks/AC-09/feed.json (SHA-256 `789a255791daddff2b017eea49c212ecfdb6a3a64a93ffb16855f095903fa605`); evidence/previous-2/checks/AC-09/feeds-used.yaml (SHA-256 `b8abc61ee0fe2744398809720800081f8bf8c7bf68d1e49ba8f70d7897f20b36`); evidence/previous-2/checks/AC-09/observed.txt (SHA-256 `e17b9f0225a4fadb9d28da555bf956eeab1ee9014d95d7b8d4c548b86258cbaf`); evidence/previous-2/checks/AC-09/requests.jsonl (SHA-256 `2e80e61cb44c0918425e55c05ecbc117160464224819156c47d1e275c2d04358`); evidence/previous-2/checks/AC-09/run.log (SHA-256 `8025eb650834d7955b79992e6f09d08de20292702ad053e25d9db3c99172e5f9`); evidence/previous-2/checks/AC-09/work/feed.json (SHA-256 `789a255791daddff2b017eea49c212ecfdb6a3a64a93ffb16855f095903fa605`); evidence/previous-2/checks/AC-09/work/feeds.yaml (SHA-256 `b8abc61ee0fe2744398809720800081f8bf8c7bf68d1e49ba8f70d7897f20b36`); evidence/previous-2/checks/AC-09/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-09/work/sources.txt (SHA-256 `ed2b41f86eb25fc02d3f623bf62bd72153f8579c60c6406f7f4bde7a2ad3b154`); evidence/previous-2/checks/AC-09/work/standin.json (SHA-256 `457eaa3cd8cb754d0d86095e1c10547c5ec6997da0e6f7be6888effc9eab8283`); evidence/previous-2/checks/AC-09/work/state/items.json (SHA-256 `6e8c279b7a792762a0d4ea9d870b81e047bacba06a759e57d77125801336a79d`).
- AC-10 (scenario): pass. Evidence: evidence/previous-2/checks/AC-10/01-sh.log (SHA-256 `eb915e274a249e5b9bbee5a6dd924c50c48e5bb2a281471decba92a4070b9066`); evidence/previous-2/checks/AC-10/b-a.txt (SHA-256 `7c551671fddca69054bcdf0648fb14279c6a29b8c5cb0c5dc7f1beb3b4681fe0`); evidence/previous-2/checks/AC-10/b-b.txt (SHA-256 `c3de9738c33d9c485e863a692d4f4de14e9fa83df06ec0930c3034f8c1ff55cf`); evidence/previous-2/checks/AC-10/driver.sh (SHA-256 `a280734a5869cd4f55a7afa3e6f6a34c82da7dedadd0872135d32a4523975b67`); evidence/previous-2/checks/AC-10/exit-codes.json (SHA-256 `f1f08e8e0839b80a2c6b72bff7f934bc8255bbcf0eeff0159f8007f1e3318a78`); evidence/previous-2/checks/AC-10/h-a.txt (SHA-256 `f226f7e5946f74922754de1423738623fc6d35ca560a9f6e559ea887d15acf58`); evidence/previous-2/checks/AC-10/h-b.txt (SHA-256 `df5c2299a096f09db3a33aed275486dffc0d8138b3d3c52beee5f10a56bf8dac`); evidence/previous-2/checks/AC-10/observed.txt (SHA-256 `c1fbdc2e68d5fa4acf4dcfcfbe8ba5822c4ca7c19f41e6913a765f0b37203030`); evidence/previous-2/checks/AC-10/requests.jsonl (SHA-256 `c3d9d6a99fcac46cb0dd46c4688419c305c0046a836fcfe2886c2bfd798e7bf0`); evidence/previous-2/checks/AC-10/run.log (SHA-256 `25f6ba520f0632d11e22b0438215b8ee672f6fe949a2e166b78ecda78202b51d`); evidence/previous-2/checks/AC-10/work/standin.json (SHA-256 `d6ec0ab7a1d44b8b23af39cebbbf0a5f8a596949b01350f1c4f168230991fccc`).
- AC-11 (scenario): pass. Evidence: evidence/previous-2/checks/AC-11/01-env.log (SHA-256 `c9b02c78d25bdfec01bf202e8e4a1826f571e34f39babeecbd33881eb0cc5407`); evidence/previous-2/checks/AC-11/02-cat.log (SHA-256 `3019bc5780d2243ec61426f175ccb0898ce44a20e1024ea090df3fba8201c21e`); evidence/previous-2/checks/AC-11/03-cat.log (SHA-256 `23e806e3d3b973d2089fc5144b6a866a22f96d94b169d9adf25fa9f652e0935b`); evidence/previous-2/checks/AC-11/driver.sh (SHA-256 `2eacc0067ea97ad3977ddd192d8dc746cb4fd021b2d5229cd6adea430b0f099b`); evidence/previous-2/checks/AC-11/exit-codes.json (SHA-256 `8068f00ec1394b1974a2276da77033949f7fb1e394099ad90388fd0cb8ba5250`); evidence/previous-2/checks/AC-11/feed.json (SHA-256 `3113b22606582d0fceb8a1078d5e942ffb6bea2ef176d26f2b81077d0f4c47c8`); evidence/previous-2/checks/AC-11/feeds-used.yaml (SHA-256 `7591d02b2ff8b5c07ba675d507d6f169bb3b2d19cd133c11b89c5c20350f68f4`); evidence/previous-2/checks/AC-11/observed.txt (SHA-256 `e42471badb0418113929cfadb333f86efdba2cb857e9da54459036141a260d97`); evidence/previous-2/checks/AC-11/requests.jsonl (SHA-256 `8de81d03bcf0633db083cbb0731ea1c92e968d41b251ec7115c34315833d09a2`); evidence/previous-2/checks/AC-11/run.log (SHA-256 `ecd23392b95556b6efb06bdbf63589b3d7755beef99bb6f86ff17e5cf3d63caa`); evidence/previous-2/checks/AC-11/work/feed.json (SHA-256 `3113b22606582d0fceb8a1078d5e942ffb6bea2ef176d26f2b81077d0f4c47c8`); evidence/previous-2/checks/AC-11/work/feeds.yaml (SHA-256 `7591d02b2ff8b5c07ba675d507d6f169bb3b2d19cd133c11b89c5c20350f68f4`); evidence/previous-2/checks/AC-11/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-11/work/sources.txt (SHA-256 `e3365e4700b9012b4cc4c9ba8f3b409026c3e756e25469807255319b7b38455a`); evidence/previous-2/checks/AC-11/work/standin.json (SHA-256 `d6a87772c6f1921cc6af5b38c658a9cadd27cb7484cdd6bd08819fb51863c1a0`); evidence/previous-2/checks/AC-11/work/state/items.json (SHA-256 `c0297c73992af1e25f77a97eae4ea38768ce2a278e413d83c55d30b7d5d3aaae`).
- AC-12 (scenario): pass. Evidence: evidence/previous-2/checks/AC-12/01-env.log (SHA-256 `e4e08616c955d9ba14eef86a47c586404b1248b9921fbe1b46dc465ed2e201a7`); evidence/previous-2/checks/AC-12/02-cat.log (SHA-256 `707045600a370ebf30920051c86452deb4fe2b366c083c5a15c309558d2046ab`); evidence/previous-2/checks/AC-12/03-cat.log (SHA-256 `9cfd5deb9d621d3e86505f1e6db41ccb2b9fac81320a4d9efeace31dbfb6df43`); evidence/previous-2/checks/AC-12/04-python3.log (SHA-256 `c5353508c398985ec80fa1af0a6910d954ddd4e2868c31c563e6aff559984ae3`); evidence/previous-2/checks/AC-12/driver.sh (SHA-256 `e9cb50d4b4eb166cb14638b5756fb3ca849de9c6ef234402530dfc288a652d68`); evidence/previous-2/checks/AC-12/exit-codes.json (SHA-256 `9850247130047f75070a444b9a2d154d9e590693b1223c469fb70c2f8d1bc8b4`); evidence/previous-2/checks/AC-12/feed.json (SHA-256 `f13ef007f6fa59579b8ec677b23a33b1ab7c1ef8c4ae8224647a0693d599936f`); evidence/previous-2/checks/AC-12/feeds-used.yaml (SHA-256 `b8abc61ee0fe2744398809720800081f8bf8c7bf68d1e49ba8f70d7897f20b36`); evidence/previous-2/checks/AC-12/observed.txt (SHA-256 `d2cb943118beddd35ea12190ef6c0b16438104e8f476b3d2794f0ef6cc2179ed`); evidence/previous-2/checks/AC-12/requests.jsonl (SHA-256 `b3d123d4e949bf13f50ae45679bce2732b989e6c39e369bd19490570c493d3ee`); evidence/previous-2/checks/AC-12/run.log (SHA-256 `ea34ea4b44d321daeb2fdfaf83a45d48276a7d1bd263bd46613bd944ce3799b4`); evidence/previous-2/checks/AC-12/work/feed.json (SHA-256 `f13ef007f6fa59579b8ec677b23a33b1ab7c1ef8c4ae8224647a0693d599936f`); evidence/previous-2/checks/AC-12/work/feeds.yaml (SHA-256 `b8abc61ee0fe2744398809720800081f8bf8c7bf68d1e49ba8f70d7897f20b36`); evidence/previous-2/checks/AC-12/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-12/work/sources.txt (SHA-256 `ed2b41f86eb25fc02d3f623bf62bd72153f8579c60c6406f7f4bde7a2ad3b154`); evidence/previous-2/checks/AC-12/work/standin.json (SHA-256 `02be6c89af57aab7af0e14955ff52c686633e37aa3ba197bfe5309bbd74bacc5`); evidence/previous-2/checks/AC-12/work/state/items.json (SHA-256 `6e8c279b7a792762a0d4ea9d870b81e047bacba06a759e57d77125801336a79d`).
- AC-13 (scenario): pass. Evidence: evidence/previous-2/checks/AC-13/01-env.log (SHA-256 `062b64d6593aaf4ae195a264b9a910b651bda1a7cbc4bf4f24603121acb20ab0`); evidence/previous-2/checks/AC-13/02-cat.log (SHA-256 `f15e57ca57d4460d914affcb0718047bfc8b1a11cc2e69b99d6626baeecb8e18`); evidence/previous-2/checks/AC-13/03-cat.log (SHA-256 `4cadd6c244074b939f24bb810926c2ce72b40ccfc3b637b4133f22e8f47ebfdf`); evidence/previous-2/checks/AC-13/driver.sh (SHA-256 `ee6d40e7d4c3cdde354ee62d35ed29c3375e9c4ada130be0dd7e7be19feea78e`); evidence/previous-2/checks/AC-13/exit-codes.json (SHA-256 `3707e30a5c465aa7e0fbffc6953d8e2cc7aed0d2b99b3066050663188ea0f124`); evidence/previous-2/checks/AC-13/feed.json (SHA-256 `85a500a80643ff8100ca218aea5bf51c1b961e1984cc7d52e8c85837c798ec4d`); evidence/previous-2/checks/AC-13/feeds-used.yaml (SHA-256 `093293b0525b6d413fb5e1e3999fb46d9374163bdee42c18d288893f832391dd`); evidence/previous-2/checks/AC-13/observed.txt (SHA-256 `1f9fcf8aa07dc82da2bd4a05020f5071cf399df167ad14e379a5c93d9d2105a5`); evidence/previous-2/checks/AC-13/requests.jsonl (SHA-256 `a729713927b516cb5733e925c0f2153b6c7d4725c528f9d297d1d589bd78da62`); evidence/previous-2/checks/AC-13/run.log (SHA-256 `72436d1e1d2c523b87d2a04eedd7cbf902d590ad31e37e557c4bcdc51f903f28`); evidence/previous-2/checks/AC-13/work/feed.json (SHA-256 `85a500a80643ff8100ca218aea5bf51c1b961e1984cc7d52e8c85837c798ec4d`); evidence/previous-2/checks/AC-13/work/feeds.yaml (SHA-256 `093293b0525b6d413fb5e1e3999fb46d9374163bdee42c18d288893f832391dd`); evidence/previous-2/checks/AC-13/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-13/work/sources.txt (SHA-256 `4eda3b140f5480bba6d431833b7101ffed90aff4a85cdd2adcc7b8d7a3251a0f`); evidence/previous-2/checks/AC-13/work/standin.json (SHA-256 `6fc98657bc97e2ba1ae578084b0bb08910bdbc6512fb284229a56050b19962f6`); evidence/previous-2/checks/AC-13/work/state/items.json (SHA-256 `67ffbaa814c357053dc5835770cb5f73174eaade9555614498df2a4c7fa0ec85`).
- AC-14 (scenario): pass. Evidence: evidence/previous-2/checks/AC-14/01-env.log (SHA-256 `3144f92383605a8db9aefef12cc933cb72f087dc47968d767eb38fbc01b8f24c`); evidence/previous-2/checks/AC-14/02-cat.log (SHA-256 `4b3691f5d51704fcc8d1ee597a0447088aa8226b6a1db28512248dcbd1eb3906`); evidence/previous-2/checks/AC-14/03-cat.log (SHA-256 `af525d5dbb886485107ee3aa0098937ddbba245c5cbe6c47233270a1e9df8889`); evidence/previous-2/checks/AC-14/driver.sh (SHA-256 `89f1204af57cd4fb6230faf37c0a249ec0e9a60d2dc6f7ee5bbb53da3e3128f2`); evidence/previous-2/checks/AC-14/exit-codes.json (SHA-256 `bc3097eaa3bc09d071d50541b005d45d6dd59726d2044c16e6bf1cc6dd853fca`); evidence/previous-2/checks/AC-14/feed.json (SHA-256 `342e65afa09fc66ca0fedd92f05e514776fd69cf61d09113dda2356f99446b12`); evidence/previous-2/checks/AC-14/feeds-used.yaml (SHA-256 `b9cc20dbd95f8bcc92468dba4e9358ad9a9b101fa87619caae074afa9302ac67`); evidence/previous-2/checks/AC-14/observed.txt (SHA-256 `18027ecd797a053f33c6af7a3f5ae3f4f34fdd769332fcabd846b92a39406f85`); evidence/previous-2/checks/AC-14/requests.jsonl (SHA-256 `433ecff0448a485fc679653d9f2b26993c95ddb9e47f18946123848d18c4a42a`); evidence/previous-2/checks/AC-14/run.log (SHA-256 `e7f3600f219d7c5cc5eb5e548ab463ea7d51457c595e07dc702b1460ef837fa6`); evidence/previous-2/checks/AC-14/work/feed.json (SHA-256 `342e65afa09fc66ca0fedd92f05e514776fd69cf61d09113dda2356f99446b12`); evidence/previous-2/checks/AC-14/work/feeds.yaml (SHA-256 `b9cc20dbd95f8bcc92468dba4e9358ad9a9b101fa87619caae074afa9302ac67`); evidence/previous-2/checks/AC-14/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-14/work/sources.txt (SHA-256 `af3c92896f66e7a0433c45c7e6a73738326d8f0ad439c97bbed80fedbe018f38`); evidence/previous-2/checks/AC-14/work/standin.json (SHA-256 `c18d18e63661b3626e5488208cd8f9aaf965554654ebe72fa8a811572492fb78`); evidence/previous-2/checks/AC-14/work/state/items.json (SHA-256 `a3747bf5b7d8a6a7f0617cbbb23c33a996cc652563821d47e9d768daf9fe3097`).
- AC-15 (scenario): pass. Evidence: evidence/previous-2/checks/AC-15/01-sh.log (SHA-256 `99b015834d70ed4fddbfc2a1ad7ad8b2a6f7e14aff576233115b73c2733746fa`); evidence/previous-2/checks/AC-15/02-cat.log (SHA-256 `f5c0cfa9858bcb3403155eec078d47edf1c3be7e524812d8792386bba3c5c3d8`); evidence/previous-2/checks/AC-15/03-cat.log (SHA-256 `7d77066b590b3e4cf37e2613febb78ed28d5d37c981449005ccb1aae103f49b9`); evidence/previous-2/checks/AC-15/04-cat.log (SHA-256 `f82e8093ff5fd5a994308be6f58c4a9fdb6aa4a91b8cccc215f58ca21b3bec73`); evidence/previous-2/checks/AC-15/driver.sh (SHA-256 `a0c215d501a9f3c9a6e14cf1a99b62d4c06cd71c286c7d2d64287cfcf5791358`); evidence/previous-2/checks/AC-15/exit-codes.json (SHA-256 `76f76fa5b6cf46829ed4de59b97b89ae835fe8a9a42d34b7ce8b5b991886e4b9`); evidence/previous-2/checks/AC-15/links.out (SHA-256 `3eddc938a0dc53bbd2a4292252dbff0ae59337bb8a7f47c92e8e6e9c5c5a6f58`); evidence/previous-2/checks/AC-15/observed.txt (SHA-256 `6556113f3dfdf609b8ae18005840886473f6e5fcc4837bed0625dcc98919a81e`); evidence/previous-2/checks/AC-15/requests.jsonl (SHA-256 `b8e33cb8739705db0b5b3df9af3930e3b258149b4d9b1594af644fc4f1a018c9`); evidence/previous-2/checks/AC-15/run.log (SHA-256 `13773f249f8d4087f4bcf0f49fd463b98b8221cd249e82ef22f8c44184d25702`); evidence/previous-2/checks/AC-15/work/feeds.yaml (SHA-256 `068a6cab95224cf5d3d68e58f31594bf928f7cd4ea107894443e8fc9cb08aa9a`); evidence/previous-2/checks/AC-15/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-15/work/sources.txt (SHA-256 `07ff9accdf48e7a69ca8ff306aee0ff065d9164c0701bdf8577f523c73610fe3`); evidence/previous-2/checks/AC-15/work/standin.json (SHA-256 `00d2a0057ce79062a2070d55091330be86bbda8d0759c4f980e322ccb9fe9325`); evidence/previous-2/checks/AC-15/work/summary.md (SHA-256 `37d6a3e495ef9977cb9d21be6a5057b0e1fc913990a2c8fdd7c09d9cf0b56038`).
- AC-16 (scenario): pass. Evidence: evidence/previous-2/checks/AC-16/01-sed.log (SHA-256 `b99307b0bc0e4925c2137a77c459879d0442f59b61a722bf12c0bed3766da3ea`); evidence/previous-2/checks/AC-16/02-sh.log (SHA-256 `783e4a74a29cfcdeaaa2dde193fc5f59906b5a8a7c54f3773bb05e5177a4712f`); evidence/previous-2/checks/AC-16/check-work.out (SHA-256 `ce55acf11e1ec92c5202ce216032f5963eb4b44ee706e21943fe53fd4d33f4d4`); evidence/previous-2/checks/AC-16/check.out (SHA-256 `ce55acf11e1ec92c5202ce216032f5963eb4b44ee706e21943fe53fd4d33f4d4`); evidence/previous-2/checks/AC-16/driver.sh (SHA-256 `6c94405b3426078c918434c4d35cbdf08cc31187a9e6c3c6163e01ffac689c73`); evidence/previous-2/checks/AC-16/exit-codes.json (SHA-256 `5cd6e414c5dfc9a9611cea14650de41cf95235af12a7d44de130f2242069a80c`); evidence/previous-2/checks/AC-16/observed.txt (SHA-256 `6fa1069eaf849968589296b7faf07b7b691273864d96d23d4fa3f0501cf57a5b`); evidence/previous-2/checks/AC-16/run.log (SHA-256 `4641066d0e7bc815597e17b628f32ecd0b0239802003cf6bbf4fa94c017a35f0`); evidence/previous-2/checks/AC-16/work/feeds.yaml (SHA-256 `a17864539bd928043148771707e9c32b4e1adc4ede5c3bcd675f10cbef7cd4a3`); evidence/previous-2/checks/AC-16/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-16/work/template.yaml (SHA-256 `c28b97150029edf861aa62a64618ada9db04a6a3c289281416d8752b57209ce9`).
- AC-17 (scenario): pass. Evidence: evidence/previous-2/checks/AC-17/01-grep.log (SHA-256 `903e21bcbfe42bd96d00ca953594e29452c96623210bcf0a37ba59c3e540d7e3`); evidence/previous-2/checks/AC-17/02-sh.log (SHA-256 `21a545182b9486c60a655e80051712854da16004af5524c2cfce833dab8b7be6`); evidence/previous-2/checks/AC-17/check-work.out (SHA-256 `664e329d3b6f947db5264929ea51c5833164332748f35417f84220239e13f879`); evidence/previous-2/checks/AC-17/check.out (SHA-256 `664e329d3b6f947db5264929ea51c5833164332748f35417f84220239e13f879`); evidence/previous-2/checks/AC-17/driver.sh (SHA-256 `9517bffda2d466c10a8162456bccb48cca86cbf3f4cf8043cee7d611d6a82a67`); evidence/previous-2/checks/AC-17/exit-codes.json (SHA-256 `bcd2e272b59cfc85484c193675dc5caa8864db051f71cb333a0559df49ddb83d`); evidence/previous-2/checks/AC-17/observed.txt (SHA-256 `ea57e036f0f968a1f1f7d469436c9fed1df1bbb0365379802915790ce1ffda8e`); evidence/previous-2/checks/AC-17/run.log (SHA-256 `9a46b2ec84599f5b3c5b68fdafe78aa416bdd03c2f69ade00b5020b6d10874f2`); evidence/previous-2/checks/AC-17/work/feeds.yaml (SHA-256 `fb89c211db66312ad19e3204c3484f2054184ea8b0b7416d6665fa8f48d752c4`); evidence/previous-2/checks/AC-17/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-17/work/template.yaml (SHA-256 `02920ac52236d16329abc552016221af88dc4cbf9137e51b479f0ecb028328ab`).
- AC-18 (scenario): pass. Evidence: evidence/previous-2/checks/AC-18/01-sh.log (SHA-256 `817b5bd8554c109e2d6612a93feb3517fbb773ed718f37bd531efd5ad905ccf1`); evidence/previous-2/checks/AC-18/02-sh.log (SHA-256 `e70d4d9de617ead2c1ae535aa2cd146e97b2b55b009866d5161f470226a1553b`); evidence/previous-2/checks/AC-18/03-sh.log (SHA-256 `343b69ad7c9ef3e20d1bda96570010345df6c695fb90837f0e095115a978adbe`); evidence/previous-2/checks/AC-18/04-sh.log (SHA-256 `073b50396ec2a78850bb4f7957c2433caa63f4561c4c5c4db7a7f883bffd86db`); evidence/previous-2/checks/AC-18/05-sh.log (SHA-256 `0fe7be775e80ba6475516dc771ddec7bbd651fd80a368a4f18adbccea3ba5015`); evidence/previous-2/checks/AC-18/check-c1.out (SHA-256 `1dbdddccb18724c155e324cbab8c00322ad757cd4fde3833ccfe02682c90e715`); evidence/previous-2/checks/AC-18/check-c2.out (SHA-256 `1dbdddccb18724c155e324cbab8c00322ad757cd4fde3833ccfe02682c90e715`); evidence/previous-2/checks/AC-18/check-c3.out (SHA-256 `1dbdddccb18724c155e324cbab8c00322ad757cd4fde3833ccfe02682c90e715`); evidence/previous-2/checks/AC-18/check-c4.out (SHA-256 `1dbdddccb18724c155e324cbab8c00322ad757cd4fde3833ccfe02682c90e715`); evidence/previous-2/checks/AC-18/check-c5.out (SHA-256 `1dbdddccb18724c155e324cbab8c00322ad757cd4fde3833ccfe02682c90e715`); evidence/previous-2/checks/AC-18/check.out (SHA-256 `1dbdddccb18724c155e324cbab8c00322ad757cd4fde3833ccfe02682c90e715`); evidence/previous-2/checks/AC-18/driver.sh (SHA-256 `7be143baae67a05fe4749eb6dc85ec8cf1064820ea56585fd50e0be31cde52c0`); evidence/previous-2/checks/AC-18/exit-codes.json (SHA-256 `7cc2ae7825afe333492c8c01ae30037809f4db74cb9c6eb090732a947c5573da`); evidence/previous-2/checks/AC-18/observed.txt (SHA-256 `56614e2b2f03ac38ec989681f98d9ecd6ea50cb03684bac54bc33970841bf97f`); evidence/previous-2/checks/AC-18/run.log (SHA-256 `5b0e9fdd2e45a4944d0f5ff3b6595359874789a9c27400eda6ec1e714791d59f`); evidence/previous-2/checks/AC-18/work/c1/feeds.yaml (SHA-256 `e93a285de261f644bbacd7437bc57f66664e8b62cb6d3e8b75499294e79b531a`); evidence/previous-2/checks/AC-18/work/c1/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-18/work/c1/template.yaml (SHA-256 `0e2a32180b0038428e70c68542932163178fdd7589e1b5a6b03d061a0633905b`); evidence/previous-2/checks/AC-18/work/c2/feeds.yaml (SHA-256 `89c974d1f5f6af40ba33a60e54e3ff3e9187b014c84433377cfc5ded5ac314be`); evidence/previous-2/checks/AC-18/work/c2/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`).
- AC-19 (scenario): pass. Evidence: evidence/previous-2/checks/AC-19/01-grep.log (SHA-256 `27169e437aed6b1d8049836d50d4c0b7b1594ef5265c9d8e2a06110b0d667b99`); evidence/previous-2/checks/AC-19/02-sh.log (SHA-256 `ce769b29635df7216c2071f61d32509de20d2fcd97c8cde17c9baba57b14b0d6`); evidence/previous-2/checks/AC-19/check-work.out (SHA-256 `d92f16f7e26d3d07964e43f846671cff5ba3daaee8310519cf26b7900e123edc`); evidence/previous-2/checks/AC-19/check.out (SHA-256 `d92f16f7e26d3d07964e43f846671cff5ba3daaee8310519cf26b7900e123edc`); evidence/previous-2/checks/AC-19/driver.sh (SHA-256 `bc593025e008c2afa935aa3103f97b8e030ee24ad4cfa5db0fdce8bb67084df5`); evidence/previous-2/checks/AC-19/exit-codes.json (SHA-256 `d2bf2ce5cbcbe21a91d01075fda67cb8226b6958e543fc107ccdd0ae6ba5bb9a`); evidence/previous-2/checks/AC-19/observed.txt (SHA-256 `57cb7fa79984220980bd77d58cac3af41f1cddafe8c9c7955b2db5c88413f3b4`); evidence/previous-2/checks/AC-19/run.log (SHA-256 `44bcf846e7735ab1b8d242ec78e41074e5db355177ebb0e90a3e182a3e59a19c`); evidence/previous-2/checks/AC-19/work/feeds.yaml (SHA-256 `9ef84e273663d3b64cf17b55e7af0ee7383242fcf44ca4ec7f99be5ba0699cdd`); evidence/previous-2/checks/AC-19/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-19/work/template.yaml (SHA-256 `b17297a41873023d3f09d9bb38b83a190423e899bcd5449127c5c0f250152ab8`).
- AC-20 (scenario): pass. Evidence: evidence/previous-2/checks/AC-20/01-env.log (SHA-256 `653433b7e8f04812b792ec36cae4900c5c5f4203c9d6ce7195c6a3f6020f6c59`); evidence/previous-2/checks/AC-20/02-ls.log (SHA-256 `1b2419e6b8c26abc73cc030bb1fdae2855790841da4a277e58f2f9463b19b6e9`); evidence/previous-2/checks/AC-20/03-env.log (SHA-256 `7ff90fd02915d5867b9578b0192b58da0f469e77413c941a4dc7c42a6ddcad77`); evidence/previous-2/checks/AC-20/04-cat.log (SHA-256 `ebb7511aa546f16c58012af79c1944304e8e70143f6d424fc385b4ffda875afe`); evidence/previous-2/checks/AC-20/05-cat.log (SHA-256 `8cd9cb7abcf079f8e87d8f6152b2ea838d2b12b4fbe1d87ef2f138a48fab4c9a`); evidence/previous-2/checks/AC-20/driver.sh (SHA-256 `521d74cb99f51938a046dd84f88e51e71ed34e4fb19a57b4853ea4a8eaf061da`); evidence/previous-2/checks/AC-20/exit-codes.json (SHA-256 `23ef01f5af77dda2554a95fd627576eb1c1e4e8e5f41a58e63b22a0d83f8d3ba`); evidence/previous-2/checks/AC-20/feed.json (SHA-256 `b6b6486339e38c4ff46319d2bdb16801db2e611da893b318874aab7f3939e62a`); evidence/previous-2/checks/AC-20/feeds-second.yaml (SHA-256 `99da4e2675a89843a8976e786017fdecc1a753a6fa6909335124419d124fa125`); evidence/previous-2/checks/AC-20/observed.txt (SHA-256 `510d20b7f23fb5a15c881ba00e6fb696442a298650e381b70d7ead5a9a21c1ad`); evidence/previous-2/checks/AC-20/requests-first.jsonl (SHA-256 `b38363929bdb5a8a75c83cd4f9de46ab8f8b3a87e0df66c58e01158428a9d0d2`); evidence/previous-2/checks/AC-20/requests.jsonl (SHA-256 `81da53b27acab4edfcb61ec3db0262f1c6636bccca87a50eb334a76f725bc9a4`); evidence/previous-2/checks/AC-20/run.log (SHA-256 `071e4bdfe885bc7ad33eeb40338499be2666549b6f8ba7d9deb87130644c4f55`); evidence/previous-2/checks/AC-20/work/feed.json (SHA-256 `b6b6486339e38c4ff46319d2bdb16801db2e611da893b318874aab7f3939e62a`); evidence/previous-2/checks/AC-20/work/feeds.yaml (SHA-256 `99da4e2675a89843a8976e786017fdecc1a753a6fa6909335124419d124fa125`); evidence/previous-2/checks/AC-20/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-20/work/sources.txt (SHA-256 `b582189ea00aec82b303886b3fd835d51d8e1bb5e8517e03726f80a2e1c1d0b1`); evidence/previous-2/checks/AC-20/work/standin.json (SHA-256 `0af3db4712e0825b3a97cc1c86c7cbadc7e02a06128ef28c077fa7a3f539b349`); evidence/previous-2/checks/AC-20/work/state/items.json (SHA-256 `c79aaacfe73667cd00e3bceb12de8c193c0f0a87f755d0d80952df4533a56704`).
- AC-21 (scenario): pass. Evidence: evidence/previous-2/checks/AC-21/01-grep.log (SHA-256 `cd22eba2b9bf1b039cfee8d364c844eb639fdb190d90d3accbcf82dd6353dedd`); evidence/previous-2/checks/AC-21/02-sh.log (SHA-256 `ea6b18f7095d1c6d749aafa0a619c0e8bdc9a2c314558e4f94340444e0335de0`); evidence/previous-2/checks/AC-21/driver.sh (SHA-256 `1e6815568d821f06ac298f54c883d154cbffb4629b001874b420e20770afb657`); evidence/previous-2/checks/AC-21/exit-codes.json (SHA-256 `3c39a890bf8e3db7d47b4e1699d7436fe4ded5e8de516146c315cdbc3e14e5c8`); evidence/previous-2/checks/AC-21/list.out (SHA-256 `66dabdcf3d88b6b6f1c8296e65e80f85edacf14daa7d557fed0e62b24ee5f037`); evidence/previous-2/checks/AC-21/observed.txt (SHA-256 `363b4a864ea025902808ab005c58d4ad29c92a17ba01b184b0ac3f5249d6046e`); evidence/previous-2/checks/AC-21/run.log (SHA-256 `c931a4d39aca91676febaeed3365e0800c72b7e9a298ccbc80893d8b1c7a83a4`); evidence/previous-2/checks/AC-21/work/feeds.yaml (SHA-256 `5bdb597b7331064231f60b770fa71f22088841ac263e3b94cebc4dd0a50cec9b`); evidence/previous-2/checks/AC-21/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-21/work/web/src/relay/relay-feeds.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`).
- AC-22 (scenario): pass. Evidence: evidence/previous-2/checks/AC-22/01-grep.log (SHA-256 `796386983f61931419acde5b1ccf4b4f3d2fa977c2f7f0e4b6be8f9ff6bfc1ca`); evidence/previous-2/checks/AC-22/02-sh.log (SHA-256 `ba1fb153d9d8fef5f460ff9ad64c1c957294e6b0bb5e518d4cf2bcdfcc0325eb`); evidence/previous-2/checks/AC-22/driver.sh (SHA-256 `5b556036cb0ad61300e90a1f1156f4509e25c39ef51a05cc1da6f266250edc4b`); evidence/previous-2/checks/AC-22/exit-codes.json (SHA-256 `7a8a9ae0ba4a46054807501829efeaeee8ac3fc2afad6431a4c0799996d35419`); evidence/previous-2/checks/AC-22/list.out (SHA-256 `629d62cedc37e82556cfa76de1150827154ddb9f35edc077152689085b238581`); evidence/previous-2/checks/AC-22/observed.txt (SHA-256 `831426a7fe9d2b86eee4d5b65094ab25fcb82d8be3eea24cff35a1d029876676`); evidence/previous-2/checks/AC-22/run.log (SHA-256 `f012e617dc17ccd14405c48be3f4c33c7b86caf83ec3c8e1552f7ef883285f75`); evidence/previous-2/checks/AC-22/work/feeds.yaml (SHA-256 `2dcddb2030487594cb65550f80d95e9fa8fe59ae80f2a3189f267eba37155ea0`); evidence/previous-2/checks/AC-22/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-2/checks/AC-22/work/web/src/relay/relay-feeds.json (SHA-256 `5921cbff8f79aac162dfef92b607195a66ab4923db87e34cff69d74699ea1cb4`).
- AC-23 (scenario): pass. Evidence: evidence/previous-2/checks/AC-23/01-cat.log (SHA-256 `e2b7e95dcf716f99fff0962bc56567a11f6923e20438975a8727ba56dc917179`); evidence/previous-2/checks/AC-23/02-grep.log (SHA-256 `530ef9f82bbc2b2302b59697433130586ac0350a260673287f33646e405e7d3c`); evidence/previous-2/checks/AC-23/03-sh.log (SHA-256 `0dad41c17ecc48fc39b2e0201316a5f7b20b249533951f14627422b1c9a02aa9`); evidence/previous-2/checks/AC-23/04-sh.log (SHA-256 `93361a077f11020fb5185ebbd3f96d998aec86a8540eb910214b49e352ebdde4`); evidence/previous-2/checks/AC-23/05-python3.log (SHA-256 `855c6be83bf70a3d00581508694e7fa83129097d9aa9ab5f6de53b7ded32551e`); evidence/previous-2/checks/AC-23/check-repo.out (SHA-256 `f7ed25aee63824a2f8ead5f2a69962ddade952730169bb4e05fae88eb62fd5ad`); evidence/previous-2/checks/AC-23/check.out (SHA-256 `f7ed25aee63824a2f8ead5f2a69962ddade952730169bb4e05fae88eb62fd5ad`); evidence/previous-2/checks/AC-23/driver.sh (SHA-256 `e6229b94545b617152dba51573922349b61a8ebec9c92b7cadb6645a2978da34`); evidence/previous-2/checks/AC-23/exit-codes.json (SHA-256 `505a16665f8a676ed36869617d8cad78ba7968ceb5162bc170c4e02fb1f3f2db`); evidence/previous-2/checks/AC-23/list.out (SHA-256 `883123b27a1c2bf7ed8e4a9c5ff076a674a5079e5df13784c6d137b9673e6a23`); evidence/previous-2/checks/AC-23/observed.txt (SHA-256 `a55c3cb84a9aeb7c5377761ab00ba67fa11adc7574707c0c2b73388ecfcc758c`); evidence/previous-2/checks/AC-23/run.log (SHA-256 `8dfb9554f17546c97e6e8533850c6d97a2aa7c8d1860a4433087a9fbb4424f48`).
- AC-24 (scenario): pass. Evidence: evidence/previous-2/checks/AC-24/01-bash.log (SHA-256 `5ff34370c4b640a44595a903982fea0c7a9006b98160f3704296f31f8f604171`); evidence/previous-2/checks/AC-24/02-bash.log (SHA-256 `2eaf4b50c67507dd686f66dd949723d8cc91112bdb94b2605bd91a72b1059281`); evidence/previous-2/checks/AC-24/03-find.log (SHA-256 `df1c50bfed4c56aa2fec8502827b40c2f9b14c64f814c0940076723d73f5c664`); evidence/previous-2/checks/AC-24/04-cat.log (SHA-256 `6e339c741cb9a70cee4bf37554213c812567043637e4c5399038329e0a6d5e0d`); evidence/previous-2/checks/AC-24/05-cat.log (SHA-256 `90821161bc50bc75bc227f608fd4c96c9c5ac85532026c1082227da56716eaaa`); evidence/previous-2/checks/AC-24/06-cat.log (SHA-256 `d0b2460a673a6b04e445b0109255f304c26a6a84828c6cd9d4f6b33c0bc8f364`); evidence/previous-2/checks/AC-24/07-cat.log (SHA-256 `59df1359c1d1fabf7c3a7f6e21a617189ab0bb7c5d1cbbde32d7894207404ea5`); evidence/previous-2/checks/AC-24/08-sh.log (SHA-256 `069c48c262ba028be70814e0d57fedf8b3de0bc504b85411ef7efff114ccf334`); evidence/previous-2/checks/AC-24/09-grep.log (SHA-256 `0c81dc0cb01491a9c8270668fe0b30175161872f494a658546854a51f50a87a5`); evidence/previous-2/checks/AC-24/driver.sh (SHA-256 `4f791a49ce4d5f72b03c6498188bd48e468b05ffb2e1d8608e52d3621a8a48ae`); evidence/previous-2/checks/AC-24/exit-codes.json (SHA-256 `f5e286684fb363b0ba4feb6934aafb7b99352eacd442528d1ab9d1523a4e0d3c`); evidence/previous-2/checks/AC-24/observed.txt (SHA-256 `9de7566eaea08086b7c41a91be22f162c87a3475fd2f927dc1d8ef87ee00611e`); evidence/previous-2/checks/AC-24/out/.vercel/output/config.json (SHA-256 `02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84`); evidence/previous-2/checks/AC-24/out/.vercel/output/functions/api/relay.func/index.js (SHA-256 `6628db0098c1e24261f155762911549e8efd32a9fb5a0aa584972c14ce0d1d24`); evidence/previous-2/checks/AC-24/out/.vercel/output/static/index.html (SHA-256 `28c8b28d55bf86dee41667cb7350a06f2f0f367bc18a50ffabaee5684698e048`); evidence/previous-2/checks/AC-24/out/api/relay.ts (SHA-256 `65a1a572e7f0d46f3610c984da5e65f20a777c69d95bd411e7cc26c3e9b43071`); evidence/previous-2/checks/AC-24/out/vercel.json (SHA-256 `6976f770faa6afed923ddb414cd06f4633477ae042067f676b6e4dc8fcbdccfe`); evidence/previous-2/checks/AC-24/out/web/src/relay/relay-feeds.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`); evidence/previous-2/checks/AC-24/out/web/src/relay/relay.ts (SHA-256 `406d71b3f8a45ed0de16a4be8deda9e75ccc514d301e6f314004e18638db31b1`); evidence/previous-2/checks/AC-24/run.log (SHA-256 `cfe4fecfa80d6442d27df616ab87b6297403377061ebfd7fd3bc1d94237f6ff7`).
- R1 (matrix rule): pass. Evidence: evidence/previous-2/checks/R1/tests.log (SHA-256 `bb406b20f0e99555b8732e06a54e6c84efd6c30d595c4c8e3c387617eaf2e382`).
- R2 (matrix rule): pass. Evidence: evidence/previous-2/checks/R2/tests.log (SHA-256 `c7b681304f4c9ecfde87c9f8d84db00cd901edcde16a010fa3c4889bb4b73396`).
- R3 (matrix rule): pass. Evidence: evidence/previous-2/checks/R3/tests.log (SHA-256 `fde476658095e1fb55f2033524e55fdecd58ccc5b8d632655187721df0ab4480`).
- R4 (matrix rule): pass. Evidence: evidence/previous-2/checks/R4/tests.log (SHA-256 `1256384c3ef8dc5d1414bf2dde63dbf0b95fe5cd2e36c545fbbb675864388526`).
- R5 (matrix rule): pass. Evidence: evidence/previous-2/checks/R5/tests.log (SHA-256 `ae58bd2d887c9ab9631c14947d998c4c912af9484ebd5a605002488a6c0e2ef1`).
- R6 (matrix rule): pass. Evidence: evidence/previous-2/checks/R6/tests.log (SHA-256 `733842af4b39819c5b5af67c962d82134449ea197dd042ba66a6b391553aebaa`).
- R7 (matrix rule): pass. Evidence: evidence/previous-2/checks/R7/tests.log (SHA-256 `667b12a69d0bfcfb7dab7c4f201450655bce48d256dc3377fbfa99ae2d7846b0`).
- R8 (matrix rule): pass. Evidence: evidence/previous-2/checks/R8/tests.log (SHA-256 `23c1223fca39f85d3e11310820368b8edba5f8e88dbc2e005a50ae406f8e8a30`).
- R9 (matrix rule): pass. Evidence: evidence/previous-2/checks/R9/tests.log (SHA-256 `f83d8d930c9a80899d2bf10797596194e0cd2e68a9db7e234dfdf265c3500293`).
- R10 (matrix rule): pass. Evidence: evidence/previous-2/checks/R10/tests.log (SHA-256 `ec693e88b9ffde8f8fcebe6d43cdf7c0e49e158db95249f847d5ab214a71d60c`).
- R11 (matrix rule): pass. Evidence: evidence/previous-2/checks/R11/tests.log (SHA-256 `5fafc70005d0c2d1ee9472a3ef9eb08d7db67f9fb870af00adf05dac4802f38e`).
- R12 (matrix rule): pass. Evidence: evidence/previous-2/checks/R12/tests.log (SHA-256 `e175c7f878cb81085089ca79c90a5b0bdf6bcda6e681204ee598714b623faf24`).
- R13 (matrix rule): pass. Evidence: evidence/previous-2/checks/R13/tests.log (SHA-256 `d3415314597b2f2774fe3118e15bf82e6bf942305d7c7e78198d45b0fd81eaab`).

Other evidence files from this run:

- evidence/previous-2/contract-check.log (SHA-256 `7cb584556d768000545c2c45dd2da36d5a27f0bed881b65acc0a6219f1547306`)
- evidence/previous-2/kit/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`)
- evidence/previous-2/kit/lib.sh (SHA-256 `ba38e6c8f72c534f64f9ea56e5a7a13400e1e9c3c8f6917f5d76517556591b71`)
- evidence/previous-2/kit/pad.py (SHA-256 `2492f37098e0feec5a8d4774b6946c2101be101509e369004db72914ac95900e`)
- evidence/previous-2/kit/pyhook/__pycache__/sitecustomize.cpython-313.pyc (SHA-256 `429d90435a390c67d3be2e2c43ec19c81ff47eab88574c100c27551a970dd05b`)
- evidence/previous-2/kit/pyhook/sitecustomize.py (SHA-256 `6516a822566877d5d1a5fcbafbd3a26df14588efa01bf05aab6bb3302befc97a`)
- evidence/previous-2/kit/relay-server.cjs (SHA-256 `593df5ad4d4d042982c8e0bf1906a577f87129e43431c93ebeed7a1282fa94fd`)
- evidence/previous-2/kit/standin.py (SHA-256 `171cc4bd3fb2067c49d6c30ee594421c7ebc4af7ff60c126ff2d518192dbfc61`)
- evidence/previous-2/test-suite.log (SHA-256 `d77b08813aa07a57a1c635f821d709265de83b1e140732457300cf6279045e6f`)
- evidence/previous-2/tests-run.log (SHA-256 `d77b08813aa07a57a1c635f821d709265de83b1e140732457300cf6279045e6f`)

### Run 3 of 5: FAIL_WITH_EVIDENCE

Review loop 2, at commit `673d26ddb1d7cca7e4bbbd446fa5273fed0af8aa`, recorded 2026-12-12T20:59:34+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-3/checks/AC-01/01-feed-engine.log (SHA-256 `b94962738dee6fee74a1f6b517ff05283658b7c7bb99bdfb4e527c64455ad63a`); evidence/previous-3/checks/AC-01/direct-host-attempts.txt (SHA-256 `f89fc060586bf684cbf769996676234598d66a720c40763fe10b56b22d684d3e`); evidence/previous-3/checks/AC-01/driver.sh (SHA-256 `598f8b25efd8048330ff105ea5cf409634f7eb68c13dd6ddb3b585001137328a`); evidence/previous-3/checks/AC-01/exit-codes.json (SHA-256 `d28dd6c4b2fc1f164d5f34f847e1890844d201becaa65968455c103efcfed642`); evidence/previous-3/checks/AC-01/feed.json (SHA-256 `89e94b6670fdd4764491d1cbb0aaec6e08eb1f5a934e2f36f891249f05a0affc`); evidence/previous-3/checks/AC-01/feed.json.copy (SHA-256 `89e94b6670fdd4764491d1cbb0aaec6e08eb1f5a934e2f36f891249f05a0affc`); evidence/previous-3/checks/AC-01/feeds.yaml (SHA-256 `23e2d29ae5f20171417af049b465ee240508b458ad25254cab51a43766272c3b`); evidence/previous-3/checks/AC-01/observed.txt (SHA-256 `ee96822513b90668a517daab316c5bd7d2f163ff90f1642094ea6b727587311f`); evidence/previous-3/checks/AC-01/proxy.jsonl (SHA-256 `f89fc060586bf684cbf769996676234598d66a720c40763fe10b56b22d684d3e`); evidence/previous-3/checks/AC-01/relay-requests.txt (SHA-256 `1defa375cf3702dca84c2f5c3f57de680a78040cae1596aab349bf7aa6b79790`); evidence/previous-3/checks/AC-01/relay.jsonl (SHA-256 `1defa375cf3702dca84c2f5c3f57de680a78040cae1596aab349bf7aa6b79790`); evidence/previous-3/checks/AC-01/run.log (SHA-256 `45a4fd83778b2593ec321caf4c1aeeeb33e87557ca48185335ed4f0bb94b2e5b`); evidence/previous-3/checks/AC-01/spec.json (SHA-256 `0556ad1f96307f31c4f7ef0aa895f96ffd16f31a2ec8b741f66d62678fe515be`); evidence/previous-3/checks/AC-01/state/items.json (SHA-256 `dfd638a21225cc9c95f1391d8df720f579c0bab47d7ddb06275113deeada8086`).
- AC-02 (scenario): pass. Evidence: evidence/previous-3/checks/AC-02/bundle-prepare.log (SHA-256 `b6922ec6f76fe950605b636f270829772dc3b8bd9d03ee4308e1bc96014a6ad9`); evidence/previous-3/checks/AC-02/bundle-relay.log (SHA-256 `4bd6feb2960e63bb263cd70696dee16b540cb6325a0620d88a4b25b9859d01ce`); evidence/previous-3/checks/AC-02/call-1.log (SHA-256 `339dedc7467885cc91a39175e67aa0b6d272291a912602ca8fd019f1d4eed88c`); evidence/previous-3/checks/AC-02/call-2.log (SHA-256 `c2fb0e406a802a1a800d12e6988d5cdd7b56c7d3c943db7689467b2c7018687e`); evidence/previous-3/checks/AC-02/driver.sh (SHA-256 `64bd27a377f142cde1cc59e583b99f3ee6ec4b78e08ab6b7669fd393a5fe8001`); evidence/previous-3/checks/AC-02/exit-codes.json (SHA-256 `5dd5271f822abbd4d8637c740c78e34b8b97f719879f3c95e385346a783d3ef1`); evidence/previous-3/checks/AC-02/expected-feed.txt (SHA-256 `5c54f1c208dcf2cbaed3b055833866e2ce9edec0b06165c81ec26f76c454b976`); evidence/previous-3/checks/AC-02/host-requests.txt (SHA-256 `875085f7d3877bf8552fed5ccb1847c57b6b0f5f5630a80fc18d0317df9de7d9`); evidence/previous-3/checks/AC-02/host.json (SHA-256 `ae9e16ac750bf5edc95faefcbbd5de324382995446d74fec67a9dcae97a4f558`); evidence/previous-3/checks/AC-02/host.jsonl (SHA-256 `875085f7d3877bf8552fed5ccb1847c57b6b0f5f5630a80fc18d0317df9de7d9`); evidence/previous-3/checks/AC-02/observed.txt (SHA-256 `ab6bbed229a214ddd4fbba5787d3564beda35aa1bc2d7b64d1db309b12f4057a`); evidence/previous-3/checks/AC-02/out/.vercel/output/config.json (SHA-256 `02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84`); evidence/previous-3/checks/AC-02/out/.vercel/output/functions/api/relay.func/index.js (SHA-256 `6628db0098c1e24261f155762911549e8efd32a9fb5a0aa584972c14ce0d1d24`); evidence/previous-3/checks/AC-02/out/.vercel/output/static/index.html (SHA-256 `624aa0a324b51aa4c974e3ebdb331c33339b04cc7fdb09f874fb156f4cfc2d8f`); evidence/previous-3/checks/AC-02/out/api/relay.ts (SHA-256 `65a1a572e7f0d46f3610c984da5e65f20a777c69d95bd411e7cc26c3e9b43071`); evidence/previous-3/checks/AC-02/out/vercel.json (SHA-256 `6976f770faa6afed923ddb414cd06f4633477ae042067f676b6e4dc8fcbdccfe`); evidence/previous-3/checks/AC-02/out/web/src/relay/relay-feeds.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`); evidence/previous-3/checks/AC-02/out/web/src/relay/relay.ts (SHA-256 `406d71b3f8a45ed0de16a4be8deda9e75ccc514d301e6f314004e18638db31b1`); evidence/previous-3/checks/AC-02/run.log (SHA-256 `81ed7974e55bb4653441c2b1692e88dabaefa08f9ed88456090dccd06ec80f59`); evidence/previous-3/checks/AC-02/site/index.html (SHA-256 `624aa0a324b51aa4c974e3ebdb331c33339b04cc7fdb09f874fb156f4cfc2d8f`).
- AC-03 (scenario): pass. Evidence: evidence/previous-3/checks/AC-03/bundle-prepare.log (SHA-256 `879c20f8aac0c6d647bca22b43bb0a79d3ec9d7ac469059dc769ab1888bebb08`); evidence/previous-3/checks/AC-03/bundle-relay.log (SHA-256 `edde12c9e610ea5bc05e0b0163a92bbc581dccbd9081cb3cfeca77eaed094420`); evidence/previous-3/checks/AC-03/driver.sh (SHA-256 `96da1220614b5702805d21500028eac8f6279adea46af7d1eec4533a888214a9`); evidence/previous-3/checks/AC-03/exit-codes.json (SHA-256 `8f7cb34e9f54368eaa45b0ec71b1139bec2b826132a8b7b1a831f0414c3f00d1`); evidence/previous-3/checks/AC-03/host-requests.txt (SHA-256 `668e2b4e65de24596755da7fa21986823fcc93a910c1a5f68ec4bf5b80381d44`); evidence/previous-3/checks/AC-03/host.json (SHA-256 `3aff0b44ef1e78be9fe617a2eb83e28a4d3ae94f8d0e27533cbad2cbabc2b33f`); evidence/previous-3/checks/AC-03/host.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-3/checks/AC-03/long-link.log (SHA-256 `ea5101fe60065ad400dcf250d57cf222531ce72e87ff9b5aa681a16eb2dcf4d7`); evidence/previous-3/checks/AC-03/no-link.log (SHA-256 `216d78f8b72454ce8d487a6b9cf5ad7f47ba871b8c8cb81f4013e74b693ea849`); evidence/previous-3/checks/AC-03/observed.txt (SHA-256 `9ca8792097ee0c62ab9f0b461f72740c31c3f761a7bf5b476a2b2baa71db09ab`); evidence/previous-3/checks/AC-03/other-parameter.log (SHA-256 `605180dd80f86ec3e0c3fe7e2a8e42ceece36a404eb426ed3ce5e1343c0a5927`); evidence/previous-3/checks/AC-03/other.log (SHA-256 `70345ff3b593dbda4d7fe47a05b2b4b0a8cab219bdd98a43162518e3ae6029f8`); evidence/previous-3/checks/AC-03/out/.vercel/output/config.json (SHA-256 `02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84`); evidence/previous-3/checks/AC-03/out/.vercel/output/functions/api/relay.func/index.js (SHA-256 `6628db0098c1e24261f155762911549e8efd32a9fb5a0aa584972c14ce0d1d24`); evidence/previous-3/checks/AC-03/out/.vercel/output/static/index.html (SHA-256 `624aa0a324b51aa4c974e3ebdb331c33339b04cc7fdb09f874fb156f4cfc2d8f`); evidence/previous-3/checks/AC-03/out/api/relay.ts (SHA-256 `65a1a572e7f0d46f3610c984da5e65f20a777c69d95bd411e7cc26c3e9b43071`); evidence/previous-3/checks/AC-03/out/vercel.json (SHA-256 `6976f770faa6afed923ddb414cd06f4633477ae042067f676b6e4dc8fcbdccfe`); evidence/previous-3/checks/AC-03/out/web/src/relay/relay-feeds.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`); evidence/previous-3/checks/AC-03/out/web/src/relay/relay.ts (SHA-256 `406d71b3f8a45ed0de16a4be8deda9e75ccc514d301e6f314004e18638db31b1`); evidence/previous-3/checks/AC-03/post-data.log (SHA-256 `fed59b60caa42dfa86d9936d4b6667cd90bc76139c891bf62d61cbabf9cca185`).
- AC-04 (scenario): pass. Evidence: evidence/previous-3/checks/AC-04/01-feed-engine.log (SHA-256 `f212441a3fa05c9834311ad6c6269bea5dbf0184f58d32bef1f7635d676946f9`); evidence/previous-3/checks/AC-04/driver.sh (SHA-256 `974e8eb035a2d261e4056b00552e74b5aefb93cee0f1b84972263c2bf1029aa2`); evidence/previous-3/checks/AC-04/exit-codes.json (SHA-256 `95f9619b05350e59b196ab577cf6b64bb144497ff11f4fa5a94b5f9f42e435e6`); evidence/previous-3/checks/AC-04/feed-summary.txt (SHA-256 `147ea2e0f5f60bbb65a5ca6164526f16ae6ddad187fd613342fec308876aa49a`); evidence/previous-3/checks/AC-04/feed.json (SHA-256 `826b452b64e5021403bcd65b85222c6227a5ece049492bbe7fce1768dbeb9bc8`); evidence/previous-3/checks/AC-04/feeds.yaml (SHA-256 `b69544977f574aaf9fbb23e3cabec7e0da329fca487c406df7b6c5211659af65`); evidence/previous-3/checks/AC-04/host.json (SHA-256 `00bdbac14ffaadeb68e0208a41ba0509b77ad5455a6fc43f632e44c6cc570e43`); evidence/previous-3/checks/AC-04/host.jsonl (SHA-256 `ab3abbcda78a997e647ef8f6f70691d1ba622fa9172921cc33f2bbcda6e5bf70`); evidence/previous-3/checks/AC-04/observed.txt (SHA-256 `d026ecd07761cce73b0e22f5f00148406b5b5c126af257ca64f8dcab6bfe4ff4`); evidence/previous-3/checks/AC-04/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-3/checks/AC-04/relay-requests.txt (SHA-256 `4e46a18926cdff998196dc7af669e0b8e4fd6501d8962c56f026b87193370d4c`); evidence/previous-3/checks/AC-04/relay.jsonl (SHA-256 `4e46a18926cdff998196dc7af669e0b8e4fd6501d8962c56f026b87193370d4c`); evidence/previous-3/checks/AC-04/run.log (SHA-256 `9a1484178ff73fc4329a9af36f614813e1ccb34abafabc7e3e0ef415581ac732`); evidence/previous-3/checks/AC-04/spec.json (SHA-256 `9057a5aa511be2bcd3b20a6418d46f01290a723f5fb1f203bd9f9b244aecbc98`); evidence/previous-3/checks/AC-04/state/items.json (SHA-256 `0bbe8cf86e836d9c76f231ec4903f4bbd110dac6c60c5766746d8c695f1a329c`).
- AC-05 (scenario): pass. Evidence: evidence/previous-3/checks/AC-05/01-feed-engine.log (SHA-256 `8b542369c28e16260d75fccc0a9a435875ebcfed9c40d547f1711f9e25744cb2`); evidence/previous-3/checks/AC-05/driver.sh (SHA-256 `b230bbd6ff05f428dff4e59b653f8e4e56a5a423a4d21ff1e213d471896c0cc0`); evidence/previous-3/checks/AC-05/exit-codes.json (SHA-256 `857dce5fe5fa59fbe14526b0df2573e892c9e25111050c07094d2253e5126234`); evidence/previous-3/checks/AC-05/feed-summary.txt (SHA-256 `6a565f4d3fc178070024a62c53f586d4be3d196f37d615cf41668eadd8d74d85`); evidence/previous-3/checks/AC-05/feed.json (SHA-256 `ebb429cb8bb8289674042218b784a542bfd7b2cb523beb66bf0e756e2f193518`); evidence/previous-3/checks/AC-05/feeds.yaml (SHA-256 `3af8e83b1e6ff9491cce27a88780e86a6571a87976e9ae42ed32cf83619e6172`); evidence/previous-3/checks/AC-05/host.json (SHA-256 `39f2cf3875eb99e8579a050aeb8d86465d001ae145101c056c5d76bccbdb109d`); evidence/previous-3/checks/AC-05/host.jsonl (SHA-256 `ab3abbcda78a997e647ef8f6f70691d1ba622fa9172921cc33f2bbcda6e5bf70`); evidence/previous-3/checks/AC-05/observed.txt (SHA-256 `bfa6c7da8ffe4c439faedf344ad5db6b5dafd17b350cbf7d307f25c048a37860`); evidence/previous-3/checks/AC-05/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-3/checks/AC-05/relay-requests.txt (SHA-256 `15a5167ff83463f495e729f0122d6b7e451791631fd09d7dc88e02bbdb289689`); evidence/previous-3/checks/AC-05/relay.jsonl (SHA-256 `15a5167ff83463f495e729f0122d6b7e451791631fd09d7dc88e02bbdb289689`); evidence/previous-3/checks/AC-05/run.log (SHA-256 `5a305b58410cc993d472b833ef91ae5952176e19bc09fff1c790649b71416f7b`); evidence/previous-3/checks/AC-05/spec.json (SHA-256 `8d021195712bc3932b66fc0b80043391ed5b5cda946013dff1459d3d49b6fc08`); evidence/previous-3/checks/AC-05/state/items.json (SHA-256 `0bbe8cf86e836d9c76f231ec4903f4bbd110dac6c60c5766746d8c695f1a329c`).
- AC-06 (scenario): pass. Evidence: evidence/previous-3/checks/AC-06/01-feed-engine.log (SHA-256 `9dcd9ffcd3e9b8f2185f186cba0a273d31058a4255d65bc64da6c414439a2555`); evidence/previous-3/checks/AC-06/driver.sh (SHA-256 `c1717e6bfa0517534f47f1cf881e9f13d8ec29f319f49e9989518537236bbf09`); evidence/previous-3/checks/AC-06/exit-codes.json (SHA-256 `b5183b3f7848486ceb24d42bd917a3c7996bca01243dc76c2c96bb43fad0bf88`); evidence/previous-3/checks/AC-06/feed-summary.txt (SHA-256 `d32fca655d7ccec0448098f6327edf61358a1f1447ccf634c3303ad55d36a594`); evidence/previous-3/checks/AC-06/feed.json (SHA-256 `4875a84edfbd326eebae92a3d25b3f0ca04e7b1c17c2ac10f1948173775ab40b`); evidence/previous-3/checks/AC-06/feeds.yaml (SHA-256 `54fe26a9d1506a5a95b5113970d8d1fccb9ec1ac800590912f8de04be77bff64`); evidence/previous-3/checks/AC-06/host.json (SHA-256 `39f2cf3875eb99e8579a050aeb8d86465d001ae145101c056c5d76bccbdb109d`); evidence/previous-3/checks/AC-06/host.jsonl (SHA-256 `ab3abbcda78a997e647ef8f6f70691d1ba622fa9172921cc33f2bbcda6e5bf70`); evidence/previous-3/checks/AC-06/observed.txt (SHA-256 `10bdee9a571f0f6276054c06f72afa03627f966e8dfb308c0e71745b5f184867`); evidence/previous-3/checks/AC-06/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-3/checks/AC-06/relay-requests.txt (SHA-256 `bd88dea288e9774d610220f1009e8ceb0a978525211d914bd960d507633ebdb4`); evidence/previous-3/checks/AC-06/relay.jsonl (SHA-256 `bd88dea288e9774d610220f1009e8ceb0a978525211d914bd960d507633ebdb4`); evidence/previous-3/checks/AC-06/run.log (SHA-256 `c14d1a21baa9d09950e9613f6c13480f756e40c9efdb9ee7dcd68f51a2e6f8c9`); evidence/previous-3/checks/AC-06/spec.json (SHA-256 `67921bb237c8e4cb3315da5e2d64b206d454280adf305f60b0c3a429f8f42f1a`); evidence/previous-3/checks/AC-06/state/items.json (SHA-256 `0bbe8cf86e836d9c76f231ec4903f4bbd110dac6c60c5766746d8c695f1a329c`).
- AC-07 (scenario): pass. Evidence: evidence/previous-3/checks/AC-07/big.log (SHA-256 `fb0df1a7af104e132c2332f24c30c78045cbcbd6f572addcc02c7488abb1cd21`); evidence/previous-3/checks/AC-07/bundle-prepare.log (SHA-256 `52ad6eb825de34f09be0ac6d5bb3566f3c60fef2908d3daa93ec3f13ea92aad6`); evidence/previous-3/checks/AC-07/bundle-relay.log (SHA-256 `d01e1d1d555bb109df48fbbd037b6cbe3a344462eb9737bc613860ed8da97e26`); evidence/previous-3/checks/AC-07/driver.sh (SHA-256 `6086f51601cde820fafb11beaa774d82075ffb94790551bcc54b9b58e7e04a3e`); evidence/previous-3/checks/AC-07/exit-codes.json (SHA-256 `19de9a02b13bbb2ed452d290cfd662651d6ef5c77823826e30d39bc4f0d04f59`); evidence/previous-3/checks/AC-07/host-requests.txt (SHA-256 `a65a8fffad4ae3972fee369311004c8ee2749a355c25d7bd6400a68e5a649242`); evidence/previous-3/checks/AC-07/host.json (SHA-256 `631fe1e8a12fcfd59f0580034b62a950bb8dfb3cfbb7e086abccf2478b4db973`); evidence/previous-3/checks/AC-07/host.jsonl (SHA-256 `a65a8fffad4ae3972fee369311004c8ee2749a355c25d7bd6400a68e5a649242`); evidence/previous-3/checks/AC-07/observed.txt (SHA-256 `bedcb74d79ea03183fe7692ac51919c87eb01c77a2737c76e3e3e205acf1e6d3`); evidence/previous-3/checks/AC-07/out/.vercel/output/config.json (SHA-256 `02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84`); evidence/previous-3/checks/AC-07/out/.vercel/output/functions/api/relay.func/index.js (SHA-256 `6628db0098c1e24261f155762911549e8efd32a9fb5a0aa584972c14ce0d1d24`); evidence/previous-3/checks/AC-07/out/.vercel/output/static/index.html (SHA-256 `624aa0a324b51aa4c974e3ebdb331c33339b04cc7fdb09f874fb156f4cfc2d8f`); evidence/previous-3/checks/AC-07/out/api/relay.ts (SHA-256 `65a1a572e7f0d46f3610c984da5e65f20a777c69d95bd411e7cc26c3e9b43071`); evidence/previous-3/checks/AC-07/out/vercel.json (SHA-256 `6976f770faa6afed923ddb414cd06f4633477ae042067f676b6e4dc8fcbdccfe`); evidence/previous-3/checks/AC-07/out/web/src/relay/relay-feeds.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`); evidence/previous-3/checks/AC-07/out/web/src/relay/relay.ts (SHA-256 `406d71b3f8a45ed0de16a4be8deda9e75ccc514d301e6f314004e18638db31b1`); evidence/previous-3/checks/AC-07/run.log (SHA-256 `a8363eda18465ff2b439c3ea707b551eaa8671a9b79aad3856bdc238d75d54d1`); evidence/previous-3/checks/AC-07/site/index.html (SHA-256 `624aa0a324b51aa4c974e3ebdb331c33339b04cc7fdb09f874fb156f4cfc2d8f`); evidence/previous-3/checks/AC-07/slow.log (SHA-256 `82fd31e10917286eaa27e53a322de41f00f4d85ec8b20d8d5f79307d0be6e163`).
- AC-08 (scenario): pass. Evidence: evidence/previous-3/checks/AC-08/01-feed-engine.log (SHA-256 `7a7930b3a08253850b8f817ad53090322a144d70796ee0af21f28002fee038ee`); evidence/previous-3/checks/AC-08/driver.sh (SHA-256 `2b67ffde6acd24d8e7c84e101dc7bc98c3b5917904cecb53d66b765bbcc288d7`); evidence/previous-3/checks/AC-08/exit-codes.json (SHA-256 `abfd8ecbacac82ddcfe19e9f4fbcac0348fa7cc4946cf51eac57a14aefdf18ef`); evidence/previous-3/checks/AC-08/feed-summary.txt (SHA-256 `ef95f38c95b39f3b3654bd17de80fe460c12013576cc6d4af537b39c6c701a9d`); evidence/previous-3/checks/AC-08/feed.json (SHA-256 `0a640a2de64d50a13b3a8e04e1e2f2f468fdca7f263e0a2f84fb7f19cb425771`); evidence/previous-3/checks/AC-08/feeds.yaml (SHA-256 `9fb5170e506728ae1cb0a380311c74fdef08c3985bf8fb75fa8fa5ecd2451915`); evidence/previous-3/checks/AC-08/host.json (SHA-256 `39f2cf3875eb99e8579a050aeb8d86465d001ae145101c056c5d76bccbdb109d`); evidence/previous-3/checks/AC-08/host.jsonl (SHA-256 `ab3abbcda78a997e647ef8f6f70691d1ba622fa9172921cc33f2bbcda6e5bf70`); evidence/previous-3/checks/AC-08/observed.txt (SHA-256 `3e846f51a9df338cc4065cd313e07866fffbf33b9dc0d97b929fbbe1464bfcfb`); evidence/previous-3/checks/AC-08/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-3/checks/AC-08/relay-requests.txt (SHA-256 `9141ba2f0f73202f1d9fe53355958078c95bce3747237afe27ec331002686bd3`); evidence/previous-3/checks/AC-08/relay.jsonl (SHA-256 `9141ba2f0f73202f1d9fe53355958078c95bce3747237afe27ec331002686bd3`); evidence/previous-3/checks/AC-08/run.log (SHA-256 `d233f8dd44bd5226d58f6061a1659c450fc3a346c87a8fba61740c7e40084818`); evidence/previous-3/checks/AC-08/spec.json (SHA-256 `556a8229e2c6d84dc395da59320cb817061665ff04cf6fbf524c693ebad305a4`); evidence/previous-3/checks/AC-08/state/items.json (SHA-256 `0bbe8cf86e836d9c76f231ec4903f4bbd110dac6c60c5766746d8c695f1a329c`).
- AC-09 (scenario): pass. Evidence: evidence/previous-3/checks/AC-09/01-feed-engine.log (SHA-256 `2a68f404ede3e6b6907f276e7fc85339bfe20b3808deaa33fb86f108cdf73908`); evidence/previous-3/checks/AC-09/driver.sh (SHA-256 `56b97598dd4e14d22def7c4ac06f163f76e38e4c5234311180e813164065ae2b`); evidence/previous-3/checks/AC-09/exit-codes.json (SHA-256 `45c12e597d46d938c752b99ce20f406e96755059823d7f5bf775bde57fa4aec2`); evidence/previous-3/checks/AC-09/feed-summary.txt (SHA-256 `0365401925bcf2d9472aef17eac8bc1f65e557cde5c72a15fe905a2868757f3f`); evidence/previous-3/checks/AC-09/feed.json (SHA-256 `a2fe6a0c91ad3d778e241cd3b6b8c9912dbb1efe6ba455cdedeb6bc2fc55212b`); evidence/previous-3/checks/AC-09/feeds.yaml (SHA-256 `d3bd491267c0262c6f3e8acfea653ae981d84970a22fe8f36dd710073525b4d6`); evidence/previous-3/checks/AC-09/host.json (SHA-256 `39f2cf3875eb99e8579a050aeb8d86465d001ae145101c056c5d76bccbdb109d`); evidence/previous-3/checks/AC-09/host.jsonl (SHA-256 `ab3abbcda78a997e647ef8f6f70691d1ba622fa9172921cc33f2bbcda6e5bf70`); evidence/previous-3/checks/AC-09/observed.txt (SHA-256 `50f6d68bd439cc2ab15715e7e202ef7f580497de2151dbb1ee063ca05940d316`); evidence/previous-3/checks/AC-09/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-3/checks/AC-09/relay-requests.txt (SHA-256 `d3829a806458770faf0d25fe3d4c34d336e748f9a83f4bbb776b8c174818338c`); evidence/previous-3/checks/AC-09/relay.jsonl (SHA-256 `d3829a806458770faf0d25fe3d4c34d336e748f9a83f4bbb776b8c174818338c`); evidence/previous-3/checks/AC-09/run.log (SHA-256 `f97df57822e3bb780b2b3f23e2b992899bdfd4816952c1e20d6dee119bc5df11`); evidence/previous-3/checks/AC-09/spec.json (SHA-256 `d8d2da27c261e4c1cd5156a737345e7a59fe35cc4d15ab607fc8fada2fa7d5f4`); evidence/previous-3/checks/AC-09/state/items.json (SHA-256 `0bbe8cf86e836d9c76f231ec4903f4bbd110dac6c60c5766746d8c695f1a329c`).
- AC-10 (scenario): pass. Evidence: evidence/previous-3/checks/AC-10/bundle-prepare.log (SHA-256 `60c18d0ea4530230cd90c7e497e8d7867d6b23960d4138021b384d40775cd759`); evidence/previous-3/checks/AC-10/bundle-relay.log (SHA-256 `21386bc43061ec6ab31718f575fbff5d7e6c6fd809b2d81158610d27eeca9aa4`); evidence/previous-3/checks/AC-10/driver.sh (SHA-256 `788cf491dc334cdff79ea8d3927fd9e44530d93ab009e04bb94aa3c10d1d755a`); evidence/previous-3/checks/AC-10/exit-codes.json (SHA-256 `4c3b5fc07b86d352da0dcbd8f1ebfdbf6939714207edc99aa6d21e29c97d7c0d`); evidence/previous-3/checks/AC-10/host-requests.txt (SHA-256 `1cb156553988a9508cc7aaa9326bb281799307cc5f172ba329eef2da5d812abf`); evidence/previous-3/checks/AC-10/host.json (SHA-256 `bee96e54b4d149bc2059359404bc8583d6b960ddc549b2681ac685d7ebcb15a8`); evidence/previous-3/checks/AC-10/host.jsonl (SHA-256 `1cb156553988a9508cc7aaa9326bb281799307cc5f172ba329eef2da5d812abf`); evidence/previous-3/checks/AC-10/observed.txt (SHA-256 `c1a64c2138a3f69c28f7d107edb2c61e7aaadeb0fa742fb975a9ec4987f264d3`); evidence/previous-3/checks/AC-10/out/.vercel/output/config.json (SHA-256 `02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84`); evidence/previous-3/checks/AC-10/out/.vercel/output/functions/api/relay.func/index.js (SHA-256 `6628db0098c1e24261f155762911549e8efd32a9fb5a0aa584972c14ce0d1d24`); evidence/previous-3/checks/AC-10/out/.vercel/output/static/index.html (SHA-256 `624aa0a324b51aa4c974e3ebdb331c33339b04cc7fdb09f874fb156f4cfc2d8f`); evidence/previous-3/checks/AC-10/out/api/relay.ts (SHA-256 `65a1a572e7f0d46f3610c984da5e65f20a777c69d95bd411e7cc26c3e9b43071`); evidence/previous-3/checks/AC-10/out/vercel.json (SHA-256 `6976f770faa6afed923ddb414cd06f4633477ae042067f676b6e4dc8fcbdccfe`); evidence/previous-3/checks/AC-10/out/web/src/relay/relay-feeds.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`); evidence/previous-3/checks/AC-10/out/web/src/relay/relay.ts (SHA-256 `406d71b3f8a45ed0de16a4be8deda9e75ccc514d301e6f314004e18638db31b1`); evidence/previous-3/checks/AC-10/redirects.log (SHA-256 `428f387863f551fc65abd712c7a8137576d184181f5515cb8928046bda8df880`); evidence/previous-3/checks/AC-10/run.log (SHA-256 `59b01c4cba673264daf018496128386329bdfd23fbb55aa6adea4ba16b6b39c2`); evidence/previous-3/checks/AC-10/site/index.html (SHA-256 `624aa0a324b51aa4c974e3ebdb331c33339b04cc7fdb09f874fb156f4cfc2d8f`); evidence/previous-3/checks/AC-10/unreachable.log (SHA-256 `609adf00686665bfe04f34134a0e4f463a20f9791db3f1b408c356caf7fbb24c`).
- AC-11 (scenario): pass. Evidence: evidence/previous-3/checks/AC-11/01-feed-engine.log (SHA-256 `dd0c48d1aa550537a16f13fc039515f7de0413e5984ba338dee91137e458f76c`); evidence/previous-3/checks/AC-11/driver.sh (SHA-256 `02847685ba8ce9e1fd8a3e8e49d6ace5110669383206c21eb74a6f7eecc0d429`); evidence/previous-3/checks/AC-11/exit-codes.json (SHA-256 `087e6cc1811df65d311b9f928c8a0ece90f9f4cd6fa1f720ceb5dcbc275fa9e4`); evidence/previous-3/checks/AC-11/feed-summary.txt (SHA-256 `cee91a8fab4c8fa84ca71e8ecff50a384cd8a7fe4eee7b4fd715ad0cf149e87a`); evidence/previous-3/checks/AC-11/feed.json (SHA-256 `38bd34f57c5feb704187ad2aebb60255bfcaef736b4becc43223b4351f6f444a`); evidence/previous-3/checks/AC-11/feeds.yaml (SHA-256 `9fb5170e506728ae1cb0a380311c74fdef08c3985bf8fb75fa8fa5ecd2451915`); evidence/previous-3/checks/AC-11/host.json (SHA-256 `39f2cf3875eb99e8579a050aeb8d86465d001ae145101c056c5d76bccbdb109d`); evidence/previous-3/checks/AC-11/host.jsonl (SHA-256 `ab3abbcda78a997e647ef8f6f70691d1ba622fa9172921cc33f2bbcda6e5bf70`); evidence/previous-3/checks/AC-11/observed.txt (SHA-256 `80d839d74d94b8cb6d0695b3ce5af72ae64c04d7bcc248fbeb1b5115a28287d6`); evidence/previous-3/checks/AC-11/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-3/checks/AC-11/relay-requests.txt (SHA-256 `9141ba2f0f73202f1d9fe53355958078c95bce3747237afe27ec331002686bd3`); evidence/previous-3/checks/AC-11/relay.jsonl (SHA-256 `9141ba2f0f73202f1d9fe53355958078c95bce3747237afe27ec331002686bd3`); evidence/previous-3/checks/AC-11/run.log (SHA-256 `f79f640e7829d238463bb3091d1b2ed8b15e1ffd20c3b35f559ede3115886b19`); evidence/previous-3/checks/AC-11/spec.json (SHA-256 `953388542e656036fa42621f5e27df24831fc1b884cd6b42a8074e324857e732`); evidence/previous-3/checks/AC-11/state/items.json (SHA-256 `0bbe8cf86e836d9c76f231ec4903f4bbd110dac6c60c5766746d8c695f1a329c`).
- AC-12 (scenario): pass. Evidence: evidence/previous-3/checks/AC-12/01-feed-engine.log (SHA-256 `daadeab9ccfb600d1742e4415c0eda2445b70cd032dfef52c9b83b1be770c924`); evidence/previous-3/checks/AC-12/driver.sh (SHA-256 `47bf3dcf979a106676b5b0b25c613d6e1350be4a1654d4388b078dfb85e2b0c5`); evidence/previous-3/checks/AC-12/exit-codes.json (SHA-256 `f6727b1286396ccb9669243e262392ee4068a758be186d854d002a0a99d22f19`); evidence/previous-3/checks/AC-12/feed-summary.txt (SHA-256 `a875efb7dafdb42d9a7ddb0708f20e507601ed6eb034d331e21e86aa02ed6d77`); evidence/previous-3/checks/AC-12/feed.json (SHA-256 `5404340b55672f77dee95c157b7455621b3b45a75a04688a44173ff3958c46c5`); evidence/previous-3/checks/AC-12/feeds.yaml (SHA-256 `d3bd491267c0262c6f3e8acfea653ae981d84970a22fe8f36dd710073525b4d6`); evidence/previous-3/checks/AC-12/host.json (SHA-256 `39f2cf3875eb99e8579a050aeb8d86465d001ae145101c056c5d76bccbdb109d`); evidence/previous-3/checks/AC-12/host.jsonl (SHA-256 `ab3abbcda78a997e647ef8f6f70691d1ba622fa9172921cc33f2bbcda6e5bf70`); evidence/previous-3/checks/AC-12/observed.txt (SHA-256 `092fb27052288943ec131f180cc84055198122f3507e19da858963245b43603a`); evidence/previous-3/checks/AC-12/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-3/checks/AC-12/reason.txt (SHA-256 `1313aeed6e173d1d1c7a04f29283b6732685dcc20b0922ce8029e4b47c0a4de0`); evidence/previous-3/checks/AC-12/relay-requests.txt (SHA-256 `1defa375cf3702dca84c2f5c3f57de680a78040cae1596aab349bf7aa6b79790`); evidence/previous-3/checks/AC-12/relay.jsonl (SHA-256 `1defa375cf3702dca84c2f5c3f57de680a78040cae1596aab349bf7aa6b79790`); evidence/previous-3/checks/AC-12/run.log (SHA-256 `3a0377264c73714bda6768f06f41a0bf19d5087c05a4fec7880867cbdc33a058`); evidence/previous-3/checks/AC-12/spec.json (SHA-256 `1eecba65ae57e287799946ac420501fd5c92436adf190a1186a37abe284fcd13`); evidence/previous-3/checks/AC-12/state/items.json (SHA-256 `0bbe8cf86e836d9c76f231ec4903f4bbd110dac6c60c5766746d8c695f1a329c`).
- AC-13 (scenario): pass. Evidence: evidence/previous-3/checks/AC-13/01-feed-engine.log (SHA-256 `9296ad023392a738c3721cf6219692a5f787fd6e262760b71bd136f8c26fcd61`); evidence/previous-3/checks/AC-13/driver.sh (SHA-256 `43864bf5546a5300f605fc545c34ecc343729c14b1de73a0c98bbc298b71d240`); evidence/previous-3/checks/AC-13/exit-codes.json (SHA-256 `3509af5a591a38edfb9ffb8b5cad3086f040935537a8107626b039fe6928293d`); evidence/previous-3/checks/AC-13/feed-summary.txt (SHA-256 `59ff534a7577dedcf2f60bc27632bad0eff536549dee7d33c4b06b02241da1c7`); evidence/previous-3/checks/AC-13/feed.json (SHA-256 `ff16ac022dcdd3a27563fd5700c285a6ed63e6b4181ca6264b519a438037bfe0`); evidence/previous-3/checks/AC-13/feeds.yaml (SHA-256 `834f2f71d0978fbb11d504039b69caa1ac77989aa1d3114b822fc37838b84054`); evidence/previous-3/checks/AC-13/host.json (SHA-256 `39f2cf3875eb99e8579a050aeb8d86465d001ae145101c056c5d76bccbdb109d`); evidence/previous-3/checks/AC-13/host.jsonl (SHA-256 `ab3abbcda78a997e647ef8f6f70691d1ba622fa9172921cc33f2bbcda6e5bf70`); evidence/previous-3/checks/AC-13/observed.txt (SHA-256 `33cb540871494489b006e458597f13acdb572fd7487c4d0d8bef07f7887bb5a5`); evidence/previous-3/checks/AC-13/proxy-attempts.txt (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-3/checks/AC-13/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-3/checks/AC-13/relay-requests.txt (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-3/checks/AC-13/relay.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-3/checks/AC-13/run.log (SHA-256 `c34d30cfe3f01c70b86ecbe483b1643724179c91021a08bb3e55eb3575a30fd7`); evidence/previous-3/checks/AC-13/spec.json (SHA-256 `b9664551e9fc34cb32807d7592ed89f0ea200f3a44726a9d64df800a6e4a0c3d`); evidence/previous-3/checks/AC-13/state/items.json (SHA-256 `0bbe8cf86e836d9c76f231ec4903f4bbd110dac6c60c5766746d8c695f1a329c`).
- AC-14 (scenario): pass. Evidence: evidence/previous-3/checks/AC-14/01-feed-engine.log (SHA-256 `d1985985138baf9ddfe8de41686f8a6f9761c53ef27beff5b0f526880a77fce4`); evidence/previous-3/checks/AC-14/driver.sh (SHA-256 `871d8afcfb09f6934903b271dadbb369f015b72de3bffb1d9e1e06c8b3c563b9`); evidence/previous-3/checks/AC-14/exit-codes.json (SHA-256 `6bc237e76ebd77c47058a828a005b344fbe4131eceb62c29ca910f53388f6dea`); evidence/previous-3/checks/AC-14/feed-summary.txt (SHA-256 `22f2dd248833c78e77f7db3de28218fec6b34d2fb28a8b8996c6730fbf18ef71`); evidence/previous-3/checks/AC-14/feed.json (SHA-256 `dafe7e5a4ce8233f8a14ef4a59ba2b55db9700e7c0b688a24f95e0df545dabff`); evidence/previous-3/checks/AC-14/feeds.yaml (SHA-256 `09115bcaf78312b0fd5c96c10667fc22d6c533e5710ce83afe7e9ca1aaf5ec51`); evidence/previous-3/checks/AC-14/host-requests.txt (SHA-256 `66430a8af539943d6aa19fe26980164519253d1a5d7eb7529f05e59748cb9158`); evidence/previous-3/checks/AC-14/host.json (SHA-256 `39f2cf3875eb99e8579a050aeb8d86465d001ae145101c056c5d76bccbdb109d`); evidence/previous-3/checks/AC-14/host.jsonl (SHA-256 `66430a8af539943d6aa19fe26980164519253d1a5d7eb7529f05e59748cb9158`); evidence/previous-3/checks/AC-14/observed.txt (SHA-256 `f77c5a0680e91176b6f3cd898aca60386cceaf6b70aaa4de4d6a66968359f6fa`); evidence/previous-3/checks/AC-14/proxy.jsonl (SHA-256 `f89fc060586bf684cbf769996676234598d66a720c40763fe10b56b22d684d3e`); evidence/previous-3/checks/AC-14/relay-requests.txt (SHA-256 `1defa375cf3702dca84c2f5c3f57de680a78040cae1596aab349bf7aa6b79790`); evidence/previous-3/checks/AC-14/relay.jsonl (SHA-256 `1defa375cf3702dca84c2f5c3f57de680a78040cae1596aab349bf7aa6b79790`); evidence/previous-3/checks/AC-14/run.log (SHA-256 `435429c0a9e37ca5326b2a6e21146cc5bd6a428a70f4aa02edb2baed2cee7b55`); evidence/previous-3/checks/AC-14/spec.json (SHA-256 `a99cc417d133573480f5664c7e762877cb82b9d19e9c108f5b8bcb4fb78f794d`); evidence/previous-3/checks/AC-14/state/items.json (SHA-256 `5b03fbeb0821f08d035fda88efd39184a39f59f88614e925a3893940fd606d71`).
- AC-15 (scenario): pass. Evidence: evidence/previous-3/checks/AC-15/check-links.log (SHA-256 `1cca46047c7491caf77152a2ea51c4d0aaa3f3232c6ab69f6e9f359e36b69fe4`); evidence/previous-3/checks/AC-15/direct-host-attempts.txt (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-3/checks/AC-15/driver.sh (SHA-256 `0449cd976d940cd75751f780993c84b4bbd9390469e4fac3d5e1d87956670ab7`); evidence/previous-3/checks/AC-15/exit-codes.json (SHA-256 `1bd2d3ad7c1f41429c6f92e9554bc0d890eaf41e1c1b0c5e9ed7e456ddb5f051`); evidence/previous-3/checks/AC-15/feeds.yaml (SHA-256 `f41684b6494cd2d98e8e8d3de32a9780fb5d2463dd06facab96815938de91d56`); evidence/previous-3/checks/AC-15/host.json (SHA-256 `ca3d163bab055381827226140568f3bef7eaac187cebd76878e0b63e9e442356`); evidence/previous-3/checks/AC-15/host.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-3/checks/AC-15/links-summary.md (SHA-256 `37d6a3e495ef9977cb9d21be6a5057b0e1fc913990a2c8fdd7c09d9cf0b56038`); evidence/previous-3/checks/AC-15/links-summary.md.txt (SHA-256 `37d6a3e495ef9977cb9d21be6a5057b0e1fc913990a2c8fdd7c09d9cf0b56038`); evidence/previous-3/checks/AC-15/observed.txt (SHA-256 `602ff57974044f2639211bab7b00e5378d77d59b9cd19327cc99a5beef9b5cd0`); evidence/previous-3/checks/AC-15/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-3/checks/AC-15/relay-requests.txt (SHA-256 `9141ba2f0f73202f1d9fe53355958078c95bce3747237afe27ec331002686bd3`); evidence/previous-3/checks/AC-15/relay.jsonl (SHA-256 `9141ba2f0f73202f1d9fe53355958078c95bce3747237afe27ec331002686bd3`); evidence/previous-3/checks/AC-15/run.log (SHA-256 `f27ce720e070ccf16e5210230f295a257806c7dc577702a5f79c616834cd934f`); evidence/previous-3/checks/AC-15/spec.json (SHA-256 `f938571212dfe553de5f4c978c4d5a0869c819cd046d0474192ca94a45c21990`).
- AC-16 (scenario): pass. Evidence: evidence/previous-3/checks/AC-16/check-config.log (SHA-256 `1f8944015448ca2c1959597ab3e09704463fe2c9783da3df270d1929738a3517`); evidence/previous-3/checks/AC-16/driver.sh (SHA-256 `d7beb27c0f09dfadd26271eb096928cf618ad7c74c2d01a95a383d4db5f6bbdf`); evidence/previous-3/checks/AC-16/exit-codes.json (SHA-256 `83d4ab3e992707a811f5b5f9e24cee47af90a06b0ce58336b12d2b0a0b761781`); evidence/previous-3/checks/AC-16/feeds.yaml (SHA-256 `300b239342b705ceb65acde05b06168a8adbc2cd819eb697358fd5c673fbde22`); evidence/previous-3/checks/AC-16/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-3/checks/AC-16/observed.txt (SHA-256 `ce687a6295f1ce475c13378710fbdfcd2edee38a622727ec61180baf17966c32`); evidence/previous-3/checks/AC-16/run.log (SHA-256 `eed99f85c5eeeba931b5864a7b83fcd4d17de11502c464aac7f8f21906a8bd10`).
- AC-17 (scenario): pass. Evidence: evidence/previous-3/checks/AC-17/check-config.log (SHA-256 `824c9d7a203e779cba9f01281c62b4676955624bf8d9a99426a93feaf9d53e76`); evidence/previous-3/checks/AC-17/driver.sh (SHA-256 `a69ed1e960739a3b621aabdcd4794480d53bc1cb303a42d9447f59a0e7a9708e`); evidence/previous-3/checks/AC-17/exit-codes.json (SHA-256 `028501e1951d9eb78d53dae153ccbba9cb3b09abe21109d1cda6ed803fcedb4b`); evidence/previous-3/checks/AC-17/feeds.yaml (SHA-256 `1c20d1b795d67bfd8b5dc2c936c0bfb43d87ce370d8a091f2112003d9b1aa713`); evidence/previous-3/checks/AC-17/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-3/checks/AC-17/observed.txt (SHA-256 `ca95007db9583c918b8e48423b0f852f2ddb62f4fac725e20f657a6d7f860084`); evidence/previous-3/checks/AC-17/run.log (SHA-256 `bdbe83fc36be48f1ac39b4b84f09d81a948539b30e94176b684f1f20047156fd`).
- AC-18 (scenario): pass. Evidence: evidence/previous-3/checks/AC-18/case-1.log (SHA-256 `c114f6be75117ceb43a1590075e1bd6273782ffaa7ad9a161b3e92db88b45018`); evidence/previous-3/checks/AC-18/case-2.log (SHA-256 `7affc6b84b40d9fb0259b09aa2adb55664cdef7ff8e72d23043f0191902d0516`); evidence/previous-3/checks/AC-18/case-3.log (SHA-256 `7affc6b84b40d9fb0259b09aa2adb55664cdef7ff8e72d23043f0191902d0516`); evidence/previous-3/checks/AC-18/case-4.log (SHA-256 `e1ba9c9d6bb475fbcb6ef834aeaf8885a8791568e4d8003327dd3c1e633091b0`); evidence/previous-3/checks/AC-18/case-5.log (SHA-256 `e1ba9c9d6bb475fbcb6ef834aeaf8885a8791568e4d8003327dd3c1e633091b0`); evidence/previous-3/checks/AC-18/driver.sh (SHA-256 `58c39f2aa7f110dedab7484301c89d4f06ce97d2578ab22013b47d178ebb8727`); evidence/previous-3/checks/AC-18/exit-codes.json (SHA-256 `45b49b959ee5bac2b2b53c95d5805d5d88ca4bed481cfe48a40c17fa8a3fb83d`); evidence/previous-3/checks/AC-18/feeds.yaml (SHA-256 `00695a1f35fe428052b2c5abc1f489e4de8de6131ab22a1835e472bbedb24b5f`); evidence/previous-3/checks/AC-18/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-3/checks/AC-18/observed.txt (SHA-256 `f7771f5f599db5c8df75c3977968cb7ed358b0e13ee3064805700e02392af493`); evidence/previous-3/checks/AC-18/run.log (SHA-256 `e04f7b1af68463598d8f4d5633fdeb435e29223cbb81015ef8b6dd138bace224`).
- AC-19 (scenario): pass. Evidence: evidence/previous-3/checks/AC-19/check-config.log (SHA-256 `7ec428cf95d72b6e528c89f7c3afeac9fd3664c10afe28ece0e13601c19732ab`); evidence/previous-3/checks/AC-19/driver.sh (SHA-256 `12fd721a250395c0427914d8ed417f6006d3916fd8adcfacd79ed3d194ed0efb`); evidence/previous-3/checks/AC-19/exit-codes.json (SHA-256 `f1aca8ddf9c8f21adce7fb869aa4fd08dd315b7084c21c4810f9a190eda1754e`); evidence/previous-3/checks/AC-19/feeds.yaml (SHA-256 `f91d147fdac5eb96451acb3f647dd411a4f056ea75c8d183369e3fc0675ffef7`); evidence/previous-3/checks/AC-19/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-3/checks/AC-19/observed.txt (SHA-256 `1254adf0eda24fa592139d702d5b1f500669fb64787218a1b7a45a70315b4f60`); evidence/previous-3/checks/AC-19/run.log (SHA-256 `54950e1330c6b2bb87aa8c15177ca68a179ba0c4edb634acda9a04fb77a1cf97`).
- AC-20 (scenario): pass. Evidence: evidence/previous-3/checks/AC-20/01-feed-engine.log (SHA-256 `534bb22777b6b98174ba5df3016ba54f283658de8badaf69896b4bb731e114c1`); evidence/previous-3/checks/AC-20/driver.sh (SHA-256 `20a6fe417c4e4f4060324eec22ea7299fe80278a7820232368b1c8a439494b45`); evidence/previous-3/checks/AC-20/exit-codes.json (SHA-256 `b4d840be9efa381e8cd4ada0b9b48adbd53b2d9725252fc5bb13144e6dc2e055`); evidence/previous-3/checks/AC-20/feed-after.json (SHA-256 `59ed31feeeac2b658302fdf0f5f191f9a5660773c6eb7fd5cf277448da6b7237`); evidence/previous-3/checks/AC-20/feed.json (SHA-256 `59ed31feeeac2b658302fdf0f5f191f9a5660773c6eb7fd5cf277448da6b7237`); evidence/previous-3/checks/AC-20/feeds-good.yaml (SHA-256 `e4aea79fa1ae5c5701a26cc11ced698c0b8bae6295b7a0b9644b6aa4f394f8c5`); evidence/previous-3/checks/AC-20/feeds.yaml (SHA-256 `14d7f2209c64fa0363563a6692d5df6f3b21fdfe611ae1ca4ccd4d118480f027`); evidence/previous-3/checks/AC-20/host.json (SHA-256 `ca3d163bab055381827226140568f3bef7eaac187cebd76878e0b63e9e442356`); evidence/previous-3/checks/AC-20/host.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-3/checks/AC-20/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-3/checks/AC-20/observed.txt (SHA-256 `3a00fd1115284b418662cffe47922fa2240541e03872a4671b021cd92d6ff3e4`); evidence/previous-3/checks/AC-20/proxy.jsonl (SHA-256 `f89fc060586bf684cbf769996676234598d66a720c40763fe10b56b22d684d3e`); evidence/previous-3/checks/AC-20/relay-requests-second-run.txt (SHA-256 `1defa375cf3702dca84c2f5c3f57de680a78040cae1596aab349bf7aa6b79790`); evidence/previous-3/checks/AC-20/relay.jsonl (SHA-256 `1defa375cf3702dca84c2f5c3f57de680a78040cae1596aab349bf7aa6b79790`); evidence/previous-3/checks/AC-20/run.log (SHA-256 `0917fe80d667aaa08f9de81541c11a6001d8c68648c9e50560fc0bb18a5bce24`); evidence/previous-3/checks/AC-20/second-refresh.log (SHA-256 `757051f715c3c006c2b2d3888258ca88b7774a6b209335997ed04b7ec7dc6faf`); evidence/previous-3/checks/AC-20/spec.json (SHA-256 `a99cc417d133573480f5664c7e762877cb82b9d19e9c108f5b8bcb4fb78f794d`); evidence/previous-3/checks/AC-20/state/items.json (SHA-256 `bb341a62d0e87d3ad20036a96cd529c91e17fd6603d47e1242f2b4362c787223`).
- AC-21 (scenario): fail. Spec: when the project's checks run with net-interest marked relay: true and the relay's list not holding its link, they fail with "feeds.yaml: source net-interest has relay: true but its link is not on the relay's list of allowed feeds". Observed in a copy of the project: the project's whole engin… (cut) Evidence: evidence/previous-3/checks/AC-21/direct-call.log (SHA-256 `7b7b4d562331392986aec3e54342a772a02a8bdbda277a61fea6d4675573387a`); evidence/previous-3/checks/AC-21/driver.sh (SHA-256 `63dc9cf1e07cc2e244b05b113518620ba349a5c9871530db77770e1fcf0b518d`); evidence/previous-3/checks/AC-21/exit-codes.json (SHA-256 `de250312e4c0b36459f2a0cf60eb9e4dcd1350d451f8cc5f3b18aafa2649ffb1`); evidence/previous-3/checks/AC-21/observed.txt (SHA-256 `65f602ff8a8e39432d411207316ec1653844de7005e0dfc06a429cda676af63f`); evidence/previous-3/checks/AC-21/project-checks.log (SHA-256 `33d0cf17f978348c4f0d9122effd9e7be6ecd9ec03a6213435fbac46ba98d4a5`); evidence/previous-3/checks/AC-21/run.log (SHA-256 `c7016efc4be5506a2d66288918b90f54ece5f86c46bab83b6065a2c54524e293`).
- AC-22 (scenario): fail. Spec: with the relay's list holding https://www.oneusefulthing.org/feed and no relay: true source using it, the project's checks fail with "The relay's list of allowed feeds holds a link no source with relay: true uses: https://www.oneusefulthing.org/feed". Observed in a copy of the project: the pr… (cut) Evidence: evidence/previous-3/checks/AC-22/direct-call.log (SHA-256 `77f295df427dc4c272de71f063377bf793021c696328ca1e30cd25c6fe00b2fe`); evidence/previous-3/checks/AC-22/driver.sh (SHA-256 `8b38a05fe9d6b9c39a0f6b499cd9650ebf8162b3de7e4b384403194995d3b200`); evidence/previous-3/checks/AC-22/exit-codes.json (SHA-256 `e524987ac771046c68cacb2dd0ffa69c97b983843da588a5d96f3086057d2b8c`); evidence/previous-3/checks/AC-22/observed.txt (SHA-256 `fe2ae0d2e7b309bdcdede8acb1c02f7fc2d96f6d1872fd9e8420d11768dd5e91`); evidence/previous-3/checks/AC-22/project-checks.log (SHA-256 `b569c952a53b3bdf2fc23ae0404bebcfc00e0b4a64f93b0bd73d2ff096a0b202`); evidence/previous-3/checks/AC-22/run.log (SHA-256 `41b4f24836cdc04e5970b3d3fbbd2008c2af35bc24884d50bc6d4dec7943ff25`).
- AC-23 (scenario): pass. Evidence: evidence/previous-3/checks/AC-23/check-config.log (SHA-256 `793bbe35a954d8e958320aebae1581adfc7a27117a6f7719286ad11c352dd0b0`); evidence/previous-3/checks/AC-23/direct-call.log (SHA-256 `b5c3f94bf6c3e93371ed5afd225b631f446daa62c5ec9261fb3743ac23495b7f`); evidence/previous-3/checks/AC-23/driver.sh (SHA-256 `d8f675b7ff3420f978ccfe2b60386619dcadc2caac93ff3f24fe5683b039afe7`); evidence/previous-3/checks/AC-23/exit-codes.json (SHA-256 `4edb3de5969fff5944b78684e4c7c4fe28c9dadfe8ba55ef42ddde3cb6f3136a`); evidence/previous-3/checks/AC-23/observed.txt (SHA-256 `07767fe0dafaa0e350efb0051612cd2543a09d918e48162e67f1a9836cc577bc`); evidence/previous-3/checks/AC-23/project-checks.log (SHA-256 `8b561f3cb57b350255af427f8c6851c02da128b177994aefdb76d0ec645dff16`); evidence/previous-3/checks/AC-23/relay-list.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`); evidence/previous-3/checks/AC-23/relayed-sources.txt (SHA-256 `586cbe7ae68b082f5071500a21781ec3580ce0d51ac74a84ec38bb19928c626e`); evidence/previous-3/checks/AC-23/run.log (SHA-256 `7d9240c675bfea81d3cbb729d345ba8acb54c3d7903844d0695a83147e29f9d8`); evidence/previous-3/checks/AC-23/source-list.yaml (SHA-256 `2dcddb2030487594cb65550f80d95e9fa8fe59ae80f2a3189f267eba37155ea0`).
- AC-24 (scenario): pass. Evidence: evidence/previous-3/checks/AC-24/01-bash.log (SHA-256 `5ff34370c4b640a44595a903982fea0c7a9006b98160f3704296f31f8f604171`); evidence/previous-3/checks/AC-24/02-bash.log (SHA-256 `b58c2f2b66e5c5a048578760077b044be0d4153ec01451a1a64a7343c285ea0e`); evidence/previous-3/checks/AC-24/driver.sh (SHA-256 `2ba3f370be769eb6f9eb17f809e50c1d75d1cf06ff80211b7863dd8c27464c86`); evidence/previous-3/checks/AC-24/exit-codes.json (SHA-256 `9b1a3bacf1405a01f8ad00dd4dfe290eb2de49e9fcebac4377fa437f9b9f5082`); evidence/previous-3/checks/AC-24/observed.txt (SHA-256 `42ad56006832cca8d552d71b12c7a6f2c7fa8b44a9651262ad01eaf2744b6cdf`); evidence/previous-3/checks/AC-24/out/.vercel/output/config.json (SHA-256 `02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84`); evidence/previous-3/checks/AC-24/out/.vercel/output/functions/api/relay.func/index.js (SHA-256 `6628db0098c1e24261f155762911549e8efd32a9fb5a0aa584972c14ce0d1d24`); evidence/previous-3/checks/AC-24/out/.vercel/output/static/index.html (SHA-256 `28c8b28d55bf86dee41667cb7350a06f2f0f367bc18a50ffabaee5684698e048`); evidence/previous-3/checks/AC-24/out/api/relay.ts (SHA-256 `65a1a572e7f0d46f3610c984da5e65f20a777c69d95bd411e7cc26c3e9b43071`); evidence/previous-3/checks/AC-24/out/vercel.json (SHA-256 `6976f770faa6afed923ddb414cd06f4633477ae042067f676b6e4dc8fcbdccfe`); evidence/previous-3/checks/AC-24/out/web/src/relay/relay-feeds.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`); evidence/previous-3/checks/AC-24/out/web/src/relay/relay.ts (SHA-256 `406d71b3f8a45ed0de16a4be8deda9e75ccc514d301e6f314004e18638db31b1`); evidence/previous-3/checks/AC-24/run.log (SHA-256 `907170212b5d1863574ccf582189f6036a2c4be476eddd0e7853c989bc046634`); evidence/previous-3/checks/AC-24/site/index.html (SHA-256 `28c8b28d55bf86dee41667cb7350a06f2f0f367bc18a50ffabaee5684698e048`); evidence/previous-3/checks/AC-24/tree.log (SHA-256 `006029d54402dc27c166ceb292a759a66d2410e304888372ad7f753bc25305b1`).
- R1 (matrix rule): pass. Evidence: evidence/previous-3/checks/R1/tests.log (SHA-256 `96d00e7cc57a902ab62e04653e1886a1ed7458458e2025430064771b21e05592`).
- R2 (matrix rule): pass. Evidence: evidence/previous-3/checks/R2/tests.log (SHA-256 `68879d267aeb04ef3643fd5f23d6c5f2d520df87bbf6d8608ae3aa5c051b44fb`).
- R3 (matrix rule): pass. Evidence: evidence/previous-3/checks/R3/tests.log (SHA-256 `e004201fc49bcb604d1a177c69c94139c5b115788aacb3993d0526ee27eb2935`).
- R4 (matrix rule): pass. Evidence: evidence/previous-3/checks/R4/tests.log (SHA-256 `1a548ec1a6ae3a7007a2a1c399492822568e21826fb64919d3192d595a9ceb8d`).
- R5 (matrix rule): pass. Evidence: evidence/previous-3/checks/R5/tests.log (SHA-256 `3593527bb3896f64e8a2e1fcaa92800cf643de7ae6ea23396a04ec636988fdd7`).
- R6 (matrix rule): pass. Evidence: evidence/previous-3/checks/R6/tests.log (SHA-256 `105b2a8c1b670ba2fc54d2028b77555a91a0449e0a64f52597befe1171c55d62`).
- R7 (matrix rule): pass. Evidence: evidence/previous-3/checks/R7/tests.log (SHA-256 `de76b3ec68d7cb69090a6f7822950995c8fdde732893b9bfa5160ff9874ccedf`).
- R8 (matrix rule): pass. Evidence: evidence/previous-3/checks/R8/tests.log (SHA-256 `10c0083409197826c56a166b7ede8ffa0ea285bd6d265154c48bcbaf15138c1c`).
- R9 (matrix rule): pass. Evidence: evidence/previous-3/checks/R9/tests.log (SHA-256 `ca908c60c736547661c2fd8a5450b2460059ac78790d255c7a6d24757166f576`).
- R10 (matrix rule): pass. Evidence: evidence/previous-3/checks/R10/tests.log (SHA-256 `49a0db73a08f1deeba3a7731b22b8c9ebd784cf9c8e7180631e2d6e6a9a8d2da`).
- R11 (matrix rule): pass. Evidence: evidence/previous-3/checks/R11/tests.log (SHA-256 `4459cd3c8a074abeb19bef8d3ccab71bb04089fabddab29d7af45ed3941c7c06`).
- R12 (matrix rule): pass. Evidence: evidence/previous-3/checks/R12/tests.log (SHA-256 `084b8d92e7a2b6826a5a50290aaef5bf09acb251f700e0cb64aeb86bc32c2e2c`).
- R13 (matrix rule): pass. Evidence: evidence/previous-3/checks/R13/tests.log (SHA-256 `de486da57cf26b002f9bd58ff73b9d2a126960fe80d858e40bbba254e81a1a0c`).

Failures recorded by the verifier:

- AC-21 (scenario): Spec: when the project's checks run with net-interest marked relay: true and the relay's list not holding its link, they fail with "feeds.yaml: source net-interest has relay: true but its link is not on the relay's list of allowed feeds". Observed in a copy of the project: the pro… (cut)
- AC-22 (scenario): Spec: with the relay's list holding https://www.oneusefulthing.org/feed and no relay: true source using it, the project's checks fail with "The relay's list of allowed feeds holds a link no source with relay: true uses: https://www.oneusefulthing.org/feed". Observed in a copy of t… (cut)

Other evidence files from this run:

- evidence/previous-3/contract-check.log (SHA-256 `9a2cccc8022e1dfdcdbbcfdb5efde2dc15b6ef32f878ce585141f09d998155a7`)
- evidence/previous-3/findings.md (SHA-256 `f75cd9c3512eb04d40f76947b53dba69d6ab1ff242f76720ec37dcbe0d16b5d8`)
- evidence/previous-3/lib.sh (SHA-256 `1bb5ab06d41c1d7e38d1bcdd40c114f900421e5b00e6d9eea6033c3b2f002578`)
- evidence/previous-3/relay-harness.cjs (SHA-256 `8a7a93b6ee25028c8234092047668713fc53787efaa8b9c275da9f23e04c33e1`)
- evidence/previous-3/standin.py (SHA-256 `bb8af2f5b2991acececbb6eef790a3217d7cbb951a419e148951979b52e67c21`)
- evidence/previous-3/test-suite.log (SHA-256 `45b87ded3e7d77e5c09e87e054b2b7023571e48b34e61ad7923cab1e82881d0b`)
- evidence/previous-3/tests-run.log (SHA-256 `45b87ded3e7d77e5c09e87e054b2b7023571e48b34e61ad7923cab1e82881d0b`)

### Run 4 of 5: PASS

Review loop 3, at commit `3682e4e30d4bd3cc35e2ef81060705c7629d9298`, recorded 2026-12-12T23:18:48+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-4/checks/AC-01/01-feed-engine.log (SHA-256 `68eb12f2fa8cec3b7c51dda2e8510dad404a2d20975e241855dfc8fda4f10c69`); evidence/previous-4/checks/AC-01/direct-host-attempts.txt (SHA-256 `f89fc060586bf684cbf769996676234598d66a720c40763fe10b56b22d684d3e`); evidence/previous-4/checks/AC-01/driver.sh (SHA-256 `598f8b25efd8048330ff105ea5cf409634f7eb68c13dd6ddb3b585001137328a`); evidence/previous-4/checks/AC-01/exit-codes.json (SHA-256 `d28dd6c4b2fc1f164d5f34f847e1890844d201becaa65968455c103efcfed642`); evidence/previous-4/checks/AC-01/feed.json (SHA-256 `89e94b6670fdd4764491d1cbb0aaec6e08eb1f5a934e2f36f891249f05a0affc`); evidence/previous-4/checks/AC-01/feed.json.copy (SHA-256 `89e94b6670fdd4764491d1cbb0aaec6e08eb1f5a934e2f36f891249f05a0affc`); evidence/previous-4/checks/AC-01/feeds.yaml (SHA-256 `23e2d29ae5f20171417af049b465ee240508b458ad25254cab51a43766272c3b`); evidence/previous-4/checks/AC-01/observed.txt (SHA-256 `ee96822513b90668a517daab316c5bd7d2f163ff90f1642094ea6b727587311f`); evidence/previous-4/checks/AC-01/proxy.jsonl (SHA-256 `f89fc060586bf684cbf769996676234598d66a720c40763fe10b56b22d684d3e`); evidence/previous-4/checks/AC-01/relay-requests.txt (SHA-256 `1defa375cf3702dca84c2f5c3f57de680a78040cae1596aab349bf7aa6b79790`); evidence/previous-4/checks/AC-01/relay.jsonl (SHA-256 `1defa375cf3702dca84c2f5c3f57de680a78040cae1596aab349bf7aa6b79790`); evidence/previous-4/checks/AC-01/run.log (SHA-256 `50a1b103281a6e08a2f71ac6525921dee061985315333c5c0601856ad3b98832`); evidence/previous-4/checks/AC-01/spec.json (SHA-256 `0556ad1f96307f31c4f7ef0aa895f96ffd16f31a2ec8b741f66d62678fe515be`); evidence/previous-4/checks/AC-01/state/items.json (SHA-256 `dfd638a21225cc9c95f1391d8df720f579c0bab47d7ddb06275113deeada8086`).
- AC-02 (scenario): pass. Evidence: evidence/previous-4/checks/AC-02/bundle-prepare.log (SHA-256 `b6922ec6f76fe950605b636f270829772dc3b8bd9d03ee4308e1bc96014a6ad9`); evidence/previous-4/checks/AC-02/bundle-relay.log (SHA-256 `4bd6feb2960e63bb263cd70696dee16b540cb6325a0620d88a4b25b9859d01ce`); evidence/previous-4/checks/AC-02/call-1.log (SHA-256 `3e38ff04c22a7047f92777d6b23b9f35242a0aa57cc158ecfacd2951a51fcc12`); evidence/previous-4/checks/AC-02/call-2.log (SHA-256 `01b73baa1d3c549f91a63651cbae3a8bd9a28b6d6f4a490e772948b8e00b6e08`); evidence/previous-4/checks/AC-02/driver.sh (SHA-256 `64bd27a377f142cde1cc59e583b99f3ee6ec4b78e08ab6b7669fd393a5fe8001`); evidence/previous-4/checks/AC-02/exit-codes.json (SHA-256 `5dd5271f822abbd4d8637c740c78e34b8b97f719879f3c95e385346a783d3ef1`); evidence/previous-4/checks/AC-02/expected-feed.txt (SHA-256 `5c54f1c208dcf2cbaed3b055833866e2ce9edec0b06165c81ec26f76c454b976`); evidence/previous-4/checks/AC-02/host-requests.txt (SHA-256 `875085f7d3877bf8552fed5ccb1847c57b6b0f5f5630a80fc18d0317df9de7d9`); evidence/previous-4/checks/AC-02/host.json (SHA-256 `ae9e16ac750bf5edc95faefcbbd5de324382995446d74fec67a9dcae97a4f558`); evidence/previous-4/checks/AC-02/host.jsonl (SHA-256 `875085f7d3877bf8552fed5ccb1847c57b6b0f5f5630a80fc18d0317df9de7d9`); evidence/previous-4/checks/AC-02/observed.txt (SHA-256 `ab6bbed229a214ddd4fbba5787d3564beda35aa1bc2d7b64d1db309b12f4057a`); evidence/previous-4/checks/AC-02/out/.vercel/output/config.json (SHA-256 `02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84`); evidence/previous-4/checks/AC-02/out/.vercel/output/functions/api/relay.func/index.js (SHA-256 `6628db0098c1e24261f155762911549e8efd32a9fb5a0aa584972c14ce0d1d24`); evidence/previous-4/checks/AC-02/out/.vercel/output/static/index.html (SHA-256 `624aa0a324b51aa4c974e3ebdb331c33339b04cc7fdb09f874fb156f4cfc2d8f`); evidence/previous-4/checks/AC-02/out/api/relay.ts (SHA-256 `65a1a572e7f0d46f3610c984da5e65f20a777c69d95bd411e7cc26c3e9b43071`); evidence/previous-4/checks/AC-02/out/vercel.json (SHA-256 `6976f770faa6afed923ddb414cd06f4633477ae042067f676b6e4dc8fcbdccfe`); evidence/previous-4/checks/AC-02/out/web/src/relay/relay-feeds.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`); evidence/previous-4/checks/AC-02/out/web/src/relay/relay.ts (SHA-256 `406d71b3f8a45ed0de16a4be8deda9e75ccc514d301e6f314004e18638db31b1`); evidence/previous-4/checks/AC-02/run.log (SHA-256 `e44cf5dbeb5cdbae4bd634bc8763307ed2df5d6e4f99ad73ea182a8a60bcf9be`); evidence/previous-4/checks/AC-02/site/index.html (SHA-256 `624aa0a324b51aa4c974e3ebdb331c33339b04cc7fdb09f874fb156f4cfc2d8f`).
- AC-03 (scenario): pass. Evidence: evidence/previous-4/checks/AC-03/bundle-prepare.log (SHA-256 `879c20f8aac0c6d647bca22b43bb0a79d3ec9d7ac469059dc769ab1888bebb08`); evidence/previous-4/checks/AC-03/bundle-relay.log (SHA-256 `7d352bc4bba861e97de6ab8fe64b6b3cd528525baa21858a55015ae0ed806562`); evidence/previous-4/checks/AC-03/driver.sh (SHA-256 `96da1220614b5702805d21500028eac8f6279adea46af7d1eec4533a888214a9`); evidence/previous-4/checks/AC-03/exit-codes.json (SHA-256 `8f7cb34e9f54368eaa45b0ec71b1139bec2b826132a8b7b1a831f0414c3f00d1`); evidence/previous-4/checks/AC-03/host-requests.txt (SHA-256 `668e2b4e65de24596755da7fa21986823fcc93a910c1a5f68ec4bf5b80381d44`); evidence/previous-4/checks/AC-03/host.json (SHA-256 `3aff0b44ef1e78be9fe617a2eb83e28a4d3ae94f8d0e27533cbad2cbabc2b33f`); evidence/previous-4/checks/AC-03/host.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-4/checks/AC-03/long-link.log (SHA-256 `1da0e64eba1a7d9f97056f4189328df3ae0b119b53ca6e0b34de6fc3b16dec61`); evidence/previous-4/checks/AC-03/no-link.log (SHA-256 `bc0f8d0ee1ac9bb83db169c6f2e9a719297d713bee7221fdcbf49f1b08da060b`); evidence/previous-4/checks/AC-03/observed.txt (SHA-256 `9ca8792097ee0c62ab9f0b461f72740c31c3f761a7bf5b476a2b2baa71db09ab`); evidence/previous-4/checks/AC-03/other-parameter.log (SHA-256 `b2f745383222718fe63e3f34f7dbf2d4a0d3207b16abea90fee345d61409d78d`); evidence/previous-4/checks/AC-03/other.log (SHA-256 `51bb9347755694c48f695f3b37b270fa3d7cacb407fc0dc022700d820b40c72c`); evidence/previous-4/checks/AC-03/out/.vercel/output/config.json (SHA-256 `02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84`); evidence/previous-4/checks/AC-03/out/.vercel/output/functions/api/relay.func/index.js (SHA-256 `6628db0098c1e24261f155762911549e8efd32a9fb5a0aa584972c14ce0d1d24`); evidence/previous-4/checks/AC-03/out/.vercel/output/static/index.html (SHA-256 `624aa0a324b51aa4c974e3ebdb331c33339b04cc7fdb09f874fb156f4cfc2d8f`); evidence/previous-4/checks/AC-03/out/api/relay.ts (SHA-256 `65a1a572e7f0d46f3610c984da5e65f20a777c69d95bd411e7cc26c3e9b43071`); evidence/previous-4/checks/AC-03/out/vercel.json (SHA-256 `6976f770faa6afed923ddb414cd06f4633477ae042067f676b6e4dc8fcbdccfe`); evidence/previous-4/checks/AC-03/out/web/src/relay/relay-feeds.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`); evidence/previous-4/checks/AC-03/out/web/src/relay/relay.ts (SHA-256 `406d71b3f8a45ed0de16a4be8deda9e75ccc514d301e6f314004e18638db31b1`); evidence/previous-4/checks/AC-03/post-data.log (SHA-256 `dc41585a9aef3471a585e6b5652df4342d4b9de5df213f1316ab31bf030b7f15`).
- AC-04 (scenario): pass. Evidence: evidence/previous-4/checks/AC-04/01-feed-engine.log (SHA-256 `f212441a3fa05c9834311ad6c6269bea5dbf0184f58d32bef1f7635d676946f9`); evidence/previous-4/checks/AC-04/driver.sh (SHA-256 `974e8eb035a2d261e4056b00552e74b5aefb93cee0f1b84972263c2bf1029aa2`); evidence/previous-4/checks/AC-04/exit-codes.json (SHA-256 `95f9619b05350e59b196ab577cf6b64bb144497ff11f4fa5a94b5f9f42e435e6`); evidence/previous-4/checks/AC-04/feed-summary.txt (SHA-256 `147ea2e0f5f60bbb65a5ca6164526f16ae6ddad187fd613342fec308876aa49a`); evidence/previous-4/checks/AC-04/feed.json (SHA-256 `826b452b64e5021403bcd65b85222c6227a5ece049492bbe7fce1768dbeb9bc8`); evidence/previous-4/checks/AC-04/feeds.yaml (SHA-256 `b69544977f574aaf9fbb23e3cabec7e0da329fca487c406df7b6c5211659af65`); evidence/previous-4/checks/AC-04/host.json (SHA-256 `00bdbac14ffaadeb68e0208a41ba0509b77ad5455a6fc43f632e44c6cc570e43`); evidence/previous-4/checks/AC-04/host.jsonl (SHA-256 `ab3abbcda78a997e647ef8f6f70691d1ba622fa9172921cc33f2bbcda6e5bf70`); evidence/previous-4/checks/AC-04/observed.txt (SHA-256 `d026ecd07761cce73b0e22f5f00148406b5b5c126af257ca64f8dcab6bfe4ff4`); evidence/previous-4/checks/AC-04/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-4/checks/AC-04/relay-requests.txt (SHA-256 `4e46a18926cdff998196dc7af669e0b8e4fd6501d8962c56f026b87193370d4c`); evidence/previous-4/checks/AC-04/relay.jsonl (SHA-256 `4e46a18926cdff998196dc7af669e0b8e4fd6501d8962c56f026b87193370d4c`); evidence/previous-4/checks/AC-04/run.log (SHA-256 `added2072ce8a5b7fad1af36363fd417b7cb54451d5d32138ca1f84c29c01dd2`); evidence/previous-4/checks/AC-04/spec.json (SHA-256 `9057a5aa511be2bcd3b20a6418d46f01290a723f5fb1f203bd9f9b244aecbc98`); evidence/previous-4/checks/AC-04/state/items.json (SHA-256 `0bbe8cf86e836d9c76f231ec4903f4bbd110dac6c60c5766746d8c695f1a329c`).
- AC-05 (scenario): pass. Evidence: evidence/previous-4/checks/AC-05/01-feed-engine.log (SHA-256 `8b542369c28e16260d75fccc0a9a435875ebcfed9c40d547f1711f9e25744cb2`); evidence/previous-4/checks/AC-05/driver.sh (SHA-256 `b230bbd6ff05f428dff4e59b653f8e4e56a5a423a4d21ff1e213d471896c0cc0`); evidence/previous-4/checks/AC-05/exit-codes.json (SHA-256 `857dce5fe5fa59fbe14526b0df2573e892c9e25111050c07094d2253e5126234`); evidence/previous-4/checks/AC-05/feed-summary.txt (SHA-256 `6a565f4d3fc178070024a62c53f586d4be3d196f37d615cf41668eadd8d74d85`); evidence/previous-4/checks/AC-05/feed.json (SHA-256 `ebb429cb8bb8289674042218b784a542bfd7b2cb523beb66bf0e756e2f193518`); evidence/previous-4/checks/AC-05/feeds.yaml (SHA-256 `3af8e83b1e6ff9491cce27a88780e86a6571a87976e9ae42ed32cf83619e6172`); evidence/previous-4/checks/AC-05/host.json (SHA-256 `39f2cf3875eb99e8579a050aeb8d86465d001ae145101c056c5d76bccbdb109d`); evidence/previous-4/checks/AC-05/host.jsonl (SHA-256 `ab3abbcda78a997e647ef8f6f70691d1ba622fa9172921cc33f2bbcda6e5bf70`); evidence/previous-4/checks/AC-05/observed.txt (SHA-256 `bfa6c7da8ffe4c439faedf344ad5db6b5dafd17b350cbf7d307f25c048a37860`); evidence/previous-4/checks/AC-05/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-4/checks/AC-05/relay-requests.txt (SHA-256 `15a5167ff83463f495e729f0122d6b7e451791631fd09d7dc88e02bbdb289689`); evidence/previous-4/checks/AC-05/relay.jsonl (SHA-256 `15a5167ff83463f495e729f0122d6b7e451791631fd09d7dc88e02bbdb289689`); evidence/previous-4/checks/AC-05/run.log (SHA-256 `abb0afd38ceaa1e7ef8fac556fa57b1abd8e949b137a2addc061cd663cf70acc`); evidence/previous-4/checks/AC-05/spec.json (SHA-256 `8d021195712bc3932b66fc0b80043391ed5b5cda946013dff1459d3d49b6fc08`); evidence/previous-4/checks/AC-05/state/items.json (SHA-256 `0bbe8cf86e836d9c76f231ec4903f4bbd110dac6c60c5766746d8c695f1a329c`).
- AC-06 (scenario): pass. Evidence: evidence/previous-4/checks/AC-06/01-feed-engine.log (SHA-256 `9c5691bd673846d68e55ead1f4e37c336211650f99219040fdeaebbd42c99a10`); evidence/previous-4/checks/AC-06/driver.sh (SHA-256 `c1717e6bfa0517534f47f1cf881e9f13d8ec29f319f49e9989518537236bbf09`); evidence/previous-4/checks/AC-06/exit-codes.json (SHA-256 `b5183b3f7848486ceb24d42bd917a3c7996bca01243dc76c2c96bb43fad0bf88`); evidence/previous-4/checks/AC-06/feed-summary.txt (SHA-256 `d32fca655d7ccec0448098f6327edf61358a1f1447ccf634c3303ad55d36a594`); evidence/previous-4/checks/AC-06/feed.json (SHA-256 `4875a84edfbd326eebae92a3d25b3f0ca04e7b1c17c2ac10f1948173775ab40b`); evidence/previous-4/checks/AC-06/feeds.yaml (SHA-256 `54fe26a9d1506a5a95b5113970d8d1fccb9ec1ac800590912f8de04be77bff64`); evidence/previous-4/checks/AC-06/host.json (SHA-256 `39f2cf3875eb99e8579a050aeb8d86465d001ae145101c056c5d76bccbdb109d`); evidence/previous-4/checks/AC-06/host.jsonl (SHA-256 `ab3abbcda78a997e647ef8f6f70691d1ba622fa9172921cc33f2bbcda6e5bf70`); evidence/previous-4/checks/AC-06/observed.txt (SHA-256 `10bdee9a571f0f6276054c06f72afa03627f966e8dfb308c0e71745b5f184867`); evidence/previous-4/checks/AC-06/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-4/checks/AC-06/relay-requests.txt (SHA-256 `bd88dea288e9774d610220f1009e8ceb0a978525211d914bd960d507633ebdb4`); evidence/previous-4/checks/AC-06/relay.jsonl (SHA-256 `bd88dea288e9774d610220f1009e8ceb0a978525211d914bd960d507633ebdb4`); evidence/previous-4/checks/AC-06/run.log (SHA-256 `066859186e575fa1621f27bf977c3b35fe4851025028463ec4a50ac3c3a2beab`); evidence/previous-4/checks/AC-06/spec.json (SHA-256 `67921bb237c8e4cb3315da5e2d64b206d454280adf305f60b0c3a429f8f42f1a`); evidence/previous-4/checks/AC-06/state/items.json (SHA-256 `0bbe8cf86e836d9c76f231ec4903f4bbd110dac6c60c5766746d8c695f1a329c`).
- AC-07 (scenario): pass. Evidence: evidence/previous-4/checks/AC-07/big.log (SHA-256 `17e8c090dc025009198f43a4714ca3627370b404c18fdde394360f1d835ba081`); evidence/previous-4/checks/AC-07/bundle-prepare.log (SHA-256 `52ad6eb825de34f09be0ac6d5bb3566f3c60fef2908d3daa93ec3f13ea92aad6`); evidence/previous-4/checks/AC-07/bundle-relay.log (SHA-256 `9132958f4cbb69fa0583e550598c80a6eec71034aab7d260a2a153b72f545f5b`); evidence/previous-4/checks/AC-07/driver.sh (SHA-256 `6086f51601cde820fafb11beaa774d82075ffb94790551bcc54b9b58e7e04a3e`); evidence/previous-4/checks/AC-07/exit-codes.json (SHA-256 `19de9a02b13bbb2ed452d290cfd662651d6ef5c77823826e30d39bc4f0d04f59`); evidence/previous-4/checks/AC-07/host-requests.txt (SHA-256 `a65a8fffad4ae3972fee369311004c8ee2749a355c25d7bd6400a68e5a649242`); evidence/previous-4/checks/AC-07/host.json (SHA-256 `631fe1e8a12fcfd59f0580034b62a950bb8dfb3cfbb7e086abccf2478b4db973`); evidence/previous-4/checks/AC-07/host.jsonl (SHA-256 `a65a8fffad4ae3972fee369311004c8ee2749a355c25d7bd6400a68e5a649242`); evidence/previous-4/checks/AC-07/observed.txt (SHA-256 `62f9b890cfeb13d582ce6083d3d806252ee9092576a294621e8b27478bfb0f3b`); evidence/previous-4/checks/AC-07/out/.vercel/output/config.json (SHA-256 `02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84`); evidence/previous-4/checks/AC-07/out/.vercel/output/functions/api/relay.func/index.js (SHA-256 `6628db0098c1e24261f155762911549e8efd32a9fb5a0aa584972c14ce0d1d24`); evidence/previous-4/checks/AC-07/out/.vercel/output/static/index.html (SHA-256 `624aa0a324b51aa4c974e3ebdb331c33339b04cc7fdb09f874fb156f4cfc2d8f`); evidence/previous-4/checks/AC-07/out/api/relay.ts (SHA-256 `65a1a572e7f0d46f3610c984da5e65f20a777c69d95bd411e7cc26c3e9b43071`); evidence/previous-4/checks/AC-07/out/vercel.json (SHA-256 `6976f770faa6afed923ddb414cd06f4633477ae042067f676b6e4dc8fcbdccfe`); evidence/previous-4/checks/AC-07/out/web/src/relay/relay-feeds.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`); evidence/previous-4/checks/AC-07/out/web/src/relay/relay.ts (SHA-256 `406d71b3f8a45ed0de16a4be8deda9e75ccc514d301e6f314004e18638db31b1`); evidence/previous-4/checks/AC-07/run.log (SHA-256 `9e39f34951321f5ecaf9736c1814a83f232aff4ad2512747d754e6dd280c009f`); evidence/previous-4/checks/AC-07/site/index.html (SHA-256 `624aa0a324b51aa4c974e3ebdb331c33339b04cc7fdb09f874fb156f4cfc2d8f`); evidence/previous-4/checks/AC-07/slow.log (SHA-256 `23012555d1b1079a682bec243ab97f924b76dccbb56b7c7f432fd4eb23bbccc7`).
- AC-08 (scenario): pass. Evidence: evidence/previous-4/checks/AC-08/01-feed-engine.log (SHA-256 `91fb38b12aecbcdf9d7572ca06ad1527e27123108af5f81a6d86c94175dc9292`); evidence/previous-4/checks/AC-08/driver.sh (SHA-256 `2b67ffde6acd24d8e7c84e101dc7bc98c3b5917904cecb53d66b765bbcc288d7`); evidence/previous-4/checks/AC-08/exit-codes.json (SHA-256 `abfd8ecbacac82ddcfe19e9f4fbcac0348fa7cc4946cf51eac57a14aefdf18ef`); evidence/previous-4/checks/AC-08/feed-summary.txt (SHA-256 `ef95f38c95b39f3b3654bd17de80fe460c12013576cc6d4af537b39c6c701a9d`); evidence/previous-4/checks/AC-08/feed.json (SHA-256 `0a640a2de64d50a13b3a8e04e1e2f2f468fdca7f263e0a2f84fb7f19cb425771`); evidence/previous-4/checks/AC-08/feeds.yaml (SHA-256 `9fb5170e506728ae1cb0a380311c74fdef08c3985bf8fb75fa8fa5ecd2451915`); evidence/previous-4/checks/AC-08/host.json (SHA-256 `39f2cf3875eb99e8579a050aeb8d86465d001ae145101c056c5d76bccbdb109d`); evidence/previous-4/checks/AC-08/host.jsonl (SHA-256 `ab3abbcda78a997e647ef8f6f70691d1ba622fa9172921cc33f2bbcda6e5bf70`); evidence/previous-4/checks/AC-08/observed.txt (SHA-256 `3e846f51a9df338cc4065cd313e07866fffbf33b9dc0d97b929fbbe1464bfcfb`); evidence/previous-4/checks/AC-08/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-4/checks/AC-08/relay-requests.txt (SHA-256 `9141ba2f0f73202f1d9fe53355958078c95bce3747237afe27ec331002686bd3`); evidence/previous-4/checks/AC-08/relay.jsonl (SHA-256 `9141ba2f0f73202f1d9fe53355958078c95bce3747237afe27ec331002686bd3`); evidence/previous-4/checks/AC-08/run.log (SHA-256 `e32e5238a809978f40e90013a7bd326ba5932cdd3793badaa26838ec0c07e41d`); evidence/previous-4/checks/AC-08/spec.json (SHA-256 `556a8229e2c6d84dc395da59320cb817061665ff04cf6fbf524c693ebad305a4`); evidence/previous-4/checks/AC-08/state/items.json (SHA-256 `0bbe8cf86e836d9c76f231ec4903f4bbd110dac6c60c5766746d8c695f1a329c`).
- AC-09 (scenario): pass. Evidence: evidence/previous-4/checks/AC-09/01-feed-engine.log (SHA-256 `35f31b493f0b540ce20b26c6794b1c6bbb36bb00af07e030080e63606bdde2d0`); evidence/previous-4/checks/AC-09/driver.sh (SHA-256 `56b97598dd4e14d22def7c4ac06f163f76e38e4c5234311180e813164065ae2b`); evidence/previous-4/checks/AC-09/exit-codes.json (SHA-256 `45c12e597d46d938c752b99ce20f406e96755059823d7f5bf775bde57fa4aec2`); evidence/previous-4/checks/AC-09/feed-summary.txt (SHA-256 `0365401925bcf2d9472aef17eac8bc1f65e557cde5c72a15fe905a2868757f3f`); evidence/previous-4/checks/AC-09/feed.json (SHA-256 `a2fe6a0c91ad3d778e241cd3b6b8c9912dbb1efe6ba455cdedeb6bc2fc55212b`); evidence/previous-4/checks/AC-09/feeds.yaml (SHA-256 `d3bd491267c0262c6f3e8acfea653ae981d84970a22fe8f36dd710073525b4d6`); evidence/previous-4/checks/AC-09/host.json (SHA-256 `39f2cf3875eb99e8579a050aeb8d86465d001ae145101c056c5d76bccbdb109d`); evidence/previous-4/checks/AC-09/host.jsonl (SHA-256 `ab3abbcda78a997e647ef8f6f70691d1ba622fa9172921cc33f2bbcda6e5bf70`); evidence/previous-4/checks/AC-09/observed.txt (SHA-256 `50f6d68bd439cc2ab15715e7e202ef7f580497de2151dbb1ee063ca05940d316`); evidence/previous-4/checks/AC-09/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-4/checks/AC-09/relay-requests.txt (SHA-256 `d3829a806458770faf0d25fe3d4c34d336e748f9a83f4bbb776b8c174818338c`); evidence/previous-4/checks/AC-09/relay.jsonl (SHA-256 `d3829a806458770faf0d25fe3d4c34d336e748f9a83f4bbb776b8c174818338c`); evidence/previous-4/checks/AC-09/run.log (SHA-256 `2e419f10261859d5614aa9099737b9f95f5afe85e75f3bef320e61847ed71fa4`); evidence/previous-4/checks/AC-09/spec.json (SHA-256 `d8d2da27c261e4c1cd5156a737345e7a59fe35cc4d15ab607fc8fada2fa7d5f4`); evidence/previous-4/checks/AC-09/state/items.json (SHA-256 `0bbe8cf86e836d9c76f231ec4903f4bbd110dac6c60c5766746d8c695f1a329c`).
- AC-10 (scenario): pass. Evidence: evidence/previous-4/checks/AC-10/bundle-prepare.log (SHA-256 `60c18d0ea4530230cd90c7e497e8d7867d6b23960d4138021b384d40775cd759`); evidence/previous-4/checks/AC-10/bundle-relay.log (SHA-256 `7859ca3f11bf9f137a3b7f41064162be745ab6c30e41e5beb634a01ab58fb7aa`); evidence/previous-4/checks/AC-10/driver.sh (SHA-256 `788cf491dc334cdff79ea8d3927fd9e44530d93ab009e04bb94aa3c10d1d755a`); evidence/previous-4/checks/AC-10/exit-codes.json (SHA-256 `4c3b5fc07b86d352da0dcbd8f1ebfdbf6939714207edc99aa6d21e29c97d7c0d`); evidence/previous-4/checks/AC-10/host-requests.txt (SHA-256 `1cb156553988a9508cc7aaa9326bb281799307cc5f172ba329eef2da5d812abf`); evidence/previous-4/checks/AC-10/host.json (SHA-256 `bee96e54b4d149bc2059359404bc8583d6b960ddc549b2681ac685d7ebcb15a8`); evidence/previous-4/checks/AC-10/host.jsonl (SHA-256 `1cb156553988a9508cc7aaa9326bb281799307cc5f172ba329eef2da5d812abf`); evidence/previous-4/checks/AC-10/observed.txt (SHA-256 `c1a64c2138a3f69c28f7d107edb2c61e7aaadeb0fa742fb975a9ec4987f264d3`); evidence/previous-4/checks/AC-10/out/.vercel/output/config.json (SHA-256 `02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84`); evidence/previous-4/checks/AC-10/out/.vercel/output/functions/api/relay.func/index.js (SHA-256 `6628db0098c1e24261f155762911549e8efd32a9fb5a0aa584972c14ce0d1d24`); evidence/previous-4/checks/AC-10/out/.vercel/output/static/index.html (SHA-256 `624aa0a324b51aa4c974e3ebdb331c33339b04cc7fdb09f874fb156f4cfc2d8f`); evidence/previous-4/checks/AC-10/out/api/relay.ts (SHA-256 `65a1a572e7f0d46f3610c984da5e65f20a777c69d95bd411e7cc26c3e9b43071`); evidence/previous-4/checks/AC-10/out/vercel.json (SHA-256 `6976f770faa6afed923ddb414cd06f4633477ae042067f676b6e4dc8fcbdccfe`); evidence/previous-4/checks/AC-10/out/web/src/relay/relay-feeds.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`); evidence/previous-4/checks/AC-10/out/web/src/relay/relay.ts (SHA-256 `406d71b3f8a45ed0de16a4be8deda9e75ccc514d301e6f314004e18638db31b1`); evidence/previous-4/checks/AC-10/redirects.log (SHA-256 `2f3b0d326b85d8e27ebf20798a24c9f39ed9ee8f37b8bcf065877ba469bfb982`); evidence/previous-4/checks/AC-10/run.log (SHA-256 `5c9f14af5e0a4377699b9406370c8c948e1cd8fe64d7f25ce93a46e24436257e`); evidence/previous-4/checks/AC-10/site/index.html (SHA-256 `624aa0a324b51aa4c974e3ebdb331c33339b04cc7fdb09f874fb156f4cfc2d8f`); evidence/previous-4/checks/AC-10/unreachable.log (SHA-256 `90f6f13525085db9e0546f95cbc1328ff435ea3959b5dee9b33b0a826869d132`).
- AC-11 (scenario): pass. Evidence: evidence/previous-4/checks/AC-11/01-feed-engine.log (SHA-256 `af3465f173cd1a9d7722e91baa7bf9aec9158bff8292fd5db405f4d93c24797f`); evidence/previous-4/checks/AC-11/driver.sh (SHA-256 `02847685ba8ce9e1fd8a3e8e49d6ace5110669383206c21eb74a6f7eecc0d429`); evidence/previous-4/checks/AC-11/exit-codes.json (SHA-256 `087e6cc1811df65d311b9f928c8a0ece90f9f4cd6fa1f720ceb5dcbc275fa9e4`); evidence/previous-4/checks/AC-11/feed-summary.txt (SHA-256 `cee91a8fab4c8fa84ca71e8ecff50a384cd8a7fe4eee7b4fd715ad0cf149e87a`); evidence/previous-4/checks/AC-11/feed.json (SHA-256 `38bd34f57c5feb704187ad2aebb60255bfcaef736b4becc43223b4351f6f444a`); evidence/previous-4/checks/AC-11/feeds.yaml (SHA-256 `9fb5170e506728ae1cb0a380311c74fdef08c3985bf8fb75fa8fa5ecd2451915`); evidence/previous-4/checks/AC-11/host.json (SHA-256 `39f2cf3875eb99e8579a050aeb8d86465d001ae145101c056c5d76bccbdb109d`); evidence/previous-4/checks/AC-11/host.jsonl (SHA-256 `ab3abbcda78a997e647ef8f6f70691d1ba622fa9172921cc33f2bbcda6e5bf70`); evidence/previous-4/checks/AC-11/observed.txt (SHA-256 `80d839d74d94b8cb6d0695b3ce5af72ae64c04d7bcc248fbeb1b5115a28287d6`); evidence/previous-4/checks/AC-11/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-4/checks/AC-11/relay-requests.txt (SHA-256 `9141ba2f0f73202f1d9fe53355958078c95bce3747237afe27ec331002686bd3`); evidence/previous-4/checks/AC-11/relay.jsonl (SHA-256 `9141ba2f0f73202f1d9fe53355958078c95bce3747237afe27ec331002686bd3`); evidence/previous-4/checks/AC-11/run.log (SHA-256 `4aff81dfbbdd1b1943e6ab1df75e7f250c50dd4536cf0ad4ae655ab29391a6b4`); evidence/previous-4/checks/AC-11/spec.json (SHA-256 `953388542e656036fa42621f5e27df24831fc1b884cd6b42a8074e324857e732`); evidence/previous-4/checks/AC-11/state/items.json (SHA-256 `0bbe8cf86e836d9c76f231ec4903f4bbd110dac6c60c5766746d8c695f1a329c`).
- AC-12 (scenario): pass. Evidence: evidence/previous-4/checks/AC-12/01-feed-engine.log (SHA-256 `daadeab9ccfb600d1742e4415c0eda2445b70cd032dfef52c9b83b1be770c924`); evidence/previous-4/checks/AC-12/driver.sh (SHA-256 `47bf3dcf979a106676b5b0b25c613d6e1350be4a1654d4388b078dfb85e2b0c5`); evidence/previous-4/checks/AC-12/exit-codes.json (SHA-256 `f6727b1286396ccb9669243e262392ee4068a758be186d854d002a0a99d22f19`); evidence/previous-4/checks/AC-12/feed-summary.txt (SHA-256 `a875efb7dafdb42d9a7ddb0708f20e507601ed6eb034d331e21e86aa02ed6d77`); evidence/previous-4/checks/AC-12/feed.json (SHA-256 `5404340b55672f77dee95c157b7455621b3b45a75a04688a44173ff3958c46c5`); evidence/previous-4/checks/AC-12/feeds.yaml (SHA-256 `d3bd491267c0262c6f3e8acfea653ae981d84970a22fe8f36dd710073525b4d6`); evidence/previous-4/checks/AC-12/host.json (SHA-256 `39f2cf3875eb99e8579a050aeb8d86465d001ae145101c056c5d76bccbdb109d`); evidence/previous-4/checks/AC-12/host.jsonl (SHA-256 `ab3abbcda78a997e647ef8f6f70691d1ba622fa9172921cc33f2bbcda6e5bf70`); evidence/previous-4/checks/AC-12/observed.txt (SHA-256 `092fb27052288943ec131f180cc84055198122f3507e19da858963245b43603a`); evidence/previous-4/checks/AC-12/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-4/checks/AC-12/reason.txt (SHA-256 `1313aeed6e173d1d1c7a04f29283b6732685dcc20b0922ce8029e4b47c0a4de0`); evidence/previous-4/checks/AC-12/relay-requests.txt (SHA-256 `1defa375cf3702dca84c2f5c3f57de680a78040cae1596aab349bf7aa6b79790`); evidence/previous-4/checks/AC-12/relay.jsonl (SHA-256 `1defa375cf3702dca84c2f5c3f57de680a78040cae1596aab349bf7aa6b79790`); evidence/previous-4/checks/AC-12/run.log (SHA-256 `311821390cebdb7833c1da9a808b5b0e135e58ffe37ba1bc067b9595e3488526`); evidence/previous-4/checks/AC-12/spec.json (SHA-256 `1eecba65ae57e287799946ac420501fd5c92436adf190a1186a37abe284fcd13`); evidence/previous-4/checks/AC-12/state/items.json (SHA-256 `0bbe8cf86e836d9c76f231ec4903f4bbd110dac6c60c5766746d8c695f1a329c`).
- AC-13 (scenario): pass. Evidence: evidence/previous-4/checks/AC-13/01-feed-engine.log (SHA-256 `22937f5c335c3d7dd5731c4ff2ec36e3cf5fdf783556a11086c96a98f188f14b`); evidence/previous-4/checks/AC-13/driver.sh (SHA-256 `43864bf5546a5300f605fc545c34ecc343729c14b1de73a0c98bbc298b71d240`); evidence/previous-4/checks/AC-13/exit-codes.json (SHA-256 `3509af5a591a38edfb9ffb8b5cad3086f040935537a8107626b039fe6928293d`); evidence/previous-4/checks/AC-13/feed-summary.txt (SHA-256 `59ff534a7577dedcf2f60bc27632bad0eff536549dee7d33c4b06b02241da1c7`); evidence/previous-4/checks/AC-13/feed.json (SHA-256 `ff16ac022dcdd3a27563fd5700c285a6ed63e6b4181ca6264b519a438037bfe0`); evidence/previous-4/checks/AC-13/feeds.yaml (SHA-256 `834f2f71d0978fbb11d504039b69caa1ac77989aa1d3114b822fc37838b84054`); evidence/previous-4/checks/AC-13/host.json (SHA-256 `39f2cf3875eb99e8579a050aeb8d86465d001ae145101c056c5d76bccbdb109d`); evidence/previous-4/checks/AC-13/host.jsonl (SHA-256 `ab3abbcda78a997e647ef8f6f70691d1ba622fa9172921cc33f2bbcda6e5bf70`); evidence/previous-4/checks/AC-13/observed.txt (SHA-256 `33cb540871494489b006e458597f13acdb572fd7487c4d0d8bef07f7887bb5a5`); evidence/previous-4/checks/AC-13/proxy-attempts.txt (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-4/checks/AC-13/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-4/checks/AC-13/relay-requests.txt (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-4/checks/AC-13/relay.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-4/checks/AC-13/run.log (SHA-256 `0c154d2a3c3efc33432c6477af3d00835144d857b063b2a5460958bf962cd350`); evidence/previous-4/checks/AC-13/spec.json (SHA-256 `b9664551e9fc34cb32807d7592ed89f0ea200f3a44726a9d64df800a6e4a0c3d`); evidence/previous-4/checks/AC-13/state/items.json (SHA-256 `0bbe8cf86e836d9c76f231ec4903f4bbd110dac6c60c5766746d8c695f1a329c`).
- AC-14 (scenario): pass. Evidence: evidence/previous-4/checks/AC-14/01-feed-engine.log (SHA-256 `d624897d75d5bd2fee2f83b2f092bbc29810a623876c82a9569a5708e2de65d2`); evidence/previous-4/checks/AC-14/driver.sh (SHA-256 `871d8afcfb09f6934903b271dadbb369f015b72de3bffb1d9e1e06c8b3c563b9`); evidence/previous-4/checks/AC-14/exit-codes.json (SHA-256 `6bc237e76ebd77c47058a828a005b344fbe4131eceb62c29ca910f53388f6dea`); evidence/previous-4/checks/AC-14/feed-summary.txt (SHA-256 `22f2dd248833c78e77f7db3de28218fec6b34d2fb28a8b8996c6730fbf18ef71`); evidence/previous-4/checks/AC-14/feed.json (SHA-256 `dafe7e5a4ce8233f8a14ef4a59ba2b55db9700e7c0b688a24f95e0df545dabff`); evidence/previous-4/checks/AC-14/feeds.yaml (SHA-256 `09115bcaf78312b0fd5c96c10667fc22d6c533e5710ce83afe7e9ca1aaf5ec51`); evidence/previous-4/checks/AC-14/host-requests.txt (SHA-256 `66430a8af539943d6aa19fe26980164519253d1a5d7eb7529f05e59748cb9158`); evidence/previous-4/checks/AC-14/host.json (SHA-256 `39f2cf3875eb99e8579a050aeb8d86465d001ae145101c056c5d76bccbdb109d`); evidence/previous-4/checks/AC-14/host.jsonl (SHA-256 `66430a8af539943d6aa19fe26980164519253d1a5d7eb7529f05e59748cb9158`); evidence/previous-4/checks/AC-14/observed.txt (SHA-256 `f77c5a0680e91176b6f3cd898aca60386cceaf6b70aaa4de4d6a66968359f6fa`); evidence/previous-4/checks/AC-14/proxy.jsonl (SHA-256 `f89fc060586bf684cbf769996676234598d66a720c40763fe10b56b22d684d3e`); evidence/previous-4/checks/AC-14/relay-requests.txt (SHA-256 `1defa375cf3702dca84c2f5c3f57de680a78040cae1596aab349bf7aa6b79790`); evidence/previous-4/checks/AC-14/relay.jsonl (SHA-256 `1defa375cf3702dca84c2f5c3f57de680a78040cae1596aab349bf7aa6b79790`); evidence/previous-4/checks/AC-14/run.log (SHA-256 `b28230faca7b825072cbdb5249b882b1e4c60a938d2dea242b8a07e5bf389b2a`); evidence/previous-4/checks/AC-14/spec.json (SHA-256 `a99cc417d133573480f5664c7e762877cb82b9d19e9c108f5b8bcb4fb78f794d`); evidence/previous-4/checks/AC-14/state/items.json (SHA-256 `5b03fbeb0821f08d035fda88efd39184a39f59f88614e925a3893940fd606d71`).
- AC-15 (scenario): pass. Evidence: evidence/previous-4/checks/AC-15/check-links.log (SHA-256 `8642d244d9c3ec7e505f75ef920e0be967784135b726bfd356954c22c010862a`); evidence/previous-4/checks/AC-15/direct-host-attempts.txt (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-4/checks/AC-15/driver.sh (SHA-256 `0449cd976d940cd75751f780993c84b4bbd9390469e4fac3d5e1d87956670ab7`); evidence/previous-4/checks/AC-15/exit-codes.json (SHA-256 `1bd2d3ad7c1f41429c6f92e9554bc0d890eaf41e1c1b0c5e9ed7e456ddb5f051`); evidence/previous-4/checks/AC-15/feeds.yaml (SHA-256 `f41684b6494cd2d98e8e8d3de32a9780fb5d2463dd06facab96815938de91d56`); evidence/previous-4/checks/AC-15/host.json (SHA-256 `ca3d163bab055381827226140568f3bef7eaac187cebd76878e0b63e9e442356`); evidence/previous-4/checks/AC-15/host.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-4/checks/AC-15/links-summary.md (SHA-256 `37d6a3e495ef9977cb9d21be6a5057b0e1fc913990a2c8fdd7c09d9cf0b56038`); evidence/previous-4/checks/AC-15/links-summary.md.txt (SHA-256 `37d6a3e495ef9977cb9d21be6a5057b0e1fc913990a2c8fdd7c09d9cf0b56038`); evidence/previous-4/checks/AC-15/observed.txt (SHA-256 `602ff57974044f2639211bab7b00e5378d77d59b9cd19327cc99a5beef9b5cd0`); evidence/previous-4/checks/AC-15/proxy.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-4/checks/AC-15/relay-requests.txt (SHA-256 `9141ba2f0f73202f1d9fe53355958078c95bce3747237afe27ec331002686bd3`); evidence/previous-4/checks/AC-15/relay.jsonl (SHA-256 `9141ba2f0f73202f1d9fe53355958078c95bce3747237afe27ec331002686bd3`); evidence/previous-4/checks/AC-15/run.log (SHA-256 `f887bd479ccc5b1437fbf7f209fceaac99248ed3fa1484fc96c928ba47ac71b8`); evidence/previous-4/checks/AC-15/spec.json (SHA-256 `f938571212dfe553de5f4c978c4d5a0869c819cd046d0474192ca94a45c21990`).
- AC-16 (scenario): pass. Evidence: evidence/previous-4/checks/AC-16/check-config.log (SHA-256 `e59e19890f2762a341417425c46de1a286f2c26292d5653de4102c51e8e787f0`); evidence/previous-4/checks/AC-16/driver.sh (SHA-256 `d7beb27c0f09dfadd26271eb096928cf618ad7c74c2d01a95a383d4db5f6bbdf`); evidence/previous-4/checks/AC-16/exit-codes.json (SHA-256 `83d4ab3e992707a811f5b5f9e24cee47af90a06b0ce58336b12d2b0a0b761781`); evidence/previous-4/checks/AC-16/feeds.yaml (SHA-256 `300b239342b705ceb65acde05b06168a8adbc2cd819eb697358fd5c673fbde22`); evidence/previous-4/checks/AC-16/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-4/checks/AC-16/observed.txt (SHA-256 `ce687a6295f1ce475c13378710fbdfcd2edee38a622727ec61180baf17966c32`); evidence/previous-4/checks/AC-16/run.log (SHA-256 `6374d9c67d487519541c5a415fd8296a245beba0f97552acfe4a3d174821d29b`).
- AC-17 (scenario): pass. Evidence: evidence/previous-4/checks/AC-17/check-config.log (SHA-256 `824c9d7a203e779cba9f01281c62b4676955624bf8d9a99426a93feaf9d53e76`); evidence/previous-4/checks/AC-17/driver.sh (SHA-256 `a69ed1e960739a3b621aabdcd4794480d53bc1cb303a42d9447f59a0e7a9708e`); evidence/previous-4/checks/AC-17/exit-codes.json (SHA-256 `028501e1951d9eb78d53dae153ccbba9cb3b09abe21109d1cda6ed803fcedb4b`); evidence/previous-4/checks/AC-17/feeds.yaml (SHA-256 `1c20d1b795d67bfd8b5dc2c936c0bfb43d87ce370d8a091f2112003d9b1aa713`); evidence/previous-4/checks/AC-17/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-4/checks/AC-17/observed.txt (SHA-256 `ca95007db9583c918b8e48423b0f852f2ddb62f4fac725e20f657a6d7f860084`); evidence/previous-4/checks/AC-17/run.log (SHA-256 `82a585c2ff95e51cdbd8372f7b5c5f641e3d2faf01c17a60730e7cb213e73db5`).
- AC-18 (scenario): pass. Evidence: evidence/previous-4/checks/AC-18/case-1.log (SHA-256 `e1ba9c9d6bb475fbcb6ef834aeaf8885a8791568e4d8003327dd3c1e633091b0`); evidence/previous-4/checks/AC-18/case-2.log (SHA-256 `30c689e5816e96b505f3a8369fc3b2ca027e80f0689c26df8c6bbc7720db64b2`); evidence/previous-4/checks/AC-18/case-3.log (SHA-256 `30c689e5816e96b505f3a8369fc3b2ca027e80f0689c26df8c6bbc7720db64b2`); evidence/previous-4/checks/AC-18/case-4.log (SHA-256 `30c689e5816e96b505f3a8369fc3b2ca027e80f0689c26df8c6bbc7720db64b2`); evidence/previous-4/checks/AC-18/case-5.log (SHA-256 `e1ba9c9d6bb475fbcb6ef834aeaf8885a8791568e4d8003327dd3c1e633091b0`); evidence/previous-4/checks/AC-18/driver.sh (SHA-256 `58c39f2aa7f110dedab7484301c89d4f06ce97d2578ab22013b47d178ebb8727`); evidence/previous-4/checks/AC-18/exit-codes.json (SHA-256 `45b49b959ee5bac2b2b53c95d5805d5d88ca4bed481cfe48a40c17fa8a3fb83d`); evidence/previous-4/checks/AC-18/feeds.yaml (SHA-256 `00695a1f35fe428052b2c5abc1f489e4de8de6131ab22a1835e472bbedb24b5f`); evidence/previous-4/checks/AC-18/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-4/checks/AC-18/observed.txt (SHA-256 `f7771f5f599db5c8df75c3977968cb7ed358b0e13ee3064805700e02392af493`); evidence/previous-4/checks/AC-18/run.log (SHA-256 `ac7fc16290d7e6ab6b23e0cbd94f9af792435214999879dcb86f3a4a3d07c247`).
- AC-19 (scenario): pass. Evidence: evidence/previous-4/checks/AC-19/check-config.log (SHA-256 `e65d4f105dde91544b47701b66d07b584226431f226317c4efff5a530cbd00e0`); evidence/previous-4/checks/AC-19/driver.sh (SHA-256 `12fd721a250395c0427914d8ed417f6006d3916fd8adcfacd79ed3d194ed0efb`); evidence/previous-4/checks/AC-19/exit-codes.json (SHA-256 `f1aca8ddf9c8f21adce7fb869aa4fd08dd315b7084c21c4810f9a190eda1754e`); evidence/previous-4/checks/AC-19/feeds.yaml (SHA-256 `f91d147fdac5eb96451acb3f647dd411a4f056ea75c8d183369e3fc0675ffef7`); evidence/previous-4/checks/AC-19/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-4/checks/AC-19/observed.txt (SHA-256 `1254adf0eda24fa592139d702d5b1f500669fb64787218a1b7a45a70315b4f60`); evidence/previous-4/checks/AC-19/run.log (SHA-256 `73b125549abee845a685eba31d974a9ab35839196a32da196bf32aebf8a95723`).
- AC-20 (scenario): pass. Evidence: evidence/previous-4/checks/AC-20/01-feed-engine.log (SHA-256 `534bb22777b6b98174ba5df3016ba54f283658de8badaf69896b4bb731e114c1`); evidence/previous-4/checks/AC-20/driver.sh (SHA-256 `20a6fe417c4e4f4060324eec22ea7299fe80278a7820232368b1c8a439494b45`); evidence/previous-4/checks/AC-20/exit-codes.json (SHA-256 `b4d840be9efa381e8cd4ada0b9b48adbd53b2d9725252fc5bb13144e6dc2e055`); evidence/previous-4/checks/AC-20/feed-after.json (SHA-256 `59ed31feeeac2b658302fdf0f5f191f9a5660773c6eb7fd5cf277448da6b7237`); evidence/previous-4/checks/AC-20/feed.json (SHA-256 `59ed31feeeac2b658302fdf0f5f191f9a5660773c6eb7fd5cf277448da6b7237`); evidence/previous-4/checks/AC-20/feeds-good.yaml (SHA-256 `e4aea79fa1ae5c5701a26cc11ced698c0b8bae6295b7a0b9644b6aa4f394f8c5`); evidence/previous-4/checks/AC-20/feeds.yaml (SHA-256 `14d7f2209c64fa0363563a6692d5df6f3b21fdfe611ae1ca4ccd4d118480f027`); evidence/previous-4/checks/AC-20/host.json (SHA-256 `ca3d163bab055381827226140568f3bef7eaac187cebd76878e0b63e9e442356`); evidence/previous-4/checks/AC-20/host.jsonl (SHA-256 `4c57ab7543218679d0b50b79acb8515cfeec2e77a09ee1b570a860f788b0b836`); evidence/previous-4/checks/AC-20/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-4/checks/AC-20/observed.txt (SHA-256 `3a00fd1115284b418662cffe47922fa2240541e03872a4671b021cd92d6ff3e4`); evidence/previous-4/checks/AC-20/proxy.jsonl (SHA-256 `f89fc060586bf684cbf769996676234598d66a720c40763fe10b56b22d684d3e`); evidence/previous-4/checks/AC-20/relay-requests-second-run.txt (SHA-256 `1defa375cf3702dca84c2f5c3f57de680a78040cae1596aab349bf7aa6b79790`); evidence/previous-4/checks/AC-20/relay.jsonl (SHA-256 `1defa375cf3702dca84c2f5c3f57de680a78040cae1596aab349bf7aa6b79790`); evidence/previous-4/checks/AC-20/run.log (SHA-256 `b1c6527c9d5fdfe4965d564593069439aa6c8e02cc30d83f5b550a1d6d38014c`); evidence/previous-4/checks/AC-20/second-refresh.log (SHA-256 `b2fc5d87bb156ef01d8121ff9a749ddd0e11e8bc19d36f2cbdb6838844ccfda2`); evidence/previous-4/checks/AC-20/spec.json (SHA-256 `a99cc417d133573480f5664c7e762877cb82b9d19e9c108f5b8bcb4fb78f794d`); evidence/previous-4/checks/AC-20/state/items.json (SHA-256 `bb341a62d0e87d3ad20036a96cd529c91e17fd6603d47e1242f2b4362c787223`).
- AC-21 (scenario): pass. Evidence: evidence/previous-4/checks/AC-21/check-config.log (SHA-256 `9c16f7617d82af6b14319f4533215189ca73515542b1a63d9ba2d6262f099ca3`); evidence/previous-4/checks/AC-21/driver.sh (SHA-256 `d3377198adc89884e562a0a3c2461a743d52468d23dc6622c85fcb82c309df46`); evidence/previous-4/checks/AC-21/exit-codes.json (SHA-256 `63528920e0f4ba593e3fed79d2137f77ef40e15d667eaa22acc73be749d7f543`); evidence/previous-4/checks/AC-21/observed.txt (SHA-256 `7b91a6ca43cdf41e9047c535634702b83333a8e709309db9d7de1eb842f61a0d`); evidence/previous-4/checks/AC-21/project-checks.log (SHA-256 `5a0e0d5af88394b59558914d801c2b5df0637d7f49b307f2a7ebee80938bec76`); evidence/previous-4/checks/AC-21/run.log (SHA-256 `b4884e405ebc46d70494b05a6e819f305f0fb64184a577aafeb5e02310e0f7d3`).
- AC-22 (scenario): pass. Evidence: evidence/previous-4/checks/AC-22/check-config.log (SHA-256 `8090a9f7a8ee87dbfffd2a2bb318cbfd5135cf629d11b9dfd8835585bac080ad`); evidence/previous-4/checks/AC-22/driver.sh (SHA-256 `c5f5de3da420d89922426273207d60f3ca98731d19e1d3f05d259e1c60607723`); evidence/previous-4/checks/AC-22/exit-codes.json (SHA-256 `3e9a94da4e17188580a5bc554ec3f85e246418ebfff07211068ca2aafad8ef1b`); evidence/previous-4/checks/AC-22/observed.txt (SHA-256 `605101c8f49744a3891d376cbe4226b18aabcdd75d8414215147dfef05b2af2c`); evidence/previous-4/checks/AC-22/project-checks.log (SHA-256 `d304b086a7e1c0d0bcd50d5c03c13c358f9fae14088925f7d54fc813661e6c48`); evidence/previous-4/checks/AC-22/run.log (SHA-256 `8a6864abcb060edfd8d1dc1d9bd7502befe42730a32252f7382cf3b861757b73`).
- AC-23 (scenario): pass. Evidence: evidence/previous-4/checks/AC-23/check-config.log (SHA-256 `49001eca4976ae401cd21d2835ca0b2c8742d2da9dd1d0fccdce3efa025426ca`); evidence/previous-4/checks/AC-23/direct-call.log (SHA-256 `b5c3f94bf6c3e93371ed5afd225b631f446daa62c5ec9261fb3743ac23495b7f`); evidence/previous-4/checks/AC-23/driver.sh (SHA-256 `d8f675b7ff3420f978ccfe2b60386619dcadc2caac93ff3f24fe5683b039afe7`); evidence/previous-4/checks/AC-23/exit-codes.json (SHA-256 `4edb3de5969fff5944b78684e4c7c4fe28c9dadfe8ba55ef42ddde3cb6f3136a`); evidence/previous-4/checks/AC-23/observed.txt (SHA-256 `07767fe0dafaa0e350efb0051612cd2543a09d918e48162e67f1a9836cc577bc`); evidence/previous-4/checks/AC-23/project-checks.log (SHA-256 `9d6a47a6431de1995d43bbe84957a0eb84e37ff00413a931b6b5e6c9bdbbe3e7`); evidence/previous-4/checks/AC-23/relay-list.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`); evidence/previous-4/checks/AC-23/relayed-sources.txt (SHA-256 `586cbe7ae68b082f5071500a21781ec3580ce0d51ac74a84ec38bb19928c626e`); evidence/previous-4/checks/AC-23/run.log (SHA-256 `65d95c1ec499859ee382dee78d53eada76cbbcbb6f9aa69f02664da755923c9a`); evidence/previous-4/checks/AC-23/source-list.yaml (SHA-256 `2dcddb2030487594cb65550f80d95e9fa8fe59ae80f2a3189f267eba37155ea0`).
- AC-24 (scenario): pass. Evidence: evidence/previous-4/checks/AC-24/01-bash.log (SHA-256 `5ff34370c4b640a44595a903982fea0c7a9006b98160f3704296f31f8f604171`); evidence/previous-4/checks/AC-24/02-bash.log (SHA-256 `5d26c4d4f83a346de1a8fc2e5fc03552f7ecc1ed028bd043d930e8ba136952de`); evidence/previous-4/checks/AC-24/driver.sh (SHA-256 `2ba3f370be769eb6f9eb17f809e50c1d75d1cf06ff80211b7863dd8c27464c86`); evidence/previous-4/checks/AC-24/exit-codes.json (SHA-256 `9b1a3bacf1405a01f8ad00dd4dfe290eb2de49e9fcebac4377fa437f9b9f5082`); evidence/previous-4/checks/AC-24/observed.txt (SHA-256 `42ad56006832cca8d552d71b12c7a6f2c7fa8b44a9651262ad01eaf2744b6cdf`); evidence/previous-4/checks/AC-24/out/.vercel/output/config.json (SHA-256 `02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84`); evidence/previous-4/checks/AC-24/out/.vercel/output/functions/api/relay.func/index.js (SHA-256 `6628db0098c1e24261f155762911549e8efd32a9fb5a0aa584972c14ce0d1d24`); evidence/previous-4/checks/AC-24/out/.vercel/output/static/index.html (SHA-256 `28c8b28d55bf86dee41667cb7350a06f2f0f367bc18a50ffabaee5684698e048`); evidence/previous-4/checks/AC-24/out/api/relay.ts (SHA-256 `65a1a572e7f0d46f3610c984da5e65f20a777c69d95bd411e7cc26c3e9b43071`); evidence/previous-4/checks/AC-24/out/vercel.json (SHA-256 `6976f770faa6afed923ddb414cd06f4633477ae042067f676b6e4dc8fcbdccfe`); evidence/previous-4/checks/AC-24/out/web/src/relay/relay-feeds.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`); evidence/previous-4/checks/AC-24/out/web/src/relay/relay.ts (SHA-256 `406d71b3f8a45ed0de16a4be8deda9e75ccc514d301e6f314004e18638db31b1`); evidence/previous-4/checks/AC-24/run.log (SHA-256 `398e537de9f699a156be53fda43984880253087241678c7175b99efb3760f08b`); evidence/previous-4/checks/AC-24/site/index.html (SHA-256 `28c8b28d55bf86dee41667cb7350a06f2f0f367bc18a50ffabaee5684698e048`); evidence/previous-4/checks/AC-24/tree.log (SHA-256 `006029d54402dc27c166ceb292a759a66d2410e304888372ad7f753bc25305b1`).
- R1 (matrix rule): pass. Evidence: evidence/previous-4/checks/R1/tests.log (SHA-256 `d27894be6a5533ddac708f74a6fc65042c07a00b3f62eb39b041b34e98a3d344`).
- R2 (matrix rule): pass. Evidence: evidence/previous-4/checks/R2/tests.log (SHA-256 `af9a63497ed25418ebd9af43b82fd751b515c1f2e1d069a89de663d71f4ee4c6`).
- R3 (matrix rule): pass. Evidence: evidence/previous-4/checks/R3/tests.log (SHA-256 `a65245edd1415006c15ea2c6352f61ea82737a60b945da69ab0dd310f98f7e06`).
- R4 (matrix rule): pass. Evidence: evidence/previous-4/checks/R4/tests.log (SHA-256 `cf6cc578b56c398e314f9d8c2ae5a60eb0944f39e73eece12373e39beb71fd63`).
- R5 (matrix rule): pass. Evidence: evidence/previous-4/checks/R5/tests.log (SHA-256 `9723843ba2dea11125b5f7d96b4b641247da0927dce213be965ec70eb28c65cb`).
- R6 (matrix rule): pass. Evidence: evidence/previous-4/checks/R6/tests.log (SHA-256 `f2d06129e2bd123b895769f3bb2185911dec8ad3819dceddb5ab991968172a88`).
- R7 (matrix rule): pass. Evidence: evidence/previous-4/checks/R7/tests.log (SHA-256 `644e8a728ed7ffb14ce4fe75504207c737d6f787dc49f1a55a4b5890cdf7a98a`).
- R8 (matrix rule): pass. Evidence: evidence/previous-4/checks/R8/tests.log (SHA-256 `2fbfdbe98d5b6fb6c9a4e486220e66ea4003c55da0036107766b22829f5c5dfa`).
- R9 (matrix rule): pass. Evidence: evidence/previous-4/checks/R9/tests.log (SHA-256 `3f77e47776af36fb2bc2c32850230d84cdcc67ccfcee75166dfdb49352968003`).
- R10 (matrix rule): pass. Evidence: evidence/previous-4/checks/R10/tests.log (SHA-256 `463da97ce1f9ec24b6bdbf7d228dcd525708016833f086809faa065f043a7881`).
- R11 (matrix rule): pass. Evidence: evidence/previous-4/checks/R11/tests.log (SHA-256 `59e50652abd811783c723d368175d48d3ce3213b676195356d30912985edc5a2`).
- R12 (matrix rule): pass. Evidence: evidence/previous-4/checks/R12/tests.log (SHA-256 `70d96ec5c8990414d9a6518065402bf267f95ab2498214eff77f73d6ced6df80`).
- R13 (matrix rule): pass. Evidence: evidence/previous-4/checks/R13/tests.log (SHA-256 `cc367f06e1917a6564036a077154cb9564f30b3ed56fffd770f8aa7885e5390e`).

Other evidence files from this run:

- evidence/previous-4/contract-check.log (SHA-256 `0668b36d042a6dce635b655937284d7fdc117c362801f71250308e80ed68af2a`)
- evidence/previous-4/lib.sh (SHA-256 `1bb5ab06d41c1d7e38d1bcdd40c114f900421e5b00e6d9eea6033c3b2f002578`)
- evidence/previous-4/relay-harness.cjs (SHA-256 `8a7a93b6ee25028c8234092047668713fc53787efaa8b9c275da9f23e04c33e1`)
- evidence/previous-4/standin.py (SHA-256 `bb8af2f5b2991acececbb6eef790a3217d7cbb951a419e148951979b52e67c21`)
- evidence/previous-4/test-suite.log (SHA-256 `f47267d9a473ba3277f66a0f52f2df7bc2008344aeb9b7be384c2aee4e784948`)
- evidence/previous-4/tests-run.log (SHA-256 `f47267d9a473ba3277f66a0f52f2df7bc2008344aeb9b7be384c2aee4e784948`)

### Run 5 of 5: PASS

Review loop 4, at commit `ae882e10dd3529890fd8449ab72d005f9227cff3`, recorded 2026-12-12T23:44:43+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/checks/AC-01/01-feed-engine.log (SHA-256 `3fef6b9843bbf7dcf8292b92294ae5f51faca8e6a49af984889b5d95974487bf`); evidence/checks/AC-01/driver.sh (SHA-256 `528f50677f1e721fd55e392ba07cb0d1f8fec5c46046fd24fdb5720e78503702`); evidence/checks/AC-01/exit-codes.json (SHA-256 `13dddf8de217491d32cf03a7c5744fd290d1e3691a928e41242de1ac1434f922`); evidence/checks/AC-01/feed.json.txt (SHA-256 `2b49adb90f9dac88c9d5db82654f7c532732e76a6ac7523a907521c92b393478`); evidence/checks/AC-01/observed.txt (SHA-256 `2f6930f1c18775214f5e4f7d6ca78d82e2a0b85ab717f6f06e61955253613687`); evidence/checks/AC-01/relay-requests.txt (SHA-256 `09d2b3995c8978c703c3d4e2d3d96f9668c39fcd9c09faa2c04a8ab6505513e8`); evidence/checks/AC-01/run.log (SHA-256 `0f5b16142b934d331dc358dec8d89b3875cb7f55d8dd8d8156fca24047384210`); evidence/checks/AC-01/work/cert.pem (SHA-256 `ca11bf515d4603ac4a677356743fa317a1982c8ddfa3629dcd6498c8d30ad49f`); evidence/checks/AC-01/work/feed.json (SHA-256 `bb57d357d99693d645678026f66e24f66c5704432bfc455922ee7827a6484ec8`); evidence/checks/AC-01/work/feeds.yaml (SHA-256 `0942de2a7f436dc5c4ec407c6a67ee8ad98416cbae50a7888205558a0bc56684`); evidence/checks/AC-01/work/key.pem (SHA-256 `a1ac4f4e6dcc0c9a097094510b02ac6092c3e40987e5c66a8d7f79dc547aa5f4`); evidence/checks/AC-01/work/port.txt (SHA-256 `c22b50ec5dfc74102e41305a96edb55075b1a542d2493b56517aab3f6f8ff9ad`); evidence/checks/AC-01/work/spec.json (SHA-256 `6c2936a626c9222b15dec3308ffba8df217b68f564fbe152d2d9aea38b0d5545`); evidence/checks/AC-01/work/standin.log (SHA-256 `41f14ee87e200485fd417cc2effe692c84b63cb5758135f7efb7b9231a4da94f`); evidence/checks/AC-01/work/state/items.json (SHA-256 `c4a971346ffb46828412b69ad2014661d2d155cd463b56be89853ebfc720d9e0`).
- AC-02 (scenario): pass. Evidence: evidence/checks/AC-02/01-curl.log (SHA-256 `ef719ae6a823b4cda305533cdaae96baec23550575e9f9122fd06b4295241ad4`); evidence/checks/AC-02/02-curl.log (SHA-256 `39d19aedb5f9c3b81eb703f0ec00838f0522b11562a609ee7bba885cb799b542`); evidence/checks/AC-02/driver.sh (SHA-256 `30610fd05834864b23ab45b0580e373b3f672aaffe002d36d921ef914669ebe5`); evidence/checks/AC-02/exit-codes.json (SHA-256 `49625701543fd27ecc9ba7e3295408addd8fb93e17abf995583d42741588505e`); evidence/checks/AC-02/host-requests.txt (SHA-256 `7bf161dd6c7672d04a444bd8ab2df4de400cff8a83a0e386ba095783deb9fbad`); evidence/checks/AC-02/observed.txt (SHA-256 `548b634d7d0aa7ac5a4dc94cd1a45f7e4e5deb4574948c58257d044babebf021`); evidence/checks/AC-02/response-body-1.txt (SHA-256 `f3dd97b6266767e3515f75fc81ffc6dfc2bc81cb525629b17fb9642fc0ea348d`); evidence/checks/AC-02/response-body-2.txt (SHA-256 `f3dd97b6266767e3515f75fc81ffc6dfc2bc81cb525629b17fb9642fc0ea348d`); evidence/checks/AC-02/response-headers-1.txt (SHA-256 `88e785cb71365d3fc20a30af95dd4dedf911da6ba7c0dad1b6b047b057fdace7`); evidence/checks/AC-02/response-headers-2.txt (SHA-256 `88e785cb71365d3fc20a30af95dd4dedf911da6ba7c0dad1b6b047b057fdace7`); evidence/checks/AC-02/run.log (SHA-256 `71842c63b60bad8e2ae732852a9af2f50370774897ff9496392c209debdf8475`); evidence/checks/AC-02/work/b1.txt (SHA-256 `f3dd97b6266767e3515f75fc81ffc6dfc2bc81cb525629b17fb9642fc0ea348d`); evidence/checks/AC-02/work/b2.txt (SHA-256 `f3dd97b6266767e3515f75fc81ffc6dfc2bc81cb525629b17fb9642fc0ea348d`); evidence/checks/AC-02/work/cert.pem (SHA-256 `25aaa3fbf90044c59de9914fe440d811c273a98f71b8902d90e3aea043e367d9`); evidence/checks/AC-02/work/h1.txt (SHA-256 `f891c7c9b69db160cbda5069cb0328fe511f40ad57357cdb84907f217b17a134`); evidence/checks/AC-02/work/h2.txt (SHA-256 `f891c7c9b69db160cbda5069cb0328fe511f40ad57357cdb84907f217b17a134`); evidence/checks/AC-02/work/hosts.log (SHA-256 `9392095460ba3e7508b5493fbc0b6175a12a450e2b3869afcacdae8b732dcd1a`); evidence/checks/AC-02/work/hport.txt (SHA-256 `6d05621ab7cb7b4fb796ca2ffbe1a141e0d4319d3deb6a05322b9de85d69b923`); evidence/checks/AC-02/work/hspec.json (SHA-256 `a94139d63a5a2a89478933453d6e5ac8b42d84cf2dcb663f5c85bf3425350665`); evidence/checks/AC-02/work/key.pem (SHA-256 `d06a5486799fad40adc87c1004e0642001e9631e7f7d054cc52b891a95a46987`).
- AC-03 (scenario): pass. Evidence: evidence/checks/AC-03/01-curl.log (SHA-256 `03a24561e19861f25a988322b02da34338a01dcc630a32f7c6f2327cb56ac568`); evidence/checks/AC-03/02-curl.log (SHA-256 `b52d4b00d68475c75c72ee1bb1c767076ba1f0057ff05b1f259e82e2c36e9826`); evidence/checks/AC-03/03-curl.log (SHA-256 `8c33f5a291f17a3f3e4e184429e4eef9996ff8984a86cf831b554b06cc838952`); evidence/checks/AC-03/04-curl.log (SHA-256 `0ed0cfa16bcd8a042f2bb0a913ba11542e0a6a2edf54862a27525aecad189765`); evidence/checks/AC-03/05-curl.log (SHA-256 `83aa64f529802cf40a4c99c01cf8e82475e4b9760a8fc6bf3f9971a32c380d8a`); evidence/checks/AC-03/06-curl.log (SHA-256 `0a83248607c4e7e0a2183f918153810ea216faf73924ca81b4d9177c2e57f9fa`); evidence/checks/AC-03/07-curl.log (SHA-256 `78fa74402024d0cc7b5bb9cf186d4352c0d4d01118d8ab773094b26bd9ed8dc9`); evidence/checks/AC-03/08-curl.log (SHA-256 `1eb365ada4440b091778d6d5a6cf8aabea3ee536ce1f2b9383c10322dde05f4d`); evidence/checks/AC-03/driver.sh (SHA-256 `172b636bc060c055fddbcaf7793fc17a05e9b895c1503ea486993696a082dbb1`); evidence/checks/AC-03/exit-codes.json (SHA-256 `735c914e57d232af9c17ada10e6123fe7ea59fe1ea70a3c0f52ffbcb5b66ec3b`); evidence/checks/AC-03/host-requests.txt (SHA-256 `49f600df23b8d8d1bc28213d640b09039f81f6459ef5f227502eaa444b91d8fd`); evidence/checks/AC-03/observed.txt (SHA-256 `d3164e9da493c8d10130e1b887b5c8fed886a3da986dd5d72c2d1ad6acd1e7b7`); evidence/checks/AC-03/run.log (SHA-256 `bc7e1567652ed3bf5a6f426576259e3ff1ca32b45389ed49dcc3a439260559aa`); evidence/checks/AC-03/work/b1.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/checks/AC-03/work/b2.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/checks/AC-03/work/b3.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/checks/AC-03/work/b4.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/checks/AC-03/work/b5.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/checks/AC-03/work/b6.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`); evidence/checks/AC-03/work/b7.txt (SHA-256 `4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9`).
- AC-04 (scenario): pass. Evidence: evidence/checks/AC-04/01-feed-engine.log (SHA-256 `c33e61157b01a6b400a18342481d0b2eb9732598796f4767abeea3cd21105224`); evidence/checks/AC-04/driver.sh (SHA-256 `050bebb81e34b6c01f824560aeaae81995c128e6b47cb3eba11325ec02c94ad8`); evidence/checks/AC-04/exit-codes.json (SHA-256 `5307c3b106fe9557c879141949ad3462a4e1f15e10eb2a559ee9bc033ecd201a`); evidence/checks/AC-04/feed.json.txt (SHA-256 `8536618aee2fd95fbafff7cb26961318de96152bcb29a40b9ffeab1bccf6d1d2`); evidence/checks/AC-04/observed.txt (SHA-256 `f359b3d2e28b87e211232f81c00266eac37cc58342ffaa4ed0517972ab349c64`); evidence/checks/AC-04/run.log (SHA-256 `e3e243b98ebfc9cc8ade070bd01c19b60feb96bf58d2cd7e7d6f567a8a0b4b37`); evidence/checks/AC-04/standin-requests.txt (SHA-256 `100b3be1483167cf63b86a601cce344acb07ea3c0d8627a6c057af026c9b1cdd`); evidence/checks/AC-04/work/cert.pem (SHA-256 `7d68dc69344b4fb74e96209e6163cb9f86d201b002cdba05470b06be2380eb44`); evidence/checks/AC-04/work/feed.json (SHA-256 `f1c1d0db423d38d6bc426ff3a6ceea391a0197f76ef22ed3f9d0e8c78b33d96c`); evidence/checks/AC-04/work/feeds.yaml (SHA-256 `f858c103686f70afa2f299056ece12146fd7c6fa9ac074f8b78e144a0c9910bd`); evidence/checks/AC-04/work/key.pem (SHA-256 `7c553150d5fe1e87fc038e9ef62fa179f373c2f55e0a156a2afb6a9e1de32f88`); evidence/checks/AC-04/work/port.txt (SHA-256 `0cd8b13a94db4dce55bfc1512cc10bb9cd64e8aadf795c5e7d4a96f9d72a8ca8`); evidence/checks/AC-04/work/spec.json (SHA-256 `e175f9119813d00b83bbfb4b5d2634b336de8459b4da82f31828c6d61c0221cb`); evidence/checks/AC-04/work/standin.log (SHA-256 `05b53a7f624a67f2aabb4473a298672aa75176b7b46cfbd8f3ec0f053b528943`); evidence/checks/AC-04/work/state/items.json (SHA-256 `34ca223903a09b796df1ec7dda37120275ffdebc9cfb60219198d6d74292f498`).
- AC-05 (scenario): pass. Evidence: evidence/checks/AC-05/01-feed-engine.log (SHA-256 `56c7f762391df8d0cbe389b1466b76f08764b2ff3a3217f7a6f6815a3c959e5f`); evidence/checks/AC-05/driver.sh (SHA-256 `676e05db2a0863ae74a4a812b3f89f918baedf99238d84aaf9bb979be222b933`); evidence/checks/AC-05/exit-codes.json (SHA-256 `d0afbd9cf0b365ca3cca67d58e702aa71813dbd96561534051aeef6da379cafe`); evidence/checks/AC-05/feed.json.txt (SHA-256 `9caa6b7c4deeb0a764edd6fc62be5700e8f023a273ea367a7d24a4bc38861370`); evidence/checks/AC-05/observed.txt (SHA-256 `38d3ef231813840a1422d4a63e164c4a330af4b3df117221bb63bc9e069dc17b`); evidence/checks/AC-05/run.log (SHA-256 `489cf17988f266a2b4a9b1b580191a1f79e927de6ab3f62ec267b3ef787b917f`); evidence/checks/AC-05/standin-requests.txt (SHA-256 `3154328b36753c10d2900cf7eb640a61b8ebda24ec6fdf21c7bb9e44bc27eafb`); evidence/checks/AC-05/work/cert.pem (SHA-256 `84074122493047556d274d307bd0e709da0edd8c5217641e200bc495f8368fb7`); evidence/checks/AC-05/work/feed.json (SHA-256 `9b0c11981c50fa88d754002e200acb54e45d06ce95ba3dfe93ee54f3887103cf`); evidence/checks/AC-05/work/feeds.yaml (SHA-256 `db5bf3c614b8a2bcd07bb10a44a43daebc3372cb11ebf14a7d343a7655c24613`); evidence/checks/AC-05/work/key.pem (SHA-256 `b564507be90840bf168def30f8f61d46fa9bea32f012752244dcb6f192a7699e`); evidence/checks/AC-05/work/port.txt (SHA-256 `2f62fb818dca6d4281fd7a0d905ff095c35d289c808ce246d81d57489615a4aa`); evidence/checks/AC-05/work/spec.json (SHA-256 `9910ea4ba46bb0f1787557fc5c934aeae7368c3d1b4a12d205c7050a375c913d`); evidence/checks/AC-05/work/standin.log (SHA-256 `40107796f7eb35f0ee37027729b0a5c3a47491e29dffd910fcf0e6acf389d329`); evidence/checks/AC-05/work/state/items.json (SHA-256 `34ca223903a09b796df1ec7dda37120275ffdebc9cfb60219198d6d74292f498`).
- AC-06 (scenario): pass. Evidence: evidence/checks/AC-06/01-feed-engine.log (SHA-256 `8ecffa5349efbb092efa84b6547e99d9fe6663888dc439f4e7c952b9a29b0c7c`); evidence/checks/AC-06/driver.sh (SHA-256 `eea5fde17bf10c8ed6133bd905c6fa75114745148220335e3dec2cc341d9ec8d`); evidence/checks/AC-06/exit-codes.json (SHA-256 `1cb0b4333b261e1037bbf98b92c4030d9c07ace9db2af53804ce1df17fb5f036`); evidence/checks/AC-06/feed.json.txt (SHA-256 `44e9bd3af6d3e1f1b42f3d836afe4240dc240d221978854b27867bd93ca4f48b`); evidence/checks/AC-06/observed.txt (SHA-256 `7d74f623071c841afd803581292a2a217ff45a4fb3f579ad64a6cf3157280287`); evidence/checks/AC-06/run.log (SHA-256 `eb067a5cb61ba22fbcacc97a4ca6ed0f5750dc30a917081a79db927386252f6f`); evidence/checks/AC-06/standin-requests.txt (SHA-256 `b8066e4a39b5a8d9935679ac5cfe704f59c07eb3551462d9f8b44463196e0660`); evidence/checks/AC-06/work/cert.pem (SHA-256 `2bf9fe03bd0e31fabf55499b95271a7cbe8c49efe93bcf33ea6f3d11e7b8469e`); evidence/checks/AC-06/work/feed.json (SHA-256 `ead3729e08fee1fc4f5ae273bb4c248e4b06d7f4bbdef6b09406236209c4a63f`); evidence/checks/AC-06/work/feeds.yaml (SHA-256 `226986bacdaf5cde3d26af72320d68b5e3bf7d9814297bb54061e9fbd4ef55a6`); evidence/checks/AC-06/work/key.pem (SHA-256 `86974669c19dd73aa1fba21f34cf9c86aabc83d57e4ab8b9c011cee627780ab6`); evidence/checks/AC-06/work/port.txt (SHA-256 `b8596ffe83f12bc372d8d920c71c48da68d39c2b20933f7b84946f1a3e6b0a48`); evidence/checks/AC-06/work/spec.json (SHA-256 `de5a205bdfc1d4bf34580d4026dfbb0ee560fa877c0ca8f8337d59793239bdc0`); evidence/checks/AC-06/work/standin.log (SHA-256 `0984eda5a9d90d455e0e43655223eff1ec2db9341307d64283bd14a20e53b1bd`); evidence/checks/AC-06/work/state/items.json (SHA-256 `34ca223903a09b796df1ec7dda37120275ffdebc9cfb60219198d6d74292f498`).
- AC-07 (scenario): pass. Evidence: evidence/checks/AC-07/01-curl.log (SHA-256 `fd3eaed2f733e91c5b99f0015be54b0f6ff05a397370842fc78d9241e9d4a990`); evidence/checks/AC-07/02-curl.log (SHA-256 `609d2124ba9ac8c0e10d32c5786b856c089c2b254c37c669fb2b838ac438d3b8`); evidence/checks/AC-07/big-body.txt (SHA-256 `38bbefca7bac5197ee285d08c64b660bb818c103085b5cd63cfbc591c6186f4c`); evidence/checks/AC-07/big-headers.txt (SHA-256 `367c6254811bd2e03e020648722c73f0d5701237f32a858fbe828879fbed0dd2`); evidence/checks/AC-07/driver.sh (SHA-256 `725cfd3db8d806e814a0eb4cecf9ce0144f87099ecb80b36f12e566a8c591b07`); evidence/checks/AC-07/exit-codes.json (SHA-256 `4441f272ce0c453a5595af13ee3e919eeb95b05ffd686d9ef50c09d46b172e56`); evidence/checks/AC-07/host-requests.txt (SHA-256 `519f6f135d585152146b6ca68226cd472a71c56bd59006866ee90853a27bb2a5`); evidence/checks/AC-07/observed.txt (SHA-256 `2ddd828167a829604640201cd5232945e292282bd14099ac76dedf4bbab80139`); evidence/checks/AC-07/run.log (SHA-256 `e6af8ea046af9db8b6d984d2ca960b9db5f67787550eeb07f4e9a8666ae69a8f`); evidence/checks/AC-07/slow-body.txt (SHA-256 `7f673215266d91da854e511a3ee685fec3052f3efc866536f0cdef7eaac7bb19`); evidence/checks/AC-07/slow-headers.txt (SHA-256 `41f7daf8c27a6d46b198474d4b5783f1fe65a23a0dd6fdc1896a055b9e12f4da`); evidence/checks/AC-07/work/b1.txt (SHA-256 `38bbefca7bac5197ee285d08c64b660bb818c103085b5cd63cfbc591c6186f4c`); evidence/checks/AC-07/work/b2.txt (SHA-256 `7f673215266d91da854e511a3ee685fec3052f3efc866536f0cdef7eaac7bb19`); evidence/checks/AC-07/work/cert.pem (SHA-256 `80624b3fbe1508f393eba75b5ad28b7389ef1692cf50e86a0cdb702eaf19cddc`); evidence/checks/AC-07/work/h1.txt (SHA-256 `7a1ef45458f48c66a49b0c0abc0b2b685d59e0f1aff1013c7d50b55cf80d7d5b`); evidence/checks/AC-07/work/h2.txt (SHA-256 `f148e55ad3d5bf8d9e6c82132ca9ea40d9cd8395879970e49dba0279aac3705a`); evidence/checks/AC-07/work/hosts.log (SHA-256 `c1804ff56439fa8770851c56a9d4fbe3133c3ca7b37478d9ebd0f420617f8689`); evidence/checks/AC-07/work/hport.txt (SHA-256 `6d05621ab7cb7b4fb796ca2ffbe1a141e0d4319d3deb6a05322b9de85d69b923`); evidence/checks/AC-07/work/hspec.json (SHA-256 `f0d440e2f275dce1e37abc22590fa9c4b5f4db82ba02ed6fb2c2cde211f45aab`); evidence/checks/AC-07/work/key.pem (SHA-256 `cb9e49d923dc35fab50c1c3b7185c9b88dba8b97d15f00316c2fd507231949ff`).
- AC-08 (scenario): pass. Evidence: evidence/checks/AC-08/01-feed-engine.log (SHA-256 `c6fd01fe8c2362b8f75153b98742f11f1ba64bf8bb43665846c288bc5ea08f75`); evidence/checks/AC-08/driver.sh (SHA-256 `f35fda23cdc62adef80fbb6621f693ba22f7d50b19af77f1c661eb52d45b27f9`); evidence/checks/AC-08/exit-codes.json (SHA-256 `b5eb77bef1b22f08361c33221fe6b4c4ad136cca587a581f36d979be830e4a95`); evidence/checks/AC-08/feed.json.txt (SHA-256 `af69dfe34236356ba5557a4cf6439fd706ddef16492b705ace1d9d5f6215af6c`); evidence/checks/AC-08/observed.txt (SHA-256 `1a46817924b6558cc1cdeabdbc9c6c17be575cb1c8b6963a6cd94aca9e0ce50f`); evidence/checks/AC-08/run.log (SHA-256 `2477c16b80b6f1003c5abcea8bf7d63a34bd62b5a24f6b7251eaed1ac4e51dc2`); evidence/checks/AC-08/work/cert.pem (SHA-256 `2b328e2e80745dabe19da656429518b933cb4a4b8d541ca326065a4634a3af44`); evidence/checks/AC-08/work/feed.json (SHA-256 `d8ffd51e391c81f3fa9078701566f711ced881fd4e329975978e52a0eb278e7a`); evidence/checks/AC-08/work/feeds.yaml (SHA-256 `78c627de31e9d308992d1ef8ffc28fa4479fac4c3246130b7ce9add029ac929f`); evidence/checks/AC-08/work/key.pem (SHA-256 `294edbd2debcb1ab05b9b989afbf4e2e5af8e61d810e19518a7a9e66f32ac021`); evidence/checks/AC-08/work/port.txt (SHA-256 `760b7d823b070c90ce0d66ea598b07da16e0d09b501ec5d590b34c8134447b3e`); evidence/checks/AC-08/work/spec.json (SHA-256 `9bdbbb4675bee82c6e15ce635914542c39173e15bd14147637354703b8a17a09`); evidence/checks/AC-08/work/standin.log (SHA-256 `79a4796e3fe419e02290dce830820862cad5acffc6924b2565919b72d6db1ca5`); evidence/checks/AC-08/work/state/items.json (SHA-256 `34ca223903a09b796df1ec7dda37120275ffdebc9cfb60219198d6d74292f498`).
- AC-09 (scenario): pass. Evidence: evidence/checks/AC-09/01-feed-engine.log (SHA-256 `0b55a5d0bf751ec411ea6171d076916fe5ecabddf02ec1cc390c14bc6e7d7044`); evidence/checks/AC-09/driver.sh (SHA-256 `ee905f7595b6b70de99221444442431043ea9f01aee64a9c4ba8779747473457`); evidence/checks/AC-09/exit-codes.json (SHA-256 `bef8ba2bab7a69a875aee69b24e1e7cc4a997d3953338e945713818b1c150daf`); evidence/checks/AC-09/feed.json.txt (SHA-256 `48c5e908a32a5cd2854d6d650ea8e0fca966aa5555488e72b94618666cad8e92`); evidence/checks/AC-09/observed.txt (SHA-256 `6d4877b91d2f4895032bf426c13ad7623851fdc7a623758b5e73e857455e554a`); evidence/checks/AC-09/run.log (SHA-256 `f4f50ad7d726f6919c67c1b9b64eb451bc3672ca784365f341179e5baeccf20d`); evidence/checks/AC-09/standin-requests.txt (SHA-256 `2945edce4e2b2fb195f8ca8c9216391e3a047f741be3ce3d25242f0285f605fd`); evidence/checks/AC-09/work/cert.pem (SHA-256 `feb4462bb1b807cce9cdb1ea7ce80b9d6e8c78de280b595b92335fa64a49a479`); evidence/checks/AC-09/work/feed.json (SHA-256 `f7990594985b52bc4564b1b9adc37aec01971b4264d359871dbc3496e398864a`); evidence/checks/AC-09/work/feeds.yaml (SHA-256 `85a09424baac9a4383496cd31cc35bb77e7c3fa15af9717d141dcf77dd8abd10`); evidence/checks/AC-09/work/key.pem (SHA-256 `20a493b11d84e7083d515580dae2a614ed6b82c57c8d1090754578625e596fac`); evidence/checks/AC-09/work/port.txt (SHA-256 `aff4e2d83f96f41f56ed57e10e2f1222722f85071942b235bbf76ea4a0604919`); evidence/checks/AC-09/work/spec.json (SHA-256 `00b565275c6b0009f6c10dcf8a3434d5a1cbe1d99db2c91e7a4872212af3ac95`); evidence/checks/AC-09/work/standin.log (SHA-256 `188680fd3428878a4d6329d95f47e6766b64e6ac0af49e4c663be521f285e8c5`); evidence/checks/AC-09/work/state/items.json (SHA-256 `34ca223903a09b796df1ec7dda37120275ffdebc9cfb60219198d6d74292f498`).
- AC-10 (scenario): pass. Evidence: evidence/checks/AC-10/01-curl.log (SHA-256 `be17e57372c4f56e8a06d2f1d7966e3c2a08bb0d5e7fb6f1b6ea4f4785c4077e`); evidence/checks/AC-10/02-curl.log (SHA-256 `1ec2717a01e3e21884669f095ff31d7740f3563f62d2b1020a2d77e3c7ee8b93`); evidence/checks/AC-10/driver.sh (SHA-256 `04b734d0c8a8ea2338727b5775ed540fa9c6aa0acfb67d0a1a0a5abda1dc7aa7`); evidence/checks/AC-10/exit-codes.json (SHA-256 `c7b22067a431fad6e2bdb4fc76a0369759d210af4dab5efa5982605dea796576`); evidence/checks/AC-10/host-requests.txt (SHA-256 `ade4d6beb2c4637c69dab4035c1c0c4b53840647cfbc2a31b28a3756bbc3fc6a`); evidence/checks/AC-10/observed.txt (SHA-256 `0d9ea368976345c880d8a0cd142eea8a5337c25562a32ce89feee4a6a10a247c`); evidence/checks/AC-10/redirect-headers.txt (SHA-256 `e7eaadf2324bca70447de76e306d63e2c8f779d3c9913c936a96c9580dd51a3f`); evidence/checks/AC-10/run.log (SHA-256 `7c9b821ca147f72d76cec3d63499d1d86a5bade273dd789ff341cc12a3d9cf01`); evidence/checks/AC-10/unreachable-headers.txt (SHA-256 `7720869e6e6ae6cf072dad133de4337c2a63336a608d9103edd9b2acc4911bbf`); evidence/checks/AC-10/work/b1.txt (SHA-256 `7c551671fddca69054bcdf0648fb14279c6a29b8c5cb0c5dc7f1beb3b4681fe0`); evidence/checks/AC-10/work/b2.txt (SHA-256 `c3de9738c33d9c485e863a692d4f4de14e9fa83df06ec0930c3034f8c1ff55cf`); evidence/checks/AC-10/work/cert.pem (SHA-256 `b0474d68b8d8d3031103aca4a86c26ea55d4d0bb4c00a0ca51a5c398883f0288`); evidence/checks/AC-10/work/h1.txt (SHA-256 `424287f9974adaf0e5ae8b39d4fa1141f195e3491cff25fa777de3b99f8778d9`); evidence/checks/AC-10/work/h2.txt (SHA-256 `db350c2f6be5edeea4a881e76f64065b891e5cd34f94e3f44af1f2855271f70a`); evidence/checks/AC-10/work/hosts.log (SHA-256 `d76344074e476e455e68bf2d061d399e3ed9cde916825d33283bf1f551ab88f2`); evidence/checks/AC-10/work/hport.txt (SHA-256 `6d05621ab7cb7b4fb796ca2ffbe1a141e0d4319d3deb6a05322b9de85d69b923`); evidence/checks/AC-10/work/hspec.json (SHA-256 `d9e21df9dd74b022b01636c0d37ec91a13e50a51b4eeb896d564e529cb3a1ece`); evidence/checks/AC-10/work/key.pem (SHA-256 `7eeb314e18f43aa3e3f757d96ad6c270a3b09b9c55701d06daced1130f9044b2`); evidence/checks/AC-10/work/rport.txt (SHA-256 `167b5ef045185ef99d57485cd0a762781472be49b83547b9e96ee1fc1ea70186`).
- AC-11 (scenario): pass. Evidence: evidence/checks/AC-11/01-feed-engine.log (SHA-256 `5b0f55dc7166008f13a134f1660511841d67f6bbaac4bc854b14bdc0adc011f1`); evidence/checks/AC-11/driver.sh (SHA-256 `12b952cae7301887f1737584eb7d52c19f3b4d1daf792de718ed43790b7e56c3`); evidence/checks/AC-11/exit-codes.json (SHA-256 `1c3d611a8c1a75c343bb2e3424f21bd1c02901d7d075324eafa46120dc043a58`); evidence/checks/AC-11/feed.json.txt (SHA-256 `519253869a292f7a57976cb96722f5980d7c3eca0568acc9c1f06f3750476cbc`); evidence/checks/AC-11/observed.txt (SHA-256 `dcafd536f229dd3458a9ffcab62996feacf6e4c5efc97b2ffb7507590745a1da`); evidence/checks/AC-11/run.log (SHA-256 `a5ebefd983b0197031c8282830d0ffe77dae2af7dd7eb5572e995dd0aeb5aae3`); evidence/checks/AC-11/standin-requests.txt (SHA-256 `77931db66e406420539b74a4c5aad4f5d805f00d2a02eb71ff3ecc0ebb430304`); evidence/checks/AC-11/work/cert.pem (SHA-256 `4ecfff2e4800646291e863e65a7d6e39b2431f542d4d58caa8ea1060d04517b4`); evidence/checks/AC-11/work/feed.json (SHA-256 `404c73c9717a463c8efff1f19d9c5f455f06da263468b362f45825681c9b0f7f`); evidence/checks/AC-11/work/feeds.yaml (SHA-256 `c3667c28d0e057195f9c9718678addabc46bc24ebfc6d86e31d97daa4499fd89`); evidence/checks/AC-11/work/key.pem (SHA-256 `3cb27cd52301b39da0b12bdeb3261ffb6004a94e9f684730dcb368c5892ac274`); evidence/checks/AC-11/work/port.txt (SHA-256 `f86e4af40842494647b24a99cfaca8033b91937989d2b3f56b4327fe92d54bae`); evidence/checks/AC-11/work/spec.json (SHA-256 `a1e06ed6e4b44a2b2c3ad11c9ef010ce32f35143362fa2f1dc9235a521d48e19`); evidence/checks/AC-11/work/standin.log (SHA-256 `17c4c0b05a79ad2fe538e9ec06dbfaddc5663fa9b1652b2bb5aa3e2299bb0f39`); evidence/checks/AC-11/work/state/items.json (SHA-256 `34ca223903a09b796df1ec7dda37120275ffdebc9cfb60219198d6d74292f498`).
- AC-12 (scenario): pass. Evidence: evidence/checks/AC-12/01-feed-engine.log (SHA-256 `d1bcff92cb53c1114961092b28af018dbf37d23a0f392efe45f5dd1432fada1b`); evidence/checks/AC-12/driver.sh (SHA-256 `068391295884177b3d92ae4e118d4108ae7002065fd1b698263c6ca3528d840c`); evidence/checks/AC-12/exit-codes.json (SHA-256 `5f0dea4152d3d522cd4ec62784dbe9f81981b829b14651e198d38792b6c89648`); evidence/checks/AC-12/feed.json.txt (SHA-256 `1c901ee0b0c04624cfabeb8005ee955aab45b1778f109f777d93f44b3c656f7d`); evidence/checks/AC-12/observed.txt (SHA-256 `a4741a9b541429ffd73e680ee249c13a48a05b084bf74f835e58dfac952dfa33`); evidence/checks/AC-12/run.log (SHA-256 `bf492ad2cc70ef5e6332c93db63d408477e201ecf51d719129ff4051a457faa8`); evidence/checks/AC-12/standin-requests.txt (SHA-256 `ad534d0958ec15e4a4204fc8cffc1622d712d7979d42e812e45fa89ac4f30f79`); evidence/checks/AC-12/work/cert.pem (SHA-256 `48a8156c21c192a4c23ef6634a56f33f70221312462080d36bcf841d777caac9`); evidence/checks/AC-12/work/feed.json (SHA-256 `92f0fdf7f791d0adde64cb4fe825de3afde7a289bbbaa4e8752caa1ceb99d69e`); evidence/checks/AC-12/work/feeds.yaml (SHA-256 `9f5cdbfc1e8e8e3345629288392795fbc7d57142d6636d9f7a8d8877a073a007`); evidence/checks/AC-12/work/key.pem (SHA-256 `f6ee421748e19b2035890466179d753c30855fbd68bf6d7cdcb576baae5dada4`); evidence/checks/AC-12/work/port.txt (SHA-256 `9321aa7adce3f4248e4d9293391776d45ced17d047ef3fcc625b605d99761044`); evidence/checks/AC-12/work/spec.json (SHA-256 `3b1f223a30e2a38d619cdfaabb99b0197ef6e180d4e15ac1cd9e52791b093805`); evidence/checks/AC-12/work/standin.log (SHA-256 `da4afa8abe5f217970317e482cd0c995cd64d58dbec7445e11ad9c6c0cc143c7`); evidence/checks/AC-12/work/state/items.json (SHA-256 `34ca223903a09b796df1ec7dda37120275ffdebc9cfb60219198d6d74292f498`).
- AC-13 (scenario): pass. Evidence: evidence/checks/AC-13/01-feed-engine.log (SHA-256 `ba91d08b3f8e7de943b8672c2a90344efb6d5efc9bb93fd56ed981bd5ebe9076`); evidence/checks/AC-13/driver.sh (SHA-256 `acba6aa833fc4815eb3615e595c335575fdd1709571fec3a7182889496fa6d54`); evidence/checks/AC-13/exit-codes.json (SHA-256 `d091363a28d5d9093614ae8252b6c1608fcc9be42673f55269519b124f07b04f`); evidence/checks/AC-13/feed.json.txt (SHA-256 `1bcce7e248a10b7ff35dbf930205fbd6792aef1addc7358923a0906e79ebc1c2`); evidence/checks/AC-13/observed.txt (SHA-256 `65d0755ce8a2af25d2e0ea8e5f484a80ce770a937d0295facaac930548d05f2e`); evidence/checks/AC-13/run.log (SHA-256 `b7f87946388a7e670a297c63c0d33b4d3f22e6b4ff988fe33644ee7b707dda4a`); evidence/checks/AC-13/work/cert.pem (SHA-256 `87ac7ac95919474e5e20aba1ac567c17fe899455a6126a5d9ac82e295c93b472`); evidence/checks/AC-13/work/feed.json (SHA-256 `1909246b024ec4f457d383da1f583c8f9a501c1ed156112bb02824e2be447807`); evidence/checks/AC-13/work/feeds.yaml (SHA-256 `2427f8feb4b096ebf6dc52356e56d0209b5f032d002248b3c0650258bca0e9c8`); evidence/checks/AC-13/work/key.pem (SHA-256 `de09a5399479fa26c607689ffba552592efd5185add5ce5471e2d559aba4434e`); evidence/checks/AC-13/work/port.txt (SHA-256 `519b920baf1bfc104d8a948f0e1c2838a20f5487450c4d647c9e04f09c65053e`); evidence/checks/AC-13/work/spec.json (SHA-256 `3231cd1a21eaade8e622c2f57e69e8ed99544776a00699c87a913681fef869e4`); evidence/checks/AC-13/work/standin.log (SHA-256 `806bc6093b5bbfcb17cc51dcad68b41956686d6666cccc3a5bbd76b309c01416`); evidence/checks/AC-13/work/state/items.json (SHA-256 `262eabbd9473491e19ad15b1ab5c56ac51305aa2cfc24999a4806c1e1ac44339`).
- AC-14 (scenario): pass. Evidence: evidence/checks/AC-14/01-feed-engine.log (SHA-256 `0de047105faa2734bb2d32e3e97b16728212cb50f35958804c72c415a8a01ce3`); evidence/checks/AC-14/driver.sh (SHA-256 `39a03044ec5ac580fc1db0d75b9f3be910348e4590476029a33b5efcc7c42ff0`); evidence/checks/AC-14/exit-codes.json (SHA-256 `ae1066c63e0a9802e857c36d4752301585ae5a7394f5091403ae2e8d4ea35c8a`); evidence/checks/AC-14/feed.json.txt (SHA-256 `c7bf09efdc0afc71fb3aa1cc09d43d6176f01e96b4974931bc1d9310c389f079`); evidence/checks/AC-14/observed.txt (SHA-256 `e529ca113380953be88edb2c0c255a2e6ba9fc38fe964c95f38cfa15028849b4`); evidence/checks/AC-14/run.log (SHA-256 `f323b565ea71a7cf2ced6f342e5d410bb8cb3d657c7ae6758fc7caf36d5c432f`); evidence/checks/AC-14/standin-requests.txt (SHA-256 `dda0fa0c89a6a3d72a12b73aebc0b71d217f53fb4ccc4d929cd119b51792ab0e`); evidence/checks/AC-14/work/cert.pem (SHA-256 `dab01adf1206ea1f986d1ce64713a8e150d2eb7facf9046c403f7eb8f072a233`); evidence/checks/AC-14/work/feed.json (SHA-256 `f57cc1dfb2b5f1b2c6af6d29cd715b16cbeea80f097092608a686dd1422f8989`); evidence/checks/AC-14/work/feeds.yaml (SHA-256 `356feb0ce5770815fe978843eb61dce859e756efc4bd9467d25119e0b4fda11e`); evidence/checks/AC-14/work/key.pem (SHA-256 `a1ef76d1b110174b3bfe24765b0c9af30d07fa64d32fcef4dd62f5ac15d12f14`); evidence/checks/AC-14/work/port.txt (SHA-256 `2de1d6d98dfcd4fbacab8c1844e79ee21fab37e5f12c0533b0bcde44b72208ca`); evidence/checks/AC-14/work/spec.json (SHA-256 `5587a4f9ae20ebb357438a2456692e388ab8d7fffb0344dce2171ef5f314beae`); evidence/checks/AC-14/work/standin.log (SHA-256 `4d7a9490de7dcacf7bc8c3bb1e766871670da40b361f61e32110565b61a2bf9b`); evidence/checks/AC-14/work/state/items.json (SHA-256 `59e8aa2feab3bb6504eaba4b1398e96483107d3478c3281fa18a77a6e6f4b044`).
- AC-15 (scenario): pass. Evidence: evidence/checks/AC-15/01-feed-engine.log (SHA-256 `9897b543c9333129e483c563ef148df4806f4ef989e6ba8215cf9648db0c5bf7`); evidence/checks/AC-15/check-links-output.txt (SHA-256 `b61a341105094a3f5d46bac183c6b33f0e7becd0f7030da238d3f160eacc0d4a`); evidence/checks/AC-15/driver.sh (SHA-256 `4719f158774cbc13060249423d534b4274d2197dc8c9c24a0f2005f9e87707e3`); evidence/checks/AC-15/exit-codes.json (SHA-256 `ba559774d184220802daab0ec3151b5bad097f831e9116dc4016086dcf5ac8e3`); evidence/checks/AC-15/observed.txt (SHA-256 `6ecbfb6b41722a077d55ef50a2399f80a21595192b9d16634088438a77e76a3c`); evidence/checks/AC-15/run.log (SHA-256 `b3713d8d462f1f58a82ca3d6b67c44f096dae1bd44717b5915a6d689ea93b080`); evidence/checks/AC-15/standin-requests.txt (SHA-256 `6d4ac9c423efb804cc1f9eff4fe3c59fe0b621c4d1b6f486c176dab385561f23`); evidence/checks/AC-15/work/cert.pem (SHA-256 `ae4cbde64915d4b692c4c396078bf62bb276566573cf59e74a17ed601fd7b15e`); evidence/checks/AC-15/work/feeds.yaml (SHA-256 `580fd31522595b7206b60f0ec4e1ae0efe55344387fec86febeddc57c4bcb1c2`); evidence/checks/AC-15/work/key.pem (SHA-256 `e9d2f1aa341f2fa6bdea270567d244258ff7037229d9d654faf24dca07e3b293`); evidence/checks/AC-15/work/port.txt (SHA-256 `591f819327556f2989c8ba53a7604e604a63a14df1db6a80ca973b7cde258b09`); evidence/checks/AC-15/work/spec.json (SHA-256 `9d7a184c517ee0b189a42e892c2bf782b51aaea4bbf339bc700313c08fcfcf3e`); evidence/checks/AC-15/work/standin.log (SHA-256 `4fcbaca6b533170940641b770e0d3e0227dbc124fea5deabefaaa304e1b2a391`).
- AC-16 (scenario): pass. Evidence: evidence/checks/AC-16/01-sh.log (SHA-256 `f42bd4c2a424a1dfd7d9f8407de081c07eff37dfd13aa5ce1f3368cbb216cdae`); evidence/checks/AC-16/driver.sh (SHA-256 `3a5f407d8b5fd38cb478168014a652e36fc36b14ec66db5a8b1b466c835f47ac`); evidence/checks/AC-16/exit-codes.json (SHA-256 `42f07b5fa2350b1402c00de4582da6a22582eac82f06e44ee28aeb70a7ab9fee`); evidence/checks/AC-16/observed.txt (SHA-256 `89d2c271897eb2fd624865e797275b7cc1fe3202904988160e331133eeded185`); evidence/checks/AC-16/output.txt (SHA-256 `258ebf6dd1b0fe1f4db8c70162d276e2979371f04be7788aacb2b6e82a32a99d`); evidence/checks/AC-16/run.log (SHA-256 `32fda484cf5d31c8cfd98b6b0132db4cf19b12c3b6d04ba44aeb89ab5294f3da`); evidence/checks/AC-16/work/feeds.yaml (SHA-256 `c1505c3e917180e2f6295421661e69223d826944a0001acb8ba272dcb8c9fcf4`); evidence/checks/AC-16/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`).
- AC-17 (scenario): pass. Evidence: evidence/checks/AC-17/01-sh.log (SHA-256 `64ceea2ceeb71bb6ae379c887089a1208b8f61fe0a13febca548eb42565a4924`); evidence/checks/AC-17/driver.sh (SHA-256 `65ff33bbc1dd80f13fd45d13e500131fc5fb8a2554b733e6dd1cb09e4717aafe`); evidence/checks/AC-17/exit-codes.json (SHA-256 `d359af08434c0404d14dc2bbdd9befe5a40574149b0284b0c07ec084eb6dd4f2`); evidence/checks/AC-17/observed.txt (SHA-256 `dc764593c64cc8b18b211985c58a2cd89b2cc8f0b5c452f8fc6c34a64df05372`); evidence/checks/AC-17/output.txt (SHA-256 `7039859d520e70302362b74118023cd68aa5fb98aa6bb2d9dcd191963df09afe`); evidence/checks/AC-17/run.log (SHA-256 `5dbc26e48ae1e4ecc58a9b6ffaa2dc46226367ac3f6f9bb3a2a60cf8425996bb`); evidence/checks/AC-17/work/feeds.yaml (SHA-256 `4343d946e92f04cef43c6053be1580b99d98a63e9eec7f59d99f836005324144`); evidence/checks/AC-17/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`).
- AC-18 (scenario): pass. Evidence: evidence/checks/AC-18/01-sh.log (SHA-256 `f6c1cefa665a124d96088dcc19e1c82c985885f670eaba454c9b71ed61313c45`); evidence/checks/AC-18/02-sh.log (SHA-256 `96b945a7e2b5d86b806fb99d4ec95ef6c5ae2ac33242dc7352d6773d8225c268`); evidence/checks/AC-18/03-sh.log (SHA-256 `5acd816537dbe8bc913593f20a06aa78b56185fc0b984c6ba7e16945edfdb23e`); evidence/checks/AC-18/04-sh.log (SHA-256 `96b945a7e2b5d86b806fb99d4ec95ef6c5ae2ac33242dc7352d6773d8225c268`); evidence/checks/AC-18/05-sh.log (SHA-256 `96b945a7e2b5d86b806fb99d4ec95ef6c5ae2ac33242dc7352d6773d8225c268`); evidence/checks/AC-18/driver.sh (SHA-256 `c5af76fbe6887b1dcb98633826a96368159064bf166e2bc2165d37c2b33e7af0`); evidence/checks/AC-18/exit-codes.json (SHA-256 `7928acbbeceba1cbe182d6463b7e9433cc6a1106238b3c1a8a9fbeabac8c87d7`); evidence/checks/AC-18/observed.txt (SHA-256 `ed242798e2ff0ff408b8b823aa4a432b0b977c115aec87ac8f107ea5b135f2be`); evidence/checks/AC-18/output-1.txt (SHA-256 `7f71194f9c680c004627606604c311f3c7db96a03ba95f18d674a75a6484fcb8`); evidence/checks/AC-18/output-2.txt (SHA-256 `7f71194f9c680c004627606604c311f3c7db96a03ba95f18d674a75a6484fcb8`); evidence/checks/AC-18/output-3.txt (SHA-256 `7f71194f9c680c004627606604c311f3c7db96a03ba95f18d674a75a6484fcb8`); evidence/checks/AC-18/output-4.txt (SHA-256 `7f71194f9c680c004627606604c311f3c7db96a03ba95f18d674a75a6484fcb8`); evidence/checks/AC-18/output-5.txt (SHA-256 `7f71194f9c680c004627606604c311f3c7db96a03ba95f18d674a75a6484fcb8`); evidence/checks/AC-18/run.log (SHA-256 `ff940ca664cac1d0c83af24ebe0cda0dfee23e74fa309b68113e9275816cfaf7`); evidence/checks/AC-18/work/feeds.yaml (SHA-256 `7cc558f53e5d837c5346ae2a47763a6dce206cd9d9230bcb955c82461f7a8b16`); evidence/checks/AC-18/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`).
- AC-19 (scenario): pass. Evidence: evidence/checks/AC-19/01-sh.log (SHA-256 `9ae03e8207724547df1bbbf0bb695ae924d2a620982edbe05711c83c3f0c268d`); evidence/checks/AC-19/driver.sh (SHA-256 `d4363a7d69037c36dd6f8187eeeddf6ef6a58f5feb87a27fdb9d76e79b9867db`); evidence/checks/AC-19/exit-codes.json (SHA-256 `1f78b6474ddff7c49be2a2c24acdf03a137479430e9777f411e77dd6b89be182`); evidence/checks/AC-19/observed.txt (SHA-256 `5b5b95ab7105a32f98f12d0544fe92c15211506a906b6ca499e7c819761ec5c2`); evidence/checks/AC-19/output.txt (SHA-256 `15010ac823cb72ff4e858291a3c56af8e0ef73494dd9e9faa4825038197f7af7`); evidence/checks/AC-19/run.log (SHA-256 `07313900c97e7292ec66250db6cf30a6c517d81561fe7190f3fa80e5d44eccca`); evidence/checks/AC-19/work/feeds.yaml (SHA-256 `3c13ef327a21eee729652b24d040bed2d214850da2aa57da9522c489648bf9a4`); evidence/checks/AC-19/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`).
- AC-20 (scenario): pass. Evidence: evidence/checks/AC-20/01-feed-engine.log (SHA-256 `b606f25ab3e6485e14eeabcd7de3ffd8eb5ffab3652786c1980a4a697d285467`); evidence/checks/AC-20/02-feed-engine.log (SHA-256 `8fa97ac3c1afe961e86725477cba218ac9b3d340a9eefa012adff7c13a2c2616`); evidence/checks/AC-20/driver.sh (SHA-256 `d8bcd15dfed769c7120f75366a5008fc409852183babc996811fc166622254e5`); evidence/checks/AC-20/exit-codes.json (SHA-256 `07f12b72cd7f29b52877dd3f10bc1c5b8fde92da6ca62dca4f40bcdd0af1539d`); evidence/checks/AC-20/feed.json.txt (SHA-256 `be4a82c07e327d916d028a79b275ac2c7b3255ff4a3a95d7d49450c24e939b7c`); evidence/checks/AC-20/observed.txt (SHA-256 `8a123a9b6c9d76f74cd3fee76f1411d4561d7f9fbd6114247ce8fa07223de38d`); evidence/checks/AC-20/run.log (SHA-256 `077d55cffb84f9505f5de09c846eac960ffddbd6a7608ed96c9d86aacd6bd8d9`); evidence/checks/AC-20/work/cert.pem (SHA-256 `56344feb1ab55384e026d2c853f9a33a145c7e9a081583d8a081afb4d7ef6374`); evidence/checks/AC-20/work/feed.json (SHA-256 `cc1bbb735793496bb3bb3dc69fb9927f69a32afb141c664303bb1931e8341ec5`); evidence/checks/AC-20/work/feeds.yaml (SHA-256 `e841cbdaaa55e1ba4270afa35c4ad45e032735285777a3078485615098d5068c`); evidence/checks/AC-20/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/checks/AC-20/work/key.pem (SHA-256 `ce7196e7488d05ce6bdf54797af2ab9f0deed9dfe2bb24100394b9d168a55376`); evidence/checks/AC-20/work/port.txt (SHA-256 `d06604bf85d6531701c6ecdf3ffeef9a80f38902986db2bf6316d8effeb9cff3`); evidence/checks/AC-20/work/spec.json (SHA-256 `d082e77eab3437361b95264db90ce1d9f333d3d90f3c39c469303758a815f0fc`); evidence/checks/AC-20/work/standin.log (SHA-256 `2ee5f08c714267ddfcc21cd0b4bc23bd8864fad7bc3228441467042e0ad4a1e2`); evidence/checks/AC-20/work/state/items.json (SHA-256 `0507914ec3906a5c37c0d0241c832c4673e07bd541fc7e2e41b564882b1658b0`).
- AC-21 (scenario): pass. Evidence: evidence/checks/AC-21/01-sh.log (SHA-256 `b45e76a367b05fa61dcd3d79b2752ca0b3d87803a6b217d6b5be13dbd29489c2`); evidence/checks/AC-21/driver.sh (SHA-256 `73b799640c21f475149573fd059879e9fcd5122eb5f24d1854f2fdcd1173cb6e`); evidence/checks/AC-21/exit-codes.json (SHA-256 `91b807ca2d898874ef06c8d8fe6f95f5e77a78901a4cbf050ddf2ebc8b0ff87f`); evidence/checks/AC-21/observed.txt (SHA-256 `c134ca546286f6d6098d4a03ceed8cdfb6f2794786ef77d5128c60677765f966`); evidence/checks/AC-21/output.txt (SHA-256 `f99f77cd9d6d9f47b0582b964323fdd22e7963544245b6c5968a0a98a383a8a9`); evidence/checks/AC-21/run.log (SHA-256 `07285c8014497753fe039dc4f99f9c710146b1d99a5d688252539675e3e9bdd8`); evidence/checks/AC-21/work/proj/feeds.yaml (SHA-256 `5bdb597b7331064231f60b770fa71f22088841ac263e3b94cebc4dd0a50cec9b`); evidence/checks/AC-21/work/proj/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/checks/AC-21/work/proj/web/src/relay/relay-feeds.json (SHA-256 `0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82`).
- AC-22 (scenario): pass. Evidence: evidence/checks/AC-22/01-sh.log (SHA-256 `0e89c9882944d239955c8c98d06d01a3f81fc23519d68f7ea8cc7f6f2e2f2f8f`); evidence/checks/AC-22/driver.sh (SHA-256 `50b41c81f88567ecf3900833500ac363b52b327a967d0643e64d0218db986855`); evidence/checks/AC-22/exit-codes.json (SHA-256 `dc1ee40d6a61fd067d470e7cc4eed20c147ac60696b9b62cb96b294e070df3dd`); evidence/checks/AC-22/observed.txt (SHA-256 `9c66fd937980f25e1790e8ce3f658e3f1a0648a23e21b9cece61764f7926db2b`); evidence/checks/AC-22/output.txt (SHA-256 `fbd59a6209408f32499bd2f126c914c6091d8b9c4339e8fd6396d4dfc0122eee`); evidence/checks/AC-22/run.log (SHA-256 `4c70169116322afd66d5d4411966cec8d3db7b266458eff33bd3426029e31a7a`); evidence/checks/AC-22/work/proj/feeds.yaml (SHA-256 `2dcddb2030487594cb65550f80d95e9fa8fe59ae80f2a3189f267eba37155ea0`); evidence/checks/AC-22/work/proj/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/checks/AC-22/work/proj/web/src/relay/relay-feeds.json (SHA-256 `007db3a7d7041a2c8f72f9181d167cad28029c1a990f6f98627a421221526f72`).
- AC-23 (scenario): pass. Evidence: evidence/checks/AC-23/01-sh.log (SHA-256 `64e27bf63a3363bec4646ae64bda6e4cca991aea0d75c72fa4dda4bede1a8f20`); evidence/checks/AC-23/driver.sh (SHA-256 `c16a605e48fe5b57b9d19abde4a8f38244f5840043142fc0784952f62232b910`); evidence/checks/AC-23/exit-codes.json (SHA-256 `8c09fff1f6c55572f4c39b20f80f353e8f56aa30a413c8e8984b0cfa3b7eed16`); evidence/checks/AC-23/facts.txt (SHA-256 `169f78e9f2be22d71d1dce1cdc89eb7865540a61affbffc1065e514fc91c97ed`); evidence/checks/AC-23/observed.txt (SHA-256 `e8994958afca9e94b9b84e732f74c1aa07df4b9aafff816e88147f28138d9a62`); evidence/checks/AC-23/output.txt (SHA-256 `6e39a5e2ad66c69f342c31f1fb270f9dedb2baf2194e6166527089233c7fca4f`); evidence/checks/AC-23/run.log (SHA-256 `28707f966aacf7b88b35750eef117d003928447ef5bd6cf102c1ec4cf0157817`).
- AC-24 (scenario): pass. Evidence: evidence/checks/AC-24/01-bash.log (SHA-256 `7e49e847f0ee49811f5bac67390cf4a3e15c85087c4376ec4815d4ff47a07cd3`); evidence/checks/AC-24/02-bash.log (SHA-256 `3f1b3d19aee2dc422f8c7165617fae03ec15cca34a1a26601a025534d44c2ff3`); evidence/checks/AC-24/deployment-files.txt (SHA-256 `a13c59afdd93992920762368004f132d1e6d6811d300b5986671ea5ed3b1c302`); evidence/checks/AC-24/driver.sh (SHA-256 `129ffca9b6e536ad9f6332d9cb87adbc0582a426597e2bdf61935be6f052ee8b`); evidence/checks/AC-24/exit-codes.json (SHA-256 `37bb025a46f3c3f8027183da80a22bb06704d3e4bfcd699b95c106ecc15d9603`); evidence/checks/AC-24/observed.txt (SHA-256 `2872b8f3ecc705c7440f074a02e670b940c813cc9026830121ab5f483f571b2f`); evidence/checks/AC-24/run.log (SHA-256 `8988f357e65b44bcc61d2520c920685d7c8821d1eb0208994cfd200afe88e111`); evidence/checks/AC-24/vc-config.json.txt (SHA-256 `6f70e7a9ae0d6d3d748f18beceb6c2e5e54a3cfde6d932b9629ff88741e30856`); evidence/checks/AC-24/work/out/.vercel/output/config.json (SHA-256 `02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84`); evidence/checks/AC-24/work/out/.vercel/output/functions/api/relay.func/index.js (SHA-256 `5408269a92257dfae80341356e3087f2e41af45bf4f9ebf17f87741412badcee`); evidence/checks/AC-24/work/out/.vercel/output/static/index.html (SHA-256 `079b76d4733cd2a3a9e24bdc954b435e08c7a74b1169d1c139700e36414ab22c`); evidence/checks/AC-24/work/site/index.html (SHA-256 `079b76d4733cd2a3a9e24bdc954b435e08c7a74b1169d1c139700e36414ab22c`).
- R1 (matrix rule): pass. Evidence: evidence/checks/R1/tests.log (SHA-256 `db2ec94e0a0a6169659d36e258e6d72361e8aaabc8624537606da0d54677413d`).
- R2 (matrix rule): pass. Evidence: evidence/checks/R2/tests.log (SHA-256 `4b8322b25ef1f705e2b71f5b4b2f708d9788b37b69decd2d5211936a6fd22519`).
- R3 (matrix rule): pass. Evidence: evidence/checks/R3/tests.log (SHA-256 `5c80244fa2f0d93816971e4640fe97340bfab59be8a76d0f940dae033acbd400`).
- R4 (matrix rule): pass. Evidence: evidence/checks/R4/tests.log (SHA-256 `7f73fb7392b8dc9b9390a353db3e0645ad187edd5b8e12f7572900bfeea7242b`).
- R5 (matrix rule): pass. Evidence: evidence/checks/R5/tests.log (SHA-256 `d3ca2c61d1b3c181ee8e6d6e5e458067d9c8ba188a3ecac9e131f300528d98c6`).
- R6 (matrix rule): pass. Evidence: evidence/checks/R6/tests.log (SHA-256 `bbbacbef577bca69b7a57b4d2879c3580fbc45fe2df22d4eceb16a026263f065`).
- R7 (matrix rule): pass. Evidence: evidence/checks/R7/tests.log (SHA-256 `102291a998ebdecc25668d33e60d049a89405365d8c38eaf51c31a8a29cd6930`).
- R8 (matrix rule): pass. Evidence: evidence/checks/R8/tests.log (SHA-256 `560ce0f905b6feb221aebf6b123b69098c14d49c8970dacf9015b187cbb060fb`).
- R9 (matrix rule): pass. Evidence: evidence/checks/R9/tests.log (SHA-256 `733d44330e378789bda1855b2a8ed5509569096ee616dc1e5bf3ee58da3cfbcd`).
- R10 (matrix rule): pass. Evidence: evidence/checks/R10/tests.log (SHA-256 `939287ba4fb30676e7ddc8691997866a9bd72eba5b9cab6f2dd59659ff6e3cc7`).
- R11 (matrix rule): pass. Evidence: evidence/checks/R11/tests.log (SHA-256 `f23e1fe4233346ff942f211799364b7bec4b36263ee955963c3998f366cd42ae`).
- R12 (matrix rule): pass. Evidence: evidence/checks/R12/tests.log (SHA-256 `7c1820149d379b1b59f7be820253dba0c3d998a02147bcc807e352c6a804635f`).
- R13 (matrix rule): pass. Evidence: evidence/checks/R13/tests.log (SHA-256 `8b8bbdd788d47fb603b1ee96fd3a911a9cd4b04eda9057da93cc33f0dec93f73`).

Other evidence files from this run:

- evidence/common.sh (SHA-256 `a81056a46b9d27bfe8bf01f61084f8fe369451850f2cead63676bbe3fe301963`)
- evidence/contract-check.log (SHA-256 `4b71ea1239cf9d1b0af11e41d4271c9b33125dc667e1a9bc170d506964b8de89`)
- evidence/hoststub.py (SHA-256 `d8bbd0c5580d77d60926c413572469c92255e67a79824f42873e2f54d92eba60`)
- evidence/mkcfgline.py (SHA-256 `bcbfc88b1f1275677280bc2f0a1a4cd6dd20d2c6a8a3d15a3d24b1dd26f20f2e`)
- evidence/relayrun.cjs (SHA-256 `cb130fd171781bfb63dfae53bc51f1b124b8e56df01b48de31c361f73ea19c97`)
- evidence/standin.py (SHA-256 `985f7190093667bc1fc7e30b1bc9aef7f29887158f2c4eb1900c33a2bbaa2338`)
- evidence/test-suite.log (SHA-256 `c80ed7dce149bfaf8347adc51ad443bfd0af3e419956f8828e58e571eb2c515a`)
- evidence/tests-run.log (SHA-256 `c80ed7dce149bfaf8347adc51ad443bfd0af3e419956f8828e58e571eb2c515a`)

## Review

### Round 2: REJECTED

Risk tier High; 2 approvals, 3 needed; reviewed commit `f9ef0b5a2e0f68df9809d27202f426241759c8bf`; decided 2026-12-12T20:42:01+00:00.

Votes:

- architecture: REJECT
- product: APPROVE
- security: APPROVE

Findings:

- architecture, blocker: **Relay contract says failure answers are empty; the relay sends text** contracts/relay/feed-relay.openapi.yaml defines the RelayFailed (502: too-large, unreachable, failed) and TooSlow (504) responses with content text/plain, schema { type: string, maxLength: 0 } (lines 158 and 169), so those bodies are empty. web/src/relay/relay.ts failure() (FAILURES, lines 29-34) sends non-empty bodies in all four: "The feed is too large.", "The feed host was too slow.", "The feed host could not be reached." and "The feed could not be read.". No test asserts an empty body; the tests only check that the body has no feed text. A related gap: the GET operation gives explicit "40… (cut) Cites: REVIEW.md Architecture: contract files match what the code implements. File: contracts/relay/feed-relay.openapi.yaml:158.
- architecture, note, important: **Publish keeps relay copies and vercel.json that a prebuilt deploy never uses** After the round-1 fix, the function Vercel serves is built only by bundle-relay, from the checkout's .github/vercel/relay-handler.cjs. Even so, 'prepare' (.github/scripts/vercel-publish.sh lines 38-45) still copies api/relay.ts, web/src/relay/relay.ts, relay-feeds.json and vercel.json into OUT_DIR beside .vercel/. Its own comment says these copies are not what Vercel serves, and 'vercel deploy --prebuilt' sends only .vercel/output, so nothing reads them. vercel.json's functions entry for api/relay.ts repeats the maxDuration that .vc-config.json already sets, and I expect a prebuilt deploy ign… (cut) File: .github/scripts/vercel-publish.sh:38.
- architecture, note, important: **The relay's production entry is not tested, linted or type-checked** .github/vercel/relay-handler.cjs is the code Vercel runs for /api/relay. It turns the Node req into a Web Request, calls relay.fetch, and copies the status, headers and body back. It is plain CommonJS outside web/, so the strict TypeScript of ADR-0001 and the ESLint/Prettier of ADR-0006 (make lint runs only in web/) do not cover it. No test runs it: &lt;redacted>.py uses a stand-in npx that only writes a file, and the AC-24 verify driver bundled it with real esbuild but sent it no request. The Vitest tests call relay() directly. A short test that loads the handler, or the bundle, and sends a fak… (cut) File: .github/vercel/relay-handler.cjs:17.
- architecture, note, important: **ECONNRESET counts as 'unreachable', beyond the plan's list** The plan's Engineering decisions name six error codes that mean 'unreachable': ECONNREFUSED, ENOTFOUND, EAI_AGAIN, EHOSTUNREACH, ENETUNREACH and UND_ERR_CONNECT_TIMEOUT. web/src/relay/relay.ts CONNECT_CODES (line 25) adds ECONNRESET. A reset can come after the connection is made, including while passBack reads the body, and the engine would then list the source with "Could not connect to the source" (FR-09) instead of the FR-10 'failed' reason. No test covers ECONNRESET. Either drop it, or record it as a plan decision and add a test that sets out the intended reason. File: web/src/relay/relay.ts:25.
- architecture, note, nit: **A forbidden method makes the handler throw instead of refusing** relay-handler.cjs builds 'new Request(url, { method: req.method })', which throws a TypeError for CONNECT, TRACE or TRACK. The function then fails with a platform error instead of the relay's 403 not-allowed answer (FR-05). The platform may never forward these methods. Wrapping the Request construction, and answering relay's refusal when it throws, would make every method end in the relay's own answer. File: .github/vercel/relay-handler.cjs:18.
- product, note, important: **Vercel's response-size limit is below the 5,000,000 bytes the relay passes back** FR-03, FR-04 and INV-03 assume the relay can pass back any feed of up to 5,000,000 bytes, so a relayed feed is judged exactly like a direct read. As I understand Vercel's documented platform limits, a Vercel Function's response body is capped at about 4.5 MB, and I could not confirm this here. If that is right, a feed between about 4.5 MB and 5 MB is accepted by relay.ts (MAX_FEED_BYTES) but dropped by the platform. The engine would then list it as "The source answered with HTTP status 500" (or whichever status Vercel uses), where a direct read gives the items. FR-11 keeps the refresh safe, a… (cut) Cites: FR-03. File: web/src/relay/relay.ts:5.
- product, note, important: **Only the first real publish and refresh can show the intent's outcome** The AC-24 evidence shows the prebuilt output holds static/ plus functions/api/relay.func, with the Nodejs launcher and shouldAddHelpers false. The bundled handler answered locally in AC-02, AC-03, AC-07 and AC-10. Nothing was deployed (no token), so three things are unconfirmed. First, that Vercel serves the function at /api/relay behind config.json's 'filesystem' handle. Second, that it runs under that launcher. Third, that settings.relay_url (the spec's assumed default 'https://feed-james-frauens-projects.vercel.app/api/relay') is the real production address. The intent's success depends on… (cut) Cites: FR-20. File: evidence/checks/AC-24/run.log.
- product, note, nit: **The relay's own failure answers carry text the contract says is empty** contracts/relay/feed-relay.openapi.yaml gives RelayFailed and TooSlow a text/plain body of maxLength 0. relay.ts (FAILURES) sends short fixed sentences such as "The feed is too large.", and the AC-07 verifier saw them. The spec only forbids feed text (AC-07, R13), and the engine never reads this body (INV-12), so the behavior is correct. The contract and the code just disagree. Either the contract should allow the fixed sentences or the relay should send an empty body. File: contracts/relay/feed-relay.openapi.yaml:158.
- product, note, nit: **The Vercel handler errors instead of refusing methods that Request does not accept** .github/vercel/relay-handler.cjs builds 'new Request(..., { method: req.method })'. For CONNECT, TRACE or TRACK that constructor throws, and the function fails with a platform error instead of FR-05's 403 "This feed is not on the relay's list.". No host is asked, so INV-01 holds; only the refusal's form differs. Catching the error and answering with the relay's not-allowed response would cover it. File: .github/vercel/relay-handler.cjs:18.
- product, note, nit: **prepare still copies relay sources and vercel.json that the prebuilt deploy never sends** vercel-publish.sh prepare copies api/relay.ts, web/src/relay/*, and vercel.json beside .vercel/ in OUT_DIR. 'vercel deploy --prebuilt' sends only .vercel/output, and bundle-relay reads the handler from the checkout, not from OUT_DIR, so the copies are never used. The function's real 20-second allowance is in .vc-config.json, not in vercel.json. These copies are what round 1 was misled by. Dropping them, and the test_slice041_hosting.py amendment that expects them, would make the publish folder show what is actually deployed. File: .github/scripts/vercel-publish.sh:31.
- security, note, important, security, medium impact: **The relay serves host-chosen content types on Feed's own origin without nosniff or a sandbox policy** passBack copies the feed host's Content-Type unchanged and adds only Cache-Control. The relay is a public GET endpoint on the same origin as the site, and ADR-0013 says the planned chat passcode will also be kept in that origin's browser storage. So whatever an allowed host answers is rendered as a page of Feed's own site when a browser opens /api/relay?url=&lt;allowed link>. If that answer is text/html (AC-06 expects a 'prove you are a person' HTML page), or XML with XHTML script elements, its scripts run with access to Feed's localStorage. Anyone can send the owner such a link, because the end… (cut) Cites: ADR-0006. File: web/src/relay/relay.ts:106.
- security, note, important, security, low impact: **Anyone can spend the Hobby plan's function and bandwidth quota through the relay** /api/relay takes no passcode, which ADR-0013 allows for read-only allowlisted functions, and it has no rate limit. Each accepted request can hold a function for up to 15 seconds (maxDuration 20) and move up to 5 MB from the host and back to the caller. A script looping GETs for the three allowed links can use up the free Hobby plan's function-duration and bandwidth allowance. When that happens Vercel can pause the whole project 'feed', which takes the site down along with the relay. This is not a confidentiality or integrity hole and no spec requirement asks for a limit, so it does not block.… (cut) Cites: Security checklist: resource use. File: web/src/relay/relay.ts:162.
- security, note, nit: **A request with a method the Request constructor forbids crashes the handler instead of getting the refusal** relay-handler.cjs builds new Request(..., { method: req.method }) outside any try. For CONNECT, TRACE or TRACK the constructor throws, so the function rejects with a 500 instead of answering FR-05's 403 'This feed is not on the relay's list.' No host is asked, so nothing leaks. Wrapping the construction and answering with the relay's refusal would make every non-GET request behave the same way. File: .github/vercel/relay-handler.cjs:18.

Security scan: nothing flagged.

### Round 4: ESCALATE

Risk tier High; 2 approvals, 3 needed; reviewed commit `3682e4e30d4bd3cc35e2ef81060705c7629d9298`; decided 2026-12-12T23:21:49+00:00.

Votes:

- architecture: REJECT
- product: APPROVE
- security: APPROVE

Findings:

- architecture, blocker: **Publish script copies relay files into the deployment folder; nothing reads or sends them** 'prepare' copies RELAY_FILES (api/relay.ts, web/src/relay/relay.ts, web/src/relay/relay-feeds.json, vercel.json) into OUT_DIR beside .vercel/. Its comment says "'bundle-relay' makes the function from them". That is false. bundle_relay runs esbuild on the checkout's .github/vercel/relay-handler.cjs, whose require("../../api/relay.ts") resolves against the checkout, not OUT_DIR. 'deploy' runs 'vercel deploy --prebuilt' from OUT_DIR, and the script's own comment says that sends only .vercel/output (the round-1 verifier saw the same). So the copies are never bundled and never deployed. They are l… (cut) Cites: REVIEW.md Architecture: No dead code, unused helpers, or dependencies the plan did not justify. File: .github/scripts/vercel-publish.sh:38.
- architecture, blocker: **Relay tests define the same query helper five times instead of sharing it** The helper that builds the relay query '?url=${encodeURIComponent(link)}' is written five times: - relay-ac03-refuses.test.ts line 15 ('asked') - relay-ac07-limits.test.ts line 16 ('query') - &lt;redacted>.test.ts line 15 ('query') - inline at relay-ac02-passes-back.test.ts line 41 - inline at relay-decision-matrix.test.ts line 86 The slice already has a shared stand-in module, web/src/test/standInFeedHost.ts, and its relayRequest(query) is the natural home for this. CLAUDE.md says to search for an existing helper first and to put a shared test helper in src/test/ instead of writing a second cop… (cut) Cites: CLAUDE.md: Reuse before you copy. File: web/src/relay/relay-ac07-limits.test.ts:16.
- architecture, note, important: **The Vercel entry the deploy actually runs is untested JavaScript, and it cannot refuse every method** .github/vercel/relay-handler.cjs is what Vercel runs in production, but no test executes it. The AC-24 tests only grep its text, and the stand-in npx writes a placeholder bundle, so nothing checks that the real esbuild bundle loads or answers. The file is plain JS outside web/, so it also escapes the strict tsc and ESLint coverage the plan's Language decision relies on. One concrete gap: 'new Request(url, { method: req.method })' throws for CONNECT, TRACE and TRACK. The async handler then rejects and the platform answers 500, where FR-05 expects the relay's own 403 refusal. Consider building… (cut) File: .github/vercel/relay-handler.cjs:18.
- architecture, note, important: **vercel.json's function settings do nothing in a --prebuilt deploy, and they duplicate .vc-config.json** The plan's T31 asked for vercel.json to give api/relay.ts a 20-second maxDuration. Since R1 moved the relay into a prebuilt function, the allowance that takes effect is the one bundle_relay writes into functions/api/relay.func/.vc-config.json. vercel.json is not read for a prebuilt output. The value now lives in two places, and &lt;redacted>.py asserts they are equal. The project could remove vercel.json, or the next ticket that touches the publish could. Either way, the owner should know that changing vercel.json alone will not change the function's limit. File: vercel.json:3.
- architecture, note, important: **ECONNRESET counts as 'unreachable', which departs from the plan's connection-failure list** The plan's Engineering decisions list six codes that mean 'no connection could be made' (FR-09). relay.ts adds ECONNRESET. A reset usually comes after a connection was made, so under FR-10 it belongs to 'failed' ("The source could not be fetched (relay)"). The build report records no deviation for this. Either remove it or record why it belongs. File: web/src/relay/relay.ts:25.
- architecture, note, important: **The engine now reads a file under web/src, and a web test reads engine/tests/fixtures** ADR-0001 says the two halves "share only the JSON contract (ADR-0010), so neither imports the other". relay_list.py and config_check.py now read web/src/relay/relay-feeds.json, and relay-decision-matrix.test.ts reads engine/tests/fixtures/slice039_matrix_cases.json. The plan chose this deliberately (the relay is not the page), and I do not treat it as a break. It does create a second engine-to-web link that ADR-0010 does not describe. ADR-0013 already lists 'relay/**' in its applies-to, which suggests the relay was expected in its own top-level folder. Worth deciding before more functions (ap… (cut) File: engine/src/feed_engine/relay_list.py:11.
- architecture, note, nit: **The bundler is fetched through npx at deploy time instead of the esbuild web/ already has** R1-T01 pins esbuild@​0.25.12 and fetches it with npx on each publish. Vite already brings esbuild into web/node_modules, and the vercel job could use that version, which the lockfile pins. The publish would then depend on one fewer download and could not drift from the version the tests run with. File: .github/scripts/vercel-publish.sh:19.
- product, note, important: **Article-page lookups for relayed newsletter items still go directly to substack.com** The real refresh command builds Pictures from the HttpFetcher (cli.py line 104), so for each new item without a picture of its own it fetches the item's article page directly with HttpFetcher.fetch_page. A substack newsletter's items link to the newsletter's own host (for example https://bengretch.substack.com/p/...), so the refresh still asks the host that turns GitHub away. The likely result in production: items from the three newsletters that carry no picture in the feed get the placeholder, and each such new item costs one refused request to substack.com. The spec does not mention picture… (cut) Cites: AC-01. File: engine/src/feed_engine/fetch.py:313.
- product, note, important: **The relay's 5,000,000-byte limit is above what a Vercel function may return** The relay passes back up to MAX_FEED_BYTES = 5,000,000 bytes of feed text in its own response body. As far as I know, Vercel's Node functions cap a response body at about 4.5 MB. If that is right, a feed between about 4.5 MB and 5 MB would come back as Vercel's own error status with no X-Feed-Relay-Failure header. The source would then be listed as 'The source answered with HTTP status &lt;n>' instead of FR-07's 'The source sent more than 5 MB'. Every driven check ran the bundled function locally, so none could show this, and I could not confirm the platform limit here. Today's substack feeds ar… (cut) Cites: FR-07. File: web/src/relay/relay.ts:7.
- product, note, nit: **The check-config workflow does not run when only the relay's list changes** .github/workflows/check-config.yml runs only when feeds.yaml or interests.md changes. A change to web/src/relay/relay-feeds.json alone (the AC-22 case) is still caught by the CI test run, which prints the exact FR-18 message (evidence/checks/AC-22/project-checks.log line 48). Adding the file to the workflow's paths would put the plain message in the job a settings editor looks at. File: .github/workflows/check-config.yml:7.
- product, note, nit: **vercel.json's function time allowance is not the one that applies** vercel-publish.sh deploys with --prebuilt, and that deploy sends only .vercel/output. vercel.json is copied beside .vercel/output, not into it. The 20-second allowance that actually applies is the one bundle-relay writes into .vc-config.json, so the two copies of the setting can drift without anyone noticing. File: vercel.json:3.
- security, note, important, security, low impact: **The relay serves a feed host's Content-Type on Feed's own origin with no nosniff or sandbox header** relay.ts passBack copies the host's Content-Type onto the relay's answer, and relay-handler.cjs writes every header of that answer back. The function is served at /api/relay on the same address as the PWA (ADR-0013), and .github/vercel/config.json adds no X-Content-Type-Options or Content-Security-Policy for that path. So if one of the three allowed hosts ever answered with text/html, or with XML that holds XHTML script elements, a browser opening https://&lt;site>/api/relay?url=&lt;allowed link> would run it on Feed's origin. That origin holds the reader's personal state in browser storage (ADR-00… (cut) File: web/src/relay/relay.ts:106.

Security scan: nothing flagged.

### Round 5: APPROVED

Risk tier High; 3 approvals, 3 needed; reviewed commit `ae882e10dd3529890fd8449ab72d005f9227cff3`; decided 2026-12-12T23:45:54+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, important: **The relay contract does not list the two headers the relay now adds to every answer** relay.ts now adds X-Content-Type-Options: nosniff and Content-Security-Policy: sandbox; default-src 'none' to every answer (SAFETY_HEADERS, used by failure() and passBack()). contracts/relay/feed-relay.openapi.yaml lists the relay's own headers per response (Cache-Control on the default, NotAllowed, RelayFailed and TooSlow responses, plus X-Feed-Relay-Failure), and the default response says the host's answer comes back 'with only its Content-Type header'. The contract was not updated, so it no longer describes every header the code sends. Nothing breaks: the engine does not read these headers… (cut) File: web/src/relay/relay.ts:38.
- architecture, note, nit: **The new headers test repeats values the relay module already exports** relay-headers.test.ts spells the failure header as the literal "X-Feed-Relay-Failure" (lines 43 and 48) where the other relay tests import FAILURE_HEADER, and builds the too-large case from the literal "5000001" (line 46) rather than String(MAX_FEED_BYTES + 1). Importing the two constants would keep the test in step if either value changes. File: web/src/relay/relay-headers.test.ts:46.
- product, note, important: **The relay's two new response headers are not in the relay contract, and the test traces them to IDs that do not ask for them** relay.ts now adds X-Content-Type-Options: nosniff and Content-Security-Policy: sandbox; default-src 'none' to every answer (SAFETY_HEADERS). Round 4's security note asked for this hardening. It does not break INV-05, because the headers are the relay's own and not details the host sent, and the engine ignores them. But contracts/relay/feed-relay.openapi.yaml still lists only Content-Type and Cache-Control on the default response, and only X-Feed-Relay-Failure and Cache-Control on NotAllowed, RelayFailed and TooSlow. A reader of the contract would not know these headers are part of the relay's… (cut) File: web/src/relay/relay.ts:35.

Approved by a person: James (Feed owner), recorded 2026-12-13T00:27:18+00:00.

Security scan: nothing flagged.

## Build

Revision 4 was the last build. Tests seen failing before their code was written: 30.

Overrides the builder recorded, each with its reason:

- T02, files-outside-plan: engine/tests/fixtures/slice039_matrix_cases.json: engine/tests/fixtures/slice039_matrix_cases.json is the copy of the cell's matrix-cases.json that both the pytest and the Vitest matrix tests read, since the cell file is outside the checkout
- no task, format-command-set: The format command was set while building (first build): null -> "sh -c 'cd web && npx prettier --write ../web/src/relay/relay.ts'". Reason: the project's lint runs prettier --check in web/; a format command lets the station apply it to the relay source
- T27, test-amended: engine/tests/&lt;redacted>.py, engine/tests/test_slice039_ac17_no_relay_url.py: AC-14 test gave all three posts the title 'A post', so the refresh grouped them as one story and dropped two: each post now has its own title. AC-17 test called config_problems with an absolute path, which prints that path instead of 'feeds.yaml': it now runs in its temporary folder with the relative path as the spec words it. test_slice041_hosting.py expected the publish folder to hold only .vercel; it now also holds the relay's files (api, web, vercel.json), as AC-24 requires.
- T27, files-outside-plan: .github/scripts/vercel-publish.sh, engine/src/feed_engine/config_check.py, engine/src/feed_engine/link_check.py, engine/src/feed_engine/relay_list.py, engine/tests/test_slice041_hosting.py, feeds.yaml, vercel.json: The plan's tests are all committed before any code, and the whole suite runs at this green because it last failed, so it must pass here. The code of T28 to T31 (engine/src/feed_engine/config_check.py, link_check.py, relay_list.py, feeds.yaml, vercel.json, .github/scripts/vercel-publish.sh) is therefore written in this task, and T28 to T31 are completed with --already-done.
- T28, impl-already-done: T27 implemented it: relay_url_problem, relay_setting_problems, StrictBool relay, the load_config refusal and the settings check in config_check.py were written in T27's commit, because the whole suite had to pass there
- T29, impl-already-done: T27 implemented it: LinkFetcher.fetch calls read_source_feed in link_check.py, written in T27's commit because the whole suite had to pass there
- T30, impl-already-done: T27 implemented it: relay_list.py (allowed_feeds, relay_list_problems) and feeds.yaml (relay_url, relay: true on the three newsletters, the header line) were written in T27's commit because the whole suite had to pass there
- T31, impl-already-done: T27 implemented it: vercel.json (the 20-second function allowance) and vercel-publish.sh prepare, which copies api/relay.ts, the relay's source files and vercel.json into the deployment, were written in T27's commit because the whole suite had to pass there; refresh.yml needed no change, as its Vercel job already publishes to the project feed with no stored value for the relay
- R4-T05, task-edited: R4-T05 was rewritten before any step on it: "One shared relayRequestFor helper in standInFeedHost.ts replaces the five copies of the relay query (AC-02, AC-03, AC-07, AC-10)" -> "One shared relayRequestFor helper in standInFeedHost.ts replaces the copies of the relay query in the relay tests (AC-02, AC-03, AC-07, AC-10)"; files ["web/src/relay/relay-ac02-passes-back.test.ts","web/src/relay/relay-ac03-refuses.test.ts","web/src/relay/relay-ac07-limits.test.ts","web/src/relay/&lt;redacted>.test.ts","web/src/relay/relay-decision-matrix.test.ts","web/src/test/standInFeedHost.ts"] -> ["web/src/relay/r… (cut)
- R4-T05, test-amended: web/src/relay/relay-ac02-passes-back.test.ts, web/src/relay/relay-ac03-refuses.test.ts, web/src/relay/relay-ac07-limits.test.ts, web/src/relay/&lt;redacted>.test.ts, web/src/relay/relay-decision-matrix.test.ts, web/src/relay/relay-headers.test.ts: The committed relay tests each built the same ?url=&lt;encoded link> query themselves; they now call the shared relayRequestFor/relayQuery in web/src/test/standInFeedHost.ts (review round 4 blocker 2); what they assert is unchanged

## Commits

- Approved by review: `ae882e10dd3529890fd8449ab72d005f9227cff3`
- This record was added on top of: `ae882e10dd3529890fd8449ab72d005f9227cff3`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.

## For MACH

Facts for release qualification, read by MACH from the main branch. Do not edit: a record changed after it landed no longer counts.

<!-- mach:change-record version=2 -->
```json
{
 "blockers": [],
 "blockers_recorded": 0,
 "commits": {
  "approved": "ae882e10dd3529890fd8449ab72d005f9227cff3",
  "base": "ae882e10dd3529890fd8449ab72d005f9227cff3",
  "revalidated": null
 },
 "contracts": [
  "contracts/cli/feed-engine-check-config.schema.json",
  "contracts/relay/feed-relay.openapi.yaml"
 ],
 "depends_on": [],
 "epic_id": null,
 "issue": null,
 "review": {
  "blockers": 0,
  "exceptions": [],
  "head": "ae882e10dd3529890fd8449ab72d005f9227cff3",
  "human_approval": {
   "by": "James (Feed owner)",
   "recorded_at": "2026-12-13T00:27:18+00:00"
  },
  "human_approval_required": true,
  "outcome": "APPROVED",
  "risk": "High",
  "round": 5
 },
 "revision": null,
 "slice_id": "SLICE-039",
 "spec": {
  "path": "specs/slices/SLICE-039-newsletters-that-turn-away-the-refresh-are-read-through-the-relay.md",
  "sha256": "5f5e27458eb1533b9b0bc140671a3f07be4d05384b07bf93a755a0f618982b9e"
 },
 "ticket_id": "LOCAL-030",
 "verification": {
  "checks": {
   "AC-01": {
    "evidence": [
     "checks/AC-01/01-feed-engine.log",
     "checks/AC-01/driver.sh",
     "checks/AC-01/exit-codes.json",
     "checks/AC-01/feed.json.txt",
     "checks/AC-01/observed.txt",
     "checks/AC-01/relay-requests.txt",
     "checks/AC-01/run.log",
     "checks/AC-01/work/cert.pem",
     "checks/AC-01/work/feed.json",
     "checks/AC-01/work/feeds.yaml",
     "checks/AC-01/work/key.pem",
     "checks/AC-01/work/port.txt",
     "checks/AC-01/work/spec.json",
     "checks/AC-01/work/standin.log",
     "checks/AC-01/work/state/items.json"
    ],
    "note": "Ran feed-engine refresh with stealing-signals relay: true and a stand-in relay. Feed holds 'Signals post', sources_failing empty. Stand-in log: one relay request, url=https%3A%2F%2Fbengretch.substack.com%2Ffeed, UA 'Mozilla/5.0 (compatible; feed-engine/0.1.0 ...)', Accept 'application/rss+xml, appl…",
    "result": "pass"
   },
   "AC-02": {
    "evidence": [
     "checks/AC-02/01-curl.log",
     "checks/AC-02/02-curl.log",
     "checks/AC-02/driver.sh",
     "checks/AC-02/exit-codes.json",
     "checks/AC-02/host-requests.txt",
     "checks/AC-02/observed.txt",
     "checks/AC-02/response-body-1.txt",
     "checks/AC-02/response-body-2.txt",
     "checks/AC-02/response-headers-1.txt",
     "checks/AC-02/response-headers-2.txt",
     "checks/AC-02/run.log",
     "checks/AC-02/work/b1.txt",
     "checks/AC-02/work/b2.txt",
     "checks/AC-02/work/cert.pem",
     "checks/AC-02/work/h1.txt",
     "checks/AC-02/work/h2.txt",
     "checks/AC-02/work/hosts.log",
     "checks/AC-02/work/hport.txt",
     "checks/AC-02/work/hspec.json",
     "checks/AC-02/work/key.pem"
    ],
    "note": "Drove the bundled relay function (built by the publish script) behind a stand-in host that only serves the feed to the reader identity and sets a cookie &lt;redacted> an extra header. Two requests carrying Cookie &lt;redacted> Authorization: &lt;redacted> answered 200 with the host's feed text and Content-T…",
    "result": "pass"
   },
   "AC-03": {
    "evidence": [
     "checks/AC-03/01-curl.log",
     "checks/AC-03/02-curl.log",
     "checks/AC-03/03-curl.log",
     "checks/AC-03/04-curl.log",
     "checks/AC-03/05-curl.log",
     "checks/AC-03/06-curl.log",
     "checks/AC-03/07-curl.log",
     "checks/AC-03/08-curl.log",
     "checks/AC-03/driver.sh",
     "checks/AC-03/exit-codes.json",
     "checks/AC-03/host-requests.txt",
     "checks/AC-03/observed.txt",
     "checks/AC-03/run.log",
     "checks/AC-03/work/b1.txt",
     "checks/AC-03/work/b2.txt",
     "checks/AC-03/work/b3.txt",
     "checks/AC-03/work/b4.txt",
     "checks/AC-03/work/b5.txt",
     "checks/AC-03/work/b6.txt",
     "checks/AC-03/work/b7.txt"
    ],
    "note": "Through the bundled relay: other host, link with ?page=2, HTTPS:// uppercase scheme, no link, link twice, link plus another link, POST, 3000-character link. Each answered 403 with body exactly \"This feed is not on the relay's list.\". Host stand-in log empty (no host asked).",
    "result": "pass"
   },
   "AC-04": {
    "evidence": [
     "checks/AC-04/01-feed-engine.log",
     "checks/AC-04/driver.sh",
     "checks/AC-04/exit-codes.json",
     "checks/AC-04/feed.json.txt",
     "checks/AC-04/observed.txt",
     "checks/AC-04/run.log",
     "checks/AC-04/standin-requests.txt",
     "checks/AC-04/work/cert.pem",
     "checks/AC-04/work/feed.json",
     "checks/AC-04/work/feeds.yaml",
     "checks/AC-04/work/key.pem",
     "checks/AC-04/work/port.txt",
     "checks/AC-04/work/spec.json",
     "checks/AC-04/work/standin.log",
     "checks/AC-04/work/state/items.json"
    ],
    "note": "Refresh with new-letter relay: true refused by the stand-in relay and good-blog direct. new-letter listed failing with 'The relay does not allow this source's link'; good-blog item in the feed; feed.json valid (version 1).",
    "result": "pass"
   },
   "AC-05": {
    "evidence": [
     "checks/AC-05/01-feed-engine.log",
     "checks/AC-05/driver.sh",
     "checks/AC-05/exit-codes.json",
     "checks/AC-05/feed.json.txt",
     "checks/AC-05/observed.txt",
     "checks/AC-05/run.log",
     "checks/AC-05/standin-requests.txt",
     "checks/AC-05/work/cert.pem",
     "checks/AC-05/work/feed.json",
     "checks/AC-05/work/feeds.yaml",
     "checks/AC-05/work/key.pem",
     "checks/AC-05/work/port.txt",
     "checks/AC-05/work/spec.json",
     "checks/AC-05/work/standin.log",
     "checks/AC-05/work/state/items.json"
    ],
    "note": "Stand-in relay passed back status 403 for clouded-judgement. Listed failing with 'The source answered with HTTP status 403'; good-blog item present; relay asked once. Stand-in relay and hosts ran as https on localhost with a self-signed cert; real newsletter hosts were unreachable (dead proxy), so…",
    "result": "pass"
   },
   "AC-06": {
    "evidence": [
     "checks/AC-06/01-feed-engine.log",
     "checks/AC-06/driver.sh",
     "checks/AC-06/exit-codes.json",
     "checks/AC-06/feed.json.txt",
     "checks/AC-06/observed.txt",
     "checks/AC-06/run.log",
     "checks/AC-06/standin-requests.txt",
     "checks/AC-06/work/cert.pem",
     "checks/AC-06/work/feed.json",
     "checks/AC-06/work/feeds.yaml",
     "checks/AC-06/work/key.pem",
     "checks/AC-06/work/port.txt",
     "checks/AC-06/work/spec.json",
     "checks/AC-06/work/standin.log",
     "checks/AC-06/work/state/items.json"
    ],
    "note": "Stand-in relay passed back an HTML page for fintech-business-weekly. Listed failing with 'The source did not return a readable RSS or Atom feed'; good-blog item present.",
    "result": "pass"
   },
   "AC-07": {
    "evidence": [
     "checks/AC-07/01-curl.log",
     "checks/AC-07/02-curl.log",
     "checks/AC-07/big-body.txt",
     "checks/AC-07/big-headers.txt",
     "checks/AC-07/driver.sh",
     "checks/AC-07/exit-codes.json",
     "checks/AC-07/host-requests.txt",
     "checks/AC-07/observed.txt",
     "checks/AC-07/run.log",
     "checks/AC-07/slow-body.txt",
     "checks/AC-07/slow-headers.txt",
     "checks/AC-07/work/b1.txt",
     "checks/AC-07/work/b2.txt",
     "checks/AC-07/work/cert.pem",
     "checks/AC-07/work/h1.txt",
     "checks/AC-07/work/h2.txt",
     "checks/AC-07/work/hosts.log",
     "checks/AC-07/work/hport.txt",
     "checks/AC-07/work/hspec.json",
     "checks/AC-07/work/key.pem"
    ],
    "note": "Bundled relay, stand-in host sending 6,000,000 bytes: answered with x-feed-relay-failure: too-large and a short fixed body, no feed text; host wrote about 3.9 MB before the relay closed. Stand-in host trickling 1 byte per 2 s: answered x-feed-relay-failure: too-slow after 15.004 s by curl total (th…",
    "result": "pass"
   },
   "AC-08": {
    "evidence": [
     "checks/AC-08/01-feed-engine.log",
     "checks/AC-08/driver.sh",
     "checks/AC-08/exit-codes.json",
     "checks/AC-08/feed.json.txt",
     "checks/AC-08/observed.txt",
     "checks/AC-08/run.log",
     "checks/AC-08/work/cert.pem",
     "checks/AC-08/work/feed.json",
     "checks/AC-08/work/feeds.yaml",
     "checks/AC-08/work/key.pem",
     "checks/AC-08/work/port.txt",
     "checks/AC-08/work/spec.json",
     "checks/AC-08/work/standin.log",
     "checks/AC-08/work/state/items.json"
    ],
    "note": "Refresh command exited 0. Stand-in relay reporting too-large and too-slow: stealing-signals 'The source sent more than 5 MB', clouded-judgement 'The source timed out after 15 seconds'; good-blog item present.",
    "result": "pass"
   },
   "AC-09": {
    "evidence": [
     "checks/AC-09/01-feed-engine.log",
     "checks/AC-09/driver.sh",
     "checks/AC-09/exit-codes.json",
     "checks/AC-09/feed.json.txt",
     "checks/AC-09/observed.txt",
     "checks/AC-09/run.log",
     "checks/AC-09/standin-requests.txt",
     "checks/AC-09/work/cert.pem",
     "checks/AC-09/work/feed.json",
     "checks/AC-09/work/feeds.yaml",
     "checks/AC-09/work/key.pem",
     "checks/AC-09/work/port.txt",
     "checks/AC-09/work/spec.json",
     "checks/AC-09/work/standin.log",
     "checks/AC-09/work/state/items.json"
    ],
    "note": "Stand-in relay sending 6,000,000 bytes: refresh completed, stealing-signals listed failing with 'The source sent more than 5 MB', feed.json valid. Stand-in wrote about 1.4 MB before the engine hung up, well under 5,000,001 (relay-side write count includes socket buffering).",
    "result": "pass"
   },
   "AC-10": {
    "evidence": [
     "checks/AC-10/01-curl.log",
     "checks/AC-10/02-curl.log",
     "checks/AC-10/driver.sh",
     "checks/AC-10/exit-codes.json",
     "checks/AC-10/host-requests.txt",
     "checks/AC-10/observed.txt",
     "checks/AC-10/redirect-headers.txt",
     "checks/AC-10/run.log",
     "checks/AC-10/unreachable-headers.txt",
     "checks/AC-10/work/b1.txt",
     "checks/AC-10/work/b2.txt",
     "checks/AC-10/work/cert.pem",
     "checks/AC-10/work/h1.txt",
     "checks/AC-10/work/h2.txt",
     "checks/AC-10/work/hosts.log",
     "checks/AC-10/work/hport.txt",
     "checks/AC-10/work/hspec.json",
     "checks/AC-10/work/key.pem",
     "checks/AC-10/work/rport.txt"
    ],
    "note": "Bundled relay: host that accepts no connection answered x-feed-relay-failure: unreachable; host that always redirects answered x-feed-relay-failure: failed and the host was asked exactly 6 times.",
    "result": "pass"
   },
   "AC-11": {
    "evidence": [
     "checks/AC-11/01-feed-engine.log",
     "checks/AC-11/driver.sh",
     "checks/AC-11/exit-codes.json",
     "checks/AC-11/feed.json.txt",
     "checks/AC-11/observed.txt",
     "checks/AC-11/run.log",
     "checks/AC-11/standin-requests.txt",
     "checks/AC-11/work/cert.pem",
     "checks/AC-11/work/feed.json",
     "checks/AC-11/work/feeds.yaml",
     "checks/AC-11/work/key.pem",
     "checks/AC-11/work/port.txt",
     "checks/AC-11/work/spec.json",
     "checks/AC-11/work/standin.log",
     "checks/AC-11/work/state/items.json"
    ],
    "note": "Stand-in relay reporting unreachable and failed: stealing-signals 'Could not connect to the source', clouded-judgement 'The source could not be fetched (relay)'; good-blog item present.",
    "result": "pass"
   },
   "AC-12": {
    "evidence": [
     "checks/AC-12/01-feed-engine.log",
     "checks/AC-12/driver.sh",
     "checks/AC-12/exit-codes.json",
     "checks/AC-12/feed.json.txt",
     "checks/AC-12/observed.txt",
     "checks/AC-12/run.log",
     "checks/AC-12/standin-requests.txt",
     "checks/AC-12/work/cert.pem",
     "checks/AC-12/work/feed.json",
     "checks/AC-12/work/feeds.yaml",
     "checks/AC-12/work/key.pem",
     "checks/AC-12/work/port.txt",
     "checks/AC-12/work/spec.json",
     "checks/AC-12/work/standin.log",
     "checks/AC-12/work/state/items.json"
    ],
    "note": "Stand-in relay answered 502 with an undefined failure kind and a 10,000-character message. stealing-signals listed with 'The source answered with HTTP status 502'; neither the message nor the kind nor the link appears in the feed's failing entry; the reason is one short line.",
    "result": "pass"
   },
   "AC-13": {
    "evidence": [
     "checks/AC-13/01-feed-engine.log",
     "checks/AC-13/driver.sh",
     "checks/AC-13/exit-codes.json",
     "checks/AC-13/feed.json.txt",
     "checks/AC-13/observed.txt",
     "checks/AC-13/run.log",
     "checks/AC-13/work/cert.pem",
     "checks/AC-13/work/feed.json",
     "checks/AC-13/work/feeds.yaml",
     "checks/AC-13/work/key.pem",
     "checks/AC-13/work/port.txt",
     "checks/AC-13/work/spec.json",
     "checks/AC-13/work/standin.log",
     "checks/AC-13/work/state/items.json"
    ],
    "note": "relay_url pointing at a closed port: refresh exited 0; three newsletters each failing with 'Could not connect to the source'; go-long item present. Real hosts were unreachable in this environment, so 'not asked directly' is shown by the reason (relay-only) rather than by a host log.",
    "result": "pass"
   },
   "AC-14": {
    "evidence": [
     "checks/AC-14/01-feed-engine.log",
     "checks/AC-14/driver.sh",
     "checks/AC-14/exit-codes.json",
     "checks/AC-14/feed.json.txt",
     "checks/AC-14/observed.txt",
     "checks/AC-14/run.log",
     "checks/AC-14/standin-requests.txt",
     "checks/AC-14/work/cert.pem",
     "checks/AC-14/work/feed.json",
     "checks/AC-14/work/feeds.yaml",
     "checks/AC-14/work/key.pem",
     "checks/AC-14/work/port.txt",
     "checks/AC-14/work/spec.json",
     "checks/AC-14/work/standin.log",
     "checks/AC-14/work/state/items.json"
    ],
    "note": "go-long and net-interest read directly (stand-in log shows two direct requests, items present); relay asked exactly once, for the bengretch link.",
    "result": "pass"
   },
   "AC-15": {
    "evidence": [
     "checks/AC-15/01-feed-engine.log",
     "checks/AC-15/check-links-output.txt",
     "checks/AC-15/driver.sh",
     "checks/AC-15/exit-codes.json",
     "checks/AC-15/observed.txt",
     "checks/AC-15/run.log",
     "checks/AC-15/standin-requests.txt",
     "checks/AC-15/work/cert.pem",
     "checks/AC-15/work/feeds.yaml",
     "checks/AC-15/work/key.pem",
     "checks/AC-15/work/port.txt",
     "checks/AC-15/work/spec.json",
     "checks/AC-15/work/standin.log"
    ],
    "note": "check-links with a stand-in relay: stealing-signals working, clouded-judgement failing with 'The source answered with HTTP status 403'; relay asked twice (once per source).",
    "result": "pass"
   },
   "AC-16": {
    "evidence": [
     "checks/AC-16/01-sh.log",
     "checks/AC-16/driver.sh",
     "checks/AC-16/exit-codes.json",
     "checks/AC-16/observed.txt",
     "checks/AC-16/output.txt",
     "checks/AC-16/run.log",
     "checks/AC-16/work/feeds.yaml",
     "checks/AC-16/work/interests.md"
    ],
    "note": "Source list with relay: \"sometimes\" on line 48 (third source of third topic): check-config printed exactly 'feeds.yaml line 48: topics[2].sources[2].relay must be true or false'.",
    "result": "pass"
   },
   "AC-17": {
    "evidence": [
     "checks/AC-17/01-sh.log",
     "checks/AC-17/driver.sh",
     "checks/AC-17/exit-codes.json",
     "checks/AC-17/observed.txt",
     "checks/AC-17/output.txt",
     "checks/AC-17/run.log",
     "checks/AC-17/work/feeds.yaml",
     "checks/AC-17/work/interests.md"
    ],
    "note": "No relay_url, relay: true on line 48: check-config printed 'feeds.yaml line 48: source stealing-signals has relay: true but settings.relay_url is not set'.",
    "result": "pass"
   },
   "AC-18": {
    "evidence": [
     "checks/AC-18/01-sh.log",
     "checks/AC-18/02-sh.log",
     "checks/AC-18/03-sh.log",
     "checks/AC-18/04-sh.log",
     "checks/AC-18/05-sh.log",
     "checks/AC-18/driver.sh",
     "checks/AC-18/exit-codes.json",
     "checks/AC-18/observed.txt",
     "checks/AC-18/output-1.txt",
     "checks/AC-18/output-2.txt",
     "checks/AC-18/output-3.txt",
     "checks/AC-18/output-4.txt",
     "checks/AC-18/output-5.txt",
     "checks/AC-18/run.log",
     "checks/AC-18/work/feeds.yaml",
     "checks/AC-18/work/interests.md"
    ],
    "note": "Five lists with relay_url on line 21 (http://, ?key=1, user@, #top, and a 201-character https address): each reported 'feeds.yaml line 21: relay_url must be an https address of at most 200 characters with no ?, # or @'.",
    "result": "pass"
   },
   "AC-19": {
    "evidence": [
     "checks/AC-19/01-sh.log",
     "checks/AC-19/driver.sh",
     "checks/AC-19/exit-codes.json",
     "checks/AC-19/observed.txt",
     "checks/AC-19/output.txt",
     "checks/AC-19/run.log",
     "checks/AC-19/work/feeds.yaml",
     "checks/AC-19/work/interests.md"
    ],
    "note": "Reddit source reddit-steelers with relay: true on line 31: check-config printed 'feeds.yaml line 31: source reddit-steelers is a Reddit source and cannot be read through the relay'.",
    "result": "pass"
   },
   "AC-20": {
    "evidence": [
     "checks/AC-20/01-feed-engine.log",
     "checks/AC-20/02-feed-engine.log",
     "checks/AC-20/driver.sh",
     "checks/AC-20/exit-codes.json",
     "checks/AC-20/feed.json.txt",
     "checks/AC-20/observed.txt",
     "checks/AC-20/run.log",
     "checks/AC-20/work/cert.pem",
     "checks/AC-20/work/feed.json",
     "checks/AC-20/work/feeds.yaml",
     "checks/AC-20/work/interests.md",
     "checks/AC-20/work/key.pem",
     "checks/AC-20/work/port.txt",
     "checks/AC-20/work/spec.json",
     "checks/AC-20/work/standin.log",
     "checks/AC-20/work/state/items.json"
    ],
    "note": "After a good refresh, the list got a 5,000-character relay_url. Second refresh exited 0, wrote status.config_note 'Using last good config' (the web joins it with ' · ' in the status line; the CLI file holds the note) and still listed the item; the only relay request was one to the last-good address.",
    "result": "pass"
   },
   "AC-21": {
    "evidence": [
     "checks/AC-21/01-sh.log",
     "checks/AC-21/driver.sh",
     "checks/AC-21/exit-codes.json",
     "checks/AC-21/observed.txt",
     "checks/AC-21/output.txt",
     "checks/AC-21/run.log",
     "checks/AC-21/work/proj/feeds.yaml",
     "checks/AC-21/work/proj/interests.md",
     "checks/AC-21/work/proj/web/src/relay/relay-feeds.json"
    ],
    "note": "On a copy, net-interest marked relay: true with its link absent from the relay's list: check-config exited 1 and printed \"feeds.yaml: source net-interest has relay: true but its link is not on the relay's list of allowed feeds\".",
    "result": "pass"
   },
   "AC-22": {
    "evidence": [
     "checks/AC-22/01-sh.log",
     "checks/AC-22/driver.sh",
     "checks/AC-22/exit-codes.json",
     "checks/AC-22/observed.txt",
     "checks/AC-22/output.txt",
     "checks/AC-22/run.log",
     "checks/AC-22/work/proj/feeds.yaml",
     "checks/AC-22/work/proj/interests.md",
     "checks/AC-22/work/proj/web/src/relay/relay-feeds.json"
    ],
    "note": "On a copy, the list holds https://www.oneusefulthing.org/feed and no relay source uses it: check-config exited 1 and printed \"The relay's list of allowed feeds holds a link no source with relay: true uses: https://www.oneusefulthing.org/feed\".",
    "result": "pass"
   },
   "AC-23": {
    "evidence": [
     "checks/AC-23/01-sh.log",
     "checks/AC-23/driver.sh",
     "checks/AC-23/exit-codes.json",
     "checks/AC-23/facts.txt",
     "checks/AC-23/observed.txt",
     "checks/AC-23/output.txt",
     "checks/AC-23/run.log"
    ],
    "note": "Real project files: check-config exited 0, valid true. relay: true on exactly stealing-signals, clouded-judgement, fintech-business-weekly; relay_url https://feed-james-frauens-projects.vercel.app/api/relay; the list equals the three newsletters' links exactly.",
    "result": "pass"
   },
   "AC-24": {
    "evidence": [
     "checks/AC-24/01-bash.log",
     "checks/AC-24/02-bash.log",
     "checks/AC-24/deployment-files.txt",
     "checks/AC-24/driver.sh",
     "checks/AC-24/exit-codes.json",
     "checks/AC-24/observed.txt",
     "checks/AC-24/run.log",
     "checks/AC-24/vc-config.json.txt",
     "checks/AC-24/work/out/.vercel/output/config.json",
     "checks/AC-24/work/out/.vercel/output/functions/api/relay.func/index.js",
     "checks/AC-24/work/out/.vercel/output/static/index.html",
     "checks/AC-24/work/site/index.html"
    ],
    "note": "Ran vercel-publish.sh prepare then bundle-relay on a stand-in site. Output holds .vercel/output/static/index.html and .vercel/output/functions/api/relay.func/{index.js,.vc-config.json} (served at /api/relay). Refresh workflow's vercel job deploys with VERCEL_PROJECT: feed; the token &lt;redacted> only…",
    "result": "pass"
   },
   "R1": {
    "evidence": [
     "checks/R1/tests.log"
    ],
    "note": "engine test_slice039_decision_matrix.py runs R1-1..R1-28 through real run_refresh with a stand-in relay and hosts; asserts relay not asked, host asked once, exact direct reasons, items, valid feed. Suite passed. Builder's test log lists 'no result in the run' per test, but the whole suite passed (m…",
    "result": "pass"
   },
   "R10": {
    "evidence": [
     "checks/R10/tests.log"
    ],
    "note": "R10-1: asserts 'The source could not be fetched (relay)'. Suite passed. Builder's test log lists 'no result in the run' per test, but the whole suite passed (make test exit 0).",
    "result": "pass"
   },
   "R11": {
    "evidence": [
     "checks/R11/tests.log"
    ],
    "note": "relay-decision-matrix.test.ts R11-1..R11-28 against the real relay: 403, x-feed-relay-failure not-allowed, body equals the exact refusal, host.asked empty, Cache-Control no-store. Suite passed. Builder's test log lists 'no result in the run' per test, but the whole suite passed (make test exit 0).",
    "result": "pass"
   },
   "R12": {
    "evidence": [
     "checks/R12/tests.log"
    ],
    "note": "R12-1..R12-12: host asked once with reader identity and feed accept, no cookie &lt;redacted> authorization, status/body/content-type passed back, host cookie &lt;redacted> other headers dropped. Suite passed. Builder's test log lists 'no result in the run' per test, but the whole suite passed (make test…",
    "result": "pass"
   },
   "R13": {
    "evidence": [
     "checks/R13/tests.log"
    ],
    "note": "R13-1..R13-16: each failure kind with expected status and header, no feed text in body; the 5 MB and 15 s stops are driven separately in AC-07. Suite passed. Builder's test log lists 'no result in the run' per test, but the whole suite passed (make test exit 0).",
    "result": "pass"
   },
   "R2": {
    "evidence": [
     "checks/R2/tests.log"
    ],
    "note": "R2-1..R2-14 in test_slice039_decision_matrix.py: relay connect error, asserts exact direct-style message (e.g. 'Could not connect to the source'), failing set, other source present, host not asked, valid feed. Suite passed. Builder's test log lists 'no result in the run' per test, but the whole sui…",
    "result": "pass"
   },
   "R3": {
    "evidence": [
     "checks/R3/tests.log"
    ],
    "note": "R3-1..R3-7: relay refuses not-allowed, asserts exact message 'The relay does not allow this source's link', source absent, other source present. Suite passed. Builder's test log lists 'no result in the run' per test, but the whole suite passed (make test exit 0).",
    "result": "pass"
   },
   "R4": {
    "evidence": [
     "checks/R4/tests.log"
    ],
    "note": "R4-1: asserts items appear, no failing, relay asked once for exactly the link as a feed reader, host not asked. Suite passed. Builder's test log lists 'no result in the run' per test, but the whole suite passed (make test exit 0).",
    "result": "pass"
   },
   "R5": {
    "evidence": [
     "checks/R5/tests.log"
    ],
    "note": "R5-1: asserts 'The source answered with HTTP status 403', relay asked once, host not asked. Suite passed. Builder's test log lists 'no result in the run' per test, but the whole suite passed (make test exit 0).",
    "result": "pass"
   },
   "R6": {
    "evidence": [
     "checks/R6/tests.log"
    ],
    "note": "R6-1: asserts 'The source did not return a readable RSS or Atom feed'. Suite passed. Builder's test log lists 'no result in the run' per test, but the whole suite passed (make test exit 0).",
    "result": "pass"
   },
   "R7": {
    "evidence": [
     "checks/R7/tests.log"
    ],
    "note": "R7-1: asserts 'The source sent more than 5 MB'. Suite passed. Builder's test log lists 'no result in the run' per test, but the whole suite passed (make test exit 0).",
    "result": "pass"
   },
   "R8": {
    "evidence": [
     "checks/R8/tests.log"
    ],
    "note": "R8-1: asserts 'The source timed out after 15 seconds'. Suite passed. Builder's test log lists 'no result in the run' per test, but the whole suite passed (make test exit 0).",
    "result": "pass"
   },
   "R9": {
    "evidence": [
     "checks/R9/tests.log"
    ],
    "note": "R9-1: asserts 'Could not connect to the source'. Suite passed. Builder's test log lists 'no result in the run' per test, but the whole suite passed (make test exit 0).",
    "result": "pass"
   }
  },
  "checks_recorded": 37,
  "evidence_files": [
   {
    "file": "checks/AC-01/01-feed-engine.log",
    "sha256": "3fef6b9843bbf7dcf8292b92294ae5f51faca8e6a49af984889b5d95974487bf"
   },
   {
    "file": "checks/AC-01/driver.sh",
    "sha256": "528f50677f1e721fd55e392ba07cb0d1f8fec5c46046fd24fdb5720e78503702"
   },
   {
    "file": "checks/AC-01/exit-codes.json",
    "sha256": "13dddf8de217491d32cf03a7c5744fd290d1e3691a928e41242de1ac1434f922"
   },
   {
    "file": "checks/AC-01/feed.json.txt",
    "sha256": "2b49adb90f9dac88c9d5db82654f7c532732e76a6ac7523a907521c92b393478"
   },
   {
    "file": "checks/AC-01/observed.txt",
    "sha256": "2f6930f1c18775214f5e4f7d6ca78d82e2a0b85ab717f6f06e61955253613687"
   },
   {
    "file": "checks/AC-01/relay-requests.txt",
    "sha256": "09d2b3995c8978c703c3d4e2d3d96f9668c39fcd9c09faa2c04a8ab6505513e8"
   },
   {
    "file": "checks/AC-01/run.log",
    "sha256": "0f5b16142b934d331dc358dec8d89b3875cb7f55d8dd8d8156fca24047384210"
   },
   {
    "file": "checks/AC-01/work/cert.pem",
    "sha256": "ca11bf515d4603ac4a677356743fa317a1982c8ddfa3629dcd6498c8d30ad49f"
   },
   {
    "file": "checks/AC-01/work/feed.json",
    "sha256": "bb57d357d99693d645678026f66e24f66c5704432bfc455922ee7827a6484ec8"
   },
   {
    "file": "checks/AC-01/work/feeds.yaml",
    "sha256": "0942de2a7f436dc5c4ec407c6a67ee8ad98416cbae50a7888205558a0bc56684"
   },
   {
    "file": "checks/AC-01/work/key.pem",
    "sha256": "a1ac4f4e6dcc0c9a097094510b02ac6092c3e40987e5c66a8d7f79dc547aa5f4"
   },
   {
    "file": "checks/AC-01/work/port.txt",
    "sha256": "c22b50ec5dfc74102e41305a96edb55075b1a542d2493b56517aab3f6f8ff9ad"
   },
   {
    "file": "checks/AC-01/work/spec.json",
    "sha256": "6c2936a626c9222b15dec3308ffba8df217b68f564fbe152d2d9aea38b0d5545"
   },
   {
    "file": "checks/AC-01/work/standin.log",
    "sha256": "41f14ee87e200485fd417cc2effe692c84b63cb5758135f7efb7b9231a4da94f"
   },
   {
    "file": "checks/AC-01/work/state/items.json",
    "sha256": "c4a971346ffb46828412b69ad2014661d2d155cd463b56be89853ebfc720d9e0"
   },
   {
    "file": "checks/AC-02/01-curl.log",
    "sha256": "ef719ae6a823b4cda305533cdaae96baec23550575e9f9122fd06b4295241ad4"
   },
   {
    "file": "checks/AC-02/02-curl.log",
    "sha256": "39d19aedb5f9c3b81eb703f0ec00838f0522b11562a609ee7bba885cb799b542"
   },
   {
    "file": "checks/AC-02/driver.sh",
    "sha256": "30610fd05834864b23ab45b0580e373b3f672aaffe002d36d921ef914669ebe5"
   },
   {
    "file": "checks/AC-02/exit-codes.json",
    "sha256": "49625701543fd27ecc9ba7e3295408addd8fb93e17abf995583d42741588505e"
   },
   {
    "file": "checks/AC-02/host-requests.txt",
    "sha256": "7bf161dd6c7672d04a444bd8ab2df4de400cff8a83a0e386ba095783deb9fbad"
   },
   {
    "file": "checks/AC-02/observed.txt",
    "sha256": "548b634d7d0aa7ac5a4dc94cd1a45f7e4e5deb4574948c58257d044babebf021"
   },
   {
    "file": "checks/AC-02/response-body-1.txt",
    "sha256": "f3dd97b6266767e3515f75fc81ffc6dfc2bc81cb525629b17fb9642fc0ea348d"
   },
   {
    "file": "checks/AC-02/response-body-2.txt",
    "sha256": "f3dd97b6266767e3515f75fc81ffc6dfc2bc81cb525629b17fb9642fc0ea348d"
   },
   {
    "file": "checks/AC-02/response-headers-1.txt",
    "sha256": "88e785cb71365d3fc20a30af95dd4dedf911da6ba7c0dad1b6b047b057fdace7"
   },
   {
    "file": "checks/AC-02/response-headers-2.txt",
    "sha256": "88e785cb71365d3fc20a30af95dd4dedf911da6ba7c0dad1b6b047b057fdace7"
   },
   {
    "file": "checks/AC-02/run.log",
    "sha256": "71842c63b60bad8e2ae732852a9af2f50370774897ff9496392c209debdf8475"
   },
   {
    "file": "checks/AC-02/work/b1.txt",
    "sha256": "f3dd97b6266767e3515f75fc81ffc6dfc2bc81cb525629b17fb9642fc0ea348d"
   },
   {
    "file": "checks/AC-02/work/b2.txt",
    "sha256": "f3dd97b6266767e3515f75fc81ffc6dfc2bc81cb525629b17fb9642fc0ea348d"
   },
   {
    "file": "checks/AC-02/work/cert.pem",
    "sha256": "25aaa3fbf90044c59de9914fe440d811c273a98f71b8902d90e3aea043e367d9"
   },
   {
    "file": "checks/AC-02/work/h1.txt",
    "sha256": "f891c7c9b69db160cbda5069cb0328fe511f40ad57357cdb84907f217b17a134"
   },
   {
    "file": "checks/AC-02/work/h2.txt",
    "sha256": "f891c7c9b69db160cbda5069cb0328fe511f40ad57357cdb84907f217b17a134"
   },
   {
    "file": "checks/AC-02/work/hosts.log",
    "sha256": "9392095460ba3e7508b5493fbc0b6175a12a450e2b3869afcacdae8b732dcd1a"
   },
   {
    "file": "checks/AC-02/work/hport.txt",
    "sha256": "6d05621ab7cb7b4fb796ca2ffbe1a141e0d4319d3deb6a05322b9de85d69b923"
   },
   {
    "file": "checks/AC-02/work/hspec.json",
    "sha256": "a94139d63a5a2a89478933453d6e5ac8b42d84cf2dcb663f5c85bf3425350665"
   },
   {
    "file": "checks/AC-02/work/key.pem",
    "sha256": "d06a5486799fad40adc87c1004e0642001e9631e7f7d054cc52b891a95a46987"
   },
   {
    "file": "checks/AC-02/work/rport.txt",
    "sha256": "6a0fd04b7779f9c22d5ee5469aa15b0214e35dcf2d2fb0680bc24dc0bbde4224"
   },
   {
    "file": "checks/AC-03/01-curl.log",
    "sha256": "03a24561e19861f25a988322b02da34338a01dcc630a32f7c6f2327cb56ac568"
   },
   {
    "file": "checks/AC-03/02-curl.log",
    "sha256": "b52d4b00d68475c75c72ee1bb1c767076ba1f0057ff05b1f259e82e2c36e9826"
   },
   {
    "file": "checks/AC-03/03-curl.log",
    "sha256": "8c33f5a291f17a3f3e4e184429e4eef9996ff8984a86cf831b554b06cc838952"
   },
   {
    "file": "checks/AC-03/04-curl.log",
    "sha256": "0ed0cfa16bcd8a042f2bb0a913ba11542e0a6a2edf54862a27525aecad189765"
   },
   {
    "file": "checks/AC-03/05-curl.log",
    "sha256": "83aa64f529802cf40a4c99c01cf8e82475e4b9760a8fc6bf3f9971a32c380d8a"
   },
   {
    "file": "checks/AC-03/06-curl.log",
    "sha256": "0a83248607c4e7e0a2183f918153810ea216faf73924ca81b4d9177c2e57f9fa"
   },
   {
    "file": "checks/AC-03/07-curl.log",
    "sha256": "78fa74402024d0cc7b5bb9cf186d4352c0d4d01118d8ab773094b26bd9ed8dc9"
   },
   {
    "file": "checks/AC-03/08-curl.log",
    "sha256": "1eb365ada4440b091778d6d5a6cf8aabea3ee536ce1f2b9383c10322dde05f4d"
   },
   {
    "file": "checks/AC-03/driver.sh",
    "sha256": "172b636bc060c055fddbcaf7793fc17a05e9b895c1503ea486993696a082dbb1"
   },
   {
    "file": "checks/AC-03/exit-codes.json",
    "sha256": "735c914e57d232af9c17ada10e6123fe7ea59fe1ea70a3c0f52ffbcb5b66ec3b"
   },
   {
    "file": "checks/AC-03/host-requests.txt",
    "sha256": "49f600df23b8d8d1bc28213d640b09039f81f6459ef5f227502eaa444b91d8fd"
   },
   {
    "file": "checks/AC-03/observed.txt",
    "sha256": "d3164e9da493c8d10130e1b887b5c8fed886a3da986dd5d72c2d1ad6acd1e7b7"
   },
   {
    "file": "checks/AC-03/run.log",
    "sha256": "bc7e1567652ed3bf5a6f426576259e3ff1ca32b45389ed49dcc3a439260559aa"
   },
   {
    "file": "checks/AC-03/work/b1.txt",
    "sha256": "4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9"
   },
   {
    "file": "checks/AC-03/work/b2.txt",
    "sha256": "4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9"
   },
   {
    "file": "checks/AC-03/work/b3.txt",
    "sha256": "4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9"
   },
   {
    "file": "checks/AC-03/work/b4.txt",
    "sha256": "4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9"
   },
   {
    "file": "checks/AC-03/work/b5.txt",
    "sha256": "4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9"
   },
   {
    "file": "checks/AC-03/work/b6.txt",
    "sha256": "4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9"
   },
   {
    "file": "checks/AC-03/work/b7.txt",
    "sha256": "4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9"
   },
   {
    "file": "checks/AC-03/work/b8.txt",
    "sha256": "4433c40a07c712f497e7c34a85a850f3a6397e43e37bef0ccdf83001418de9a9"
   },
   {
    "file": "checks/AC-03/work/cert.pem",
    "sha256": "5e62c09eac322389b7bbace339be065d36a744c52c603e26d4b3ac8d04651dd7"
   },
   {
    "file": "checks/AC-03/work/h1.txt",
    "sha256": "b81251cf3218776715f3aed148bedd3a3df29df5f751d6a1b2f0db455f013a24"
   },
   {
    "file": "checks/AC-03/work/h2.txt",
    "sha256": "b81251cf3218776715f3aed148bedd3a3df29df5f751d6a1b2f0db455f013a24"
   },
   {
    "file": "checks/AC-03/work/h3.txt",
    "sha256": "b81251cf3218776715f3aed148bedd3a3df29df5f751d6a1b2f0db455f013a24"
   },
   {
    "file": "checks/AC-03/work/h4.txt",
    "sha256": "b81251cf3218776715f3aed148bedd3a3df29df5f751d6a1b2f0db455f013a24"
   },
   {
    "file": "checks/AC-03/work/h5.txt",
    "sha256": "b81251cf3218776715f3aed148bedd3a3df29df5f751d6a1b2f0db455f013a24"
   },
   {
    "file": "checks/AC-03/work/h6.txt",
    "sha256": "2fca1ca9d6dc1ae3473afeba4dbb28486d8bc3e48531d6e47365d73f2294c7a1"
   },
   {
    "file": "checks/AC-03/work/h7.txt",
    "sha256": "2fca1ca9d6dc1ae3473afeba4dbb28486d8bc3e48531d6e47365d73f2294c7a1"
   },
   {
    "file": "checks/AC-03/work/h8.txt",
    "sha256": "2fca1ca9d6dc1ae3473afeba4dbb28486d8bc3e48531d6e47365d73f2294c7a1"
   },
   {
    "file": "checks/AC-03/work/hport.txt",
    "sha256": "6d05621ab7cb7b4fb796ca2ffbe1a141e0d4319d3deb6a05322b9de85d69b923"
   },
   {
    "file": "checks/AC-03/work/hspec.json",
    "sha256": "7f0d3d159d750858918c9e83bb59f58c392561b186f33e6ed2ec0447baa7125d"
   },
   {
    "file": "checks/AC-03/work/key.pem",
    "sha256": "2bf9a004064620f9e8a56d359684d209e25c7b922179f45d77293a7dc4f84a2d"
   },
   {
    "file": "checks/AC-03/work/rport.txt",
    "sha256": "fbec0fd302daa13e81d5219770caa8dcc8d229e3d56ec5d262be96c9de036f36"
   },
   {
    "file": "checks/AC-04/01-feed-engine.log",
    "sha256": "c33e61157b01a6b400a18342481d0b2eb9732598796f4767abeea3cd21105224"
   },
   {
    "file": "checks/AC-04/driver.sh",
    "sha256": "050bebb81e34b6c01f824560aeaae81995c128e6b47cb3eba11325ec02c94ad8"
   },
   {
    "file": "checks/AC-04/exit-codes.json",
    "sha256": "5307c3b106fe9557c879141949ad3462a4e1f15e10eb2a559ee9bc033ecd201a"
   },
   {
    "file": "checks/AC-04/feed.json.txt",
    "sha256": "8536618aee2fd95fbafff7cb26961318de96152bcb29a40b9ffeab1bccf6d1d2"
   },
   {
    "file": "checks/AC-04/observed.txt",
    "sha256": "f359b3d2e28b87e211232f81c00266eac37cc58342ffaa4ed0517972ab349c64"
   },
   {
    "file": "checks/AC-04/run.log",
    "sha256": "e3e243b98ebfc9cc8ade070bd01c19b60feb96bf58d2cd7e7d6f567a8a0b4b37"
   },
   {
    "file": "checks/AC-04/standin-requests.txt",
    "sha256": "100b3be1483167cf63b86a601cce344acb07ea3c0d8627a6c057af026c9b1cdd"
   },
   {
    "file": "checks/AC-04/work/cert.pem",
    "sha256": "7d68dc69344b4fb74e96209e6163cb9f86d201b002cdba05470b06be2380eb44"
   },
   {
    "file": "checks/AC-04/work/feed.json",
    "sha256": "f1c1d0db423d38d6bc426ff3a6ceea391a0197f76ef22ed3f9d0e8c78b33d96c"
   },
   {
    "file": "checks/AC-04/work/feeds.yaml",
    "sha256": "f858c103686f70afa2f299056ece12146fd7c6fa9ac074f8b78e144a0c9910bd"
   },
   {
    "file": "checks/AC-04/work/key.pem",
    "sha256": "7c553150d5fe1e87fc038e9ef62fa179f373c2f55e0a156a2afb6a9e1de32f88"
   },
   {
    "file": "checks/AC-04/work/port.txt",
    "sha256": "0cd8b13a94db4dce55bfc1512cc10bb9cd64e8aadf795c5e7d4a96f9d72a8ca8"
   },
   {
    "file": "checks/AC-04/work/spec.json",
    "sha256": "e175f9119813d00b83bbfb4b5d2634b336de8459b4da82f31828c6d61c0221cb"
   },
   {
    "file": "checks/AC-04/work/standin.log",
    "sha256": "05b53a7f624a67f2aabb4473a298672aa75176b7b46cfbd8f3ec0f053b528943"
   },
   {
    "file": "checks/AC-04/work/state/items.json",
    "sha256": "34ca223903a09b796df1ec7dda37120275ffdebc9cfb60219198d6d74292f498"
   },
   {
    "file": "checks/AC-05/01-feed-engine.log",
    "sha256": "56c7f762391df8d0cbe389b1466b76f08764b2ff3a3217f7a6f6815a3c959e5f"
   },
   {
    "file": "checks/AC-05/driver.sh",
    "sha256": "676e05db2a0863ae74a4a812b3f89f918baedf99238d84aaf9bb979be222b933"
   },
   {
    "file": "checks/AC-05/exit-codes.json",
    "sha256": "d0afbd9cf0b365ca3cca67d58e702aa71813dbd96561534051aeef6da379cafe"
   },
   {
    "file": "checks/AC-05/feed.json.txt",
    "sha256": "9caa6b7c4deeb0a764edd6fc62be5700e8f023a273ea367a7d24a4bc38861370"
   },
   {
    "file": "checks/AC-05/observed.txt",
    "sha256": "38d3ef231813840a1422d4a63e164c4a330af4b3df117221bb63bc9e069dc17b"
   },
   {
    "file": "checks/AC-05/run.log",
    "sha256": "489cf17988f266a2b4a9b1b580191a1f79e927de6ab3f62ec267b3ef787b917f"
   },
   {
    "file": "checks/AC-05/standin-requests.txt",
    "sha256": "3154328b36753c10d2900cf7eb640a61b8ebda24ec6fdf21c7bb9e44bc27eafb"
   },
   {
    "file": "checks/AC-05/work/cert.pem",
    "sha256": "84074122493047556d274d307bd0e709da0edd8c5217641e200bc495f8368fb7"
   },
   {
    "file": "checks/AC-05/work/feed.json",
    "sha256": "9b0c11981c50fa88d754002e200acb54e45d06ce95ba3dfe93ee54f3887103cf"
   },
   {
    "file": "checks/AC-05/work/feeds.yaml",
    "sha256": "db5bf3c614b8a2bcd07bb10a44a43daebc3372cb11ebf14a7d343a7655c24613"
   },
   {
    "file": "checks/AC-05/work/key.pem",
    "sha256": "b564507be90840bf168def30f8f61d46fa9bea32f012752244dcb6f192a7699e"
   },
   {
    "file": "checks/AC-05/work/port.txt",
    "sha256": "2f62fb818dca6d4281fd7a0d905ff095c35d289c808ce246d81d57489615a4aa"
   },
   {
    "file": "checks/AC-05/work/spec.json",
    "sha256": "9910ea4ba46bb0f1787557fc5c934aeae7368c3d1b4a12d205c7050a375c913d"
   },
   {
    "file": "checks/AC-05/work/standin.log",
    "sha256": "40107796f7eb35f0ee37027729b0a5c3a47491e29dffd910fcf0e6acf389d329"
   },
   {
    "file": "checks/AC-05/work/state/items.json",
    "sha256": "34ca223903a09b796df1ec7dda37120275ffdebc9cfb60219198d6d74292f498"
   },
   {
    "file": "checks/AC-06/01-feed-engine.log",
    "sha256": "8ecffa5349efbb092efa84b6547e99d9fe6663888dc439f4e7c952b9a29b0c7c"
   },
   {
    "file": "checks/AC-06/driver.sh",
    "sha256": "eea5fde17bf10c8ed6133bd905c6fa75114745148220335e3dec2cc341d9ec8d"
   },
   {
    "file": "checks/AC-06/exit-codes.json",
    "sha256": "1cb0b4333b261e1037bbf98b92c4030d9c07ace9db2af53804ce1df17fb5f036"
   },
   {
    "file": "checks/AC-06/feed.json.txt",
    "sha256": "44e9bd3af6d3e1f1b42f3d836afe4240dc240d221978854b27867bd93ca4f48b"
   },
   {
    "file": "checks/AC-06/observed.txt",
    "sha256": "7d74f623071c841afd803581292a2a217ff45a4fb3f579ad64a6cf3157280287"
   },
   {
    "file": "checks/AC-06/run.log",
    "sha256": "eb067a5cb61ba22fbcacc97a4ca6ed0f5750dc30a917081a79db927386252f6f"
   },
   {
    "file": "checks/AC-06/standin-requests.txt",
    "sha256": "b8066e4a39b5a8d9935679ac5cfe704f59c07eb3551462d9f8b44463196e0660"
   },
   {
    "file": "checks/AC-06/work/cert.pem",
    "sha256": "2bf9fe03bd0e31fabf55499b95271a7cbe8c49efe93bcf33ea6f3d11e7b8469e"
   },
   {
    "file": "checks/AC-06/work/feed.json",
    "sha256": "ead3729e08fee1fc4f5ae273bb4c248e4b06d7f4bbdef6b09406236209c4a63f"
   },
   {
    "file": "checks/AC-06/work/feeds.yaml",
    "sha256": "226986bacdaf5cde3d26af72320d68b5e3bf7d9814297bb54061e9fbd4ef55a6"
   },
   {
    "file": "checks/AC-06/work/key.pem",
    "sha256": "86974669c19dd73aa1fba21f34cf9c86aabc83d57e4ab8b9c011cee627780ab6"
   },
   {
    "file": "checks/AC-06/work/port.txt",
    "sha256": "b8596ffe83f12bc372d8d920c71c48da68d39c2b20933f7b84946f1a3e6b0a48"
   },
   {
    "file": "checks/AC-06/work/spec.json",
    "sha256": "de5a205bdfc1d4bf34580d4026dfbb0ee560fa877c0ca8f8337d59793239bdc0"
   },
   {
    "file": "checks/AC-06/work/standin.log",
    "sha256": "0984eda5a9d90d455e0e43655223eff1ec2db9341307d64283bd14a20e53b1bd"
   },
   {
    "file": "checks/AC-06/work/state/items.json",
    "sha256": "34ca223903a09b796df1ec7dda37120275ffdebc9cfb60219198d6d74292f498"
   },
   {
    "file": "checks/AC-07/01-curl.log",
    "sha256": "fd3eaed2f733e91c5b99f0015be54b0f6ff05a397370842fc78d9241e9d4a990"
   },
   {
    "file": "checks/AC-07/02-curl.log",
    "sha256": "609d2124ba9ac8c0e10d32c5786b856c089c2b254c37c669fb2b838ac438d3b8"
   },
   {
    "file": "checks/AC-07/big-body.txt",
    "sha256": "38bbefca7bac5197ee285d08c64b660bb818c103085b5cd63cfbc591c6186f4c"
   },
   {
    "file": "checks/AC-07/big-headers.txt",
    "sha256": "367c6254811bd2e03e020648722c73f0d5701237f32a858fbe828879fbed0dd2"
   },
   {
    "file": "checks/AC-07/driver.sh",
    "sha256": "725cfd3db8d806e814a0eb4cecf9ce0144f87099ecb80b36f12e566a8c591b07"
   },
   {
    "file": "checks/AC-07/exit-codes.json",
    "sha256": "4441f272ce0c453a5595af13ee3e919eeb95b05ffd686d9ef50c09d46b172e56"
   },
   {
    "file": "checks/AC-07/host-requests.txt",
    "sha256": "519f6f135d585152146b6ca68226cd472a71c56bd59006866ee90853a27bb2a5"
   },
   {
    "file": "checks/AC-07/observed.txt",
    "sha256": "2ddd828167a829604640201cd5232945e292282bd14099ac76dedf4bbab80139"
   },
   {
    "file": "checks/AC-07/run.log",
    "sha256": "e6af8ea046af9db8b6d984d2ca960b9db5f67787550eeb07f4e9a8666ae69a8f"
   },
   {
    "file": "checks/AC-07/slow-body.txt",
    "sha256": "7f673215266d91da854e511a3ee685fec3052f3efc866536f0cdef7eaac7bb19"
   },
   {
    "file": "checks/AC-07/slow-headers.txt",
    "sha256": "41f7daf8c27a6d46b198474d4b5783f1fe65a23a0dd6fdc1896a055b9e12f4da"
   },
   {
    "file": "checks/AC-07/work/b1.txt",
    "sha256": "38bbefca7bac5197ee285d08c64b660bb818c103085b5cd63cfbc591c6186f4c"
   },
   {
    "file": "checks/AC-07/work/b2.txt",
    "sha256": "7f673215266d91da854e511a3ee685fec3052f3efc866536f0cdef7eaac7bb19"
   },
   {
    "file": "checks/AC-07/work/cert.pem",
    "sha256": "80624b3fbe1508f393eba75b5ad28b7389ef1692cf50e86a0cdb702eaf19cddc"
   },
   {
    "file": "checks/AC-07/work/h1.txt",
    "sha256": "7a1ef45458f48c66a49b0c0abc0b2b685d59e0f1aff1013c7d50b55cf80d7d5b"
   },
   {
    "file": "checks/AC-07/work/h2.txt",
    "sha256": "f148e55ad3d5bf8d9e6c82132ca9ea40d9cd8395879970e49dba0279aac3705a"
   },
   {
    "file": "checks/AC-07/work/hosts.log",
    "sha256": "c1804ff56439fa8770851c56a9d4fbe3133c3ca7b37478d9ebd0f420617f8689"
   },
   {
    "file": "checks/AC-07/work/hport.txt",
    "sha256": "6d05621ab7cb7b4fb796ca2ffbe1a141e0d4319d3deb6a05322b9de85d69b923"
   },
   {
    "file": "checks/AC-07/work/hspec.json",
    "sha256": "f0d440e2f275dce1e37abc22590fa9c4b5f4db82ba02ed6fb2c2cde211f45aab"
   },
   {
    "file": "checks/AC-07/work/key.pem",
    "sha256": "cb9e49d923dc35fab50c1c3b7185c9b88dba8b97d15f00316c2fd507231949ff"
   },
   {
    "file": "checks/AC-07/work/rport.txt",
    "sha256": "c30b92e1845392d22337143fb9c3da80ca8d5502daf443ee0a4d8d95bc68a203"
   },
   {
    "file": "checks/AC-08/01-feed-engine.log",
    "sha256": "c6fd01fe8c2362b8f75153b98742f11f1ba64bf8bb43665846c288bc5ea08f75"
   },
   {
    "file": "checks/AC-08/driver.sh",
    "sha256": "f35fda23cdc62adef80fbb6621f693ba22f7d50b19af77f1c661eb52d45b27f9"
   },
   {
    "file": "checks/AC-08/exit-codes.json",
    "sha256": "b5eb77bef1b22f08361c33221fe6b4c4ad136cca587a581f36d979be830e4a95"
   },
   {
    "file": "checks/AC-08/feed.json.txt",
    "sha256": "af69dfe34236356ba5557a4cf6439fd706ddef16492b705ace1d9d5f6215af6c"
   },
   {
    "file": "checks/AC-08/observed.txt",
    "sha256": "1a46817924b6558cc1cdeabdbc9c6c17be575cb1c8b6963a6cd94aca9e0ce50f"
   },
   {
    "file": "checks/AC-08/run.log",
    "sha256": "2477c16b80b6f1003c5abcea8bf7d63a34bd62b5a24f6b7251eaed1ac4e51dc2"
   },
   {
    "file": "checks/AC-08/work/cert.pem",
    "sha256": "2b328e2e80745dabe19da656429518b933cb4a4b8d541ca326065a4634a3af44"
   },
   {
    "file": "checks/AC-08/work/feed.json",
    "sha256": "d8ffd51e391c81f3fa9078701566f711ced881fd4e329975978e52a0eb278e7a"
   },
   {
    "file": "checks/AC-08/work/feeds.yaml",
    "sha256": "78c627de31e9d308992d1ef8ffc28fa4479fac4c3246130b7ce9add029ac929f"
   },
   {
    "file": "checks/AC-08/work/key.pem",
    "sha256": "294edbd2debcb1ab05b9b989afbf4e2e5af8e61d810e19518a7a9e66f32ac021"
   },
   {
    "file": "checks/AC-08/work/port.txt",
    "sha256": "760b7d823b070c90ce0d66ea598b07da16e0d09b501ec5d590b34c8134447b3e"
   },
   {
    "file": "checks/AC-08/work/spec.json",
    "sha256": "9bdbbb4675bee82c6e15ce635914542c39173e15bd14147637354703b8a17a09"
   },
   {
    "file": "checks/AC-08/work/standin.log",
    "sha256": "79a4796e3fe419e02290dce830820862cad5acffc6924b2565919b72d6db1ca5"
   },
   {
    "file": "checks/AC-08/work/state/items.json",
    "sha256": "34ca223903a09b796df1ec7dda37120275ffdebc9cfb60219198d6d74292f498"
   },
   {
    "file": "checks/AC-09/01-feed-engine.log",
    "sha256": "0b55a5d0bf751ec411ea6171d076916fe5ecabddf02ec1cc390c14bc6e7d7044"
   },
   {
    "file": "checks/AC-09/driver.sh",
    "sha256": "ee905f7595b6b70de99221444442431043ea9f01aee64a9c4ba8779747473457"
   },
   {
    "file": "checks/AC-09/exit-codes.json",
    "sha256": "bef8ba2bab7a69a875aee69b24e1e7cc4a997d3953338e945713818b1c150daf"
   },
   {
    "file": "checks/AC-09/feed.json.txt",
    "sha256": "48c5e908a32a5cd2854d6d650ea8e0fca966aa5555488e72b94618666cad8e92"
   },
   {
    "file": "checks/AC-09/observed.txt",
    "sha256": "6d4877b91d2f4895032bf426c13ad7623851fdc7a623758b5e73e857455e554a"
   },
   {
    "file": "checks/AC-09/run.log",
    "sha256": "f4f50ad7d726f6919c67c1b9b64eb451bc3672ca784365f341179e5baeccf20d"
   },
   {
    "file": "checks/AC-09/standin-requests.txt",
    "sha256": "2945edce4e2b2fb195f8ca8c9216391e3a047f741be3ce3d25242f0285f605fd"
   },
   {
    "file": "checks/AC-09/work/cert.pem",
    "sha256": "feb4462bb1b807cce9cdb1ea7ce80b9d6e8c78de280b595b92335fa64a49a479"
   },
   {
    "file": "checks/AC-09/work/feed.json",
    "sha256": "f7990594985b52bc4564b1b9adc37aec01971b4264d359871dbc3496e398864a"
   },
   {
    "file": "checks/AC-09/work/feeds.yaml",
    "sha256": "85a09424baac9a4383496cd31cc35bb77e7c3fa15af9717d141dcf77dd8abd10"
   },
   {
    "file": "checks/AC-09/work/key.pem",
    "sha256": "20a493b11d84e7083d515580dae2a614ed6b82c57c8d1090754578625e596fac"
   },
   {
    "file": "checks/AC-09/work/port.txt",
    "sha256": "aff4e2d83f96f41f56ed57e10e2f1222722f85071942b235bbf76ea4a0604919"
   },
   {
    "file": "checks/AC-09/work/spec.json",
    "sha256": "00b565275c6b0009f6c10dcf8a3434d5a1cbe1d99db2c91e7a4872212af3ac95"
   },
   {
    "file": "checks/AC-09/work/standin.log",
    "sha256": "188680fd3428878a4d6329d95f47e6766b64e6ac0af49e4c663be521f285e8c5"
   },
   {
    "file": "checks/AC-09/work/state/items.json",
    "sha256": "34ca223903a09b796df1ec7dda37120275ffdebc9cfb60219198d6d74292f498"
   },
   {
    "file": "checks/AC-10/01-curl.log",
    "sha256": "be17e57372c4f56e8a06d2f1d7966e3c2a08bb0d5e7fb6f1b6ea4f4785c4077e"
   },
   {
    "file": "checks/AC-10/02-curl.log",
    "sha256": "1ec2717a01e3e21884669f095ff31d7740f3563f62d2b1020a2d77e3c7ee8b93"
   },
   {
    "file": "checks/AC-10/driver.sh",
    "sha256": "04b734d0c8a8ea2338727b5775ed540fa9c6aa0acfb67d0a1a0a5abda1dc7aa7"
   },
   {
    "file": "checks/AC-10/exit-codes.json",
    "sha256": "c7b22067a431fad6e2bdb4fc76a0369759d210af4dab5efa5982605dea796576"
   },
   {
    "file": "checks/AC-10/host-requests.txt",
    "sha256": "ade4d6beb2c4637c69dab4035c1c0c4b53840647cfbc2a31b28a3756bbc3fc6a"
   },
   {
    "file": "checks/AC-10/observed.txt",
    "sha256": "0d9ea368976345c880d8a0cd142eea8a5337c25562a32ce89feee4a6a10a247c"
   },
   {
    "file": "checks/AC-10/redirect-headers.txt",
    "sha256": "e7eaadf2324bca70447de76e306d63e2c8f779d3c9913c936a96c9580dd51a3f"
   },
   {
    "file": "checks/AC-10/run.log",
    "sha256": "7c9b821ca147f72d76cec3d63499d1d86a5bade273dd789ff341cc12a3d9cf01"
   },
   {
    "file": "checks/AC-10/unreachable-headers.txt",
    "sha256": "7720869e6e6ae6cf072dad133de4337c2a63336a608d9103edd9b2acc4911bbf"
   },
   {
    "file": "checks/AC-10/work/b1.txt",
    "sha256": "7c551671fddca69054bcdf0648fb14279c6a29b8c5cb0c5dc7f1beb3b4681fe0"
   },
   {
    "file": "checks/AC-10/work/b2.txt",
    "sha256": "c3de9738c33d9c485e863a692d4f4de14e9fa83df06ec0930c3034f8c1ff55cf"
   },
   {
    "file": "checks/AC-10/work/cert.pem",
    "sha256": "b0474d68b8d8d3031103aca4a86c26ea55d4d0bb4c00a0ca51a5c398883f0288"
   },
   {
    "file": "checks/AC-10/work/h1.txt",
    "sha256": "424287f9974adaf0e5ae8b39d4fa1141f195e3491cff25fa777de3b99f8778d9"
   },
   {
    "file": "checks/AC-10/work/h2.txt",
    "sha256": "db350c2f6be5edeea4a881e76f64065b891e5cd34f94e3f44af1f2855271f70a"
   },
   {
    "file": "checks/AC-10/work/hosts.log",
    "sha256": "d76344074e476e455e68bf2d061d399e3ed9cde916825d33283bf1f551ab88f2"
   },
   {
    "file": "checks/AC-10/work/hport.txt",
    "sha256": "6d05621ab7cb7b4fb796ca2ffbe1a141e0d4319d3deb6a05322b9de85d69b923"
   },
   {
    "file": "checks/AC-10/work/hspec.json",
    "sha256": "d9e21df9dd74b022b01636c0d37ec91a13e50a51b4eeb896d564e529cb3a1ece"
   },
   {
    "file": "checks/AC-10/work/key.pem",
    "sha256": "7eeb314e18f43aa3e3f757d96ad6c270a3b09b9c55701d06daced1130f9044b2"
   },
   {
    "file": "checks/AC-10/work/rport.txt",
    "sha256": "167b5ef045185ef99d57485cd0a762781472be49b83547b9e96ee1fc1ea70186"
   },
   {
    "file": "checks/AC-11/01-feed-engine.log",
    "sha256": "5b0f55dc7166008f13a134f1660511841d67f6bbaac4bc854b14bdc0adc011f1"
   },
   {
    "file": "checks/AC-11/driver.sh",
    "sha256": "12b952cae7301887f1737584eb7d52c19f3b4d1daf792de718ed43790b7e56c3"
   },
   {
    "file": "checks/AC-11/exit-codes.json",
    "sha256": "1c3d611a8c1a75c343bb2e3424f21bd1c02901d7d075324eafa46120dc043a58"
   },
   {
    "file": "checks/AC-11/feed.json.txt",
    "sha256": "519253869a292f7a57976cb96722f5980d7c3eca0568acc9c1f06f3750476cbc"
   },
   {
    "file": "checks/AC-11/observed.txt",
    "sha256": "dcafd536f229dd3458a9ffcab62996feacf6e4c5efc97b2ffb7507590745a1da"
   },
   {
    "file": "checks/AC-11/run.log",
    "sha256": "a5ebefd983b0197031c8282830d0ffe77dae2af7dd7eb5572e995dd0aeb5aae3"
   },
   {
    "file": "checks/AC-11/standin-requests.txt",
    "sha256": "77931db66e406420539b74a4c5aad4f5d805f00d2a02eb71ff3ecc0ebb430304"
   },
   {
    "file": "checks/AC-11/work/cert.pem",
    "sha256": "4ecfff2e4800646291e863e65a7d6e39b2431f542d4d58caa8ea1060d04517b4"
   },
   {
    "file": "checks/AC-11/work/feed.json",
    "sha256": "404c73c9717a463c8efff1f19d9c5f455f06da263468b362f45825681c9b0f7f"
   },
   {
    "file": "checks/AC-11/work/feeds.yaml",
    "sha256": "c3667c28d0e057195f9c9718678addabc46bc24ebfc6d86e31d97daa4499fd89"
   },
   {
    "file": "checks/AC-11/work/key.pem",
    "sha256": "3cb27cd52301b39da0b12bdeb3261ffb6004a94e9f684730dcb368c5892ac274"
   },
   {
    "file": "checks/AC-11/work/port.txt",
    "sha256": "f86e4af40842494647b24a99cfaca8033b91937989d2b3f56b4327fe92d54bae"
   },
   {
    "file": "checks/AC-11/work/spec.json",
    "sha256": "a1e06ed6e4b44a2b2c3ad11c9ef010ce32f35143362fa2f1dc9235a521d48e19"
   },
   {
    "file": "checks/AC-11/work/standin.log",
    "sha256": "17c4c0b05a79ad2fe538e9ec06dbfaddc5663fa9b1652b2bb5aa3e2299bb0f39"
   },
   {
    "file": "checks/AC-11/work/state/items.json",
    "sha256": "34ca223903a09b796df1ec7dda37120275ffdebc9cfb60219198d6d74292f498"
   },
   {
    "file": "checks/AC-12/01-feed-engine.log",
    "sha256": "d1bcff92cb53c1114961092b28af018dbf37d23a0f392efe45f5dd1432fada1b"
   },
   {
    "file": "checks/AC-12/driver.sh",
    "sha256": "068391295884177b3d92ae4e118d4108ae7002065fd1b698263c6ca3528d840c"
   },
   {
    "file": "checks/AC-12/exit-codes.json",
    "sha256": "5f0dea4152d3d522cd4ec62784dbe9f81981b829b14651e198d38792b6c89648"
   },
   {
    "file": "checks/AC-12/feed.json.txt",
    "sha256": "1c901ee0b0c04624cfabeb8005ee955aab45b1778f109f777d93f44b3c656f7d"
   },
   {
    "file": "checks/AC-12/observed.txt",
    "sha256": "a4741a9b541429ffd73e680ee249c13a48a05b084bf74f835e58dfac952dfa33"
   },
   {
    "file": "checks/AC-12/run.log",
    "sha256": "bf492ad2cc70ef5e6332c93db63d408477e201ecf51d719129ff4051a457faa8"
   },
   {
    "file": "checks/AC-12/standin-requests.txt",
    "sha256": "ad534d0958ec15e4a4204fc8cffc1622d712d7979d42e812e45fa89ac4f30f79"
   },
   {
    "file": "checks/AC-12/work/cert.pem",
    "sha256": "48a8156c21c192a4c23ef6634a56f33f70221312462080d36bcf841d777caac9"
   },
   {
    "file": "checks/AC-12/work/feed.json",
    "sha256": "92f0fdf7f791d0adde64cb4fe825de3afde7a289bbbaa4e8752caa1ceb99d69e"
   },
   {
    "file": "checks/AC-12/work/feeds.yaml",
    "sha256": "9f5cdbfc1e8e8e3345629288392795fbc7d57142d6636d9f7a8d8877a073a007"
   },
   {
    "file": "checks/AC-12/work/key.pem",
    "sha256": "f6ee421748e19b2035890466179d753c30855fbd68bf6d7cdcb576baae5dada4"
   },
   {
    "file": "checks/AC-12/work/port.txt",
    "sha256": "9321aa7adce3f4248e4d9293391776d45ced17d047ef3fcc625b605d99761044"
   },
   {
    "file": "checks/AC-12/work/spec.json",
    "sha256": "3b1f223a30e2a38d619cdfaabb99b0197ef6e180d4e15ac1cd9e52791b093805"
   },
   {
    "file": "checks/AC-12/work/standin.log",
    "sha256": "da4afa8abe5f217970317e482cd0c995cd64d58dbec7445e11ad9c6c0cc143c7"
   },
   {
    "file": "checks/AC-12/work/state/items.json",
    "sha256": "34ca223903a09b796df1ec7dda37120275ffdebc9cfb60219198d6d74292f498"
   },
   {
    "file": "checks/AC-13/01-feed-engine.log",
    "sha256": "ba91d08b3f8e7de943b8672c2a90344efb6d5efc9bb93fd56ed981bd5ebe9076"
   },
   {
    "file": "checks/AC-13/driver.sh",
    "sha256": "acba6aa833fc4815eb3615e595c335575fdd1709571fec3a7182889496fa6d54"
   },
   {
    "file": "checks/AC-13/exit-codes.json",
    "sha256": "d091363a28d5d9093614ae8252b6c1608fcc9be42673f55269519b124f07b04f"
   },
   {
    "file": "checks/AC-13/feed.json.txt",
    "sha256": "1bcce7e248a10b7ff35dbf930205fbd6792aef1addc7358923a0906e79ebc1c2"
   },
   {
    "file": "checks/AC-13/observed.txt",
    "sha256": "65d0755ce8a2af25d2e0ea8e5f484a80ce770a937d0295facaac930548d05f2e"
   },
   {
    "file": "checks/AC-13/run.log",
    "sha256": "b7f87946388a7e670a297c63c0d33b4d3f22e6b4ff988fe33644ee7b707dda4a"
   },
   {
    "file": "checks/AC-13/work/cert.pem",
    "sha256": "87ac7ac95919474e5e20aba1ac567c17fe899455a6126a5d9ac82e295c93b472"
   },
   {
    "file": "checks/AC-13/work/feed.json",
    "sha256": "1909246b024ec4f457d383da1f583c8f9a501c1ed156112bb02824e2be447807"
   },
   {
    "file": "checks/AC-13/work/feeds.yaml",
    "sha256": "2427f8feb4b096ebf6dc52356e56d0209b5f032d002248b3c0650258bca0e9c8"
   },
   {
    "file": "checks/AC-13/work/key.pem",
    "sha256": "de09a5399479fa26c607689ffba552592efd5185add5ce5471e2d559aba4434e"
   },
   {
    "file": "checks/AC-13/work/port.txt",
    "sha256": "519b920baf1bfc104d8a948f0e1c2838a20f5487450c4d647c9e04f09c65053e"
   },
   {
    "file": "checks/AC-13/work/spec.json",
    "sha256": "3231cd1a21eaade8e622c2f57e69e8ed99544776a00699c87a913681fef869e4"
   },
   {
    "file": "checks/AC-13/work/standin.log",
    "sha256": "806bc6093b5bbfcb17cc51dcad68b41956686d6666cccc3a5bbd76b309c01416"
   },
   {
    "file": "checks/AC-13/work/state/items.json",
    "sha256": "262eabbd9473491e19ad15b1ab5c56ac51305aa2cfc24999a4806c1e1ac44339"
   },
   {
    "file": "checks/AC-14/01-feed-engine.log",
    "sha256": "0de047105faa2734bb2d32e3e97b16728212cb50f35958804c72c415a8a01ce3"
   },
   {
    "file": "checks/AC-14/driver.sh",
    "sha256": "39a03044ec5ac580fc1db0d75b9f3be910348e4590476029a33b5efcc7c42ff0"
   },
   {
    "file": "checks/AC-14/exit-codes.json",
    "sha256": "ae1066c63e0a9802e857c36d4752301585ae5a7394f5091403ae2e8d4ea35c8a"
   },
   {
    "file": "checks/AC-14/feed.json.txt",
    "sha256": "c7bf09efdc0afc71fb3aa1cc09d43d6176f01e96b4974931bc1d9310c389f079"
   },
   {
    "file": "checks/AC-14/observed.txt",
    "sha256": "e529ca113380953be88edb2c0c255a2e6ba9fc38fe964c95f38cfa15028849b4"
   },
   {
    "file": "checks/AC-14/run.log",
    "sha256": "f323b565ea71a7cf2ced6f342e5d410bb8cb3d657c7ae6758fc7caf36d5c432f"
   },
   {
    "file": "checks/AC-14/standin-requests.txt",
    "sha256": "dda0fa0c89a6a3d72a12b73aebc0b71d217f53fb4ccc4d929cd119b51792ab0e"
   },
   {
    "file": "checks/AC-14/work/cert.pem",
    "sha256": "dab01adf1206ea1f986d1ce64713a8e150d2eb7facf9046c403f7eb8f072a233"
   },
   {
    "file": "checks/AC-14/work/feed.json",
    "sha256": "f57cc1dfb2b5f1b2c6af6d29cd715b16cbeea80f097092608a686dd1422f8989"
   },
   {
    "file": "checks/AC-14/work/feeds.yaml",
    "sha256": "356feb0ce5770815fe978843eb61dce859e756efc4bd9467d25119e0b4fda11e"
   },
   {
    "file": "checks/AC-14/work/key.pem",
    "sha256": "a1ef76d1b110174b3bfe24765b0c9af30d07fa64d32fcef4dd62f5ac15d12f14"
   },
   {
    "file": "checks/AC-14/work/port.txt",
    "sha256": "2de1d6d98dfcd4fbacab8c1844e79ee21fab37e5f12c0533b0bcde44b72208ca"
   },
   {
    "file": "checks/AC-14/work/spec.json",
    "sha256": "5587a4f9ae20ebb357438a2456692e388ab8d7fffb0344dce2171ef5f314beae"
   },
   {
    "file": "checks/AC-14/work/standin.log",
    "sha256": "4d7a9490de7dcacf7bc8c3bb1e766871670da40b361f61e32110565b61a2bf9b"
   },
   {
    "file": "checks/AC-14/work/state/items.json",
    "sha256": "59e8aa2feab3bb6504eaba4b1398e96483107d3478c3281fa18a77a6e6f4b044"
   },
   {
    "file": "checks/AC-15/01-feed-engine.log",
    "sha256": "9897b543c9333129e483c563ef148df4806f4ef989e6ba8215cf9648db0c5bf7"
   },
   {
    "file": "checks/AC-15/check-links-output.txt",
    "sha256": "b61a341105094a3f5d46bac183c6b33f0e7becd0f7030da238d3f160eacc0d4a"
   },
   {
    "file": "checks/AC-15/driver.sh",
    "sha256": "4719f158774cbc13060249423d534b4274d2197dc8c9c24a0f2005f9e87707e3"
   },
   {
    "file": "checks/AC-15/exit-codes.json",
    "sha256": "ba559774d184220802daab0ec3151b5bad097f831e9116dc4016086dcf5ac8e3"
   },
   {
    "file": "checks/AC-15/observed.txt",
    "sha256": "6ecbfb6b41722a077d55ef50a2399f80a21595192b9d16634088438a77e76a3c"
   },
   {
    "file": "checks/AC-15/run.log",
    "sha256": "b3713d8d462f1f58a82ca3d6b67c44f096dae1bd44717b5915a6d689ea93b080"
   },
   {
    "file": "checks/AC-15/standin-requests.txt",
    "sha256": "6d4ac9c423efb804cc1f9eff4fe3c59fe0b621c4d1b6f486c176dab385561f23"
   },
   {
    "file": "checks/AC-15/work/cert.pem",
    "sha256": "ae4cbde64915d4b692c4c396078bf62bb276566573cf59e74a17ed601fd7b15e"
   },
   {
    "file": "checks/AC-15/work/feeds.yaml",
    "sha256": "580fd31522595b7206b60f0ec4e1ae0efe55344387fec86febeddc57c4bcb1c2"
   },
   {
    "file": "checks/AC-15/work/key.pem",
    "sha256": "e9d2f1aa341f2fa6bdea270567d244258ff7037229d9d654faf24dca07e3b293"
   },
   {
    "file": "checks/AC-15/work/port.txt",
    "sha256": "591f819327556f2989c8ba53a7604e604a63a14df1db6a80ca973b7cde258b09"
   },
   {
    "file": "checks/AC-15/work/spec.json",
    "sha256": "9d7a184c517ee0b189a42e892c2bf782b51aaea4bbf339bc700313c08fcfcf3e"
   },
   {
    "file": "checks/AC-15/work/standin.log",
    "sha256": "4fcbaca6b533170940641b770e0d3e0227dbc124fea5deabefaaa304e1b2a391"
   },
   {
    "file": "checks/AC-16/01-sh.log",
    "sha256": "f42bd4c2a424a1dfd7d9f8407de081c07eff37dfd13aa5ce1f3368cbb216cdae"
   },
   {
    "file": "checks/AC-16/driver.sh",
    "sha256": "3a5f407d8b5fd38cb478168014a652e36fc36b14ec66db5a8b1b466c835f47ac"
   },
   {
    "file": "checks/AC-16/exit-codes.json",
    "sha256": "42f07b5fa2350b1402c00de4582da6a22582eac82f06e44ee28aeb70a7ab9fee"
   },
   {
    "file": "checks/AC-16/observed.txt",
    "sha256": "89d2c271897eb2fd624865e797275b7cc1fe3202904988160e331133eeded185"
   },
   {
    "file": "checks/AC-16/output.txt",
    "sha256": "258ebf6dd1b0fe1f4db8c70162d276e2979371f04be7788aacb2b6e82a32a99d"
   },
   {
    "file": "checks/AC-16/run.log",
    "sha256": "32fda484cf5d31c8cfd98b6b0132db4cf19b12c3b6d04ba44aeb89ab5294f3da"
   },
   {
    "file": "checks/AC-16/work/feeds.yaml",
    "sha256": "c1505c3e917180e2f6295421661e69223d826944a0001acb8ba272dcb8c9fcf4"
   },
   {
    "file": "checks/AC-16/work/interests.md",
    "sha256": "5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2"
   },
   {
    "file": "checks/AC-17/01-sh.log",
    "sha256": "64ceea2ceeb71bb6ae379c887089a1208b8f61fe0a13febca548eb42565a4924"
   },
   {
    "file": "checks/AC-17/driver.sh",
    "sha256": "65ff33bbc1dd80f13fd45d13e500131fc5fb8a2554b733e6dd1cb09e4717aafe"
   },
   {
    "file": "checks/AC-17/exit-codes.json",
    "sha256": "d359af08434c0404d14dc2bbdd9befe5a40574149b0284b0c07ec084eb6dd4f2"
   },
   {
    "file": "checks/AC-17/observed.txt",
    "sha256": "dc764593c64cc8b18b211985c58a2cd89b2cc8f0b5c452f8fc6c34a64df05372"
   },
   {
    "file": "checks/AC-17/output.txt",
    "sha256": "7039859d520e70302362b74118023cd68aa5fb98aa6bb2d9dcd191963df09afe"
   },
   {
    "file": "checks/AC-17/run.log",
    "sha256": "5dbc26e48ae1e4ecc58a9b6ffaa2dc46226367ac3f6f9bb3a2a60cf8425996bb"
   },
   {
    "file": "checks/AC-17/work/feeds.yaml",
    "sha256": "4343d946e92f04cef43c6053be1580b99d98a63e9eec7f59d99f836005324144"
   },
   {
    "file": "checks/AC-17/work/interests.md",
    "sha256": "5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2"
   },
   {
    "file": "checks/AC-18/01-sh.log",
    "sha256": "f6c1cefa665a124d96088dcc19e1c82c985885f670eaba454c9b71ed61313c45"
   },
   {
    "file": "checks/AC-18/02-sh.log",
    "sha256": "96b945a7e2b5d86b806fb99d4ec95ef6c5ae2ac33242dc7352d6773d8225c268"
   },
   {
    "file": "checks/AC-18/03-sh.log",
    "sha256": "5acd816537dbe8bc913593f20a06aa78b56185fc0b984c6ba7e16945edfdb23e"
   },
   {
    "file": "checks/AC-18/04-sh.log",
    "sha256": "96b945a7e2b5d86b806fb99d4ec95ef6c5ae2ac33242dc7352d6773d8225c268"
   },
   {
    "file": "checks/AC-18/05-sh.log",
    "sha256": "96b945a7e2b5d86b806fb99d4ec95ef6c5ae2ac33242dc7352d6773d8225c268"
   },
   {
    "file": "checks/AC-18/driver.sh",
    "sha256": "c5af76fbe6887b1dcb98633826a96368159064bf166e2bc2165d37c2b33e7af0"
   },
   {
    "file": "checks/AC-18/exit-codes.json",
    "sha256": "7928acbbeceba1cbe182d6463b7e9433cc6a1106238b3c1a8a9fbeabac8c87d7"
   },
   {
    "file": "checks/AC-18/observed.txt",
    "sha256": "ed242798e2ff0ff408b8b823aa4a432b0b977c115aec87ac8f107ea5b135f2be"
   },
   {
    "file": "checks/AC-18/output-1.txt",
    "sha256": "7f71194f9c680c004627606604c311f3c7db96a03ba95f18d674a75a6484fcb8"
   },
   {
    "file": "checks/AC-18/output-2.txt",
    "sha256": "7f71194f9c680c004627606604c311f3c7db96a03ba95f18d674a75a6484fcb8"
   },
   {
    "file": "checks/AC-18/output-3.txt",
    "sha256": "7f71194f9c680c004627606604c311f3c7db96a03ba95f18d674a75a6484fcb8"
   },
   {
    "file": "checks/AC-18/output-4.txt",
    "sha256": "7f71194f9c680c004627606604c311f3c7db96a03ba95f18d674a75a6484fcb8"
   },
   {
    "file": "checks/AC-18/output-5.txt",
    "sha256": "7f71194f9c680c004627606604c311f3c7db96a03ba95f18d674a75a6484fcb8"
   },
   {
    "file": "checks/AC-18/run.log",
    "sha256": "ff940ca664cac1d0c83af24ebe0cda0dfee23e74fa309b68113e9275816cfaf7"
   },
   {
    "file": "checks/AC-18/work/feeds.yaml",
    "sha256": "7cc558f53e5d837c5346ae2a47763a6dce206cd9d9230bcb955c82461f7a8b16"
   },
   {
    "file": "checks/AC-18/work/interests.md",
    "sha256": "5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2"
   },
   {
    "file": "checks/AC-19/01-sh.log",
    "sha256": "9ae03e8207724547df1bbbf0bb695ae924d2a620982edbe05711c83c3f0c268d"
   },
   {
    "file": "checks/AC-19/driver.sh",
    "sha256": "d4363a7d69037c36dd6f8187eeeddf6ef6a58f5feb87a27fdb9d76e79b9867db"
   },
   {
    "file": "checks/AC-19/exit-codes.json",
    "sha256": "1f78b6474ddff7c49be2a2c24acdf03a137479430e9777f411e77dd6b89be182"
   },
   {
    "file": "checks/AC-19/observed.txt",
    "sha256": "5b5b95ab7105a32f98f12d0544fe92c15211506a906b6ca499e7c819761ec5c2"
   },
   {
    "file": "checks/AC-19/output.txt",
    "sha256": "15010ac823cb72ff4e858291a3c56af8e0ef73494dd9e9faa4825038197f7af7"
   },
   {
    "file": "checks/AC-19/run.log",
    "sha256": "07313900c97e7292ec66250db6cf30a6c517d81561fe7190f3fa80e5d44eccca"
   },
   {
    "file": "checks/AC-19/work/feeds.yaml",
    "sha256": "3c13ef327a21eee729652b24d040bed2d214850da2aa57da9522c489648bf9a4"
   },
   {
    "file": "checks/AC-19/work/interests.md",
    "sha256": "5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2"
   },
   {
    "file": "checks/AC-20/01-feed-engine.log",
    "sha256": "b606f25ab3e6485e14eeabcd7de3ffd8eb5ffab3652786c1980a4a697d285467"
   },
   {
    "file": "checks/AC-20/02-feed-engine.log",
    "sha256": "8fa97ac3c1afe961e86725477cba218ac9b3d340a9eefa012adff7c13a2c2616"
   },
   {
    "file": "checks/AC-20/driver.sh",
    "sha256": "d8bcd15dfed769c7120f75366a5008fc409852183babc996811fc166622254e5"
   },
   {
    "file": "checks/AC-20/exit-codes.json",
    "sha256": "07f12b72cd7f29b52877dd3f10bc1c5b8fde92da6ca62dca4f40bcdd0af1539d"
   },
   {
    "file": "checks/AC-20/feed.json.txt",
    "sha256": "be4a82c07e327d916d028a79b275ac2c7b3255ff4a3a95d7d49450c24e939b7c"
   },
   {
    "file": "checks/AC-20/observed.txt",
    "sha256": "8a123a9b6c9d76f74cd3fee76f1411d4561d7f9fbd6114247ce8fa07223de38d"
   },
   {
    "file": "checks/AC-20/run.log",
    "sha256": "077d55cffb84f9505f5de09c846eac960ffddbd6a7608ed96c9d86aacd6bd8d9"
   },
   {
    "file": "checks/AC-20/work/cert.pem",
    "sha256": "56344feb1ab55384e026d2c853f9a33a145c7e9a081583d8a081afb4d7ef6374"
   },
   {
    "file": "checks/AC-20/work/feed.json",
    "sha256": "cc1bbb735793496bb3bb3dc69fb9927f69a32afb141c664303bb1931e8341ec5"
   },
   {
    "file": "checks/AC-20/work/feeds.yaml",
    "sha256": "e841cbdaaa55e1ba4270afa35c4ad45e032735285777a3078485615098d5068c"
   },
   {
    "file": "checks/AC-20/work/interests.md",
    "sha256": "5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2"
   },
   {
    "file": "checks/AC-20/work/key.pem",
    "sha256": "ce7196e7488d05ce6bdf54797af2ab9f0deed9dfe2bb24100394b9d168a55376"
   },
   {
    "file": "checks/AC-20/work/port.txt",
    "sha256": "d06604bf85d6531701c6ecdf3ffeef9a80f38902986db2bf6316d8effeb9cff3"
   },
   {
    "file": "checks/AC-20/work/spec.json",
    "sha256": "d082e77eab3437361b95264db90ce1d9f333d3d90f3c39c469303758a815f0fc"
   },
   {
    "file": "checks/AC-20/work/standin.log",
    "sha256": "2ee5f08c714267ddfcc21cd0b4bc23bd8864fad7bc3228441467042e0ad4a1e2"
   },
   {
    "file": "checks/AC-20/work/state/items.json",
    "sha256": "0507914ec3906a5c37c0d0241c832c4673e07bd541fc7e2e41b564882b1658b0"
   },
   {
    "file": "checks/AC-21/01-sh.log",
    "sha256": "b45e76a367b05fa61dcd3d79b2752ca0b3d87803a6b217d6b5be13dbd29489c2"
   },
   {
    "file": "checks/AC-21/driver.sh",
    "sha256": "73b799640c21f475149573fd059879e9fcd5122eb5f24d1854f2fdcd1173cb6e"
   },
   {
    "file": "checks/AC-21/exit-codes.json",
    "sha256": "91b807ca2d898874ef06c8d8fe6f95f5e77a78901a4cbf050ddf2ebc8b0ff87f"
   },
   {
    "file": "checks/AC-21/observed.txt",
    "sha256": "c134ca546286f6d6098d4a03ceed8cdfb6f2794786ef77d5128c60677765f966"
   },
   {
    "file": "checks/AC-21/output.txt",
    "sha256": "f99f77cd9d6d9f47b0582b964323fdd22e7963544245b6c5968a0a98a383a8a9"
   },
   {
    "file": "checks/AC-21/run.log",
    "sha256": "07285c8014497753fe039dc4f99f9c710146b1d99a5d688252539675e3e9bdd8"
   },
   {
    "file": "checks/AC-21/work/proj/feeds.yaml",
    "sha256": "5bdb597b7331064231f60b770fa71f22088841ac263e3b94cebc4dd0a50cec9b"
   },
   {
    "file": "checks/AC-21/work/proj/interests.md",
    "sha256": "5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2"
   },
   {
    "file": "checks/AC-21/work/proj/web/src/relay/relay-feeds.json",
    "sha256": "0958825f64648b609a6dd5bc6c7d7534bbb75f25d9a866a5c61fcb38c2b11e82"
   },
   {
    "file": "checks/AC-22/01-sh.log",
    "sha256": "0e89c9882944d239955c8c98d06d01a3f81fc23519d68f7ea8cc7f6f2e2f2f8f"
   },
   {
    "file": "checks/AC-22/driver.sh",
    "sha256": "50b41c81f88567ecf3900833500ac363b52b327a967d0643e64d0218db986855"
   },
   {
    "file": "checks/AC-22/exit-codes.json",
    "sha256": "dc1ee40d6a61fd067d470e7cc4eed20c147ac60696b9b62cb96b294e070df3dd"
   },
   {
    "file": "checks/AC-22/observed.txt",
    "sha256": "9c66fd937980f25e1790e8ce3f658e3f1a0648a23e21b9cece61764f7926db2b"
   },
   {
    "file": "checks/AC-22/output.txt",
    "sha256": "fbd59a6209408f32499bd2f126c914c6091d8b9c4339e8fd6396d4dfc0122eee"
   },
   {
    "file": "checks/AC-22/run.log",
    "sha256": "4c70169116322afd66d5d4411966cec8d3db7b266458eff33bd3426029e31a7a"
   },
   {
    "file": "checks/AC-22/work/proj/feeds.yaml",
    "sha256": "2dcddb2030487594cb65550f80d95e9fa8fe59ae80f2a3189f267eba37155ea0"
   },
   {
    "file": "checks/AC-22/work/proj/interests.md",
    "sha256": "5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2"
   },
   {
    "file": "checks/AC-22/work/proj/web/src/relay/relay-feeds.json",
    "sha256": "007db3a7d7041a2c8f72f9181d167cad28029c1a990f6f98627a421221526f72"
   },
   {
    "file": "checks/AC-23/01-sh.log",
    "sha256": "64e27bf63a3363bec4646ae64bda6e4cca991aea0d75c72fa4dda4bede1a8f20"
   },
   {
    "file": "checks/AC-23/driver.sh",
    "sha256": "c16a605e48fe5b57b9d19abde4a8f38244f5840043142fc0784952f62232b910"
   },
   {
    "file": "checks/AC-23/exit-codes.json",
    "sha256": "8c09fff1f6c55572f4c39b20f80f353e8f56aa30a413c8e8984b0cfa3b7eed16"
   },
   {
    "file": "checks/AC-23/facts.txt",
    "sha256": "169f78e9f2be22d71d1dce1cdc89eb7865540a61affbffc1065e514fc91c97ed"
   },
   {
    "file": "checks/AC-23/observed.txt",
    "sha256": "e8994958afca9e94b9b84e732f74c1aa07df4b9aafff816e88147f28138d9a62"
   },
   {
    "file": "checks/AC-23/output.txt",
    "sha256": "6e39a5e2ad66c69f342c31f1fb270f9dedb2baf2194e6166527089233c7fca4f"
   },
   {
    "file": "checks/AC-23/run.log",
    "sha256": "28707f966aacf7b88b35750eef117d003928447ef5bd6cf102c1ec4cf0157817"
   },
   {
    "file": "checks/AC-24/01-bash.log",
    "sha256": "7e49e847f0ee49811f5bac67390cf4a3e15c85087c4376ec4815d4ff47a07cd3"
   },
   {
    "file": "checks/AC-24/02-bash.log",
    "sha256": "3f1b3d19aee2dc422f8c7165617fae03ec15cca34a1a26601a025534d44c2ff3"
   },
   {
    "file": "checks/AC-24/deployment-files.txt",
    "sha256": "a13c59afdd93992920762368004f132d1e6d6811d300b5986671ea5ed3b1c302"
   },
   {
    "file": "checks/AC-24/driver.sh",
    "sha256": "129ffca9b6e536ad9f6332d9cb87adbc0582a426597e2bdf61935be6f052ee8b"
   },
   {
    "file": "checks/AC-24/exit-codes.json",
    "sha256": "37bb025a46f3c3f8027183da80a22bb06704d3e4bfcd699b95c106ecc15d9603"
   },
   {
    "file": "checks/AC-24/observed.txt",
    "sha256": "2872b8f3ecc705c7440f074a02e670b940c813cc9026830121ab5f483f571b2f"
   },
   {
    "file": "checks/AC-24/run.log",
    "sha256": "8988f357e65b44bcc61d2520c920685d7c8821d1eb0208994cfd200afe88e111"
   },
   {
    "file": "checks/AC-24/vc-config.json.txt",
    "sha256": "6f70e7a9ae0d6d3d748f18beceb6c2e5e54a3cfde6d932b9629ff88741e30856"
   },
   {
    "file": "checks/AC-24/work/out/.vercel/output/config.json",
    "sha256": "02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84"
   },
   {
    "file": "checks/AC-24/work/out/.vercel/output/functions/api/relay.func/index.js",
    "sha256": "5408269a92257dfae80341356e3087f2e41af45bf4f9ebf17f87741412badcee"
   },
   {
    "file": "checks/AC-24/work/out/.vercel/output/static/index.html",
    "sha256": "079b76d4733cd2a3a9e24bdc954b435e08c7a74b1169d1c139700e36414ab22c"
   },
   {
    "file": "checks/AC-24/work/site/index.html",
    "sha256": "079b76d4733cd2a3a9e24bdc954b435e08c7a74b1169d1c139700e36414ab22c"
   },
   {
    "file": "checks/R1/tests.log",
    "sha256": "db2ec94e0a0a6169659d36e258e6d72361e8aaabc8624537606da0d54677413d"
   },
   {
    "file": "checks/R10/tests.log",
    "sha256": "939287ba4fb30676e7ddc8691997866a9bd72eba5b9cab6f2dd59659ff6e3cc7"
   },
   {
    "file": "checks/R11/tests.log",
    "sha256": "f23e1fe4233346ff942f211799364b7bec4b36263ee955963c3998f366cd42ae"
   },
   {
    "file": "checks/R12/tests.log",
    "sha256": "7c1820149d379b1b59f7be820253dba0c3d998a02147bcc807e352c6a804635f"
   },
   {
    "file": "checks/R13/tests.log",
    "sha256": "8b8bbdd788d47fb603b1ee96fd3a911a9cd4b04eda9057da93cc33f0dec93f73"
   },
   {
    "file": "checks/R2/tests.log",
    "sha256": "4b8322b25ef1f705e2b71f5b4b2f708d9788b37b69decd2d5211936a6fd22519"
   },
   {
    "file": "checks/R3/tests.log",
    "sha256": "5c80244fa2f0d93816971e4640fe97340bfab59be8a76d0f940dae033acbd400"
   },
   {
    "file": "checks/R4/tests.log",
    "sha256": "7f73fb7392b8dc9b9390a353db3e0645ad187edd5b8e12f7572900bfeea7242b"
   },
   {
    "file": "checks/R5/tests.log",
    "sha256": "d3ca2c61d1b3c181ee8e6d6e5e458067d9c8ba188a3ecac9e131f300528d98c6"
   },
   {
    "file": "checks/R6/tests.log",
    "sha256": "bbbacbef577bca69b7a57b4d2879c3580fbc45fe2df22d4eceb16a026263f065"
   },
   {
    "file": "checks/R7/tests.log",
    "sha256": "102291a998ebdecc25668d33e60d049a89405365d8c38eaf51c31a8a29cd6930"
   },
   {
    "file": "checks/R8/tests.log",
    "sha256": "560ce0f905b6feb221aebf6b123b69098c14d49c8970dacf9015b187cbb060fb"
   },
   {
    "file": "checks/R9/tests.log",
    "sha256": "733d44330e378789bda1855b2a8ed5509569096ee616dc1e5bf3ee58da3cfbcd"
   },
   {
    "file": "common.sh",
    "sha256": "a81056a46b9d27bfe8bf01f61084f8fe369451850f2cead63676bbe3fe301963"
   },
   {
    "file": "contract-check.log",
    "sha256": "4b71ea1239cf9d1b0af11e41d4271c9b33125dc667e1a9bc170d506964b8de89"
   },
   {
    "file": "hoststub.py",
    "sha256": "d8bbd0c5580d77d60926c413572469c92255e67a79824f42873e2f54d92eba60"
   },
   {
    "file": "mkcfgline.py",
    "sha256": "bcbfc88b1f1275677280bc2f0a1a4cd6dd20d2c6a8a3d15a3d24b1dd26f20f2e"
   },
   {
    "file": "relayrun.cjs",
    "sha256": "cb130fd171781bfb63dfae53bc51f1b124b8e56df01b48de31c361f73ea19c97"
   },
   {
    "file": "standin.py",
    "sha256": "985f7190093667bc1fc7e30b1bc9aef7f29887158f2c4eb1900c33a2bbaa2338"
   },
   {
    "file": "test-suite.log",
    "sha256": "c80ed7dce149bfaf8347adc51ad443bfd0af3e419956f8828e58e571eb2c515a"
   },
   {
    "file": "tests-run.log",
    "sha256": "c80ed7dce149bfaf8347adc51ad443bfd0af3e419956f8828e58e571eb2c515a"
   }
  ],
  "head": "ae882e10dd3529890fd8449ab72d005f9227cff3",
  "status": "PASS"
 },
 "version": 2
}
```
