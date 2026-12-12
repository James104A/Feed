# Change record: LOCAL-005

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-005
- Title: SLICE-005: No duplicates and no junk
- Slice: SLICE-005, revision 1
- Epic: EPIC-002
- Spec: specs/slices/SLICE-005-no-duplicates-and-no-junk.md
- Risk tier: Medium
- App type: web

## Why

> # Intent: No duplicates and no junk
>
> - **Ticket:** LOCAL-005 (local)
> - **Slice:** SLICE-005 at specs/slices/SLICE-005-no-duplicates-and-no-junk.md
> - **Mode:** Interactive (Product Studio, approved by a product manager)
> - **PRD:** PRD-01 (sha256 &lt;redacted>), lines 51-61
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** The same story shows up from several sources, and junk posts waste the reader's few minutes.
> - **Who it is for:** Reader
> - **Success looks like:** Each story appears once with '+N sources', and no junk or low-score posts appear.
>
> ## Goal ancestry
>
> - **Goal:** Each visit leads with something new and ends naturally within a few minutes.
> - **Epic:** EPIC-002: The best stuff rises to the top
> - **Ticket:** LOCAL-005: No duplicates and no junk
> - **Slice:** SLICE-005: Each story appears once and junk is left out.
>
> ## Constraints
>
> - Duplicates must never show twice (INV-01).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Ordinary product behavior on public content.
>
> ## Deferred work
>
> - Judging quality against the reader's interests (SLICE-006)
> - Per-source filters and keyword mutes in the page (SLICE-017)

## Effects on shipped behaviour

Shipped rules read at commit `fe55ec4482c48f823f00d07f066c6e3477284512`.

- None: this slice changes no shipped behaviour.

## Plan

Tasks, in the plan's order:

- T01 [test] 'load_config' reads an optional whole-number 'min_score' on a source in 'feeds.yaml' onto 'Source.min_score' (50 stays 50); a source without it gets 'None'; a 'kind: reddit' source is still skipped — 'engine/tests/test_slice005_config.py' (FR-04) (done)
- T02 [impl] Add 'min_score: int | None = None' to '_RawSource' and 'Source' and pass it through in 'load_config' — 'engine/src/feed_engine/config.py' (FR-04) (done)
- T03 [test] 'normalize_source': an entry whose description holds "Points: 51" and "# Comments: 7" (the Hacker News feed format) gets 'score' 51 and 'comments' 7; an entry without them gets 'None' for both; an entry titled "[removed]" or "[deleted]" (any letter case), or whose plain-text description is exactly… (cut) (done)
- T04 [impl] Add 'score: int | None = None', 'comments: int | None = None', 'removed: bool = False', 'picture_only: bool = False' and 'also_covered_by: tuple[str, ...] = ()' to 'Item', and set the first four in '_item' as T03 describes — 'engine/src/feed_engine/normalize.py' (FR-04, FR-05) (done)
- T05 [test] 'canonical_link': "https://www.example.com/trade?utm_source=x" and "https://example.com/trade/" give the same key; "WWW.Example.com" equals "example.com"; the tracking parameters 'utm_*', 'fbclid', 'gclid', 'mc_cid', 'mc_eid', 'igshid', 'ref' and 'ref_src' are dropped while other query parameters a… (cut) (done)
- T06 [test] 'headlines_match': "Steelers trade for star receiver" and "Steelers trade for a star receiver" 3 hours apart match; word sets sharing exactly 60% (3 of 5 distinct words) match and 50% do not; words are compared case-insensitively with punctuation ignored; the same headline exactly 24 hours apart ma… (cut) (done)
- T07 [test] 'clean_items', with 'now' and a 36-hour window: a removed post and a picture-only post are left out (FR-05); with 'min_score' 50, scores 49 is left out and 50 and 51 are kept, and a post with unknown score is kept (FR-04); items older than the window are left out before merging, so a stale copy nev… (cut) (done)
- T08 [impl] New module 'clean.py' with pure functions 'canonical_link', 'headlines_match' and 'clean_items(items, *, min_scores, now, window_hours)': drop removed and picture-only posts and posts scored below their source's 'min_score'; drop items outside the window; collapse a source's repeated canonical link… (cut) (done)
- T09 [test] One parameterized test over every case in 'spec.json' 'decision_matrix.cases' (rules R1 to R4, 8 cases), each run through 'run_refresh' with sample RSS from a fake fetcher, a fixed 'now', a source "Under Test" with 'min_score' 50 and a "Kept Source" whose entry the case may duplicate (same canonica… (cut) (done)
- T10 [test] AC-01: through 'main(["refresh", "--sample-feeds", ...])' with a fixed '--now', "Example Sports" linking "https://www.example.com/trade?utm_source=x" and "Example Daily" linking "https://example.com/trade/": the feed file has one item for the trade, its 'also_covered_by' has one entry naming the ot… (cut) (done)
- T11 [test] AC-02: through 'run_refresh', "Steelers trade for star receiver" with "Points: 900" and "Steelers trade for a star receiver" with "Points: 120", from two sources, published 3 hours apart: one item remains, from the 900-point source, with 'engagement.score' 900 and the other source in 'also_covered_… (cut) (done)
- T12 [test] AC-03: through 'run_refresh' with a 36-hour window, two sources with the same headline published 30 hours apart: both items appear, each with an empty 'also_covered_by' — 'engine/tests/test_slice005_scenarios.py' (AC-03, FR-02) (done)
- T13 [test] AC-04: through 'main(["refresh", ...])' with a 'feeds.yaml' whose source has 'min_score: 50' and sample posts with "Points: 49" and "Points: 51": only the 51-point post is in the feed file — 'engine/tests/test_slice005_scenarios.py' (AC-04, FR-04) (done)
- T14 [test] AC-05: through 'run_refresh', a source with one post titled "[removed]", one post linking "https://i.redd.it/cat.jpg" and one ordinary post: only the ordinary post appears — 'engine/tests/test_slice005_scenarios.py' (AC-05, FR-05) (done)
- T15 [impl] Run 'clean_items' in 'run_refresh' between reading the sources and 'select_items', with each source's 'min_score'; in 'build_feed', write each item's 'also_covered_by' as a list (empty when none) and 'engagement' as '{"score", "comments"}' when either is known, else 'null' — 'engine/src/feed_engine… (cut) (done)
- T16 [test] AC-01 on the page: with a schema-valid fixture (checked with 'feedSchemaErrors') holding one item whose 'also_covered_by' is ["Example Daily"], its card shows "+1 sources"; an item whose 'also_covered_by' lists three names shows "+3 sources"; an item with an empty or missing 'also_covered_by' shows… (cut) (done)
- T17 [impl] Add optional 'also_covered_by?: string[]' to 'FeedItem' (the structural check stays as it is; a value that is not an array of text counts as none) and show "+&lt;n> sources" in the card's meta row when it has one or more names — 'web/src/features/feed/feed.ts', 'web/src/features/feed/FeedCard.tsx' (FR… (cut) (done)
- R1-T01 [test] Reproduce review finding 1: a 5000-digit 'Points:' and 'Comments:' number in one entry's summary must not stop the refresh; the source's other entries still appear (FR-04) — 'engine/tests/test_slice005_scenarios.py' (done)
- R1-T02 [impl] Treat a 'Points:' or 'Comments:' number longer than 9 digits as unknown instead of crashing on it (FR-04) — 'engine/src/feed_engine/normalize.py' (done)
- R1-T03 [refactor] Fix lint: shorten the long line in normalize.py's comment and the new test's docstring (E501); no behavior change (FR-04) — 'engine/src/feed_engine/normalize.py' (done)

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

Review loop 0, at commit `e397400394352f13ceb4fc5f68fbdb42d72f591a`, recorded 2026-11-25T14:58:24+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-2/ac01-screen.png (SHA-256 `988d96bcbb2d89fda68ed3c5f9d36b51dd1ed10055e99ee4b7b99ee11c775b38`); evidence/previous-2/ac01-trace.zip (SHA-256 `2d9c60d933da2c505377c4b9d9e6b8387371f75cb43283e5a96e1bb98a80e56f`); evidence/previous-2/consumer-run.log (SHA-256 `3f907220d4f87d9eb25f3e76746b0929c1737c94b067b81e406a2b8a1ba8dc04`).
- AC-02 (scenario): pass. Evidence: evidence/previous-2/ac02-screen.png (SHA-256 `683ff521d663ffe49d5992d11ed482196d4753f27eb5ab8b1fcee32d509df6ef`); evidence/previous-2/consumer-run.log (SHA-256 `3f907220d4f87d9eb25f3e76746b0929c1737c94b067b81e406a2b8a1ba8dc04`).
- AC-03 (scenario): pass. Evidence: evidence/previous-2/ac03-screen.png (SHA-256 `e3b09bdafbfcda6528b67c92d498b62a5e8007b5a69a488515c421f53f06aa96`); evidence/previous-2/consumer-run.log (SHA-256 `3f907220d4f87d9eb25f3e76746b0929c1737c94b067b81e406a2b8a1ba8dc04`).
- AC-04 (scenario): pass. Evidence: evidence/previous-2/ac04-screen.png (SHA-256 `fe5ed9c91d2d43217d146d756192aebb07c046a1a9d32ec7e6c2fd5b5c4aa4ea`); evidence/previous-2/consumer-run.log (SHA-256 `3f907220d4f87d9eb25f3e76746b0929c1737c94b067b81e406a2b8a1ba8dc04`).
- AC-05 (scenario): pass. Evidence: evidence/previous-2/ac05-screen.png (SHA-256 `2da37b1705da82c430b2a3dd50c7e4128e9c6f72db884a7da559a909c1717e16`); evidence/previous-2/consumer-run.log (SHA-256 `3f907220d4f87d9eb25f3e76746b0929c1737c94b067b81e406a2b8a1ba8dc04`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/previous-2/consumer-run.log (SHA-256 `3f907220d4f87d9eb25f3e76746b0929c1737c94b067b81e406a2b8a1ba8dc04`); evidence/previous-2/neighbour1-screen.png (SHA-256 `04a19817f3642a76e09da89e80bfb6a87517ff854badb6ddae0a7b6ffadb1a7f`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/previous-2/consumer-run.log (SHA-256 `3f907220d4f87d9eb25f3e76746b0929c1737c94b067b81e406a2b8a1ba8dc04`); evidence/previous-2/neighbour2-screen.png (SHA-256 `61d2d54cd81932d179efcfbb26a8c9ff16febaa01a1124f6196892a428550187`).
- R1 (matrix rule): pass. Evidence: evidence/previous-2/consumer-run.log (SHA-256 `3f907220d4f87d9eb25f3e76746b0929c1737c94b067b81e406a2b8a1ba8dc04`); evidence/previous-2/r1-screen.png (SHA-256 `3353de46f95f65d12a38e4681d03bf371ba44caf26bbc62283ffd0e70bfa3c11`); evidence/previous-2/r1b-screen.png (SHA-256 `1d362bcd2f676099e7e59ee48cf4ab8cc4a92551f03d3af3b9ec1877044a7f4e`).
- R2 (matrix rule): pass. Evidence: evidence/previous-2/consumer-run.log (SHA-256 `3f907220d4f87d9eb25f3e76746b0929c1737c94b067b81e406a2b8a1ba8dc04`); evidence/previous-2/r2-screen.png (SHA-256 `aa3dd059e8f6c0f1320e818ac5f52b3c710dba4cc2a1ebb2ab3c16d99aff67fb`); evidence/previous-2/r2b-screen.png (SHA-256 `6dcea5b61b87a7fd04d0583796156f8269147102b4e07848bcc7a971608b4214`).
- R3 (matrix rule): pass. Evidence: evidence/previous-2/consumer-run.log (SHA-256 `3f907220d4f87d9eb25f3e76746b0929c1737c94b067b81e406a2b8a1ba8dc04`); evidence/previous-2/r3-screen.png (SHA-256 `a862ae91e47d556219990137ced69eca0ce37b967aaba7f5cf0d83db225f26d9`).
- R4 (matrix rule): pass. Evidence: evidence/previous-2/consumer-run.log (SHA-256 `3f907220d4f87d9eb25f3e76746b0929c1737c94b067b81e406a2b8a1ba8dc04`); evidence/previous-2/r4-screen.png (SHA-256 `923aa2cc2ada8c67f48e78abb47e40d9a5f8d8b0b4a181906a9e0ecbe75ce58d`).

Shipped scenarios of neighbouring slices proven again, read at commit `63b5de6cb954ff913ef57316638252a906af218b`:

- NEIGHBOUR-1: SLICE-001 AC-01 "Recent items from two sources become one newest-first feed" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-001 AC-02 "A broken source does not stop the feed" (this slice depends on it): pass.

Other evidence files from this run:

- evidence/previous-2/ac02-trace.zip (SHA-256 `e3c3e00072b37d5d888212468ace52e8c52925358e1963a41a85a262425f2663`)
- evidence/previous-2/ac03-trace.zip (SHA-256 `569ba80ac3a3e1c2e865517e3b58da071325519d58fb319d4ac935de12a81226`)
- evidence/previous-2/ac04-trace.zip (SHA-256 `d268743e08c11a591f69169352583ba6b56050ff5c37ee21bc52c09e30a2b0a9`)
- evidence/previous-2/ac05-trace.zip (SHA-256 `9920fceb9a6f307d7225e5b2acb2fe69bdfe17f4192b5ebe9575a2a400f2277c`)
- evidence/previous-2/browser.cjs (SHA-256 `cad24f9539b47af6e1c1b52dd3c79f34b83e61fbaa8d9166f0d8499395e42193`)
- evidence/previous-2/contract-check.log (SHA-256 `27d59b1562ea60706d5296b31a32b94f363853ad73509ca4dd417796ed45401e`)
- evidence/previous-2/driver.py (SHA-256 `4641cdac15a475bf2666dd5b04491c62b4d26150717534e95a112047eed68d94`)
- evidence/previous-2/neighbour1-trace.zip (SHA-256 `47a4f7d47f5a72114aa3e6b89590b637500d358002ea7b4a8158ff9cb508f108`)
- evidence/previous-2/neighbour2-trace.zip (SHA-256 `623a3d6fa2cb53d354fcb446ff1a2783cb229cce722621f572ac63d432ee0a12`)
- evidence/previous-2/r1-trace.zip (SHA-256 `74d08549c95276433fd82af60aeea9e221dff3229839d4e2599e42a28d00b8ae`)
- evidence/previous-2/r1b-trace.zip (SHA-256 `86a2f696a6ae5aab1ce34d0b486e8a4cf0fd3cfa07107f0ebd9ca97278d04ea9`)
- evidence/previous-2/r2-trace.zip (SHA-256 `ec4799718fd9f43fce92a8464f47867a592deee08a54ad8a3bbc978d5342e203`)
- evidence/previous-2/r2b-trace.zip (SHA-256 `53ce38555e6da3c6c5b83598cf1065285cd56632a82c684b24bc2d19b0504980`)
- evidence/previous-2/r3-trace.zip (SHA-256 `9d163631b9292fba6ce193d877888e35d000136cf05897a0356da9b0928f2a7f`)
- evidence/previous-2/r4-trace.zip (SHA-256 `d74ccbe31217530fa1ddbcb76a3f7c514d00735d1a91464b2545b48e1236a0a2`)
- evidence/previous-2/run2-cases.json (SHA-256 `e2e61fd6110cb553dda792f1e588c550256d667a6d02de5a1e826668e56298f8`)
- evidence/previous-2/run2-cases/ac01/feed.json (SHA-256 `efcf8e0412028c54d2016d032a89a90d01737fa615e8d8f561ff5f68b6bf39c4`)
- evidence/previous-2/run2-cases/ac01/feeds/example-daily.xml (SHA-256 `c34446ed52cc7d49975fdf46d79655e7b413874a813ebc2ff4b7b7964d75def3`)
- evidence/previous-2/run2-cases/ac01/feeds/example-sports.xml (SHA-256 `2c3b0926e93490b98c8d0195fb232f510d97ae83829a51c9af14c51964207b60`)
- evidence/previous-2/run2-cases/ac01/sources.yaml (SHA-256 `4c36121de742c803ce5a44ec4fb476cc9ff41a6dc8e519be3a726cac45601235`)
- evidence/previous-2/run2-cases/ac02/feed.json (SHA-256 `7cabe1c4ab994028228dd5d47ce1802105ce67b45bd715bf5d98d2fae3869368`)
- evidence/previous-2/run2-cases/ac02/feeds/src-a.xml (SHA-256 `4bd8c091d67fa03c6ac3063e67b0ecd15195f49fb4b577f13582e523057797d3`)
- evidence/previous-2/run2-cases/ac02/feeds/src-b.xml (SHA-256 `585305ad543e5866eebff0d2d69eb1ee68a2e4a8267fdcd28c118e336497467c`)
- evidence/previous-2/run2-cases/ac02/sources.yaml (SHA-256 `c6f9532c440b2a4e914c9638a38ae6890749fd6f8b33de1b9ac26fbae9bbf900`)
- evidence/previous-2/run2-cases/ac03/feed.json (SHA-256 `0d997f710e4f42b933c097bb95af5e3d85f72ac9a82bd42177097c4784db4c28`)
- evidence/previous-2/run2-cases/ac03/feeds/src-a.xml (SHA-256 `cce1140f3ef09785e8afb2acd73ce0a0807dfd2ce875307828e279fc8c6b7ef1`)
- evidence/previous-2/run2-cases/ac03/feeds/src-b.xml (SHA-256 `52c978ec5f0dfecddd2792511e2381fab89644f1e0584a3d17250d3433b752d7`)
- evidence/previous-2/run2-cases/ac03/sources.yaml (SHA-256 `7e997262b29a9983e07daa5ed5f84adb44353e3accdcd4d33ac93abe6fdf39e4`)
- evidence/previous-2/run2-cases/ac04/feed.json (SHA-256 `888ba01eb6880b9698f8bc9639d498d29d216f3bed949309759332f9ebb409c3`)
- evidence/previous-2/run2-cases/ac04/feeds/forum.xml (SHA-256 `728e7c6ef250420f71be362fbe3a508f42d3db8d59153c7760294485e24ebd06`)
- evidence/previous-2/run2-cases/ac04/sources.yaml (SHA-256 `07db950b78eb93b78ca683456d21113408bbd464d6cc8c0e6ed7b9461fa7b2e8`)
- evidence/previous-2/run2-cases/ac05/feed.json (SHA-256 `82c83cc32bd7ab2fc2ea724afea9da2c873b9f84047edfb396a1b71261551e9b`)
- evidence/previous-2/run2-cases/ac05/feeds/forum.xml (SHA-256 `753639e9d6d65f3dd1c387fa310b9c1d46834341f4bde19d415531725419c105`)
- evidence/previous-2/run2-cases/ac05/sources.yaml (SHA-256 `fc616ff67c9b0e1c75b180e9aa1c64d10496631eb6cc0d82d236b81bd6ae847b`)
- evidence/previous-2/run2-cases/neighbour1/feed.json (SHA-256 `5096155de490bd3a113a3c6388c1e590ae43fcf143bce478767e3d32bf43c53d`)
- evidence/previous-2/run2-cases/neighbour1/feeds/example-blog.xml (SHA-256 `be08784cdaea71831e6af08e9062baddfe5643108fd2395a88001377579349bd`)
- evidence/previous-2/run2-cases/neighbour1/feeds/example-sports.xml (SHA-256 `b5063e9cceba36833a24bcff2c134fce32f6450119a5e07b2c807139b66ffacc`)
- evidence/previous-2/run2-cases/neighbour1/sources.yaml (SHA-256 `fedac31227f5d5c6af2a79563ce2f0bfca729408e442cab1170286b377d32291`)
- evidence/previous-2/run2-cases/neighbour2/feed.json (SHA-256 `1db76c9184ace76b5afbc1ffb0f46ee3a093801fb39f0c82e18efb948e577ebf`)
- evidence/previous-2/run2-cases/neighbour2/feeds/broken-feed.xml (SHA-256 `17702fc28e83c56f2b9cd455a62c468cc1a13ff191c775fdd5ac26c582c41f87`)
- evidence/previous-2/run2-cases/neighbour2/feeds/example-blog.xml (SHA-256 `bf3a2c17c4be5654b099376ea70f581ff93b87d46a94a37cbb5b46b3d824f1a5`)
- evidence/previous-2/run2-cases/neighbour2/sources.yaml (SHA-256 `2733c44e218dbc9fb8cb845a7c0924d3f1d0e45e1f606e85ca0e485856807aa1`)
- evidence/previous-2/run2-cases/r1/feed.json (SHA-256 `dd2e9a62e0aaba9e9c0b16921c70bf624c1c8e72aacb96291db7aef90b8836b1`)
- evidence/previous-2/run2-cases/r1/feeds/forum.xml (SHA-256 `84e55a220350546cddb780381a3dc66a48e2f036faa84019d465546b51cbc039`)
- evidence/previous-2/run2-cases/r1/sources.yaml (SHA-256 `c97ec3301b3e3af5de17c030238c158616022cad1c4f02b1dac7f9cb70477948`)
- evidence/previous-2/run2-cases/r1b/feed.json (SHA-256 `96b0350747860e98a45642923307c7e1a01c0551557857bd8fb8cb16b33d2929`)
- evidence/previous-2/run2-cases/r1b/feeds/forum.xml (SHA-256 `8656a665c377b6d840e00cabc444461b6fcd29386beac377f41f8f45bd575c0d`)
- evidence/previous-2/run2-cases/r1b/feeds/main.xml (SHA-256 `c4610aa137b2262ccf1e5096f4cb87ead15e731a0fc2185eff47962ab2f2b933`)
- evidence/previous-2/run2-cases/r1b/sources.yaml (SHA-256 `3469cf53d7a72c97c3047c44feee9353054f78e7caea639c7dd9036474971cbd`)
- evidence/previous-2/run2-cases/r2/feed.json (SHA-256 `2606743b9d5d6325736ae0c13c75ac311e56358dfd06a57383ad47c6267412f1`)
- evidence/previous-2/run2-cases/r2/feeds/forum.xml (SHA-256 `54810b0949d2c11952039c25281c5eeea9c117d3b4132173b64b642ec4b58006`)
- evidence/previous-2/run2-cases/r2/feeds/main.xml (SHA-256 `c5cf679da87f345576bbad80edc13154e84f748bbce088cf9a910a50078ac715`)
- evidence/previous-2/run2-cases/r2/sources.yaml (SHA-256 `3469cf53d7a72c97c3047c44feee9353054f78e7caea639c7dd9036474971cbd`)
- evidence/previous-2/run2-cases/r2b/feed.json (SHA-256 `a9d78254edd152d569d9b2e8a56ce3f1eda6bee49cc8655316c0badb66cf543f`)
- evidence/previous-2/run2-cases/r2b/feeds/forum.xml (SHA-256 `3cf343987a087ed6ddd288e1f6f4a0d282be91db3da4bb00f4ba076b2cf90cf1`)
- evidence/previous-2/run2-cases/r2b/sources.yaml (SHA-256 `fb4175a5868733f61798eae59410da050bbbdb9923ba50516a1b2e25550b6448`)
- evidence/previous-2/run2-cases/r3/feed.json (SHA-256 `ea034313290770a47e0d14092a11d03876ee871277208a1b4a6e42886ff3aaf9`)
- evidence/previous-2/run2-cases/r3/feeds/main.xml (SHA-256 `61e5543c2d2ffd160e763f2f067f5edf5a1f71be16dff7887de62478badd6cc1`)
- evidence/previous-2/run2-cases/r3/feeds/other.xml (SHA-256 `145e235e124d260be81fe39aeaf6444286594dd41fbd4285feaef2b7c5b033d7`)
- evidence/previous-2/run2-cases/r3/sources.yaml (SHA-256 `c8d31021e5f23ecc1f63d3b47cdac8de82c0e51259aacb653fa1ae10155a0599`)
- evidence/previous-2/run2-cases/r4/feed.json (SHA-256 `ca6cdf726645d9b1cd56add3465c69024bbff04ae46111eda349421efd9c2113`)
- evidence/previous-2/run2-cases/r4/feeds/main.xml (SHA-256 `24a086181d48cef63946238d01a5fcbb8c1b59cdaaee9e2a7c596c2d314d05e6`)
- evidence/previous-2/run2-cases/r4/sources.yaml (SHA-256 `5c671d6dcb21f980a24c7ed17cad45cce5e7acdb58461aeee9fe70dd5c14d5bd`)
- evidence/previous-2/test-suite.log (SHA-256 `f6c5aac1778e467a714822834882a95d7e0388b82f4ca76f2a7f48aa443a7523`)

### Run 2 of 2: PASS

Review loop 1, at commit `ecc24eac301f595f993ffeb4437031f32b6b0f6d`, recorded 2026-11-25T15:07:04+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/ac-01-same-link-one-card.png (SHA-256 `8d82e818a512d71f0d35b20ae011d6de5b4853dfba5a865b8ca7386ef6faad44`); evidence/engine-run.log (SHA-256 `f2b9845c2574e3db3b91eb7114847dfb3a186f718191bb2f354c90f439bd858e`).
- AC-02 (scenario): pass. Evidence: evidence/ac-02-near-identical-headline.png (SHA-256 `c7f7f2884b005d9d7ca323458be5c59595db740423481d4690eb2b2d406365b3`); evidence/engine-run.log (SHA-256 `f2b9845c2574e3db3b91eb7114847dfb3a186f718191bb2f354c90f439bd858e`).
- AC-03 (scenario): pass. Evidence: evidence/engine-run.log (SHA-256 `f2b9845c2574e3db3b91eb7114847dfb3a186f718191bb2f354c90f439bd858e`).
- AC-04 (scenario): pass. Evidence: evidence/engine-run.log (SHA-256 `f2b9845c2574e3db3b91eb7114847dfb3a186f718191bb2f354c90f439bd858e`).
- AC-05 (scenario): pass. Evidence: evidence/engine-run.log (SHA-256 `f2b9845c2574e3db3b91eb7114847dfb3a186f718191bb2f354c90f439bd858e`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/engine-run.log (SHA-256 `f2b9845c2574e3db3b91eb7114847dfb3a186f718191bb2f354c90f439bd858e`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/engine-run.log (SHA-256 `f2b9845c2574e3db3b91eb7114847dfb3a186f718191bb2f354c90f439bd858e`).
- R1 (matrix rule): pass. Evidence: evidence/engine-run.log (SHA-256 `f2b9845c2574e3db3b91eb7114847dfb3a186f718191bb2f354c90f439bd858e`).
- R2 (matrix rule): pass. Evidence: evidence/engine-run.log (SHA-256 `f2b9845c2574e3db3b91eb7114847dfb3a186f718191bb2f354c90f439bd858e`).
- R3 (matrix rule): pass. Evidence: evidence/engine-run.log (SHA-256 `f2b9845c2574e3db3b91eb7114847dfb3a186f718191bb2f354c90f439bd858e`); evidence/r3-headline-merge-card.png (SHA-256 `3401ae36a962e4c600d2e72077463632201f84b4ae6f85f3470d9b82f72c722e`).
- R4 (matrix rule): pass. Evidence: evidence/engine-run.log (SHA-256 `f2b9845c2574e3db3b91eb7114847dfb3a186f718191bb2f354c90f439bd858e`); evidence/r4-solo-card-no-label.png (SHA-256 `f6267bc7cddebbb4daef612b1dcd224e02fe9df144a1d892ace010ec53dac3ba`).

Shipped scenarios of neighbouring slices proven again, read at commit `90f8da2d9a91c2c784a88f4313b9c5f75bac4ad2`:

- NEIGHBOUR-1: SLICE-001 AC-01 "Recent items from two sources become one newest-first feed" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-001 AC-02 "A broken source does not stop the feed" (this slice depends on it): pass.

Other evidence files from this run:

- evidence/browser-driver.py (SHA-256 `3458b79bec090a827767032b16c5c51d8d8acf0de9be86f5e1be182aa1264031`)
- evidence/browser-run.log (SHA-256 `66b93e4962b70274ffd6ce539ffb295610cb053a7b696e6094c8515cf32023bb`)
- evidence/contract-check.log (SHA-256 `6eb90c97b374c3d31db96ae68265bf08dd902591a9c02d8ff3d41ecd2e007470`)
- evidence/engine-driver.py (SHA-256 `4927f22c304229c98a26ecd45c15ca980aa4cb440349b8717e2938cf59855d29`)
- evidence/shots.cjs (SHA-256 `9b8d5f3d98594da1aae70b64c8b0f0af0530eeb5642a5a4fc626688357fd89a4`)
- evidence/site/s-ac01/assets/main-BO1E3czQ.js (SHA-256 `75ba528fca41dca50ebc2aab980fbb1d45a2590dacee6d5cfa98dbd679b7fe62`)
- evidence/site/s-ac01/assets/main-XnW7ebvy.css (SHA-256 `1bfc8ccee0854547ca169fc92878ff0b2f90da01112d4b156ce1629f11f3c555`)
- evidence/site/s-ac01/data/feed.json (SHA-256 `1e29e9ff576d19df3e62bcfa0305482497d16c6b3c4fcde32c971d35be0a3eae`)
- evidence/site/s-ac01/icons/icon-192.png (SHA-256 `0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38`)
- evidence/site/s-ac01/icons/icon-512.png (SHA-256 `3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed`)
- evidence/site/s-ac01/index.html (SHA-256 `063ef0ee9c43fd40fd3210da92efb4b5aafc1e9d3b3df57268eb705f80ad114e`)
- evidence/site/s-ac01/manifest.webmanifest (SHA-256 `f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810`)
- evidence/site/s-ac01/sw.js (SHA-256 `4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b`)
- evidence/site/s-ac02/assets/main-BO1E3czQ.js (SHA-256 `75ba528fca41dca50ebc2aab980fbb1d45a2590dacee6d5cfa98dbd679b7fe62`)
- evidence/site/s-ac02/assets/main-XnW7ebvy.css (SHA-256 `1bfc8ccee0854547ca169fc92878ff0b2f90da01112d4b156ce1629f11f3c555`)
- evidence/site/s-ac02/data/feed.json (SHA-256 `143f7219bb900d33302f133817548d64c81671fa04b76a66ae52610a5bac6277`)
- evidence/site/s-ac02/icons/icon-192.png (SHA-256 `0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38`)
- evidence/site/s-ac02/icons/icon-512.png (SHA-256 `3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed`)
- evidence/site/s-ac02/index.html (SHA-256 `063ef0ee9c43fd40fd3210da92efb4b5aafc1e9d3b3df57268eb705f80ad114e`)
- evidence/site/s-ac02/manifest.webmanifest (SHA-256 `f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810`)
- evidence/site/s-ac02/sw.js (SHA-256 `4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b`)
- evidence/site/s-r3/assets/main-BO1E3czQ.js (SHA-256 `75ba528fca41dca50ebc2aab980fbb1d45a2590dacee6d5cfa98dbd679b7fe62`)
- evidence/site/s-r3/assets/main-XnW7ebvy.css (SHA-256 `1bfc8ccee0854547ca169fc92878ff0b2f90da01112d4b156ce1629f11f3c555`)
- evidence/site/s-r3/data/feed.json (SHA-256 `119e8440efe35b538d16dce09c08926539352836959f32cc71bfeb904ef0ea63`)
- evidence/site/s-r3/icons/icon-192.png (SHA-256 `0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38`)
- evidence/site/s-r3/icons/icon-512.png (SHA-256 `3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed`)
- evidence/site/s-r3/index.html (SHA-256 `063ef0ee9c43fd40fd3210da92efb4b5aafc1e9d3b3df57268eb705f80ad114e`)
- evidence/site/s-r3/manifest.webmanifest (SHA-256 `f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810`)
- evidence/site/s-r3/sw.js (SHA-256 `4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b`)
- evidence/site/s-r4/assets/main-BO1E3czQ.js (SHA-256 `75ba528fca41dca50ebc2aab980fbb1d45a2590dacee6d5cfa98dbd679b7fe62`)
- evidence/site/s-r4/assets/main-XnW7ebvy.css (SHA-256 `1bfc8ccee0854547ca169fc92878ff0b2f90da01112d4b156ce1629f11f3c555`)
- evidence/site/s-r4/data/feed.json (SHA-256 `df72429a8981828e698fc7ce36de85bc6cc607ca89c7ccc5f8f639d2f6d80a6b`)
- evidence/site/s-r4/icons/icon-192.png (SHA-256 `0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38`)
- evidence/site/s-r4/icons/icon-512.png (SHA-256 `3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed`)
- evidence/site/s-r4/index.html (SHA-256 `063ef0ee9c43fd40fd3210da92efb4b5aafc1e9d3b3df57268eb705f80ad114e`)
- evidence/site/s-r4/manifest.webmanifest (SHA-256 `f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810`)
- evidence/site/s-r4/sw.js (SHA-256 `4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b`)
- evidence/test-suite.log (SHA-256 `bf204e962b5ecae5637ab78ea4f9fa70956dbb3d288e183d40fa46c7255c20d6`)
- evidence/video-ac-01-same-link-one-card/&lt;email> (SHA-256 `37190a5ae82f6028b98c1facf52368bf2ce12f55cb9e2d8829eb57676d921209`)
- evidence/work/AC-01/feed.json (SHA-256 `1e29e9ff576d19df3e62bcfa0305482497d16c6b3c4fcde32c971d35be0a3eae`)
- evidence/work/AC-01/feeds.yaml (SHA-256 `1349a660a7ad6605f8e22fdba77be34c10db6b986ca79b18f1fb415ed3216e4c`)
- evidence/work/AC-01/samples/example-daily.xml (SHA-256 `9fbdff16dcf089db6e66eb8ab3fe96808d8815b5a176091a8c727084abb3af98`)
- evidence/work/AC-01/samples/example-sports.xml (SHA-256 `ddd269dd62c77cc78e9cdf2388e69370b04a9042214837eb8dc96fdaef782987`)
- evidence/work/AC-02-mirror/feed.json (SHA-256 `f8c5e61c4251430a6a9f0e7593cc3430da7556f2bcbfe01a184bc4a1c1914729`)
- evidence/work/AC-02-mirror/feeds.yaml (SHA-256 `a931c67ddb9b61e269fc125da53d3d3f92c8223e9a76951e3fe0c08619b1f961`)
- evidence/work/AC-02-mirror/samples/steel-a.xml (SHA-256 `9ff487bd98e9dfc4d52abec8df9ce7e412e6aabe0700e934ad69c35ebd55a854`)
- evidence/work/AC-02-mirror/samples/steel-b.xml (SHA-256 `2469540aad776630c0972abed4f3b3c75642be8901218ed697f260862663edaa`)
- evidence/work/AC-02/feed.json (SHA-256 `143f7219bb900d33302f133817548d64c81671fa04b76a66ae52610a5bac6277`)
- evidence/work/AC-02/feeds.yaml (SHA-256 `a931c67ddb9b61e269fc125da53d3d3f92c8223e9a76951e3fe0c08619b1f961`)
- evidence/work/AC-02/samples/steel-a.xml (SHA-256 `d17f335880309d3c92879b96445e47dd3c23339c259a48d13b6156a6df2be91e`)
- evidence/work/AC-02/samples/steel-b.xml (SHA-256 `a6d5a37b8c2ab028e450221f82d04372a9a4323f2f2ecdb36400dd3e1ef79d64`)
- evidence/work/AC-03/feed.json (SHA-256 `914c4fbeb1a554729c5961ca41864be504d505fb423d4d7f7221649e65cb10b0`)
- evidence/work/AC-03/feeds.yaml (SHA-256 `405e1064704e0a98c3d762e3529a15313b057838d1255634c46d725afc1a235a`)
- evidence/work/AC-03/samples/far-a.xml (SHA-256 `5007abd2596ab3db2dcb588649252f6bd4a8807b31362e96584673fbf06cb494`)
- evidence/work/AC-03/samples/far-b.xml (SHA-256 `0632239038e8f76cbb62bee5172b855c79f75d583c2cee452e8db4a4f7eae335`)
- evidence/work/AC-04/feed.json (SHA-256 `68784ce5ce511ebce323ccf4b7e45da8bf4cdd02037bdae542fb8e42aa89a563`)
- evidence/work/AC-04/feeds.yaml (SHA-256 `7e6b90c384af31cbd4eaf9c042e8c667f0a157c759de631a4a12ba27ad85ca9a`)
- evidence/work/AC-04/samples/scored.xml (SHA-256 `5f8d5760174629c0e04e7af4a5df58a550ae89c147005200ba86595d3976463e`)
- evidence/work/AC-05/feed.json (SHA-256 `ac4ac0e6799aa9d24157402a8c900f97f5b1690e47c18c867a162f93cc04fcd4`)
- evidence/work/AC-05/feeds.yaml (SHA-256 `b348c0da7b40e648e294d604c4eaaf010c4d835285f26cb96222a3634337ccc0`)
- evidence/work/AC-05/samples/junk.xml (SHA-256 `a30adf0c622b3c05357b98a505b8bdc603668101014e947e8d7e5c9bc7fd1d62`)
- evidence/work/NEIGHBOUR-1/feed.json (SHA-256 `c208e6bd33a12a67eba11e70577d874a393a9435d815d60f8c5e01841a25f251`)
- evidence/work/NEIGHBOUR-1/feeds.yaml (SHA-256 `9eb022deaf1cad26975e31b65ca979ca60eacdc1d0b48e602cded34ad7d164a5`)
- evidence/work/NEIGHBOUR-1/samples/example-blog.xml (SHA-256 `3d20c44bbf5107cc95d43248ae298a1273b2c8b085d8e5e9573ec1b502378045`)
- evidence/work/NEIGHBOUR-1/samples/example-sports.xml (SHA-256 `61b344540108a16e56a85fb92970140fbea78a2763255c0f98c1749a3c863151`)
- evidence/work/NEIGHBOUR-2/feed.json (SHA-256 `d7bb7560652c89c79b949b9fe7de744c86d3ec20ffbc3c23d8f048441bbaa8cb`)
- evidence/work/NEIGHBOUR-2/feeds.yaml (SHA-256 `297c3378f6eeb68396184d3f4ace052b584bd01eea82368d9bc9b1de4f640f41`)
- evidence/work/NEIGHBOUR-2/samples/broken-feed.xml (SHA-256 `23cb4eabf0a927fe19ad08375e7215684eafe65ea393c46090c4f90dd0791883`)
- evidence/work/NEIGHBOUR-2/samples/example-blog.xml (SHA-256 `bcd3b591ffdf694a5e01d493f5c39e010161dfb5edaa9f82d2d120255e391d94`)
- evidence/work/R1/feed.json (SHA-256 `54a29abab80ff272ac931fc535677c640eb7bf75ba17333ec9d9c9314f7262b5`)
- evidence/work/R1/feeds.yaml (SHA-256 `afca13bb300db06fae2232f0d8c9352ddfee9b875cc5101db21e895b27a0ab2c`)
- evidence/work/R1/samples/r1-junk.xml (SHA-256 `d0aa037396a238aaf9bc97a2f8ef312469d9ce36efda5f8856cd641fffb77775`)
- evidence/work/R1/samples/r1-keep.xml (SHA-256 `177d48497e13cd0ec90fa2a3d1881c5b29a1a9ffed7e9dd6f85b8ec8a7a00ba8`)
- evidence/work/R2/feed.json (SHA-256 `133df1c0bfcc329c021e4e0588484b7b5f2194c11ae277741d394d683b85a128`)
- evidence/work/R2/feeds.yaml (SHA-256 `ad50f2756c57cd32251ae85e7318ddd25cc482beb562c3be70ae9b9655cd0abf`)
- evidence/work/R2/samples/r2-keep.xml (SHA-256 `ad00f909eb95968ed50d9488c768719542a244f8fc377e1221c8bd1811c931df`)
- evidence/work/R2/samples/r2-low.xml (SHA-256 `b9867371c4fedc1d64d0fdca1e93394ebf38e3e3a011b0e74c6b4eb3a08bfb66`)
- evidence/work/R3/feed.json (SHA-256 `119e8440efe35b538d16dce09c08926539352836959f32cc71bfeb904ef0ea63`)
- evidence/work/R3/feeds.yaml (SHA-256 `a60879df29934c338265cd94e53952682ecad80d2a8170301d06d4f18d1bb59d`)
- evidence/work/R3/samples/r3-a.xml (SHA-256 `728b343f5c0039635c9232c868daac1e6790dcc5c047de54c25dfe88ff8df50b`)
- evidence/work/R3/samples/r3-b.xml (SHA-256 `b82592f959107699211cd02bf4018557c5f6c1f24bffdad904c8b35855f18f4a`)
- evidence/work/R4/feed.json (SHA-256 `df72429a8981828e698fc7ce36de85bc6cc607ca89c7ccc5f8f639d2f6d80a6b`)
- evidence/work/R4/feeds.yaml (SHA-256 `0d44d85ed18874340836fa109ba91feca174084ef3b4d1d322144708c6a9c0a2`)
- evidence/work/R4/samples/r4.xml (SHA-256 `ce736496b286d6602cb588830960f772ce7ac92c4502e982c14d73f63dd580dc`)

## Review

### Round 1: REJECTED

Risk tier Medium; 2 approvals, 2 needed; reviewed commit `e397400394352f13ceb4fc5f68fbdb42d72f591a`; decided 2026-11-25T15:01:07+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: REJECT

Findings:

- architecture, note, important: **Window cutoff and same-source link dedupe now exist in both clean_items and select_items** clean_items re-implements two rules that selection.select_items already applies (drop items published before now - window_hours; keep only the first-listed entry for a repeated (source_id, link)), the latter now on canonical links. select_items is deliberately left unchanged by the plan, and the behaviour is consistent today, so this is not a blocker. But the two copies can drift (for example if the window boundary or the dedupe key changes in one place only), and select_items's link dedupe is now unreachable in practice after clean. Consider, in a later ticket, leaving the window and per-sou… (cut) File: engine/src/feed_engine/clean.py:134.
- architecture, note, nit: **headlines_match is only used by tests** clean_items calls _same_story directly on precomputed word sets, so the public headlines_match wrapper has no caller in production code; it exists because the plan names it and the tests exercise it. Harmless, but it is a second entry point to the same rule. File: engine/src/feed_engine/clean.py:90.
- architecture, note, nit: **Summary text is parsed twice per entry** _item runs to_plain_text over the whole summary (to read Points, Comments and the removed mark) and then again, cut to the teaser length, for the summary field. Parsing once with the full length and slicing for the teaser (rstrip after the cut, as to_plain_text does) would avoid the second pass and the two near-identical calls. File: engine/src/feed_engine/normalize.py:87.
- architecture, note, nit: **http and https forms of one link get different keys** canonical_link keeps the scheme as the plan decided, so http://example.com/a and https://example.com/a are not merged by link (INV-01 says no two items for the same story link). Headline matching will usually catch them, but not when headlines differ. The spec names only tracking parts, www and a trailing slash, so this is within the plan; worth a later grooming decision. File: engine/src/feed_engine/clean.py:69.
- product, note, important: **Headline merging chains, so two items more than 24 hours apart can merge** clean_items joins every pair that passes _same_story into one group with union-find, then keeps one item per group. FR-02 and AC-03 say items published more than 24 hours apart do not merge. With the same headline published at 0h, 18h and 36h (all inside the 36h window), the 0h/18h and 18h/36h pairs each match, so all three become one item, although the 0h and 36h items are 36 hours apart and AC-03's case, two items with the same headline 30 hours apart, would be hidden. No test covers a chain of headline matches across the window (the only chain test mixes a link match with a headline match… (cut) Cites: FR-02. File: engine/src/feed_engine/clean.py:125.
- product, note, important: **Headline matching also applies inside one source and can hide distinct posts** _same_story does not require the two items to come from different sources, although FR-02 and the decision matrix describe recording 'the other source'. Two different stories from one source with similar headlines inside 24 hours (for example 'Week 12 waiver pickups' and 'Week 13 waiver pickups', 3 of 5 distinct words shared, exactly the 60% threshold) are merged and one disappears with nothing recorded, since a source is never named as covering its own item. The threshold is the accepted default, so this is not a blocker, but the reader may lose a real post. Consider limiting headline merges… (cut) Cites: FR-02. File: engine/src/feed_engine/clean.py:48.
- product, note, nit: **FR-03 compares score only, not comments** _kept uses score alone as 'engagement'. That meets AC-02 and the tests, but when only one item has a score the earlier item is kept even if the other has many comments. Worth a line in the spec's assumptions. File: engine/src/feed_engine/clean.py:69.
- product, note, nit: **Removed-post detection matches only an exact '[removed]' or '[deleted]' text** normalize.py marks a post removed only when the whole title or whole plain-text summary equals the marker. A Reddit-style entry whose summary wraps the marker in other text would not be dropped. Reddit sources are still skipped by load_config, so nothing visible is affected in this slice; keep in mind for the Reddit slice. File: engine/src/feed_engine/normalize.py:99.
- security, blocker, security, medium impact: **A hostile feed entry with a huge 'Points:' or 'Comments:' number crashes the whole refresh** _number_after() calls int() on the unbounded digit run matched by (\d+) in text taken from the feed's summary. Python refuses int() of a string of more than 4300 digits with ValueError (checked on the interpreter here: 'Exceeds the limit (4300 digits) for integer string conversion'). normalize_source() only turns SourceUnreadable into a failing source, and run_refresh() catches only (FetchError, SourceUnreadable), and cli._refresh() does not wrap run_refresh at all, so the ValueError escapes as a traceback, no feed.json is written and every other source is lost. A source may be up to 5 MB (fe… (cut) Cites: REVIEW.md Security and performance: every input from outside is validated; SLICE-001 AC-02 (a broken source does not st… (cut). File: engine/src/feed_engine/normalize.py:52.
- security, note, important: **Headline matching is quadratic in the number of items, with no cap before it runs** clean_items() compares every eligible item with every earlier item (the nested loop around _same_story, clean.py line 126), and it runs before select_items() applies max_items. Each source can send up to 5 MB, which is tens of thousands of short entries, and the window filter does not limit entries that are all recent. A feed of 20,000 recent entries means about 200 million pair checks, each building frozensets, which can take many minutes of the scheduled job. Not a spec violation and unlikely with the author's own sources, but a hostile or runaway source can slow every refresh. Consider cap… (cut) File: engine/src/feed_engine/clean.py:126.
- security, note, important: **Score and comments are claimed by the feed text itself, so any source can win a merge or pass a minimum** score is read from whatever 'Points: N' appears in an entry's summary, and FR-03 keeps the merged item with the higher score while FR-04 compares the same value to the source minimum. A source can claim a very large score and a near-copy of another source's headline to replace the legitimate item (and its link) in the feed, or claim a high score to avoid a min_score drop. This follows the spec as written (engagement taken from the feed) and links still pass the http(s) sanitizer, so it is not a blocker, but the spec's owner should know the score is unauthenticated. File: engine/src/feed_engine/normalize.py:96.

Security scan: nothing flagged.

### Round 2: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `ecc24eac301f595f993ffeb4437031f32b6b0f6d`; decided 2026-11-25T15:07:58+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, nit: **Round-1 clean.py duplication notes still stand** The window cutoff and same-source link dedupe still exist in both clean_items and select_items, and headlines_match has no production caller. Unchanged this round and not made worse; consider consolidating in a later ticket. File: engine/src/feed_engine/clean.py:134.
- product, note, nit: **Scores of 10 digits or more are treated as unknown** With the bounded pattern a Points value of 1,000,000,000 or more yields score None, so FR-04 does not drop such a post under a minimum score and FR-03 falls back to the earlier item. This is harmless for real feeds and matches the stated 'unknown, never a crash' intent; the new test covers only the 5000-digit case, not the 9/10-digit boundary. Worth a boundary test if the file is touched again. File: engine/src/feed_engine/normalize.py:23.

Security scan: nothing flagged.

## Build

Revision 1 was the last build. Tests seen failing before their code was written: 13.

Overrides the builder recorded, each with its reason:

- R1-T03, test-amended: engine/tests/test_slice005_scenarios.py: Only the docstring of the new &lt;redacted> was shortened to satisfy the linter (E501, line over 110 characters); no assertion or data changed.

## Commits

- Approved by review: `ecc24eac301f595f993ffeb4437031f32b6b0f6d`
- Brought up to date with the main branch (at `90f8da2d9a91c2c784a88f4313b9c5f75bac4ad2`) and tested again: `5835dafa3180c617956eca28b6c38eb96bf49e02`
- This record was added on top of: `5835dafa3180c617956eca28b6c38eb96bf49e02`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
