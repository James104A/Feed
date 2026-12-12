# Change record: LOCAL-029

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. Each evidence file is named here with its SHA-256. The files themselves are kept after cleanup, in the project's local archive (`.factory/archive/`), only when the project keeps archives or a person decided something on this ticket; a file that was kept can be checked against its hash here.

## Ticket

- Ticket: LOCAL-029
- Title: Reddit by public feed, and Reddit cannot take over my feed
- Slice: SLICE-037
- Spec: specs/slices/SLICE-037-reddit-by-public-feed-and-reddit-cannot-take-over-my-feed.md
- Risk tier: Medium
- App type: cli

## Why

> # Intent: Reddit by public feed, and Reddit cannot take over my feed
>
> - **Ticket:** LOCAL-029 (local)
> - **Slice:** SLICE-037 at specs/slices/SLICE-037-reddit-by-public-feed-and-reddit-cannot-take-over-my-feed.md
> - **Mode:** Headless
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** Reddit closed self-service API keys in November 2025, so the reader's subreddits can only come in by their public feeds; on the first live refresh all seven failed, and if they succeed, their roughly 175 unscored posts a day would swamp the about 60 items from every other source.
> - **Who it is for:** Reader
> - **Success looks like:** Subreddits read on the live refresh (with old Reddit as a second try), any that still fail listed with a reason while the refresh completes, and Reddit holding at most its share of the published feed (15 of 60 by default), made of its best-ranked posts.
>
> ## Goal ancestry
>
> - **Goal:** Not stated.
> - **Epic:** EPIC-004: Reddit, safely
> - **Ticket:** LOCAL-029: Reddit by RSS without API keys, with a cap on Reddit's share of the feed
> - **Slice:** SLICE-037: Each subreddit is read from its public feed, trying old Reddit once when the main site fails, and the published feed holds no more Reddit items than the reader's Reddit share allows, keeping the best-ranked ones.
>
> ## Constraints
>
> - Values from the reader's settings are bounded before use (CLAUDE.md, "Bound what comes from outside"): reddit_share 0 to 100 and a Reddit source's max_items 1 to 60 (INV-03).
> - The shipped reasons for out-of-range window_hours and max_items do not change (INV-05).
> - A subreddit that cannot be read never stops the refresh (INV-06), and each subreddit's public feed is asked for at most twice (INV-04).
> - Automated checks never contact Reddit (SLICE-012/INV-01, ADR-0004).
> - SLICE-036 (ticket LOCAL-028) is built and merged first: it makes the subreddit public feed request a feed-reader request; this slice reuses it for the old Reddit read.
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Ordinary product behaviour in the refresh engine (which sources are read and which ranked items are published) with a new bounded setting; no sign-in, money, stored-data deletion or schema change.
>
> ## Deferred work
>
> - Honouring the max_items setting of sources that are not Reddit sources (SLICE-040)

## Effects on shipped behaviour

Shipped rules read at commit `802fd618c8fd00d41eb2b785f7028657182c4f84`.

- SLICE-001/INV-01: kept, proven again by AC-04. Note: "The feed still holds at most 60 items, even with reddit_share 100."
- SLICE-007/FR-06: changed, by FR-01 in this slice. Note: "The ticket asks for exactly this: the feed still keeps at most max_items items in rank order, but passes over Reddit items past the Reddit limit or their source's max_items."
- SLICE-012/FR-03: kept, proven again by AC-10. Note: "Without keys, each subreddit's public top-of-day feed is still read."
- SLICE-012/FR-04: kept, proven again by AC-12. Note: "A subreddit Reddit refuses is still listed as failing and the refresh continues."
- SLICE-012/INV-01: kept, proven again by AC-10. Note: "Every check answers Reddit's part from recorded answers; Reddit is never contacted."
- SLICE-012/R2: kept, proven again by AC-11. Note: "Posts from the public feed still appear, now also when only old Reddit answers."
- SLICE-012/R3: kept, proven again by AC-12. Note: "The rest of the feed still appears."
- SLICE-014/R2: kept, proven again by AC-07. Note: "Broken settings with last good settings still build the feed from the last good ones."
- SLICE-014/R3: kept, proven again by AC-06. Note: "Broken settings with no last good settings are still refused and the last published feed stays."
- SLICE-035/FR-04: kept, proven again by AC-14. Note: "The reason when every way in breaks keeps its shipped wording."

## Plan

Tasks, in the plan's order:

- T01 [contract] Create the files and the empty signatures the Interfaces section names, exactly as written there and doing nothing yet (the new 'Source.max_items' and 'Config.reddit_share' fields with their defaults, 'DEFAULT_REDDIT_SHARE', '_whole_number''s 'lowest' parameter, 'reddit_setting_problems' returning… (cut) (done)
- T02 [test] The decision matrix: one table-driven test of rules R1 to R6, 48 cases: R1-1 to R1-24; R2-1 to R2-6; R3-1 to R3-6; R4-1 to R4-4; R5-1 to R5-4; R6-1 to R6-4, built from the cell's 'matrix-cases.json', each asserting its outcome, its exact message and its side effects, a refusal changing nothing. R1-… (cut) (done)
- T03 [test] Scenario AC-01: seven Reddit sources (kind reddit, no max_items) whose public feeds, built with conftest's 'build_atom' and read through 'fake_fetcher' (no Reddit reader), each send 25 posts inside the window, plus blog sources with 30 items; 'Config' with max_items 60 and no reddit_share given; as… (cut) (done)
- T04 [test] Scenario AC-02: reddit_share 25, 100 Reddit posts newer than every one of 80 blog items (so they rank above them with AI off); assert 60 items: the 15 best Reddit posts and the 45 best blog items, in rank order — 'engine/tests/test_slice037_reddit_limits.py' (AC-02, FR-01, FR-02, INV-01) (done)
- T05 [test] Scenario AC-03: reddit_share 0, two Reddit sources with 10 posts each and 5 blog items; assert the feed holds the 5 blog items, no Reddit item, and 'sources_failing' is empty — 'engine/tests/test_slice037_reddit_limits.py' (AC-03, FR-01, FR-02, INV-01) (done)
- T06 [test] Scenario AC-04: max_items 60, reddit_share 100, 175 Reddit posts newer than every blog item; assert 60 items, all Reddit, the 60 highest-ranked — 'engine/tests/test_slice037_reddit_limits.py' (AC-04, FR-01, FR-02, INV-01) (done)
- T07 [test] Scenario AC-05: reddit_share 50, "reddit-nfl" with 'max_items=5' and 25 posts, "reddit-steelers" with no max_items and 10 posts, 20 blog items; assert exactly the 5 best-ranked "reddit-nfl" posts, all 10 "reddit-steelers" posts and all 20 blog items — 'engine/tests/test_slice037_reddit_limits.py' (… (cut) (done)
- T08 [test] Scenario AC-06: no last good settings; feeds.yaml with window_hours 36, max_items 60 and reddit_share in turn '101', '-1', '25.5', 'true', '"lots"', empty, and '100000000000000000000' (the over-limit value through the refresh command, CLAUDE.md "Bound what comes from outside"); assert each refresh… (cut) (done)
- T09 [test] Scenario AC-07: last good settings saved by a first valid refresh in sample-feeds mode; feeds.yaml then sets reddit_share '100000000000000000000' and "reddit-nfl" max_items 61; assert the refresh command ends successfully, writes a valid feed built from the last good settings, and the status line e… (cut) (done)
- T10 [test] Scenario AC-08: no last good settings; reddit_share 200 and "reddit-nfl" max_items 0; assert the exact one line "The source list feeds.yaml is not usable: reddit_share must be a whole number from 0 to 100, not 200; source reddit-nfl max_items must be a whole number from 1 to 60, not 0" — 'engine/te… (cut) (done)
- T11 [test] Scenario AC-09: a feeds.yaml with reddit_share 150 on line 4 and "reddit-nfl" max_items 61 on line 12; run the check-config command; assert it lists "feeds.yaml line 4: reddit_share must be a whole number from 0 to 100, not 150" and "feeds.yaml line 12: source reddit-nfl max_items must be a whole n… (cut) (done)
- T12 [test] Scenario AC-10, and the stand-in's new "old-feed" route (GET old.reddit.com/r/SUBREDDIT/top/.rss?t=day, default answer 'SUBREDDIT-top-day.rss', 'answer' and 'disconnect' as for the other routes): "reddit-steelers", no keys, 'RedditReader(None, client=stand_in.client())'; assert 'stand_in.seen()' ho… (cut) (done)
- T13 [test] Scenario AC-11: the main-site "feed" route answers 403 and "old-feed" answers a 3-post Atom feed; assert the 3 posts are in the feed, "reddit-steelers" is not failing, exactly two requests (www then old.reddit.com, same path and query), and the old Reddit request's User-Agent and Accept equal the m… (cut) (done)
- T14 [test] Scenario AC-12: "feed" answers 403, "old-feed" answers 429, and "good-blog" with one item through 'fake_fetcher'; assert "reddit-steelers" fails with "Reddit refused or could not be reached: The source answered with HTTP status 429", "good-blog"'s item is in a valid feed, and exactly two requests w… (cut) (done)
- T15 [test] Scenario AC-13: "feed" answers 200 with an HTML page that is not a feed and "old-feed" a 2-post Atom feed; assert the 2 posts are in the feed and "reddit-steelers" is not failing — 'engine/tests/test_slice037_old_reddit.py' (AC-13, FR-09, FR-10) (done)
- T16 [test] Scenario AC-14: both public feed reads break with an already-used answer, reusing 'engine/tests/slice035_scaffolding.py''s breaking-answer helper on a mock transport (no new copy), plus "good-blog"; assert "reddit-steelers" fails with "Reddit refused or could not be reached: The source could not be… (cut) (done)
- T17 [test] Scenario AC-15: no last good settings; window_hours 36, max_items 61, reddit_share 150; assert the refresh command is refused with exactly "The source list feeds.yaml is not usable: max_items must be a whole number from 1 to 60, not 61" — 'engine/tests/test_slice037_settings.py' (AC-15, INV-05) (done)
- T18 [impl] Read and bound the Reddit settings: '_whole_number' gains 'lowest'; '_RawSource' reads 'max_items' and '_Settings' reads 'reddit_share' as raw values; 'reddit_setting_problems' checks reddit_share (0 to 100, missing means 25) and each Reddit source's max_items (1 to 60), in file order; 'load_config… (cut) (done)
- T19 [impl] Keep Reddit within its limits at the cut: 'reddit_limit' and 'keep_within_limits' in rank.py; 'run_refresh' ranks every eligible item ('rank_items(..., max_items=len(eligible))') and then calls 'keep_within_limits' with 'max_items=config.max_items', the ids of the Reddit sources, 'reddit_limit(conf… (cut) (done)
- T20 [impl] Try old Reddit once: in 'RedditReader.posts', when the www.reddit.com public feed read raises 'FetchError' or 'SourceUnreadable', read 'OLD_REDDIT_FEED' for the same subreddit through the very same request call (so it carries SLICE-036's feed-reader identity and accepted formats) and parse it with… (cut) (done)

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

Review loop 0, at commit `b5522c6790375e5a61b351e1813a20e54b124f59`, recorded 2026-12-12T06:23:40+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/checks/AC-01/01-feed-engine.log (SHA-256 `b391ece0367cd1114ee5bb1ef11974eed7752d8fce0d76e318e4ec90571df07f`); evidence/checks/AC-01/analysis.txt (SHA-256 `63bbf23cf5d8c595047df595f4b44b24166e079160c339dbcdff759501346497`); evidence/checks/AC-01/driver.sh (SHA-256 `d8546f35ed50f2da7c3732b90719af605d36670af6acd40c78c7c2ff79847a43`); evidence/checks/AC-01/exit-codes.json (SHA-256 `fd1469bca66fc8bae1c5ca50aa81d71660d3a14d55e1043dcb75fa39ed6e48c3`); evidence/checks/AC-01/feed.json (SHA-256 `4a8ccee1a12558a83b607346ece2553fdc44993c5917c569ecc1dbaac312aa5f`); evidence/checks/AC-01/feeds.yaml (SHA-256 `b30af5a38f9b8cb33273f6c16d3dd283655ceffca39059bf442ea97408e24818`); evidence/checks/AC-01/observed.txt (SHA-256 `ee929a7de071fb99d3140d69a6609fba1a7ff1f2f544c5482b4886ae6d356a8e`); evidence/checks/AC-01/run.log (SHA-256 `9ecc3043d9e876114376dec781aef8d83e765534b15dc58962b70503dbad34cd`).
- AC-02 (scenario): pass. Evidence: evidence/checks/AC-02/01-feed-engine.log (SHA-256 `399ae37b4d6498e30a091ebf72da0f937a1a661adc772c2e6664eced7d35bfd1`); evidence/checks/AC-02/analysis.txt (SHA-256 `63beacc51464818ec47776cdd155991aea8a0c98b8f9e722a4a087b53b75720f`); evidence/checks/AC-02/driver.sh (SHA-256 `ef4b30fcd1c2aac3a8259f5326ecf74e7289821c910820dbac0d5f8c3927ceaa`); evidence/checks/AC-02/exit-codes.json (SHA-256 `d3a08cc0ffc429e6d8a19c2171a4cb2c53b03bdadcb4a26f9d4ac7362abb3fde`); evidence/checks/AC-02/feed.json (SHA-256 `ae30216dfec9514110b80d60b42a41fbad4bdab5fa0d5f55de76ad0db6f107bd`); evidence/checks/AC-02/feeds.yaml (SHA-256 `bcd86fda6356ec55f427b7d0ce45c0a1391ce5d912107ba347b6b4c7ba549ff2`); evidence/checks/AC-02/observed.txt (SHA-256 `b421e13b6cc6dcf9116fb1a8531a5f09022f4f85ae99d70f5cd1ecc9f98af871`); evidence/checks/AC-02/run.log (SHA-256 `65ad7915618898a2abbfd96e41dcd57e15ec7c16fe860cd8f864191b2bc5c22a`).
- AC-03 (scenario): pass. Evidence: evidence/checks/AC-03/01-feed-engine.log (SHA-256 `df4c3cd6faf2687040c2bfe50274c6521673626fbfb71b95b898406b60c6be30`); evidence/checks/AC-03/analysis.txt (SHA-256 `b12b3348ea1aeffe6fa88e952a9b3a2dd86b45c06d8c13d5a8b3b734071c2cfa`); evidence/checks/AC-03/driver.sh (SHA-256 `426608c6cd0359e407381ecc9c66e26321e0d0d6f26472abd7c8d073ec6cd944`); evidence/checks/AC-03/exit-codes.json (SHA-256 `94e4defb26529b2249fd2bdc6e4fa04324332ba7759923fe137b9985599611d6`); evidence/checks/AC-03/feed.json (SHA-256 `063fe3fb3e8c2bc141ebe149eb1a31f37f53455db1467b7a7fd79e3ba90f425d`); evidence/checks/AC-03/feeds.yaml (SHA-256 `3255b97027900c57b3ca5e50fba570847cc72a5dc3cf42e09ca5d7b99ef7e103`); evidence/checks/AC-03/observed.txt (SHA-256 `90bb89980418b0524ef3560e6e250f83a0b62ef67f9c159a7f825493548274d7`); evidence/checks/AC-03/run.log (SHA-256 `057348aed9a5c755ab1075d337cb991802a6a71fb34b24f9d9d4a77b081270a0`).
- AC-04 (scenario): pass. Evidence: evidence/checks/AC-04/01-feed-engine.log (SHA-256 `b3b450c93d6639e7f7737ef5f24750b702bdb5b52ca88a7b9aba44de237535c5`); evidence/checks/AC-04/analysis.txt (SHA-256 `16d7bffbe7505984194935a2f451f7e1d5b9ada2a355e3871fcb8699c482e6f4`); evidence/checks/AC-04/driver.sh (SHA-256 `725486121c6f8f8846cecb8beaf6c3ae3e35aac98f5dfbde27f11bf8836a121b`); evidence/checks/AC-04/exit-codes.json (SHA-256 `462b3592a5faca54f639762b920e24eadc699e6f288bf10f922192b651b2520c`); evidence/checks/AC-04/feed.json (SHA-256 `42fe060990f2c6a7a4d1a0a0167d51b3fe8a026ee6f9ef351c699783ccdc04f6`); evidence/checks/AC-04/feeds.yaml (SHA-256 `335477d58b833b3c63921a53365c9eb146bdc00a954c8d8e94a6b856b742e870`); evidence/checks/AC-04/observed.txt (SHA-256 `8d3ab23c882fb6e6dc6010afa54db3081235a99f0b10343d66a0f32968647cfe`); evidence/checks/AC-04/run.log (SHA-256 `21aecca7f418ce1e5dd9f0bc8d4365e6b7410b8ebf787fcfcf9ac8a30a5d64e6`).
- AC-05 (scenario): pass. Evidence: evidence/checks/AC-05/01-feed-engine.log (SHA-256 `cda45fe9b08eb0c4ae641d05930cab8905d56e0ed2b44980efbaad47424bede5`); evidence/checks/AC-05/analysis.txt (SHA-256 `a7498309c1cc7febcc4c6b0a608bea2cb26559b9f413bec8c3318dc7f4eb444c`); evidence/checks/AC-05/driver.sh (SHA-256 `780a30ef368c638439257bb90831dc329135e75b4381a85cebcc89f7473a03d8`); evidence/checks/AC-05/exit-codes.json (SHA-256 `1e8d5ddbeb951b86c4df71c1cd9372e7fecff0e7356682f5eebfd38dd87d1516`); evidence/checks/AC-05/feed.json (SHA-256 `10b0b66ccf471c53c3041d8cada320298cd8991bf480c761cd4de369107a6fb6`); evidence/checks/AC-05/feeds.yaml (SHA-256 `a3adcd761e31ace3deddfd2b859528859ab9af846e6e673a4cc16d52ddb5468a`); evidence/checks/AC-05/observed.txt (SHA-256 `34cfe947d7aec71290cd16baf9818beda692e24ca107b06fd3341f4c9a0079b5`); evidence/checks/AC-05/run.log (SHA-256 `5856ed731854a628565c72840a60b5219555da295223d5414f7f65ca7a6e6966`).
- AC-06 (scenario): pass. Evidence: evidence/checks/AC-06/case1-feeds.yaml (SHA-256 `366a351be5c5aebcbfb0575e6cecf1a935c5736c9ee0162921a5ee9ee8f9da76`); evidence/checks/AC-06/case1-refresh-again.log (SHA-256 `b6caa09d887770080f08dc0769b5385c8cb430eb047ada0a9edd212d153d1680`); evidence/checks/AC-06/case1-refresh.log (SHA-256 `5db51f99c61f236af55ebbdb72c5ee344e797e11651a17d299368d4a4f0e6aa1`); evidence/checks/AC-06/case2-feeds.yaml (SHA-256 `8c07f023836e415574a1ad7f4640227754575abff5ad2f3ca443dd99449877d2`); evidence/checks/AC-06/case2-refresh-again.log (SHA-256 `daf3afa112f88c087ef88fb00574491c99d81b112c99bc57b8253a01d79c8ed3`); evidence/checks/AC-06/case2-refresh.log (SHA-256 `daf3afa112f88c087ef88fb00574491c99d81b112c99bc57b8253a01d79c8ed3`); evidence/checks/AC-06/case3-feeds.yaml (SHA-256 `dbac3685386371a7939a688cefbb97d1c6758cecde2b1df12fcc1fa433b495a4`); evidence/checks/AC-06/case3-refresh-again.log (SHA-256 `1cae7d6446eb3d8812b807e7f75b0ccfdf7ab2d854308d11da53d5a80af9029a`); evidence/checks/AC-06/case3-refresh.log (SHA-256 `1cae7d6446eb3d8812b807e7f75b0ccfdf7ab2d854308d11da53d5a80af9029a`); evidence/checks/AC-06/case4-feeds.yaml (SHA-256 `3c37f226d3b99782fb19d88c1a84b3f74a9d180d73a19248ed8f5e3baeddde77`); evidence/checks/AC-06/case4-refresh-again.log (SHA-256 `932b494553c7e333f1dced5df2bb190d3f9a6559af61f906d94f26d578cb5792`); evidence/checks/AC-06/case4-refresh.log (SHA-256 `4dae22b302af92bfb331848fce059ebb252f2718001843056ec053ba0e5da6e3`); evidence/checks/AC-06/case5-feeds.yaml (SHA-256 `22d67b1c09a079ab2354d0d082ca9628917c7ded66adedabd7b35ce6bd49841d`); evidence/checks/AC-06/case5-refresh-again.log (SHA-256 `bde6550c1135f4b77e70940ab47425a65c4a0f0b1afc4fb1d0c547f47f263f19`); evidence/checks/AC-06/case5-refresh.log (SHA-256 `bde6550c1135f4b77e70940ab47425a65c4a0f0b1afc4fb1d0c547f47f263f19`); evidence/checks/AC-06/case6-feeds.yaml (SHA-256 `7217c4e08fac270cf3c5e3508307dadd42fe5b26be47f883f16e65283566d19f`); evidence/checks/AC-06/case6-refresh-again.log (SHA-256 `f18d2d60091d57a3bd0ade2832f97131ba78d9acc325e04a307ff18d07081144`); evidence/checks/AC-06/case6-refresh.log (SHA-256 `f18d2d60091d57a3bd0ade2832f97131ba78d9acc325e04a307ff18d07081144`); evidence/checks/AC-06/case7-feeds.yaml (SHA-256 `55d9a9fb99e8726865ef5f0bbe3d018b9079044060cdee34b04428d7e3938417`); evidence/checks/AC-06/case7-refresh-again.log (SHA-256 `78f2223d16b23a295f53e127f7ad94f2ce0f56f69e61bb4a55798cf564928ec6`).
- AC-07 (scenario): pass. Evidence: evidence/checks/AC-07/bad-feeds.yaml (SHA-256 `84e999dd3b41ba3ba46ad1fe4977cf7ef5c12c355d1a8b7dc0cc2516b0c3fe3c`); evidence/checks/AC-07/driver.sh (SHA-256 `35fceceb20145d25b3f5e45bd5305f44d4a26f242caf1b4bc2e274034980e028`); evidence/checks/AC-07/exit-codes.json (SHA-256 `2b8ef97bbc7ed01da085ad3ad860a1a96fc54bc2bf12267e98db56c97ab68d94`); evidence/checks/AC-07/feed-after.json (SHA-256 `173aaccfe9d05ad1df3b3db3e8ecc2ec666ded3971876f5a71ff623b69d6bed8`); evidence/checks/AC-07/good-feeds.yaml (SHA-256 `2234df9bc35541ca6a81fe84660d33f4dda677b1f81e772ab710f938d9456103`); evidence/checks/AC-07/good-refresh.log (SHA-256 `412c6cea127a007e48bcd92a9789c76ab8e6d5c6fd394ee2eec84512a9585730`); evidence/checks/AC-07/observed.txt (SHA-256 `92ea2c270610b97ee88bbfeba2fa8cab7fa40b8c119cf26a01a4b54359bb6c64`); evidence/checks/AC-07/over-limit-refresh.log (SHA-256 `6b7c184b1f88305ce5c0831fac5ab57ad910999c6eed399bd0ffa8644dedb640`); evidence/checks/AC-07/run.log (SHA-256 `a043d0c11a4ddc320c733efd04399100efba5f67237057b6c9f85b24601af73e`); evidence/checks/AC-07/status.txt (SHA-256 `ecbe1dbe9cf7893511aa0099fc958d11bd480de70539d9c3429eca6eb3966a43`).
- AC-08 (scenario): pass. Evidence: evidence/checks/AC-08/driver.sh (SHA-256 `a9ad599f472a63a6ab9a78797e37cb0f265b6788845314fbb0e2b7c74772fca5`); evidence/checks/AC-08/exit-codes.json (SHA-256 `de707bf8efe22d36af20acde52782fb29f0b625ee98ca97b34178bbb1c1359b0`); evidence/checks/AC-08/feeds.yaml (SHA-256 `99447d5aae1ab151bb2563fdc43a313efcd5079b7d8b2bd15618732b62570eb2`); evidence/checks/AC-08/observed.txt (SHA-256 `7bcb71379cbbec138da57be3ad9d308c2768b598f07ceee1d71458369eff397d`); evidence/checks/AC-08/refresh-again.log (SHA-256 `a8c7dce313cfd775433097293de43bb2903be66d231b0507194dd659f8c84ea2`); evidence/checks/AC-08/refresh.log (SHA-256 `a8c7dce313cfd775433097293de43bb2903be66d231b0507194dd659f8c84ea2`); evidence/checks/AC-08/run.log (SHA-256 `4cb4b529e02e24f40b2f328029c08c54a4f0c63c96173f97636b620d83c036dc`).
- AC-09 (scenario): pass. Evidence: evidence/checks/AC-09/check-config-again.log (SHA-256 `7da6534b7bd84bc2b43bb12d022102757f029c126b2071823b692765aac9c193`); evidence/checks/AC-09/check-config.log (SHA-256 `7da6534b7bd84bc2b43bb12d022102757f029c126b2071823b692765aac9c193`); evidence/checks/AC-09/driver.sh (SHA-256 `284a372110371f6f83bf91a5bafb2fa219ac82af28df8925bbfba41644bea2f6`); evidence/checks/AC-09/exit-codes.json (SHA-256 `0684ca09fe067462c551738854a2a412007ea15e88a93fef4eb0dc41ce9f7d7c`); evidence/checks/AC-09/feeds.yaml (SHA-256 `5ab2929b1ace712c288662e8bdf62397bc8a6413ae474acc7ac7d240fda3cc8c`); evidence/checks/AC-09/observed.txt (SHA-256 `a12d8ad9a1370fe59d09a28905f87be6a87c8db37793b6dbf0049208e8703734`); evidence/checks/AC-09/run.log (SHA-256 `e4d5a7c98342099e1cd78aa1c260cd4b2c2e62b2e4a5a16cddd0e6c18a5e995e`).
- AC-10 (scenario): pass. Evidence: evidence/checks/AC-10/analysis.txt (SHA-256 `14f8bf52e1f85f571b11b03cb9acc82529a8cbc9d16fc937de3704bdc70a5374`); evidence/checks/AC-10/driver.sh (SHA-256 `ef6c77aa1881606cd5c681baef4d28145d4b56561fea64d5fa747badcbe13973`); evidence/checks/AC-10/exit-codes.json (SHA-256 `fe9ae8ac7b1581b975e7a98ff869ad34e81af5320cb455804093fb2dbfb8765a`); evidence/checks/AC-10/observed.txt (SHA-256 `3177c21909e371d34d6a04d7ad332b1d1782409ae4f1ba2cb82ea5a011b338a7`); evidence/checks/AC-10/run.log (SHA-256 `18399405adcf338e61691f24af1b5cd44d9bef129049083050656cb55370ee2c`); evidence/checks/AC-10/scenario-again.log (SHA-256 `88eb46aee8c2ccb597600e542f40998ad7f9a0cfa5adb85e85d78a6f1b15816e`); evidence/checks/AC-10/scenario.log (SHA-256 `88eb46aee8c2ccb597600e542f40998ad7f9a0cfa5adb85e85d78a6f1b15816e`).
- AC-11 (scenario): pass. Evidence: evidence/checks/AC-11/analysis.txt (SHA-256 `d723526bf3c6d8468fb5efb70e4bb7db9f6810d9439cb7d0c35f977f6449c5e2`); evidence/checks/AC-11/driver.sh (SHA-256 `76176af26e66660fb3a552ad5345e856a80a9523f00cb5add26e689d552c4f47`); evidence/checks/AC-11/exit-codes.json (SHA-256 `4749a7dac69eb855539c4d2d2c4b0f88c8a09dd0c573fc9b6bfc564f264957ee`); evidence/checks/AC-11/observed.txt (SHA-256 `65377c9ae455e2926e738793df37ea2621508fbce854d085441f40183b0774b7`); evidence/checks/AC-11/run.log (SHA-256 `3d290e91131169ed4ff15eca305c5a82ad3d81ab1a57031f8c66911f0af8b7c7`); evidence/checks/AC-11/scenario-again.log (SHA-256 `dd154d7d233869549ad548c81f1372c3b0b388af353e0eff458ad2b90019204f`); evidence/checks/AC-11/scenario.log (SHA-256 `fb31f8b56173a0e9d94a636b02ae81c8c3f23345473e50f392499df98e714edd`).
- AC-12 (scenario): pass. Evidence: evidence/checks/AC-12/analysis.txt (SHA-256 `596f7f7484fe9461f3464b3c022c19b2a36af6fd061365e4635d1296045ea83c`); evidence/checks/AC-12/driver.sh (SHA-256 `e643ca59974dc8fc7b38cfa013d990f322bc32b2c667620c3a2f3b65059d5e2f`); evidence/checks/AC-12/exit-codes.json (SHA-256 `8a92bf6e23c06b088082e7f14d09e6bcd79d781f76d59c7fc5bdfd9d8d2966c8`); evidence/checks/AC-12/observed.txt (SHA-256 `808456d76228dd15341c4ab7439765bacfdaf5e8e720b1ebf542a8df490401d3`); evidence/checks/AC-12/run.log (SHA-256 `696671555bba3fe3e215118aeffeaa53925488cd515f604fccfece4a85e53a73`); evidence/checks/AC-12/scenario-again.log (SHA-256 `568f5cb08202bddcf3aea4816acacc8f173426e5a53fb0eb7200b582c2e4d252`); evidence/checks/AC-12/scenario.log (SHA-256 `fc1c31b6dfd3f8b76c0d554c794c7fabf0ca94030b3149e86b7947fa7c8e30e9`).
- AC-13 (scenario): pass. Evidence: evidence/checks/AC-13/analysis.txt (SHA-256 `48ba7107f947c319d2171d3abbaf7de400206895278f282571bd99a70ceda790`); evidence/checks/AC-13/driver.sh (SHA-256 `edbef6c24153d5cbf948c0a63291134f2aede196ef60521133ca2eebcd7edb65`); evidence/checks/AC-13/exit-codes.json (SHA-256 `74c3953ceb2bdd2335c2f0d63c8d08ebbfa340dec51547a3bb856f0334b311dd`); evidence/checks/AC-13/observed.txt (SHA-256 `b68abca049363a055ee2594b9e5819f9e3b8eb39af9c3db0bbdf9c30aad9b24f`); evidence/checks/AC-13/run.log (SHA-256 `fd9cff37611223a653fb3e6adba0ad61eec0c083f1167870d0c93042bd09c8e5`); evidence/checks/AC-13/scenario-again.log (SHA-256 `84d8f5a1ceff7fe3fd602eceb335d6674ab0ff9d593fe69766c6d9871e781f82`); evidence/checks/AC-13/scenario.log (SHA-256 `070e4879219bda2374d063e4ea63f61506ab984e73f5a785b7b834a065439a06`).
- AC-14 (scenario): pass. Evidence: evidence/checks/AC-14/analysis.txt (SHA-256 `c638ede9e3bfa86de8cbd5bdaac7eea98afc5e6cd8a516b6d0984a65fb5fae0b`); evidence/checks/AC-14/driver.sh (SHA-256 `586e9d7097e7992e2cecb0dd4aec14b76977d9a868624b9b31b44a3f151c7bbd`); evidence/checks/AC-14/exit-codes.json (SHA-256 `f3b1058b822c9a69c355f9cd9b0f8761a774eaeeda30676f0867329b5091b27a`); evidence/checks/AC-14/observed.txt (SHA-256 `8530327a6ecc9cb153350b40dbaf397c7e231e77017597697e5991562de84ebb`); evidence/checks/AC-14/run.log (SHA-256 `11cfcf1b49b2e26a9a6e49660236563a3356d2222022bf85294ee1e5d458d236`); evidence/checks/AC-14/scenario-again.log (SHA-256 `09de7e91582155f73984fc26ffb9e4065f7bfd1ff9263c3d8a77535989c2f22c`); evidence/checks/AC-14/scenario.log (SHA-256 `869c9faa93130cedda3f3d747f108c812f94651bb9a3d505f905558a724b31e1`).
- AC-15 (scenario): pass. Evidence: evidence/checks/AC-15/driver.sh (SHA-256 `ba5d9525c71e675b457bef840d44e4c5f28076e5fb9ccb12f2eda8a7a2600148`); evidence/checks/AC-15/exit-codes.json (SHA-256 `aca9fa6922c62ce6651d54e5d47706f6c7ee8278247e9f273a652b64347371de`); evidence/checks/AC-15/feeds.yaml (SHA-256 `22e55da682317a022ac79d8ceeca2b8954b1c0357e079562baf6fc4cd119eece`); evidence/checks/AC-15/observed.txt (SHA-256 `2a263c3e3d5fbb4dedda890867eefde49541704c15233e347e1c322aa507cd84`); evidence/checks/AC-15/refresh-again.log (SHA-256 `ac20ff644b59eb0bdbb33da8c09a043d417e6d827c8586a7de812c8aaff4c48c`); evidence/checks/AC-15/refresh.log (SHA-256 `141f4b2a4e79201bf706ed07b3c6032e6e27aaf037c54fa61d92b3d781b09819`); evidence/checks/AC-15/run.log (SHA-256 `59cfbc68014ef797ca0deef0e8e4bb840f666ecaaabd9f30dd5945d6b2192701`).
- R1 (matrix rule): pass. Evidence: evidence/checks/R1/tests.log (SHA-256 `eccc20e019802ab132d4243fce3dcc00f78c872cfe591e88793ded02ee2de851`).
- R2 (matrix rule): pass. Evidence: evidence/checks/R2/tests.log (SHA-256 `6a39bed75f3ca84b4e8456846d985485ff02f7952628e70ef57227d1086c3db6`).
- R3 (matrix rule): pass. Evidence: evidence/checks/R3/tests.log (SHA-256 `2fc1941df6629039b117d4b19f3027bc30190d162c8cc4f96da642f56cc565f9`).
- R4 (matrix rule): pass. Evidence: evidence/checks/R4/tests.log (SHA-256 `874db3549b00ca0628f7de1e537b15320bfcf852e70151a9db1cf9847addbf73`).
- R5 (matrix rule): pass. Evidence: evidence/checks/R5/tests.log (SHA-256 `2b53e7122e6f03850e07b98f9cc85953da3d707a672bec0626049f3ff2bbf2f8`).
- R6 (matrix rule): pass. Evidence: evidence/checks/R6/tests.log (SHA-256 `ff95e0c64901c8c5a2bd6ee3ef3b8847307f436da92a870d06458a6ad879274c`).

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `90da3f7df5eb3df8155c0d37da0111459c865a7bf0681da29347ceb270d99554`)
- evidence/test-suite.log (SHA-256 `371e9fe18ac01b8a9824e6d72f80aa78e141aeedb2d83be493ac71021d24ddcd`)
- evidence/tests-run.log (SHA-256 `371e9fe18ac01b8a9824e6d72f80aa78e141aeedb2d83be493ac71021d24ddcd`)

## Review

### Round 1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `b5522c6790375e5a61b351e1813a20e54b124f59`; decided 2026-12-12T13:38:26+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, important: **Shared SLICE-037 test helpers live inside a test module** engine/tests/test_slice037_decision_matrix.py defines the helpers reddit_feed, blog_feed, reddit_thread, blog_link, distinct_title, and so on. Three other new test files import them from there (test_slice037_old_reddit.py line 23, test_slice037_reddit_limits.py line 21, test_slice037_settings.py line 20), and the matrix test itself imports snapshot, refresh and write_settings from test_slice014_decision_matrix. CLAUDE.md 'Reuse before you copy' says a shared test helper goes in conftest.py (or a shared module), and the project already keeps such helpers in shared_scaffolding.py, slice034/035/… (cut) Cites: CLAUDE.md: Reuse before you copy. File: engine/tests/test_slice037_decision_matrix.py:68.
- architecture, note, important: **Old Reddit second try is a reading of ADR-0008, not its literal text** ADR-0008 says that without keys the engine tries www.reddit.com and, if refused, marks the source failing. The change inserts one more read from old.reddit.com before marking it failing (sources/reddit.py lines 349-353), at most one extra read per subreddit (INV-04). The plan asks reviewers to confirm this reading. I judge it within the decision's aim: it uses no new library, host class or credential, the ADR already names old.reddit.com for thread links, and a source still ends up failing with the same prefix when both reads fail. A person who reads the ADR strictly should record an exceptio… (cut) File: engine/src/feed_engine/sources/reddit.py:349.
- architecture, note, nit: **Parameter reddit_limit shadows the function of the same name in rank.py** keep_within_limits takes a keyword parameter named reddit_limit while the module defines a function reddit_limit just above it. This works, and refresh.py calls it as reddit_limit=reddit_limit(...), but the shadowing is easy to misread. The names are fixed by the plan's Interfaces, so this is only worth a rename if the interface is revisited. File: engine/src/feed_engine/rank.py:127.
- architecture, note, nit: **Two near-identical try/except reads in RedditReader.posts** The www.reddit.com read and the old Reddit read are two separate try/except blocks that differ only in the URL. A loop over the two URLs would remove the repeated pattern and make INV-04 'at most twice' visible in one place. Optional: the current form is clear and small. File: engine/src/feed_engine/sources/reddit.py:343.
- product, note, nit: **reddit_share and per-source max_items are not described in the project's own docs** The new reddit_share setting (default 25) and the now-honoured Reddit source max_items are explained only in code comments and the slice spec. docs/architecture.md still says the list is cut at max_items with no mention of the Reddit limit, and the shipped feeds.yaml says nothing of reddit_share, so a reader editing the source list will not find the setting. The spec does not require it, so this is a polish note. File: no file.
- product, note, nit: **Matrix rows that differ only by 'Last good settings exist' run the same refresh for R4 to R6** In test_slice037_decision_matrix.py run_reading_case ignores the 'Last good settings exist' condition (its docstring says so), so R4-1/R4-3, R4-2/R4-4, R5-1/R5-3 and the rest are the same run twice. This is defensible because those rules do not depend on the condition, and R1 to R3 do exercise it, but the matrix's 48 cases are not 48 distinct runs. File: no file.
- product, note, nit: **Evidence for R1 to R6 lists the named tests as 'no result in the run'** evidence/checks/R*/tests.log reports every named test as 'no result in the run' because the suite log is quiet (1581 passed), so the log alone does not show the parametrised cases passing. I read the tests and they assert the exact outcomes, messages and side effects, and the whole suite is green on the reviewed commit, so I accept it, but a reader relying on tests.log gets no per-case result. File: no file.
- security, note, important: **A failing subreddit can now take up to twice as long to give up** In RedditReader.posts (engine/src/feed_engine/sources/reddit.py, the new second try/except) a subreddit whose main-site read times out now waits for a second read of up to the same 15-second timeout from old.reddit.com before it is reported failing. That adds up to 15 seconds per failing subreddit, and subreddits are read one after another. The spec asks for exactly one extra read (INV-04), so the count is bounded. I could not see an overall time budget for a refresh that would cap the sum when many subreddits are down at once. Check that the refresh as a whole still finishes within the workf… (cut) Cites: INV-04. File: engine/src/feed_engine/sources/reddit.py.
- security, note, nit: **Refusal reasons echo the written value without a length cap** _whole_number in config.py puts str(value) of a bad reddit_share or max_items, and the source id, into the one-line reason. A long text value is echoed whole, as the shipped window_hours and max_items reasons already do, and the source list file size is bounded elsewhere (MAX_SETTINGS_BYTES). It is not new and not exploitable here. A truncation of the echoed value would be tidier. File: engine/src/feed_engine/config.py:108.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 16.

Lanes were planned for this build but did not run: The ticket's test suite is red where the lanes would open, so no lane could start from a passing suite. The plan is built one task at a time on the ticket's branch instead, as without lanes, and the ticket's builder makes the suite pass on the way: /home/user/Feed/.factory/bin/mach build next LOCAL-029 names the step. It was built one task at a time on the ticket's branch.

Overrides the builder recorded, and what the build station recorded itself, each with its reason:

- T02, files-outside-plan: engine/tests/fixtures/slice037_matrix_cases.json: engine/tests/fixtures/slice037_matrix_cases.json: the copy of the cell's matrix-cases.json the table-driven test reads its 48 cases from
- no task, lanes-sequential, recorded by the build station: The ticket's test suite is red where the lanes would open, so no lane could start from a passing suite. The plan is built one task at a time on the ticket's branch instead, as without lanes, and the ticket's builder makes the suite pass on the way: /home/user/Feed/.factory/bin/mach build next LOCAL-029 names the step.
- T18, files-outside-plan: engine/src/feed_engine/rank.py, engine/src/feed_engine/refresh.py, engine/src/feed_engine/sources/reddit.py, engine/tests/test_slice012_reader.py, engine/tests/&lt;redacted>.py, engine/tests/test_slice036_decision_matrix.py: T18's own committed tests cannot pass on T18's code alone: AC-07 (test_slice037_settings.py) asserts the last good settings' reddit-nfl max_items 4 is applied, which needs T19's keep_within_limits cut in rank.py/refresh.py, and the decision matrix test (test_slice037_decision_matrix.py, which names FR-04/FR-05/FR-06/INV-03/INV-05) has R1/R3 rows needing T19's cut and R4/R5/R… (cut)
- T19, impl-already-done: T18 (commit b5522c6790) implemented T19 as planned, because T18's own tests (AC-07 and the decision matrix's R1/R3 rows) needed the cut: rank.py's reddit_limit returns reddit_share * max_items // 100 and keep_within_limits walks the ranked list best first, passing over a Reddit item once the Reddit count reached the limit or its source reached its own max_items, stopping at max_items; run_refresh ranks every eligible item (max_items=len(eligible)) and calls keep_within_limits with config.max_items, the Reddit source ids, reddit_limit(config.reddit_share, config.max_items) and each Reddit sour… (cut)
- T20, impl-already-done: T18 (commit b5522c6790) implemented T20 as planned, because T18's own decision matrix test (R4-2, R4-4, R5 and R6 rows read only old Reddit or neither) needed it: in RedditReader.posts, when the www.reddit.com public feed read raises FetchError or SourceUnreadable, OLD_REDDIT_FEED is read for the same subreddit through the same fetch.read_feed call (so it carries SLICE-036's feed-reader identity and accepted formats, no new header code) and parsed with parse_feed; when that fails too, FetchError carries 'Reddit refused or could not be reached: ' and the old Reddit read's reason, cut to 300 ch… (cut)

## Commits

- Approved by review: `b5522c6790375e5a61b351e1813a20e54b124f59`
- This record was added on top of: `b5522c6790375e5a61b351e1813a20e54b124f59`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.

## For MACH

Facts for release qualification, read by MACH from the main branch. Do not edit: a record changed after it landed no longer counts.

<!-- mach:change-record version=2 -->
```json
{
 "blockers": [],
 "blockers_recorded": 0,
 "commits": {
  "approved": "b5522c6790375e5a61b351e1813a20e54b124f59",
  "base": "b5522c6790375e5a61b351e1813a20e54b124f59",
  "revalidated": null
 },
 "contracts": [],
 "depends_on": [],
 "epic_id": null,
 "issue": null,
 "review": {
  "blockers": 0,
  "exceptions": [],
  "head": "b5522c6790375e5a61b351e1813a20e54b124f59",
  "human_approval": null,
  "human_approval_required": false,
  "outcome": "APPROVED",
  "risk": "Medium",
  "round": 1
 },
 "revision": null,
 "slice_id": "SLICE-037",
 "spec": {
  "path": "specs/slices/SLICE-037-reddit-by-public-feed-and-reddit-cannot-take-over-my-feed.md",
  "sha256": "c8a9c553019d79e1d834ab37659ed900fcd7b7271a1d8ce21b52c29d85db8ef7"
 },
 "ticket_id": "LOCAL-029",
 "verification": {
  "checks": {
   "AC-01": {
    "evidence": [
     "checks/AC-01/01-feed-engine.log",
     "checks/AC-01/analysis.txt",
     "checks/AC-01/driver.sh",
     "checks/AC-01/exit-codes.json",
     "checks/AC-01/feed.json",
     "checks/AC-01/feeds.yaml",
     "checks/AC-01/observed.txt",
     "checks/AC-01/run.log"
    ],
    "note": "Ran feed-engine refresh on a folder with max_items 60, no reddit_share, 7 Reddit sources of 25 posts each (175, saved Atom samples) and 30 blog items. Feed held 15 Reddit and 30 blog items, 45 in all. The 15 Reddit items equal the first 15 of a baseline run of the same data with reddit_share 100 (t…",
    "result": "pass"
   },
   "AC-02": {
    "evidence": [
     "checks/AC-02/01-feed-engine.log",
     "checks/AC-02/analysis.txt",
     "checks/AC-02/driver.sh",
     "checks/AC-02/exit-codes.json",
     "checks/AC-02/feed.json",
     "checks/AC-02/feeds.yaml",
     "checks/AC-02/observed.txt",
     "checks/AC-02/run.log"
    ],
    "note": "reddit_share 25, 100 Reddit posts ranking above every blog item, 80 blog items. Feed held 60 items: 15 Reddit equal to the top 15 of a share-100 baseline and 45 blog equal to the top 45 of a share-0 baseline, in descending rank_score order. See checks/AC-02/analysis.txt.",
    "result": "pass"
   },
   "AC-03": {
    "evidence": [
     "checks/AC-03/01-feed-engine.log",
     "checks/AC-03/analysis.txt",
     "checks/AC-03/driver.sh",
     "checks/AC-03/exit-codes.json",
     "checks/AC-03/feed.json",
     "checks/AC-03/feeds.yaml",
     "checks/AC-03/observed.txt",
     "checks/AC-03/run.log"
    ],
    "note": "reddit_share 0, two Reddit sources with 10 posts each, 5 blog items. Feed held exactly the 5 blog items and no Reddit item; sources_failing empty. See checks/AC-03/analysis.txt.",
    "result": "pass"
   },
   "AC-04": {
    "evidence": [
     "checks/AC-04/01-feed-engine.log",
     "checks/AC-04/analysis.txt",
     "checks/AC-04/driver.sh",
     "checks/AC-04/exit-codes.json",
     "checks/AC-04/feed.json",
     "checks/AC-04/feeds.yaml",
     "checks/AC-04/observed.txt",
     "checks/AC-04/run.log"
    ],
    "note": "reddit_share 100, 175 Reddit posts ranking above all blog items. Feed held 60 items, all Reddit, equal to the 60 highest-ranked of an independent baseline run. See checks/AC-04/analysis.txt.",
    "result": "pass"
   },
   "AC-05": {
    "evidence": [
     "checks/AC-05/01-feed-engine.log",
     "checks/AC-05/analysis.txt",
     "checks/AC-05/driver.sh",
     "checks/AC-05/exit-codes.json",
     "checks/AC-05/feed.json",
     "checks/AC-05/feeds.yaml",
     "checks/AC-05/observed.txt",
     "checks/AC-05/run.log"
    ],
    "note": "reddit_share 50, reddit-nfl max_items 5 with 25 posts, reddit-steelers 10 posts, 20 blog items. Feed held exactly 5 reddit-nfl items (the 5 newest, posts 000-004), all 10 reddit-steelers and all 20 blog items. See checks/AC-05/analysis.txt.",
    "result": "pass"
   },
   "AC-06": {
    "evidence": [
     "checks/AC-06/case1-feeds.yaml",
     "checks/AC-06/case1-refresh-again.log",
     "checks/AC-06/case1-refresh.log",
     "checks/AC-06/case2-feeds.yaml",
     "checks/AC-06/case2-refresh-again.log",
     "checks/AC-06/case2-refresh.log",
     "checks/AC-06/case3-feeds.yaml",
     "checks/AC-06/case3-refresh-again.log",
     "checks/AC-06/case3-refresh.log",
     "checks/AC-06/case4-feeds.yaml",
     "checks/AC-06/case4-refresh-again.log",
     "checks/AC-06/case4-refresh.log",
     "checks/AC-06/case5-feeds.yaml",
     "checks/AC-06/case5-refresh-again.log",
     "checks/AC-06/case5-refresh.log",
     "checks/AC-06/case6-feeds.yaml",
     "checks/AC-06/case6-refresh-again.log",
     "checks/AC-06/case6-refresh.log",
     "checks/AC-06/case7-feeds.yaml",
     "checks/AC-06/case7-refresh-again.log"
    ],
    "note": "With no last good settings and a sentinel earlier feed file, ran the refresh command for reddit_share 101, -1, 25.5, true, \"lots\", empty and 100000000000000000000 (over-limit, completed with exit 2 and no hang). Each printed exactly one stderr line 'The source list feeds.yaml is not usable: reddit_…",
    "result": "pass"
   },
   "AC-07": {
    "evidence": [
     "checks/AC-07/bad-feeds.yaml",
     "checks/AC-07/driver.sh",
     "checks/AC-07/exit-codes.json",
     "checks/AC-07/feed-after.json",
     "checks/AC-07/good-feeds.yaml",
     "checks/AC-07/good-refresh.log",
     "checks/AC-07/observed.txt",
     "checks/AC-07/over-limit-refresh.log",
     "checks/AC-07/run.log",
     "checks/AC-07/status.txt"
    ],
    "note": "First a good refresh (reddit_share 50, reddit-nfl max_items 4, with interests.md) wrote last good settings; reddit-nfl had 4 items. Then feeds.yaml was changed to reddit_share 100000000000000000000 and reddit-nfl max_items 61 and the refresh command run: exit 0, new feed written (generated_at 12:05…",
    "result": "pass"
   },
   "AC-08": {
    "evidence": [
     "checks/AC-08/driver.sh",
     "checks/AC-08/exit-codes.json",
     "checks/AC-08/feeds.yaml",
     "checks/AC-08/observed.txt",
     "checks/AC-08/refresh-again.log",
     "checks/AC-08/refresh.log",
     "checks/AC-08/run.log"
    ],
    "note": "No last good settings, reddit_share 200 and reddit-nfl max_items 0: exit 2, single stderr line exactly 'The source list feeds.yaml is not usable: reddit_share must be a whole number from 0 to 100, not 200; source reddit-nfl max_items must be a whole number from 1 to 60, not 0'; earlier feed file un…",
    "result": "pass"
   },
   "AC-09": {
    "evidence": [
     "checks/AC-09/check-config-again.log",
     "checks/AC-09/check-config.log",
     "checks/AC-09/driver.sh",
     "checks/AC-09/exit-codes.json",
     "checks/AC-09/feeds.yaml",
     "checks/AC-09/observed.txt",
     "checks/AC-09/run.log"
    ],
    "note": "feed-engine check-config on a feeds.yaml with reddit_share 150 on line 4 and reddit-nfl max_items 61 on line 12: exit 1, stderr lists 'feeds.yaml line 4: reddit_share must be a whole number from 0 to 100, not 150' and 'feeds.yaml line 12: source reddit-nfl max_items must be a whole number from 1 to…",
    "result": "pass"
   },
   "AC-10": {
    "evidence": [
     "checks/AC-10/analysis.txt",
     "checks/AC-10/driver.sh",
     "checks/AC-10/exit-codes.json",
     "checks/AC-10/observed.txt",
     "checks/AC-10/run.log",
     "checks/AC-10/scenario-again.log",
     "checks/AC-10/scenario.log"
    ],
    "note": "run_refresh with RedditReader(None) over an httpx.MockTransport stand-in answering 3 posts: exactly 1 request, GET https://www.reddit.com/r/steelers/top/.rss?t=day; 3 Reddit posts in the feed; old.reddit.com never asked. See checks/AC-10/analysis.txt.",
    "result": "pass"
   },
   "AC-11": {
    "evidence": [
     "checks/AC-11/analysis.txt",
     "checks/AC-11/driver.sh",
     "checks/AC-11/exit-codes.json",
     "checks/AC-11/observed.txt",
     "checks/AC-11/run.log",
     "checks/AC-11/scenario-again.log",
     "checks/AC-11/scenario.log"
    ],
    "note": "Stand-in: www.reddit.com 403, old.reddit.com 3 posts. 3 posts in the feed, not failing, exactly 2 requests (www then old.reddit.com same /r/steelers/top/.rss?t=day); the old request carried Accept 'application/rss+xml, application/atom+xml, application/xml;q=0.9, text/xml;q=0.9, */*;q=0.8' and User…",
    "result": "pass"
   },
   "AC-12": {
    "evidence": [
     "checks/AC-12/analysis.txt",
     "checks/AC-12/driver.sh",
     "checks/AC-12/exit-codes.json",
     "checks/AC-12/observed.txt",
     "checks/AC-12/run.log",
     "checks/AC-12/scenario-again.log",
     "checks/AC-12/scenario.log"
    ],
    "note": "Stand-in: www 403, old 429, plus a good-blog item. reddit-steelers failing with 'Reddit refused or could not be reached: The source answered with HTTP status 429'; good-blog item present; feed structure valid; exactly 2 requests. See checks/AC-12/analysis.txt.",
    "result": "pass"
   },
   "AC-13": {
    "evidence": [
     "checks/AC-13/analysis.txt",
     "checks/AC-13/driver.sh",
     "checks/AC-13/exit-codes.json",
     "checks/AC-13/observed.txt",
     "checks/AC-13/run.log",
     "checks/AC-13/scenario-again.log",
     "checks/AC-13/scenario.log"
    ],
    "note": "Stand-in: www answers an HTML login page, old answers a feed with 2 posts. 2 posts in the feed, nothing failing, requests www then old once. See checks/AC-13/analysis.txt.",
    "result": "pass"
   },
   "AC-14": {
    "evidence": [
     "checks/AC-14/analysis.txt",
     "checks/AC-14/driver.sh",
     "checks/AC-14/exit-codes.json",
     "checks/AC-14/observed.txt",
     "checks/AC-14/run.log",
     "checks/AC-14/scenario-again.log",
     "checks/AC-14/scenario.log"
    ],
    "note": "Stand-in returns an already-used (consumed stream) response for both reads. reddit-steelers failing with 'Reddit refused or could not be reached: The source could not be fetched (StreamConsumed)'; good-blog item in the feed; 2 requests. See checks/AC-14/analysis.txt.",
    "result": "pass"
   },
   "AC-15": {
    "evidence": [
     "checks/AC-15/driver.sh",
     "checks/AC-15/exit-codes.json",
     "checks/AC-15/feeds.yaml",
     "checks/AC-15/observed.txt",
     "checks/AC-15/refresh-again.log",
     "checks/AC-15/refresh.log",
     "checks/AC-15/run.log"
    ],
    "note": "No last good settings, window_hours 36, max_items 61, reddit_share 150: exit 2 with exactly 'The source list feeds.yaml is not usable: max_items must be a whole number from 1 to 60, not 61' (reddit_share not mentioned). See checks/AC-15/observed.txt.",
    "result": "pass"
   },
   "R1": {
    "evidence": [
     "checks/R1/tests.log"
    ],
    "note": "Read tests.log and engine/tests/test_slice037_decision_matrix.py (cases from fixtures/slice037_matrix_cases.json, R1-1..R1-24). run_settings_case sets up out-of-range feed limits with and without last good settings, with each Public feed read and Reddit settings in/out of range, and asserts the shi…",
    "result": "pass"
   },
   "R2": {
    "evidence": [
     "checks/R2/tests.log"
    ],
    "note": "test_decision_matrix_cases R2-1..R2-6 write a source list with reddit_share 101 and reddit-steelers max_items 61 and no last good settings; assert exit 2, empty stdout, stderr exactly 'The source list &lt;path> is not usable: &lt;problems>' with both problems, folder snapshot and earlier feed unchanged,…",
    "result": "pass"
   },
   "R3": {
    "evidence": [
     "checks/R3/tests.log"
    ],
    "note": "test_decision_matrix_cases R3-1..R3-6 run with last good settings and out-of-range Reddit settings: assert exit 0, valid feed, config_note and ' · Using last good config', last good items used (new-blog absent, limit 10 for reddit-steelers), failing only when neither read answers. Suite passes.",
    "result": "pass"
   },
   "R4": {
    "evidence": [
     "checks/R4/tests.log"
    ],
    "note": "test_decision_matrix_cases R4-1..R4-4 run run_refresh with the real RedditReader on a stand-in (main answers, only old answers) with posts under every limit; assert the feed order equals expected rank order, valid feed, nothing failing, read sequence of requests. Suite passes.",
    "result": "pass"
   },
   "R5": {
    "evidence": [
     "checks/R5/tests.log"
    ],
    "note": "R5-1..R5-4: reddit-nfl max_items 3, 25% of 60 = 15 limit, 20 steelers posts, 50 blog items; assert exactly the expected links by rank (3 nfl, 12 steelers, 45 blog), descending rank_score, request sequence for main and old reads. Suite passes.",
    "result": "pass"
   },
   "R6": {
    "evidence": [
     "checks/R6/tests.log"
    ],
    "note": "R6-1..R6-4: both reads refused (403 then 429); assert reddit-steelers failing with exactly 'Reddit refused or could not be reached: The source answered with HTTP status 429', the blog items still in the feed in rank order, two requests. Suite passes.",
    "result": "pass"
   }
  },
  "checks_recorded": 21,
  "evidence_files": [
   {
    "file": "checks/AC-01/01-feed-engine.log",
    "sha256": "b391ece0367cd1114ee5bb1ef11974eed7752d8fce0d76e318e4ec90571df07f"
   },
   {
    "file": "checks/AC-01/analysis.txt",
    "sha256": "63bbf23cf5d8c595047df595f4b44b24166e079160c339dbcdff759501346497"
   },
   {
    "file": "checks/AC-01/driver.sh",
    "sha256": "d8546f35ed50f2da7c3732b90719af605d36670af6acd40c78c7c2ff79847a43"
   },
   {
    "file": "checks/AC-01/exit-codes.json",
    "sha256": "fd1469bca66fc8bae1c5ca50aa81d71660d3a14d55e1043dcb75fa39ed6e48c3"
   },
   {
    "file": "checks/AC-01/feed.json",
    "sha256": "4a8ccee1a12558a83b607346ece2553fdc44993c5917c569ecc1dbaac312aa5f"
   },
   {
    "file": "checks/AC-01/feeds.yaml",
    "sha256": "b30af5a38f9b8cb33273f6c16d3dd283655ceffca39059bf442ea97408e24818"
   },
   {
    "file": "checks/AC-01/observed.txt",
    "sha256": "ee929a7de071fb99d3140d69a6609fba1a7ff1f2f544c5482b4886ae6d356a8e"
   },
   {
    "file": "checks/AC-01/run.log",
    "sha256": "9ecc3043d9e876114376dec781aef8d83e765534b15dc58962b70503dbad34cd"
   },
   {
    "file": "checks/AC-02/01-feed-engine.log",
    "sha256": "399ae37b4d6498e30a091ebf72da0f937a1a661adc772c2e6664eced7d35bfd1"
   },
   {
    "file": "checks/AC-02/analysis.txt",
    "sha256": "63beacc51464818ec47776cdd155991aea8a0c98b8f9e722a4a087b53b75720f"
   },
   {
    "file": "checks/AC-02/driver.sh",
    "sha256": "ef4b30fcd1c2aac3a8259f5326ecf74e7289821c910820dbac0d5f8c3927ceaa"
   },
   {
    "file": "checks/AC-02/exit-codes.json",
    "sha256": "d3a08cc0ffc429e6d8a19c2171a4cb2c53b03bdadcb4a26f9d4ac7362abb3fde"
   },
   {
    "file": "checks/AC-02/feed.json",
    "sha256": "ae30216dfec9514110b80d60b42a41fbad4bdab5fa0d5f55de76ad0db6f107bd"
   },
   {
    "file": "checks/AC-02/feeds.yaml",
    "sha256": "bcd86fda6356ec55f427b7d0ce45c0a1391ce5d912107ba347b6b4c7ba549ff2"
   },
   {
    "file": "checks/AC-02/observed.txt",
    "sha256": "b421e13b6cc6dcf9116fb1a8531a5f09022f4f85ae99d70f5cd1ecc9f98af871"
   },
   {
    "file": "checks/AC-02/run.log",
    "sha256": "65ad7915618898a2abbfd96e41dcd57e15ec7c16fe860cd8f864191b2bc5c22a"
   },
   {
    "file": "checks/AC-03/01-feed-engine.log",
    "sha256": "df4c3cd6faf2687040c2bfe50274c6521673626fbfb71b95b898406b60c6be30"
   },
   {
    "file": "checks/AC-03/analysis.txt",
    "sha256": "b12b3348ea1aeffe6fa88e952a9b3a2dd86b45c06d8c13d5a8b3b734071c2cfa"
   },
   {
    "file": "checks/AC-03/driver.sh",
    "sha256": "426608c6cd0359e407381ecc9c66e26321e0d0d6f26472abd7c8d073ec6cd944"
   },
   {
    "file": "checks/AC-03/exit-codes.json",
    "sha256": "94e4defb26529b2249fd2bdc6e4fa04324332ba7759923fe137b9985599611d6"
   },
   {
    "file": "checks/AC-03/feed.json",
    "sha256": "063fe3fb3e8c2bc141ebe149eb1a31f37f53455db1467b7a7fd79e3ba90f425d"
   },
   {
    "file": "checks/AC-03/feeds.yaml",
    "sha256": "3255b97027900c57b3ca5e50fba570847cc72a5dc3cf42e09ca5d7b99ef7e103"
   },
   {
    "file": "checks/AC-03/observed.txt",
    "sha256": "90bb89980418b0524ef3560e6e250f83a0b62ef67f9c159a7f825493548274d7"
   },
   {
    "file": "checks/AC-03/run.log",
    "sha256": "057348aed9a5c755ab1075d337cb991802a6a71fb34b24f9d9d4a77b081270a0"
   },
   {
    "file": "checks/AC-04/01-feed-engine.log",
    "sha256": "b3b450c93d6639e7f7737ef5f24750b702bdb5b52ca88a7b9aba44de237535c5"
   },
   {
    "file": "checks/AC-04/analysis.txt",
    "sha256": "16d7bffbe7505984194935a2f451f7e1d5b9ada2a355e3871fcb8699c482e6f4"
   },
   {
    "file": "checks/AC-04/driver.sh",
    "sha256": "725486121c6f8f8846cecb8beaf6c3ae3e35aac98f5dfbde27f11bf8836a121b"
   },
   {
    "file": "checks/AC-04/exit-codes.json",
    "sha256": "462b3592a5faca54f639762b920e24eadc699e6f288bf10f922192b651b2520c"
   },
   {
    "file": "checks/AC-04/feed.json",
    "sha256": "42fe060990f2c6a7a4d1a0a0167d51b3fe8a026ee6f9ef351c699783ccdc04f6"
   },
   {
    "file": "checks/AC-04/feeds.yaml",
    "sha256": "335477d58b833b3c63921a53365c9eb146bdc00a954c8d8e94a6b856b742e870"
   },
   {
    "file": "checks/AC-04/observed.txt",
    "sha256": "8d3ab23c882fb6e6dc6010afa54db3081235a99f0b10343d66a0f32968647cfe"
   },
   {
    "file": "checks/AC-04/run.log",
    "sha256": "21aecca7f418ce1e5dd9f0bc8d4365e6b7410b8ebf787fcfcf9ac8a30a5d64e6"
   },
   {
    "file": "checks/AC-05/01-feed-engine.log",
    "sha256": "cda45fe9b08eb0c4ae641d05930cab8905d56e0ed2b44980efbaad47424bede5"
   },
   {
    "file": "checks/AC-05/analysis.txt",
    "sha256": "a7498309c1cc7febcc4c6b0a608bea2cb26559b9f413bec8c3318dc7f4eb444c"
   },
   {
    "file": "checks/AC-05/driver.sh",
    "sha256": "780a30ef368c638439257bb90831dc329135e75b4381a85cebcc89f7473a03d8"
   },
   {
    "file": "checks/AC-05/exit-codes.json",
    "sha256": "1e8d5ddbeb951b86c4df71c1cd9372e7fecff0e7356682f5eebfd38dd87d1516"
   },
   {
    "file": "checks/AC-05/feed.json",
    "sha256": "10b0b66ccf471c53c3041d8cada320298cd8991bf480c761cd4de369107a6fb6"
   },
   {
    "file": "checks/AC-05/feeds.yaml",
    "sha256": "a3adcd761e31ace3deddfd2b859528859ab9af846e6e673a4cc16d52ddb5468a"
   },
   {
    "file": "checks/AC-05/observed.txt",
    "sha256": "34cfe947d7aec71290cd16baf9818beda692e24ca107b06fd3341f4c9a0079b5"
   },
   {
    "file": "checks/AC-05/run.log",
    "sha256": "5856ed731854a628565c72840a60b5219555da295223d5414f7f65ca7a6e6966"
   },
   {
    "file": "checks/AC-06/case1-feeds.yaml",
    "sha256": "366a351be5c5aebcbfb0575e6cecf1a935c5736c9ee0162921a5ee9ee8f9da76"
   },
   {
    "file": "checks/AC-06/case1-refresh-again.log",
    "sha256": "b6caa09d887770080f08dc0769b5385c8cb430eb047ada0a9edd212d153d1680"
   },
   {
    "file": "checks/AC-06/case1-refresh.log",
    "sha256": "5db51f99c61f236af55ebbdb72c5ee344e797e11651a17d299368d4a4f0e6aa1"
   },
   {
    "file": "checks/AC-06/case2-feeds.yaml",
    "sha256": "8c07f023836e415574a1ad7f4640227754575abff5ad2f3ca443dd99449877d2"
   },
   {
    "file": "checks/AC-06/case2-refresh-again.log",
    "sha256": "daf3afa112f88c087ef88fb00574491c99d81b112c99bc57b8253a01d79c8ed3"
   },
   {
    "file": "checks/AC-06/case2-refresh.log",
    "sha256": "daf3afa112f88c087ef88fb00574491c99d81b112c99bc57b8253a01d79c8ed3"
   },
   {
    "file": "checks/AC-06/case3-feeds.yaml",
    "sha256": "dbac3685386371a7939a688cefbb97d1c6758cecde2b1df12fcc1fa433b495a4"
   },
   {
    "file": "checks/AC-06/case3-refresh-again.log",
    "sha256": "1cae7d6446eb3d8812b807e7f75b0ccfdf7ab2d854308d11da53d5a80af9029a"
   },
   {
    "file": "checks/AC-06/case3-refresh.log",
    "sha256": "1cae7d6446eb3d8812b807e7f75b0ccfdf7ab2d854308d11da53d5a80af9029a"
   },
   {
    "file": "checks/AC-06/case4-feeds.yaml",
    "sha256": "3c37f226d3b99782fb19d88c1a84b3f74a9d180d73a19248ed8f5e3baeddde77"
   },
   {
    "file": "checks/AC-06/case4-refresh-again.log",
    "sha256": "932b494553c7e333f1dced5df2bb190d3f9a6559af61f906d94f26d578cb5792"
   },
   {
    "file": "checks/AC-06/case4-refresh.log",
    "sha256": "4dae22b302af92bfb331848fce059ebb252f2718001843056ec053ba0e5da6e3"
   },
   {
    "file": "checks/AC-06/case5-feeds.yaml",
    "sha256": "22d67b1c09a079ab2354d0d082ca9628917c7ded66adedabd7b35ce6bd49841d"
   },
   {
    "file": "checks/AC-06/case5-refresh-again.log",
    "sha256": "bde6550c1135f4b77e70940ab47425a65c4a0f0b1afc4fb1d0c547f47f263f19"
   },
   {
    "file": "checks/AC-06/case5-refresh.log",
    "sha256": "bde6550c1135f4b77e70940ab47425a65c4a0f0b1afc4fb1d0c547f47f263f19"
   },
   {
    "file": "checks/AC-06/case6-feeds.yaml",
    "sha256": "7217c4e08fac270cf3c5e3508307dadd42fe5b26be47f883f16e65283566d19f"
   },
   {
    "file": "checks/AC-06/case6-refresh-again.log",
    "sha256": "f18d2d60091d57a3bd0ade2832f97131ba78d9acc325e04a307ff18d07081144"
   },
   {
    "file": "checks/AC-06/case6-refresh.log",
    "sha256": "f18d2d60091d57a3bd0ade2832f97131ba78d9acc325e04a307ff18d07081144"
   },
   {
    "file": "checks/AC-06/case7-feeds.yaml",
    "sha256": "55d9a9fb99e8726865ef5f0bbe3d018b9079044060cdee34b04428d7e3938417"
   },
   {
    "file": "checks/AC-06/case7-refresh-again.log",
    "sha256": "78f2223d16b23a295f53e127f7ad94f2ce0f56f69e61bb4a55798cf564928ec6"
   },
   {
    "file": "checks/AC-06/case7-refresh.log",
    "sha256": "78f2223d16b23a295f53e127f7ad94f2ce0f56f69e61bb4a55798cf564928ec6"
   },
   {
    "file": "checks/AC-06/driver.sh",
    "sha256": "3e7f93317997c434b8babd1abb24b89f5ed15a988da6f5df967146f067e1ce81"
   },
   {
    "file": "checks/AC-06/exit-codes.json",
    "sha256": "5b0efdebf818d29e23c089a6657ad54eb51a5091cecca19b3cae2b6c1bb506c8"
   },
   {
    "file": "checks/AC-06/observed.txt",
    "sha256": "c15bd6d20d257e00c2204bc1f41402743947962a6b677c8bc44159a9494acc4d"
   },
   {
    "file": "checks/AC-06/run.log",
    "sha256": "5480f730675074b8d09d98758bfd003a66dc7facaedec3882c9f7697338ecd70"
   },
   {
    "file": "checks/AC-07/bad-feeds.yaml",
    "sha256": "84e999dd3b41ba3ba46ad1fe4977cf7ef5c12c355d1a8b7dc0cc2516b0c3fe3c"
   },
   {
    "file": "checks/AC-07/driver.sh",
    "sha256": "35fceceb20145d25b3f5e45bd5305f44d4a26f242caf1b4bc2e274034980e028"
   },
   {
    "file": "checks/AC-07/exit-codes.json",
    "sha256": "2b8ef97bbc7ed01da085ad3ad860a1a96fc54bc2bf12267e98db56c97ab68d94"
   },
   {
    "file": "checks/AC-07/feed-after.json",
    "sha256": "173aaccfe9d05ad1df3b3db3e8ecc2ec666ded3971876f5a71ff623b69d6bed8"
   },
   {
    "file": "checks/AC-07/good-feeds.yaml",
    "sha256": "2234df9bc35541ca6a81fe84660d33f4dda677b1f81e772ab710f938d9456103"
   },
   {
    "file": "checks/AC-07/good-refresh.log",
    "sha256": "412c6cea127a007e48bcd92a9789c76ab8e6d5c6fd394ee2eec84512a9585730"
   },
   {
    "file": "checks/AC-07/observed.txt",
    "sha256": "92ea2c270610b97ee88bbfeba2fa8cab7fa40b8c119cf26a01a4b54359bb6c64"
   },
   {
    "file": "checks/AC-07/over-limit-refresh.log",
    "sha256": "6b7c184b1f88305ce5c0831fac5ab57ad910999c6eed399bd0ffa8644dedb640"
   },
   {
    "file": "checks/AC-07/run.log",
    "sha256": "a043d0c11a4ddc320c733efd04399100efba5f67237057b6c9f85b24601af73e"
   },
   {
    "file": "checks/AC-07/status.txt",
    "sha256": "ecbe1dbe9cf7893511aa0099fc958d11bd480de70539d9c3429eca6eb3966a43"
   },
   {
    "file": "checks/AC-08/driver.sh",
    "sha256": "a9ad599f472a63a6ab9a78797e37cb0f265b6788845314fbb0e2b7c74772fca5"
   },
   {
    "file": "checks/AC-08/exit-codes.json",
    "sha256": "de707bf8efe22d36af20acde52782fb29f0b625ee98ca97b34178bbb1c1359b0"
   },
   {
    "file": "checks/AC-08/feeds.yaml",
    "sha256": "99447d5aae1ab151bb2563fdc43a313efcd5079b7d8b2bd15618732b62570eb2"
   },
   {
    "file": "checks/AC-08/observed.txt",
    "sha256": "7bcb71379cbbec138da57be3ad9d308c2768b598f07ceee1d71458369eff397d"
   },
   {
    "file": "checks/AC-08/refresh-again.log",
    "sha256": "a8c7dce313cfd775433097293de43bb2903be66d231b0507194dd659f8c84ea2"
   },
   {
    "file": "checks/AC-08/refresh.log",
    "sha256": "a8c7dce313cfd775433097293de43bb2903be66d231b0507194dd659f8c84ea2"
   },
   {
    "file": "checks/AC-08/run.log",
    "sha256": "4cb4b529e02e24f40b2f328029c08c54a4f0c63c96173f97636b620d83c036dc"
   },
   {
    "file": "checks/AC-09/check-config-again.log",
    "sha256": "7da6534b7bd84bc2b43bb12d022102757f029c126b2071823b692765aac9c193"
   },
   {
    "file": "checks/AC-09/check-config.log",
    "sha256": "7da6534b7bd84bc2b43bb12d022102757f029c126b2071823b692765aac9c193"
   },
   {
    "file": "checks/AC-09/driver.sh",
    "sha256": "284a372110371f6f83bf91a5bafb2fa219ac82af28df8925bbfba41644bea2f6"
   },
   {
    "file": "checks/AC-09/exit-codes.json",
    "sha256": "0684ca09fe067462c551738854a2a412007ea15e88a93fef4eb0dc41ce9f7d7c"
   },
   {
    "file": "checks/AC-09/feeds.yaml",
    "sha256": "5ab2929b1ace712c288662e8bdf62397bc8a6413ae474acc7ac7d240fda3cc8c"
   },
   {
    "file": "checks/AC-09/observed.txt",
    "sha256": "a12d8ad9a1370fe59d09a28905f87be6a87c8db37793b6dbf0049208e8703734"
   },
   {
    "file": "checks/AC-09/run.log",
    "sha256": "e4d5a7c98342099e1cd78aa1c260cd4b2c2e62b2e4a5a16cddd0e6c18a5e995e"
   },
   {
    "file": "checks/AC-10/analysis.txt",
    "sha256": "14f8bf52e1f85f571b11b03cb9acc82529a8cbc9d16fc937de3704bdc70a5374"
   },
   {
    "file": "checks/AC-10/driver.sh",
    "sha256": "ef6c77aa1881606cd5c681baef4d28145d4b56561fea64d5fa747badcbe13973"
   },
   {
    "file": "checks/AC-10/exit-codes.json",
    "sha256": "fe9ae8ac7b1581b975e7a98ff869ad34e81af5320cb455804093fb2dbfb8765a"
   },
   {
    "file": "checks/AC-10/observed.txt",
    "sha256": "3177c21909e371d34d6a04d7ad332b1d1782409ae4f1ba2cb82ea5a011b338a7"
   },
   {
    "file": "checks/AC-10/run.log",
    "sha256": "18399405adcf338e61691f24af1b5cd44d9bef129049083050656cb55370ee2c"
   },
   {
    "file": "checks/AC-10/scenario-again.log",
    "sha256": "88eb46aee8c2ccb597600e542f40998ad7f9a0cfa5adb85e85d78a6f1b15816e"
   },
   {
    "file": "checks/AC-10/scenario.log",
    "sha256": "88eb46aee8c2ccb597600e542f40998ad7f9a0cfa5adb85e85d78a6f1b15816e"
   },
   {
    "file": "checks/AC-11/analysis.txt",
    "sha256": "d723526bf3c6d8468fb5efb70e4bb7db9f6810d9439cb7d0c35f977f6449c5e2"
   },
   {
    "file": "checks/AC-11/driver.sh",
    "sha256": "76176af26e66660fb3a552ad5345e856a80a9523f00cb5add26e689d552c4f47"
   },
   {
    "file": "checks/AC-11/exit-codes.json",
    "sha256": "4749a7dac69eb855539c4d2d2c4b0f88c8a09dd0c573fc9b6bfc564f264957ee"
   },
   {
    "file": "checks/AC-11/observed.txt",
    "sha256": "65377c9ae455e2926e738793df37ea2621508fbce854d085441f40183b0774b7"
   },
   {
    "file": "checks/AC-11/run.log",
    "sha256": "3d290e91131169ed4ff15eca305c5a82ad3d81ab1a57031f8c66911f0af8b7c7"
   },
   {
    "file": "checks/AC-11/scenario-again.log",
    "sha256": "dd154d7d233869549ad548c81f1372c3b0b388af353e0eff458ad2b90019204f"
   },
   {
    "file": "checks/AC-11/scenario.log",
    "sha256": "fb31f8b56173a0e9d94a636b02ae81c8c3f23345473e50f392499df98e714edd"
   },
   {
    "file": "checks/AC-12/analysis.txt",
    "sha256": "596f7f7484fe9461f3464b3c022c19b2a36af6fd061365e4635d1296045ea83c"
   },
   {
    "file": "checks/AC-12/driver.sh",
    "sha256": "e643ca59974dc8fc7b38cfa013d990f322bc32b2c667620c3a2f3b65059d5e2f"
   },
   {
    "file": "checks/AC-12/exit-codes.json",
    "sha256": "8a92bf6e23c06b088082e7f14d09e6bcd79d781f76d59c7fc5bdfd9d8d2966c8"
   },
   {
    "file": "checks/AC-12/observed.txt",
    "sha256": "808456d76228dd15341c4ab7439765bacfdaf5e8e720b1ebf542a8df490401d3"
   },
   {
    "file": "checks/AC-12/run.log",
    "sha256": "696671555bba3fe3e215118aeffeaa53925488cd515f604fccfece4a85e53a73"
   },
   {
    "file": "checks/AC-12/scenario-again.log",
    "sha256": "568f5cb08202bddcf3aea4816acacc8f173426e5a53fb0eb7200b582c2e4d252"
   },
   {
    "file": "checks/AC-12/scenario.log",
    "sha256": "fc1c31b6dfd3f8b76c0d554c794c7fabf0ca94030b3149e86b7947fa7c8e30e9"
   },
   {
    "file": "checks/AC-13/analysis.txt",
    "sha256": "48ba7107f947c319d2171d3abbaf7de400206895278f282571bd99a70ceda790"
   },
   {
    "file": "checks/AC-13/driver.sh",
    "sha256": "edbef6c24153d5cbf948c0a63291134f2aede196ef60521133ca2eebcd7edb65"
   },
   {
    "file": "checks/AC-13/exit-codes.json",
    "sha256": "74c3953ceb2bdd2335c2f0d63c8d08ebbfa340dec51547a3bb856f0334b311dd"
   },
   {
    "file": "checks/AC-13/observed.txt",
    "sha256": "b68abca049363a055ee2594b9e5819f9e3b8eb39af9c3db0bbdf9c30aad9b24f"
   },
   {
    "file": "checks/AC-13/run.log",
    "sha256": "fd9cff37611223a653fb3e6adba0ad61eec0c083f1167870d0c93042bd09c8e5"
   },
   {
    "file": "checks/AC-13/scenario-again.log",
    "sha256": "84d8f5a1ceff7fe3fd602eceb335d6674ab0ff9d593fe69766c6d9871e781f82"
   },
   {
    "file": "checks/AC-13/scenario.log",
    "sha256": "070e4879219bda2374d063e4ea63f61506ab984e73f5a785b7b834a065439a06"
   },
   {
    "file": "checks/AC-14/analysis.txt",
    "sha256": "c638ede9e3bfa86de8cbd5bdaac7eea98afc5e6cd8a516b6d0984a65fb5fae0b"
   },
   {
    "file": "checks/AC-14/driver.sh",
    "sha256": "586e9d7097e7992e2cecb0dd4aec14b76977d9a868624b9b31b44a3f151c7bbd"
   },
   {
    "file": "checks/AC-14/exit-codes.json",
    "sha256": "f3b1058b822c9a69c355f9cd9b0f8761a774eaeeda30676f0867329b5091b27a"
   },
   {
    "file": "checks/AC-14/observed.txt",
    "sha256": "8530327a6ecc9cb153350b40dbaf397c7e231e77017597697e5991562de84ebb"
   },
   {
    "file": "checks/AC-14/run.log",
    "sha256": "11cfcf1b49b2e26a9a6e49660236563a3356d2222022bf85294ee1e5d458d236"
   },
   {
    "file": "checks/AC-14/scenario-again.log",
    "sha256": "09de7e91582155f73984fc26ffb9e4065f7bfd1ff9263c3d8a77535989c2f22c"
   },
   {
    "file": "checks/AC-14/scenario.log",
    "sha256": "869c9faa93130cedda3f3d747f108c812f94651bb9a3d505f905558a724b31e1"
   },
   {
    "file": "checks/AC-15/driver.sh",
    "sha256": "ba5d9525c71e675b457bef840d44e4c5f28076e5fb9ccb12f2eda8a7a2600148"
   },
   {
    "file": "checks/AC-15/exit-codes.json",
    "sha256": "aca9fa6922c62ce6651d54e5d47706f6c7ee8278247e9f273a652b64347371de"
   },
   {
    "file": "checks/AC-15/feeds.yaml",
    "sha256": "22e55da682317a022ac79d8ceeca2b8954b1c0357e079562baf6fc4cd119eece"
   },
   {
    "file": "checks/AC-15/observed.txt",
    "sha256": "2a263c3e3d5fbb4dedda890867eefde49541704c15233e347e1c322aa507cd84"
   },
   {
    "file": "checks/AC-15/refresh-again.log",
    "sha256": "ac20ff644b59eb0bdbb33da8c09a043d417e6d827c8586a7de812c8aaff4c48c"
   },
   {
    "file": "checks/AC-15/refresh.log",
    "sha256": "141f4b2a4e79201bf706ed07b3c6032e6e27aaf037c54fa61d92b3d781b09819"
   },
   {
    "file": "checks/AC-15/run.log",
    "sha256": "59cfbc68014ef797ca0deef0e8e4bb840f666ecaaabd9f30dd5945d6b2192701"
   },
   {
    "file": "checks/R1/tests.log",
    "sha256": "eccc20e019802ab132d4243fce3dcc00f78c872cfe591e88793ded02ee2de851"
   },
   {
    "file": "checks/R2/tests.log",
    "sha256": "6a39bed75f3ca84b4e8456846d985485ff02f7952628e70ef57227d1086c3db6"
   },
   {
    "file": "checks/R3/tests.log",
    "sha256": "2fc1941df6629039b117d4b19f3027bc30190d162c8cc4f96da642f56cc565f9"
   },
   {
    "file": "checks/R4/tests.log",
    "sha256": "874db3549b00ca0628f7de1e537b15320bfcf852e70151a9db1cf9847addbf73"
   },
   {
    "file": "checks/R5/tests.log",
    "sha256": "2b53e7122e6f03850e07b98f9cc85953da3d707a672bec0626049f3ff2bbf2f8"
   },
   {
    "file": "checks/R6/tests.log",
    "sha256": "ff95e0c64901c8c5a2bd6ee3ef3b8847307f436da92a870d06458a6ad879274c"
   },
   {
    "file": "contract-check.log",
    "sha256": "90da3f7df5eb3df8155c0d37da0111459c865a7bf0681da29347ceb270d99554"
   },
   {
    "file": "test-suite.log",
    "sha256": "371e9fe18ac01b8a9824e6d72f80aa78e141aeedb2d83be493ac71021d24ddcd"
   },
   {
    "file": "tests-run.log",
    "sha256": "371e9fe18ac01b8a9824e6d72f80aa78e141aeedb2d83be493ac71021d24ddcd"
   }
  ],
  "head": "b5522c6790375e5a61b351e1813a20e54b124f59",
  "status": "PASS"
 },
 "version": 2
}
```
