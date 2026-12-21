# Change record: LOCAL-033

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. Each evidence file is named here with its SHA-256. The files themselves are kept after cleanup, in the project's local archive (`.factory/archive/`), only when the project keeps archives or a person decided something on this ticket; a file that was kept can be checked against its hash here.

## Ticket

- Ticket: LOCAL-033
- Title: No single source can take over my feed
- Slice: SLICE-040
- Spec: specs/slices/SLICE-040-no-single-source-can-take-over-my-feed.md
- Risk tier: Medium
- App type: cli

## Why

> # Intent: No single source can take over my feed
>
> - **Ticket:** LOCAL-033 (local)
> - **Slice:** SLICE-040 at specs/slices/SLICE-040-no-single-source-can-take-over-my-feed.md
> - **Mode:** Interactive
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** One busy source, Steelers Depot, held 19 of the 60 items on the live feed, crowding out everything else; a source's own max_items is ignored for sources that are not Reddit sources.
> - **Who it is for:** Reader
> - **Success looks like:** No source holds more than 9 of 60 items (15%) after a refresh, and the freed places show the next-best items from other sources.
>
> ## Goal ancestry
>
> - **Goal:** A personal curated reading feed that replaces social-media scrolling.
> - **Epic:** Not stated.
> - **Ticket:** LOCAL-033: No single source can take over my feed
> - **Slice:** SLICE-040: The published feed holds no more items from any one source than that source's limit, keeping each source's best-ranked items.
>
> ## Constraints
>
> - The Reddit limit shipped by SLICE-037 still holds (INV-05).
> - The shipped reasons for out-of-range window_hours and max_items do not change (INV-04).
> - Settings read from the source list are bounded before use (INV-03).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Ordinary product behaviour: which ranked items the feed keeps, and a new bounded setting.
>
> ## Deferred work
>
> - None.

## Effects on shipped behaviour

Shipped rules read at commit `7c3e29579fdc945e4bec9c4e740d5a412fad6d82`.

- SLICE-014/R2: kept, proven again by AC-10. Note: "Broken settings with last good settings still build the feed from the last good ones."
- SLICE-014/R3: kept, proven again by AC-08. Note: "Broken settings with no last good settings are still refused and the last published feed stays."
- SLICE-026/INV-01: kept, proven again by AC-12. Note: "A max_items outside 1 to 60 is still refused."
- SLICE-037/FR-01: changed, by FR-01 in this slice. Note: "The owner asked for a cap on every source: the feed now also passes over any source's items past that source's limit, not only Reddit items."
- SLICE-037/FR-04: changed, by FR-05 in this slice. Note: "The broken-settings reason now also names an out-of-range source_share and any source's out-of-range max_items."
- SLICE-037/FR-06: changed, by FR-07 in this slice. Note: "The same wording now names an out-of-range max_items on any source, not only a Reddit source."
- SLICE-037/FR-07: changed, by FR-08 in this slice. Note: "The settings check now also lists source_share and any source's max_items."
- SLICE-037/INV-01: kept, proven again by AC-07. Note: "The feed still holds no more Reddit items than the Reddit limit."
- SLICE-037/INV-05: kept, proven again by AC-12. Note: "The shipped window_hours and max_items reasons stay exactly as they are."

## Plan

Tasks, in the plan's order:

- T01 [contract] Create the empty signatures the Interfaces section names, doing nothing yet: 'DEFAULT_SOURCE_SHARE', 'Config.source_share', '_Settings.source_share' and a 'setting_range_problems' stub that returns '[]' in config.py, and a 'source_limit' stub in rank.py — 'engine/src/feed_engine/config.py', 'engine… (cut) (done)
- T02 [test] Test the decision matrix, rules R1 to R5 in 16 table-driven cases built from the cases file, each asserting outcome, exact message and side effects, a refusal changing nothing, through the refresh command ('feed_engine.cli.main', sample feeds, '--now', with and without last good settings) — 'engine… (cut) (done)
- T03 [test] Test that with no source_share setting one busy source holds 9 of 60 places, the 9 best of its 25, and the other 51 are the best of the others in rank order, through 'run_refresh' with a fake fetcher and fixed time — 'engine/tests/&lt;redacted>.py' (AC-01, FR-01, FR-02, FR-03, INV-01) (done)
- T04 [test] Test that a source's own max_items lowers its limit: max_items 60, source_share 15, "simon-willison" at max_items 4 with 10 items and other sources with 20 items in all; the feed holds exactly the 4 best of its 10 and all 20 others, through 'run_refresh' — 'engine/tests/&lt;redacted>.py' (AC-02, FR-01… (cut) (done)
- T05 [test] Test that a source's own max_items cannot raise its limit past the feed's source limit: "hacker-news" at max_items 15 with 20 items holds the 9 best, through 'run_refresh' with a fake fetcher and fixed time — 'engine/tests/&lt;redacted>.py' (AC-03, FR-04, INV-01, INV-02) (done)
- T06 [test] Test that with 30 items from one source and 5 from another, max_items 60 and source_share 15, the refresh publishes 14 items (the 9 best of the large source and all 5 of the small one) and a valid feed — 'engine/tests/test_slice040_ac04_shorter_feed.py' (AC-04, FR-01, INV-01) (done)
- T07 [test] Test that a tiny feed still gives each source one place: max_items 5 and source_share 15, "steelers-depot" with 4 top-ranked items and "good-blog" with 4, the feed holds the best of each, 2 in all, through 'run_refresh' — 'engine/tests/test_slice040_ac05_tiny_feed.py' (AC-05, FR-02, INV-01) (done)
- T08 [test] Test that with source_share 100 and reddit_share 25, "reddit-nfl" (25 posts, all ranked above) holds 15 places and "steelers-depot" (70 items) holds 45, 60 in all in rank order, through 'run_refresh' with a fake fetcher and fixed time — 'engine/tests/&lt;redacted>.py' (AC-06, FR-01, FR-02, INV-05) (done)
- T09 [test] Test that the Reddit limit still holds under the source limit: seven subreddits of 25 posts ranked above 80 blog items, the feed holds 60 items, at most 15 from Reddit and at most 9 from any one source, through 'run_refresh' — 'engine/tests/&lt;redacted>.py' (AC-07, FR-01, INV-01, INV-05) (done)
- T10 [test] Test that a source_share of 0, 101, -1, 15.5, true, "lots", empty and 100000000000000000000 is each refused with no last good settings, in the one line with the value as written, the earlier feed unchanged, through the refresh command with sample feeds and '--now' — 'engine/tests/&lt;redacted>.py' (AC… (cut) (done)
- T11 [test] Test that source_share 200 with the blog source "steelers-depot" at max_items 0 is refused in one line naming both in file order, through the refresh command with sample feeds and a fixed '--now' — 'engine/tests/&lt;redacted>.py' (AC-09, FR-05, FR-07, INV-03) (done)
- T12 [test] Test that a source_share of 100000000000000000000 and a max_items of 61 on "steelers-depot", with last good settings stored, still end the refresh successfully with a valid feed from the last good settings and a status line ending " · Using last good config", through the refresh command with '--now… (cut) (done)
- T13 [test] Test that the check-config command lists "feeds.yaml line 5: source_share must be a whole number from 1 to 100, not 150" and "feeds.yaml line 14: source steelers-depot max_items must be a whole number from 1 to 60, not 61" — 'engine/tests/&lt;redacted>.py' (AC-11, FR-06, FR-07, FR-08) (done)
- T14 [test] Test that window_hours 36, max_items 61 and source_share 150 are refused with exactly the shipped max_items reason, through the refresh command with sample feeds and a fixed time; move 'write_source_list' from the SLICE-026 test into the shared scaffolding with an optional 'source_share' argument a… (cut) (done)
- T15 [impl] Read the settings the lanes share: 'load_config' passes 'source_share' as read (a missing one keeps 15) and keeps every source's own 'max_items', not only a Reddit source's; nothing is bounded or applied yet, so every existing test stays green — 'engine/src/feed_engine/config.py' (done)
- T16 [impl] Refuse out-of-range source settings: 'setting_range_problems' replaces 'reddit_setting_problems', walking the settings keys in file order for 'source_share' (1 to 100) and 'reddit_share' (0 to 100) and checking every source's own 'max_items' (1 to 60), judged only after window_hours and max_items;… (cut) (done)
- T17 [impl] Cap every source: add 'source_limit', make 'keep_within_limits' apply 'source_limits' to every source with the Reddit limit on top, and have 'run_refresh' give each source min(feed's source limit, its own max_items); give the shipped tests whose premise is one source filling the feed 'source_share'… (cut) (done)
- R1-T01 [test] Test that out-of-range reddit_share and source_share are named in file order, reddit_share written first, through the refresh command (FR-05) — 'engine/tests/test_slice040_fr05_file_order.py', 'engine/tests/shared_scaffolding.py' (done)
- R1-T02 [impl] Name out-of-range source_share and reddit_share in file order by walking the settings keys as written (FR-05) — 'engine/src/feed_engine/config.py' (done)
- R1-T03 [refactor] Reuse the shared test scaffolding in the slice 040 tests: import refresh_command, NOW and EARLIER_FEED instead of redefining them, and use shared_scaffolding.write_source_list with a source max_items argument — 'engine/tests/shared_scaffolding.py', 'engine/tests/&lt;redacted>.py', 'engine/tests/&lt;redac… (cut) (done)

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

### Run 1 of 2: PASS

Review loop 0, at commit `9a810411ca100c76e1a4471a34a4bb870f02358f`, recorded 2026-12-17T04:35:08+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-1/checks/AC-01/01-feed-engine.log (SHA-256 `1347fba095cebe72123ecd29ed6d692c7f725c9fcb928ee5b6450bb2034bb4f3`); evidence/previous-1/checks/AC-01/driver.sh (SHA-256 `3ef49429d9a3f07265f9385c9d36654be1fa00b0c0c904d4c0b5844dfeda10d4`); evidence/previous-1/checks/AC-01/exit-codes.json (SHA-256 `875873c2400e288a94b455803c259c5136eafd4c797046149970df5420be6a95`); evidence/previous-1/checks/AC-01/expected-order.txt (SHA-256 `4eb031b370cac1e9ab2795471e394d81441960000fcf0711dd58771836710e22`); evidence/previous-1/checks/AC-01/feed.json (SHA-256 `8a081acf008ed11a7046e0a419bcef2801010207f1c8fe66d635330b32a26e31`); evidence/previous-1/checks/AC-01/feeds.yaml (SHA-256 `07c985c283c48bb61322b620b74385790a2d58c6eb11ea6d47fdb4dd3a429565`); evidence/previous-1/checks/AC-01/observed-order.txt (SHA-256 `4eb031b370cac1e9ab2795471e394d81441960000fcf0711dd58771836710e22`); evidence/previous-1/checks/AC-01/observed.txt (SHA-256 `992b55b7692d4a8be9ef8f5bf3d93ad914fd98a174008914c96bddba841a13d9`); evidence/previous-1/checks/AC-01/run.log (SHA-256 `1ffb16d2dbd7012f7da1e3534bb4db73a48c985b40abda321badb9d3fef70c60`); evidence/previous-1/checks/AC-01/work/feed.json (SHA-256 `8a081acf008ed11a7046e0a419bcef2801010207f1c8fe66d635330b32a26e31`); evidence/previous-1/checks/AC-01/work/feeds.yaml (SHA-256 `07c985c283c48bb61322b620b74385790a2d58c6eb11ea6d47fdb4dd3a429565`); evidence/previous-1/checks/AC-01/work/feeds/other-1.xml (SHA-256 `55259f0a4435dfbfc4fc2b9cbad3d08fb1459423237b108a0a06ffc949f40e52`); evidence/previous-1/checks/AC-01/work/feeds/other-10.xml (SHA-256 `5b11c7f0872994a68a85953ef5690632f0d2b3d20b470ad175fa6afc64401fbf`); evidence/previous-1/checks/AC-01/work/feeds/other-2.xml (SHA-256 `d1734df0153e3ce2d00f20f4598e944da3d741cf94dc6ec0a462b0d74453c850`); evidence/previous-1/checks/AC-01/work/feeds/other-3.xml (SHA-256 `bea6dc0a7831e2df2a683a5ba6b8d2d8f8c1b05291cf4ec33957c55ef15c4293`); evidence/previous-1/checks/AC-01/work/feeds/other-4.xml (SHA-256 `9b674597c11744a60692a67736955adb3245e10ff20dc4055e29949cfd150f9b`); evidence/previous-1/checks/AC-01/work/feeds/other-5.xml (SHA-256 `21758e8632c0584e593d6fd35d74f26cd542d414f30dcdc33ae5b194e321f55a`); evidence/previous-1/checks/AC-01/work/feeds/other-6.xml (SHA-256 `da96399fdc7e30c57519502bbdcb95ae8de5492295f8ec89b7427ecc7f628cde`); evidence/previous-1/checks/AC-01/work/feeds/other-7.xml (SHA-256 `9eaa99c7d9c08c49f5e0808a915e201d30d21659eff42cbc76bfe856e92d19f9`); evidence/previous-1/checks/AC-01/work/feeds/other-8.xml (SHA-256 `a62835e13c50263e29230d6b1b226c8397bc4726296f24dd686fa1ce10774213`).
- AC-02 (scenario): pass. Evidence: evidence/previous-1/checks/AC-02/01-feed-engine.log (SHA-256 `7d563261514c53c8e4f15d43edc93b799867cd5803cc6664137bbad9c370bed4`); evidence/previous-1/checks/AC-02/driver.sh (SHA-256 `97d4e0e683b18f09de831936dd243b1f7d9f77f1a38f36c18371a03d96f689c1`); evidence/previous-1/checks/AC-02/exit-codes.json (SHA-256 `c189003ee4f80978d7b3fea4fac534f17ca415d0718adfe05e49da822a98e136`); evidence/previous-1/checks/AC-02/feed.json (SHA-256 `1d20c87abd79c6f218171fd70c9c55e6032bc74bf1c9db2a79b0de6e214fdd11`); evidence/previous-1/checks/AC-02/feeds.yaml (SHA-256 `9896c7f668dbad8e527c07aa5edf32df451d30b5c752402033a268632161b50f`); evidence/previous-1/checks/AC-02/observed-order.txt (SHA-256 `d0099ec3e730be244ac747a824b3c5a87fe59aa4c80410d8fa962c0aa99d0028`); evidence/previous-1/checks/AC-02/observed.txt (SHA-256 `7ac3e9d243a5cc8f09ef75dd33e7a7b5d6a9358f473bb9ff868159ef10704fc5`); evidence/previous-1/checks/AC-02/run.log (SHA-256 `a3e090a94f1e3931ed58d037867df96286ff34a0dbc4c7b885222574c46a9a7d`); evidence/previous-1/checks/AC-02/work/feed.json (SHA-256 `1d20c87abd79c6f218171fd70c9c55e6032bc74bf1c9db2a79b0de6e214fdd11`); evidence/previous-1/checks/AC-02/work/feeds.yaml (SHA-256 `9896c7f668dbad8e527c07aa5edf32df451d30b5c752402033a268632161b50f`); evidence/previous-1/checks/AC-02/work/feeds/other-1.xml (SHA-256 `5c47ca6793c92f945977e44e74c87ccf27f9e0f3ca099595bd2f0a9216fdae6e`); evidence/previous-1/checks/AC-02/work/feeds/other-2.xml (SHA-256 `d5f9e059d421619edfe6da8e7573009ba7a713128606acd063c1053ff193c9c8`); evidence/previous-1/checks/AC-02/work/feeds/other-3.xml (SHA-256 `dad20fb8c76941619f99f26917296a34096b5979ee8d6be5165d6421bab90fa8`); evidence/previous-1/checks/AC-02/work/feeds/other-4.xml (SHA-256 `63b5bf42b2ca04fb82d2d92001c94edd9f36a5b9e9958b8ee3ba2b168eb7cf84`); evidence/previous-1/checks/AC-02/work/feeds/simon-willison.xml (SHA-256 `99c1bc0d29c9efbbd11f756adfd5e98fb0aacf3aa65e740027328a39b290276e`); evidence/previous-1/checks/AC-02/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-1/checks/AC-02/work/state/items.json (SHA-256 `65d5bf11944fe20d458061d5395d26bdf3997e90e493bd72a20f13d33f808ef4`).
- AC-03 (scenario): pass. Evidence: evidence/previous-1/checks/AC-03/01-feed-engine.log (SHA-256 `0af30c3a00ab16b34522fb0ad88f9e379d6105b33f9907f28648d7241bbd4673`); evidence/previous-1/checks/AC-03/driver.sh (SHA-256 `6e2a1ee3d3e3254070c27b7157a7eed1d6c2f73e50bb90bd95d49f66b45215d9`); evidence/previous-1/checks/AC-03/exit-codes.json (SHA-256 `73753bbd0dcaeaf83680d0c730cf65e2e07f6d49f620b6c6030d0d3ee1360f0e`); evidence/previous-1/checks/AC-03/feed.json (SHA-256 `4d5d2794c9ee1b1f5002754408c3237c2b885a742288c3a52641da11cede6788`); evidence/previous-1/checks/AC-03/feeds.yaml (SHA-256 `db9da0a4087a188b0e7fce2a81d3b92abc921f0c2fea420664a280c1a989e126`); evidence/previous-1/checks/AC-03/observed-order.txt (SHA-256 `1c3076bd651210b7e28a0ea0548b1b0e27b569f295befcc289e5005d8a4685f7`); evidence/previous-1/checks/AC-03/observed.txt (SHA-256 `68982900e38ce22ea0d63bede38f8f25d1376173aa4e40a2f3da41d94ac9dd01`); evidence/previous-1/checks/AC-03/run.log (SHA-256 `991c0447b9e4b29ed66933be81b19c9f94f72bbd80a5d7cc79b37ff9befa192f`); evidence/previous-1/checks/AC-03/work/feed.json (SHA-256 `4d5d2794c9ee1b1f5002754408c3237c2b885a742288c3a52641da11cede6788`); evidence/previous-1/checks/AC-03/work/feeds.yaml (SHA-256 `db9da0a4087a188b0e7fce2a81d3b92abc921f0c2fea420664a280c1a989e126`); evidence/previous-1/checks/AC-03/work/feeds/hacker-news.xml (SHA-256 `3d0ed91e69592a81b87b6290d41dcd441d7901dd06315c4b07845cae505509ab`); evidence/previous-1/checks/AC-03/work/feeds/other-1.xml (SHA-256 `fe52be69f6ae49d31a4ebcd9abcd28b41d5f47291e2dba4813b7318976e8b8ec`); evidence/previous-1/checks/AC-03/work/feeds/other-2.xml (SHA-256 `9bb00cf2235ae78d15654618476dec8bb73bb8af2d95cf1e70f7093e040bc0e7`); evidence/previous-1/checks/AC-03/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-1/checks/AC-03/work/state/items.json (SHA-256 `c2d88bd42d80c6c0be7df320fc50180d238882f30ae731c29e9342ac016f1d48`).
- AC-04 (scenario): pass. Evidence: evidence/previous-1/checks/AC-04/01-feed-engine.log (SHA-256 `0fe2efe8c31d8ae7c32c21aed803ba11cc0887b617803912542faeb26af99987`); evidence/previous-1/checks/AC-04/driver.sh (SHA-256 `5a9520a1f5375b433ce1a4d7f9eecb304751154108015ac563a5d30c89ea9b37`); evidence/previous-1/checks/AC-04/exit-codes.json (SHA-256 `4851cf8bf3bfa3f1f2a81b910dce55dfd29cfa63d2b826ab90bb4c83ccd202d2`); evidence/previous-1/checks/AC-04/feed.json (SHA-256 `bfa60a98fa447fc1b993852b3f4a0fd78e563709caa50bdf0db31cf74a845b71`); evidence/previous-1/checks/AC-04/feeds.yaml (SHA-256 `8cf0658fbc60f4db911f52a1d498a177a701eba7fb2840104599d3cc2c1857fd`); evidence/previous-1/checks/AC-04/observed-order.txt (SHA-256 `f4f17727cc8bf5254660030364f50a8b701adee409e740a64dcd610f23739ab8`); evidence/previous-1/checks/AC-04/observed.txt (SHA-256 `76bba78a33e313f711833bac9ccc3ee0239f9d0834820db9c973251c3736ffd6`); evidence/previous-1/checks/AC-04/run.log (SHA-256 `06c73490ab26c0ed19312378893ef6605cccfeb38fca46367d9a1a5651234063`); evidence/previous-1/checks/AC-04/work/feed.json (SHA-256 `bfa60a98fa447fc1b993852b3f4a0fd78e563709caa50bdf0db31cf74a845b71`); evidence/previous-1/checks/AC-04/work/feeds.yaml (SHA-256 `8cf0658fbc60f4db911f52a1d498a177a701eba7fb2840104599d3cc2c1857fd`); evidence/previous-1/checks/AC-04/work/feeds/good-blog.xml (SHA-256 `d52f7673f1ecf49f1d4bb951b590960018b8adb244b91e14f49829f06b3c1c90`); evidence/previous-1/checks/AC-04/work/feeds/steelers-depot.xml (SHA-256 `9f3ba1738d46ec567710feab0b19066716469ee5aac4cbe83c52520a180ec5e8`); evidence/previous-1/checks/AC-04/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-1/checks/AC-04/work/state/items.json (SHA-256 `09f71bdf52e84213f6c47bfc44502d390f98ec9a1f9d2e86eb056313ab7085cd`).
- AC-05 (scenario): pass. Evidence: evidence/previous-1/checks/AC-05/01-feed-engine.log (SHA-256 `5e6e37440507dd5c927da829585a09fb72323605f61c7a2709c49d8bcff02470`); evidence/previous-1/checks/AC-05/driver.sh (SHA-256 `ecd19fdb5a1eb57470cfb9a24dd61e10577938b584db4092227b11663241f402`); evidence/previous-1/checks/AC-05/exit-codes.json (SHA-256 `212eb49ba46121ed7354b57286ddae50cd7d7505e34b05a0f1c2f6be4dbfed52`); evidence/previous-1/checks/AC-05/feed.json (SHA-256 `341687399f6d362e0e78d007348d91774738f23069e3116b51afe4dc1b0ca82d`); evidence/previous-1/checks/AC-05/feeds.yaml (SHA-256 `2c591a08b7ae641fb33968a926c8ea3174da6257c552a09822909a3925a541f1`); evidence/previous-1/checks/AC-05/observed-order.txt (SHA-256 `86c2d65475c3217fe311e371ba424c3409b10f4d093dce64083aab880e7bd5fd`); evidence/previous-1/checks/AC-05/observed.txt (SHA-256 `16c93c8e6dc1cf3a8eb8a7fd37904c348096306a388412ae547a461c1c1f3f28`); evidence/previous-1/checks/AC-05/run.log (SHA-256 `8abdbc45bd5e8c94c27f09ffd6d775fbdacba36feec984acfac37caf5a061d2d`); evidence/previous-1/checks/AC-05/work/feed.json (SHA-256 `341687399f6d362e0e78d007348d91774738f23069e3116b51afe4dc1b0ca82d`); evidence/previous-1/checks/AC-05/work/feeds.yaml (SHA-256 `2c591a08b7ae641fb33968a926c8ea3174da6257c552a09822909a3925a541f1`); evidence/previous-1/checks/AC-05/work/feeds/good-blog.xml (SHA-256 `c4c5e39bd3b52a6e3358ee3ff7adb086e59975825bae37fb57e8dc81314ad44d`); evidence/previous-1/checks/AC-05/work/feeds/steelers-depot.xml (SHA-256 `38444dd50d46e5d8bdfdf61eb842d800f8ded0fbd6cd8b63279a21283967ac35`); evidence/previous-1/checks/AC-05/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-1/checks/AC-05/work/state/items.json (SHA-256 `b5151b488de7a784385e6227a8afbf66000d3ede61c10d365e06e3d719290aa4`).
- AC-06 (scenario): pass. Evidence: evidence/previous-1/checks/AC-06/01-feed-engine.log (SHA-256 `097597c2e152370349841a0b4321a8054d5518ea28420afc873d7403c61c7d02`); evidence/previous-1/checks/AC-06/driver.sh (SHA-256 `9b386880c9a7d9723016eb350e87a85f0ad5f556c110eae27f829f8f6f1bba36`); evidence/previous-1/checks/AC-06/exit-codes.json (SHA-256 `410635619a273dd291ab13cbe423e3cf09a31db639d9721dbe38ba1c47ee04eb`); evidence/previous-1/checks/AC-06/feed.json (SHA-256 `c506b6c1d6c6ce42f2ed6067986cb55df969ff7dfcdc01570dd24f31c2f4849d`); evidence/previous-1/checks/AC-06/feeds.yaml (SHA-256 `b6ce322c30378aafa9f42fef5c5c340c1ce3aad8fcc0a29f7b8decd8dfdfe0d7`); evidence/previous-1/checks/AC-06/observed-order.txt (SHA-256 `e660faebd41a85b9154f5ed25e8c0536df4083064b986cbd49f44faa3b81a527`); evidence/previous-1/checks/AC-06/observed.txt (SHA-256 `7b7cc1bcc0b0935d1d3bbd8abb2a4e698063c14e7ab17d8cdc8c8d7ca5a9d749`); evidence/previous-1/checks/AC-06/run.log (SHA-256 `aa213855a5fa8345f0894730c6e352383965d0dc60dc59d6318628153d7a59e4`); evidence/previous-1/checks/AC-06/work/feed.json (SHA-256 `c506b6c1d6c6ce42f2ed6067986cb55df969ff7dfcdc01570dd24f31c2f4849d`); evidence/previous-1/checks/AC-06/work/feeds.yaml (SHA-256 `b6ce322c30378aafa9f42fef5c5c340c1ce3aad8fcc0a29f7b8decd8dfdfe0d7`); evidence/previous-1/checks/AC-06/work/feeds/reddit-nfl.xml (SHA-256 `021f5c112abdf14c25c1853ec7c45edcfe4118883a7ef3cf10099f2d4753696b`); evidence/previous-1/checks/AC-06/work/feeds/steelers-depot.xml (SHA-256 `2bbdb340f07bccf92c445027f22f48b998c8cb6ead695e790bf70b8945a212b9`); evidence/previous-1/checks/AC-06/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-1/checks/AC-06/work/state/items.json (SHA-256 `15c293e50eaf9e7ac8cd07ee1ced43dbeface9ee202be9e72c803245c034c5f1`).
- AC-07 (scenario): pass. Evidence: evidence/previous-1/checks/AC-07/01-feed-engine.log (SHA-256 `e1400f3607afb1549385a3ca7462e4c2ae2209371f77bd5afa8c3394810c7e62`); evidence/previous-1/checks/AC-07/driver.sh (SHA-256 `ffff8d957d498bd59f0986e6bd302e3eaffb30e09ec774ee7dc27766587dddc9`); evidence/previous-1/checks/AC-07/exit-codes.json (SHA-256 `5999888dc85571fe4e76345d66914fdadbc86ad43af16334568e4306226cb30f`); evidence/previous-1/checks/AC-07/feed.json (SHA-256 `47278ac18f158a82059f679d39c27209902b0430ae84c8ef3d5138db4b2f4a57`); evidence/previous-1/checks/AC-07/feeds.yaml (SHA-256 `afca9bee3eeccf24c1ccca16e7adc7d4b8b73d37580dbd43502101a2c91f645b`); evidence/previous-1/checks/AC-07/observed-order.txt (SHA-256 `5e88287cb911af0b8dfc25cdf9d2d01da2187702b655cf28b53ac10c252681ba`); evidence/previous-1/checks/AC-07/observed.txt (SHA-256 `6c5aaebcb59deb60a5287a1a75834029d07bab009b0370aeff31dddbb145492b`); evidence/previous-1/checks/AC-07/run.log (SHA-256 `3923742d419a9cfe1105a5de51b0bcbe6ae9b193031282f64c07147ebaf92454`); evidence/previous-1/checks/AC-07/work/feed.json (SHA-256 `47278ac18f158a82059f679d39c27209902b0430ae84c8ef3d5138db4b2f4a57`); evidence/previous-1/checks/AC-07/work/feeds.yaml (SHA-256 `afca9bee3eeccf24c1ccca16e7adc7d4b8b73d37580dbd43502101a2c91f645b`); evidence/previous-1/checks/AC-07/work/feeds/blog-1.xml (SHA-256 `10ce4e2b39457a5c7ee388df39697095ab7abb60f7c155f699022ecd3a3aef9e`); evidence/previous-1/checks/AC-07/work/feeds/blog-10.xml (SHA-256 `9ea0fcfd57ea08fc2e79af156ebc144a18430429fa0352f7151c067a3d27801b`); evidence/previous-1/checks/AC-07/work/feeds/blog-2.xml (SHA-256 `740e7619cac8c361f14c076a03846e6a061b88cb0eb732fa19f32eba5ebd98e3`); evidence/previous-1/checks/AC-07/work/feeds/blog-3.xml (SHA-256 `b3f553ddb8281180e38bfdca3ae6f62e2ba84ddfcc1165fde9eb83226c61ed48`); evidence/previous-1/checks/AC-07/work/feeds/blog-4.xml (SHA-256 `badd3a297d1d1e7e7f82b203d69155259f705740f9407a734c5c7524c4d7aacf`); evidence/previous-1/checks/AC-07/work/feeds/blog-5.xml (SHA-256 `cbdacc979d7ac868c2f4baa4bf9a0c725a532d9710edf05e1bd38d5311d0a5db`); evidence/previous-1/checks/AC-07/work/feeds/blog-6.xml (SHA-256 `fcc0a12efc2d9826dcbf0e8ef11037185dc1e7a1d93b1f7d51ccd28163101988`); evidence/previous-1/checks/AC-07/work/feeds/blog-7.xml (SHA-256 `f626b45ee0263be8eabc706e76034e85a0963c766bbed9345e57463a9189d153`); evidence/previous-1/checks/AC-07/work/feeds/blog-8.xml (SHA-256 `4b0d16d3623b3ec09d38372d3b14381cb3bbd52700a7a1f59d96f6db5c447d58`); evidence/previous-1/checks/AC-07/work/feeds/blog-9.xml (SHA-256 `da21425ba753f7e7e355e2ffaca90b6299b5e1748e1151e50e56b7e429421db9`).
- AC-08 (scenario): pass. Evidence: evidence/previous-1/checks/AC-08/01-sh.log (SHA-256 `6fee1ec087e175af57bab9430f5445dad985b919f5df051e853984fd23e52bc1`); evidence/previous-1/checks/AC-08/02-sh.log (SHA-256 `029eb5861a9ed5e758a287c9ed9e04a423c838c6617cd5c079e0f4bcd242b74b`); evidence/previous-1/checks/AC-08/03-sh.log (SHA-256 `69f28dbdefde495572df7a08b7ea0b2028a005050d33413f11ed355553b2ed12`); evidence/previous-1/checks/AC-08/04-sh.log (SHA-256 `1e32e0d2cec398ecf8b720fb68162de0f7745c288e3790053c93c2534f78a23f`); evidence/previous-1/checks/AC-08/05-sh.log (SHA-256 `2beacd0cea614698aa1ac001c68d1a3c7f1e854d3c6b92343a2a0ae671388a0f`); evidence/previous-1/checks/AC-08/06-sh.log (SHA-256 `2e3d865ebd42f91cf71fada679f006a561a34a71537e31180847fcd764ad48a8`); evidence/previous-1/checks/AC-08/07-sh.log (SHA-256 `52215962c6233b523a55c63af25cfa94973e0916cf2428b0cbf72d83e8484a19`); evidence/previous-1/checks/AC-08/08-sh.log (SHA-256 `7a38c548ef7361ac667da75782002cfb874c95fe50b5404f6c16a88756a6c25d`); evidence/previous-1/checks/AC-08/09-sh.log (SHA-256 `0cf635c722c68c7ee5dadad9dc076a2daea51560efe5e8ed07e8a937e7105827`); evidence/previous-1/checks/AC-08/driver.sh (SHA-256 `efd30450e3bdf508ca929a523cdcb971ce8cce3a2c5b115cd31780a934c459e4`); evidence/previous-1/checks/AC-08/exit-codes.json (SHA-256 `530c9cc235b9f0ed6dd1998a46d5b6a103a3a5a75b06ff87f905be5852918ec2`); evidence/previous-1/checks/AC-08/observed.txt (SHA-256 `4ddf81e40485cec3520bea1947148648445b6faac6a86a165d1e70b27113d691`); evidence/previous-1/checks/AC-08/out-v0.txt (SHA-256 `b9113db3cbdad2f4db59c632ae421ef4b9cfaa6d5cd5b4c0df37bb3692289718`); evidence/previous-1/checks/AC-08/out-v101.txt (SHA-256 `c90a142508a888a9f897135e6d4f2154a4e6637c34a262bec9d2c2a410e354c4`); evidence/previous-1/checks/AC-08/out-vbig.txt (SHA-256 `278aca75b652054239307f6f1e6b9b819a40cb66cf2ce1add596db6135445034`); evidence/previous-1/checks/AC-08/out-vempty.txt (SHA-256 `851042b952bdd3c65c21d8977ca64667426d1aaf16d69cf11b0b96c61280abab`); evidence/previous-1/checks/AC-08/out-vfrac.txt (SHA-256 `9ec825cdf43305a1d00bf7fe73ad9ee3889f17bfece1338db231e2c7c71b9376`); evidence/previous-1/checks/AC-08/out-vlots.txt (SHA-256 `6421e44a6b9c48fe4d4906400eb2d92b04e17221d83e93d06f8a2b545e4e811f`); evidence/previous-1/checks/AC-08/out-vneg.txt (SHA-256 `af716687b786a6350667ae4ea5da028dab944f977a0d0430f99fa75929454225`); evidence/previous-1/checks/AC-08/out-vtrue.txt (SHA-256 `26f2f11c87a08368f586955b9a0fbeea6da92bf7e3fd1d9a9a0304334ac3ab05`).
- AC-09 (scenario): pass. Evidence: evidence/previous-1/checks/AC-09/01-sh.log (SHA-256 `958be300254f71db9b9cbd2013946cfc9d18411985b8989b669965f3458e24aa`); evidence/previous-1/checks/AC-09/driver.sh (SHA-256 `c71630c77fa46f94679a2bbe6ea3523602c70396d1a85bc3153cb513c5a81bc9`); evidence/previous-1/checks/AC-09/exit-codes.json (SHA-256 `864ec9e393e127278d59fdd94ca108510cde44425da6bd69d26a365debdaee27`); evidence/previous-1/checks/AC-09/observed.txt (SHA-256 `ac19f706aaf121276b19851031f10c08572c7a08a24318c67c376fcb2c34abb8`); evidence/previous-1/checks/AC-09/out.txt (SHA-256 `b56b995dba9fcd0e9ad60e5c57863de51592f50ee51487b879b7cdc3d66b9bf6`); evidence/previous-1/checks/AC-09/run.log (SHA-256 `fddfa14911350c0d05da2b6eaabb0a534d6f7809abef362a81d1ec542eae9efa`); evidence/previous-1/checks/AC-09/work/feeds.yaml (SHA-256 `e822e8dfba8c0e1266acdc940aa0b9e5515bbf8d9d771761cfc4b33d2a1c6a1c`); evidence/previous-1/checks/AC-09/work/feeds/steelers-depot.xml (SHA-256 `4376bcd9c4329e56a7a8c5b658537946bed1900852705cdc150886faef4975bb`); evidence/previous-1/checks/AC-09/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`).
- AC-10 (scenario): pass. Evidence: evidence/previous-1/checks/AC-10/01-sh.log (SHA-256 `1dd26a3288e76eb522e8969bce2d4575b3585c33573205619c94730fbc2b15e6`); evidence/previous-1/checks/AC-10/02-sh.log (SHA-256 `1dd26a3288e76eb522e8969bce2d4575b3585c33573205619c94730fbc2b15e6`); evidence/previous-1/checks/AC-10/driver.sh (SHA-256 `b8313d789f0f1cd68e74f7ed38027971097bb66f7e18dd3c93898e289ea183fe`); evidence/previous-1/checks/AC-10/exit-codes.json (SHA-256 `bae933c1f4c983d39418c12398c03a8c52a0455abcabaf4878d7fe78b4bc2655`); evidence/previous-1/checks/AC-10/feed-after.json (SHA-256 `bd4b886c02d42da1474150c3e8876b074d68a491e662406b8f6337ddc9123cfd`); evidence/previous-1/checks/AC-10/feed-before.json (SHA-256 `5221bcd1f7c14ef61db8f92a9aec78a7bef50dc8ab5eb8d85740e498f488cc31`); evidence/previous-1/checks/AC-10/feeds-broken.yaml (SHA-256 `470ee78c185ba8105296aa9ed50ea075b85a7f1a2ffc6ee76f5e4b5ddf9bbe3f`); evidence/previous-1/checks/AC-10/observed.txt (SHA-256 `0ae82d3f051969e109b819f1f25f5e5249777f13e3c89067dc0d13b82218bb3e`); evidence/previous-1/checks/AC-10/out.txt (SHA-256 `d5d70a91212ce8f19b3e2c557757bb5ef95544ac5282369481270b4655a7eca9`); evidence/previous-1/checks/AC-10/run.log (SHA-256 `f5b60befd7599281073a02e21404197c4c707ea3b9a2c64e81bc9ff9009ee369`); evidence/previous-1/checks/AC-10/work/feed.json (SHA-256 `bd4b886c02d42da1474150c3e8876b074d68a491e662406b8f6337ddc9123cfd`); evidence/previous-1/checks/AC-10/work/feeds.yaml (SHA-256 `470ee78c185ba8105296aa9ed50ea075b85a7f1a2ffc6ee76f5e4b5ddf9bbe3f`); evidence/previous-1/checks/AC-10/work/feeds/good-blog.xml (SHA-256 `d52f7673f1ecf49f1d4bb951b590960018b8adb244b91e14f49829f06b3c1c90`); evidence/previous-1/checks/AC-10/work/feeds/steelers-depot.xml (SHA-256 `4376bcd9c4329e56a7a8c5b658537946bed1900852705cdc150886faef4975bb`); evidence/previous-1/checks/AC-10/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`); evidence/previous-1/checks/AC-10/work/state/items.json (SHA-256 `de949cb193a3912a07e8ed47b8c8d9b8be80671f05ec3e1cbe4f917709b8a3d4`).
- AC-11 (scenario): pass. Evidence: evidence/previous-1/checks/AC-11/01-sh.log (SHA-256 `beb9efcd5a1a833a4842345e3f3a54977cc82d78f3dbfb3fbcd09e16a1f68887`); evidence/previous-1/checks/AC-11/driver.sh (SHA-256 `b6827537b0e38ce5e3c83571ab41b17f6f5b14bc271da90666d109c5d3994613`); evidence/previous-1/checks/AC-11/exit-codes.json (SHA-256 `3ef2b6d34fe2c143c0d8523556ebaec3256496b1040edbf82b6a86be9de3f3d0`); evidence/previous-1/checks/AC-11/observed.txt (SHA-256 `fc6e600221c28d01e247ab56ad9ba84b5d83ada33b65b57ec51b4cd3d3d2fbcd`); evidence/previous-1/checks/AC-11/out.txt (SHA-256 `ad2c647df05673e2fccfc5c0adb1848d07b6b6aebb696d20f22281d306b9e0da`); evidence/previous-1/checks/AC-11/run.log (SHA-256 `db1836054924e7e367589ef9d07c963d30cfed84100f2ab5d5a3e588aec2c092`); evidence/previous-1/checks/AC-11/work/feeds.yaml (SHA-256 `c34eb475e613b9fd9dff759466a8a4bdc7580b79d0c5d67c1521d309f724d38f`); evidence/previous-1/checks/AC-11/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`).
- AC-12 (scenario): pass. Evidence: evidence/previous-1/checks/AC-12/01-sh.log (SHA-256 `3c8f9b7bd6ad8742154e1665c23249efde94ee44cf5686279180b0ec7e826096`); evidence/previous-1/checks/AC-12/driver.sh (SHA-256 `a8bd7db1e47fe2e1d277c0758faecc9827f4aa74504a507fdb8635409416df9c`); evidence/previous-1/checks/AC-12/exit-codes.json (SHA-256 `0e7a16f81d533f3ed538eeb833799370aa12e2c665e327e04f8769a32fb9c802`); evidence/previous-1/checks/AC-12/observed.txt (SHA-256 `f390df9dcb8cab9d3bd31b2908092a153f315c4bd7e3fa5b2e10a10bcf769590`); evidence/previous-1/checks/AC-12/out.txt (SHA-256 `5fa5d92b04a2aabab74d5c31d24c2aec0a38cd39cbd31c7c73e5ceb2e5f0655d`); evidence/previous-1/checks/AC-12/run.log (SHA-256 `dede93598603b61725d0e2a5c46e15b7e31fe7ef453c038933ecd3f8ad8f0fb0`); evidence/previous-1/checks/AC-12/work/feeds.yaml (SHA-256 `0e3ae23171f0f507928e6b21898cbb41fa57317ac92347ec3406cfee9c5bb0af`); evidence/previous-1/checks/AC-12/work/feeds/steelers-depot.xml (SHA-256 `4376bcd9c4329e56a7a8c5b658537946bed1900852705cdc150886faef4975bb`); evidence/previous-1/checks/AC-12/work/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`).
- R1 (matrix rule): pass. Evidence: evidence/previous-1/checks/R1/tests.log (SHA-256 `951acdaa703a98f6d4afb28089fd8ac058e458f90e2f5dee129156d6dfde707a`).
- R2 (matrix rule): pass. Evidence: evidence/previous-1/checks/R2/tests.log (SHA-256 `d4b0032cb2fb9ce53c6cb252b79a1eb3b73ac37c9a659756f834339b228cfb18`).
- R3 (matrix rule): pass. Evidence: evidence/previous-1/checks/R3/tests.log (SHA-256 `36cf0652081816d3f665435e8b1ae94a8cc9250f19d57c019a5d660f623aaebc`).
- R4 (matrix rule): pass. Evidence: evidence/previous-1/checks/R4/tests.log (SHA-256 `c1503e4c651d6c3236ad6e128e6fa32b1bd0cd038ca5ff3866166a576b133864`).
- R5 (matrix rule): pass. Evidence: evidence/previous-1/checks/R5/tests.log (SHA-256 `2f5f8a50e0dfcfa153af69f6d4b590d6c06d8fad3ff7b086ab2f270648e5c46c`).

Other evidence files from this run:

- evidence/previous-1/contract-check.log (SHA-256 `a5d719fe6c3c5b9cbf3b0da70fe72cfb37ae70d6c9a2b4827a04ab5bc9bd68bb`)
- evidence/previous-1/gen.sh (SHA-256 `e128760f9f49ebea2be2b30e8e198070718a510ec85d99587815b10655f3871f`)
- evidence/previous-1/gen2.sh (SHA-256 `b4043bf1bb2127af49642897dc639816eb19d19cf08df5e3aed8e60d94087b49`)
- evidence/previous-1/test-suite.log (SHA-256 `0ba10639936fd9d89f3e4dfccafb31f7495044eecc3bca8b268e1e8c442bce31`)
- evidence/previous-1/tests-run.log (SHA-256 `0ba10639936fd9d89f3e4dfccafb31f7495044eecc3bca8b268e1e8c442bce31`)

### Run 2 of 2: PASS

Review loop 1, at commit `49ea7d6c6884ca0ed78683fef13591cdf2254340`, recorded 2026-12-17T04:50:21+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/checks/AC-01/01-python3.log (SHA-256 `36ad8155e4fa39d92a1c845cbc1153cbad68c6eca1a400c2284eccdb188d93f6`); evidence/checks/AC-01/02-feed-engine.log (SHA-256 `740139dd73bee3632666d2a860fd5d58414cca9bb3fb5c1189750760c0944492`); evidence/checks/AC-01/driver.sh (SHA-256 `b7a98f8de4bf8108448fb7ebd9d99cd0e5780faf980515ee198a4167f96a9982`); evidence/checks/AC-01/exit-codes.json (SHA-256 `6c7224177bdbe80e329d4026281bde1e590899de5961c9da1ad51a057cbc3aeb`); evidence/checks/AC-01/observed.txt (SHA-256 `12240105f857de2628fd986ac52358f215f2562f800d8b487cdf5d046f3030ba`); evidence/checks/AC-01/run.log (SHA-256 `9e01ab67547a70c3f66046044d1a4a7a986e2e12055817270398d50901f5df2e`); evidence/checks/AC-01/summary.txt (SHA-256 `d1d3901284bc1bc9d21ac7f7543360fbe42e32605d88e3095aedd49b3a99f517`); evidence/checks/AC-01/work/feeds.yaml (SHA-256 `1516343c3bb594c59f6fc75ed09e76e36769ac2b0715fa0f90f775436c769ce4`); evidence/checks/AC-01/work/samples/b1.xml (SHA-256 `0543c604c6032d735790c118089e925a9cb550cee74fcb1a7d2c53d2d5974a34`); evidence/checks/AC-01/work/samples/b2.xml (SHA-256 `ba5d45e2cb12f03bc5f68eaf1deac84625c73a61bc1ee5409f276918030ab070`); evidence/checks/AC-01/work/samples/b3.xml (SHA-256 `c22d7f5f4568a57a26097365242668e368769e3f5052d38adf5af73f108da89c`); evidence/checks/AC-01/work/samples/b4.xml (SHA-256 `e36ca06e00095276dc6eb2605882d9d7cff5ed484da8667955c3ce7e59c1f2b5`); evidence/checks/AC-01/work/samples/b5.xml (SHA-256 `f7eed927728dbd4ce5932e94e4127c592e1ba29bb94a7a4c58b84cf797adfd29`); evidence/checks/AC-01/work/samples/b6.xml (SHA-256 `cfc5bc5abab033f322ddf36e3495004165710965c46df2cfb321029f17267535`); evidence/checks/AC-01/work/samples/b7.xml (SHA-256 `3859795f53733aabe412a05772f52aaf863e9f84e0e8ac244b49f2f7a92912c4`); evidence/checks/AC-01/work/samples/b8.xml (SHA-256 `049cb8436d7b906c9d7cf6ef08161e2ab9adff52ed07e8abc0893daa58f6f5e5`); evidence/checks/AC-01/work/samples/steelers-depot.xml (SHA-256 `494cc903ef418387198206fc12a3dee2603509ac3450ec71123604a88a344471`); evidence/checks/AC-01/work/site/data/feed.json (SHA-256 `87320c86203f8e76ced57ad5a3d0dd955790c5d0fe1647065c8923b889e8475f`); evidence/checks/AC-01/work/state/items.json (SHA-256 `79e71dca09f560d6b02d7aba6d9e4fbbd8aee59207742471403cca834cceaa21`); evidence/checks/AC-01/work/summary.txt (SHA-256 `d1d3901284bc1bc9d21ac7f7543360fbe42e32605d88e3095aedd49b3a99f517`).
- AC-02 (scenario): pass. Evidence: evidence/checks/AC-02/01-python3.log (SHA-256 `fb896445dd7df5ea4b010d0d77cb35fd183d00faf81433ff19311eaa4f482765`); evidence/checks/AC-02/02-feed-engine.log (SHA-256 `72a79d81ce0658135d496af65ce15137b84c1ddb2957502b4743ecdf61471f5a`); evidence/checks/AC-02/driver.sh (SHA-256 `e8cacab862972fd40342dcafd092930e3ca522ea3458687feab3c9506f247d58`); evidence/checks/AC-02/exit-codes.json (SHA-256 `f6644e628bc1231e692a2c6542c19106be798fea2003f826ca69188cee9c4130`); evidence/checks/AC-02/observed.txt (SHA-256 `55c75429c81a048c72cf806213961e323267f1f60545397abc71d2f9a49df281`); evidence/checks/AC-02/run.log (SHA-256 `33d9981fbe158ea8d803d8f25eaf625ed134b8b47df7f18b34f2fac5060b200b`); evidence/checks/AC-02/summary.txt (SHA-256 `03e0edb93a0aa1e20105dc1addbe1f6dce42f4d2cba2ddaef34f61dc5eff237d`); evidence/checks/AC-02/work/feeds.yaml (SHA-256 `d7e8e2c11193d6075c76ee55b937458e1c623a1560503406d6b7c25193b61f81`); evidence/checks/AC-02/work/samples/o1.xml (SHA-256 `eb2e324db2dea5476551883ebdaf9b381ffa9e67e46633100b76311f2c2f15c2`); evidence/checks/AC-02/work/samples/o2.xml (SHA-256 `1f0994d5c3ed98966478f4655d00493ebb385946746781f0a6d876ef9a6c8b47`); evidence/checks/AC-02/work/samples/o3.xml (SHA-256 `c1fa5393fcff5861605bd237557658976d5c76e649d7f2d1382457c8a1fc2a4c`); evidence/checks/AC-02/work/samples/simon-willison.xml (SHA-256 `85846b53f87e9d609813ed621f1e9c0a8d3caddcc4470db4b49154bb655678ba`); evidence/checks/AC-02/work/site/data/feed.json (SHA-256 `1cc684935dac10c591074d2d87e9aebee6f073fe029dc56056bc8ee9bdc3068c`); evidence/checks/AC-02/work/state/items.json (SHA-256 `79e71dca09f560d6b02d7aba6d9e4fbbd8aee59207742471403cca834cceaa21`); evidence/checks/AC-02/work/summary.txt (SHA-256 `03e0edb93a0aa1e20105dc1addbe1f6dce42f4d2cba2ddaef34f61dc5eff237d`).
- AC-03 (scenario): pass. Evidence: evidence/checks/AC-03/01-python3.log (SHA-256 `ab87b0b98d02c37e93d8b9417f0b2a495e120726ebc4d51742c18c5118039748`); evidence/checks/AC-03/02-feed-engine.log (SHA-256 `779ac782e6b020e122b58dd930df927fa80f019249f47e2382b71e6c086b6602`); evidence/checks/AC-03/driver.sh (SHA-256 `01099b9925834f8dd9a19e24b1d61de28c2928c6f09223c3d488fa818414f87b`); evidence/checks/AC-03/exit-codes.json (SHA-256 `b88d29e7daaa903c819c23513bc7a43b59b87a1e461b7fd716215883122862c0`); evidence/checks/AC-03/observed.txt (SHA-256 `d00e4ad634136a4a7069810d980e40a82fa61f9da730caba44c9b54ff1209487`); evidence/checks/AC-03/run.log (SHA-256 `f240f6fc544b8146a6fcdc54f5f7c32d4a6fb6969729199b1b3439e9fb94f0e4`); evidence/checks/AC-03/summary.txt (SHA-256 `498b4f9763d9d7ddeb734154fb6fe48cf1e6521008ff13efe0f1234daee26f7d`); evidence/checks/AC-03/work/feeds.yaml (SHA-256 `cf99f4c24ba79cc0f68bfe8a703117cd3f7711c9c3d2870d31119a0fdaf4a162`); evidence/checks/AC-03/work/samples/hacker-news.xml (SHA-256 `c87fb6d8239adb9ee0afda86b31501394ed9f8725de173a78f0a49199b79974d`); evidence/checks/AC-03/work/samples/o1.xml (SHA-256 `a542fca879ce427c0c0ce86f8aba2ecdfd000cb6f1c6e7dc43e2f2b2946b84b5`); evidence/checks/AC-03/work/samples/o2.xml (SHA-256 `fa0a8d8139aed03474d669c1b336a993e060fe11f9febfdabf2038cee422d28a`); evidence/checks/AC-03/work/site/data/feed.json (SHA-256 `69aac867bc7861dc0037507f7b204577ea0814835b9ebae9994fd94ca0304b96`); evidence/checks/AC-03/work/state/items.json (SHA-256 `79e71dca09f560d6b02d7aba6d9e4fbbd8aee59207742471403cca834cceaa21`); evidence/checks/AC-03/work/summary.txt (SHA-256 `498b4f9763d9d7ddeb734154fb6fe48cf1e6521008ff13efe0f1234daee26f7d`).
- AC-04 (scenario): pass. Evidence: evidence/checks/AC-04/01-python3.log (SHA-256 `3718e44c9acae843ad01c3ec3cc93d4e6986f4f4d9073064839a13f35cd84fea`); evidence/checks/AC-04/02-feed-engine.log (SHA-256 `52bd5c20d8475bffa9da89e4778640a5147ed1a6d520bed6658504cfd0a040d3`); evidence/checks/AC-04/driver.sh (SHA-256 `d42dcac945ba62acd1cbd4f46b0af65fff8b12d59df57ed6ca3e3feb0f67619e`); evidence/checks/AC-04/exit-codes.json (SHA-256 `683055c6851d87e9aa26c6ecb7b6288c0b9345013e92bb656af15f4363919637`); evidence/checks/AC-04/observed.txt (SHA-256 `c21f14e833cf16527cb20bfd54384103bc33e786e3c18db6d60e31f240f4b2f7`); evidence/checks/AC-04/run.log (SHA-256 `6565f14dfb6bacdc1c9bb5bcf3fb8745777d0effd8bea825ee8f682712cabfc7`); evidence/checks/AC-04/summary.txt (SHA-256 `03a27cb9b3302dfcc38c475d3748ff1450eab296212d493a270f4c027e2cb770`); evidence/checks/AC-04/work/feeds.yaml (SHA-256 `074dc62570f14b01bff777d29af36da16304ed48d547cd81d2ec4852b628fd77`); evidence/checks/AC-04/work/samples/good-blog.xml (SHA-256 `9cb1ab941045964b0c27019e7eb29f183e120b072fd84d044d4358f89d5ef58b`); evidence/checks/AC-04/work/samples/steelers-depot.xml (SHA-256 `1bae782c308d9404cd97cc9cc66093ae1b1d765f955d8a87943b90365319ed8f`); evidence/checks/AC-04/work/site/data/feed.json (SHA-256 `46370be24fc0c6041431ad361345269f12eda003aa81d8add1822f67f7b04285`); evidence/checks/AC-04/work/state/items.json (SHA-256 `79e71dca09f560d6b02d7aba6d9e4fbbd8aee59207742471403cca834cceaa21`); evidence/checks/AC-04/work/summary.txt (SHA-256 `03a27cb9b3302dfcc38c475d3748ff1450eab296212d493a270f4c027e2cb770`).
- AC-05 (scenario): pass. Evidence: evidence/checks/AC-05/01-python3.log (SHA-256 `c8f194ea8107820e8d19b3ea9adad8b093dc28e8f10a980c5c3935404eed0fa6`); evidence/checks/AC-05/02-feed-engine.log (SHA-256 `ff482f3d559998d55f23480f3c4b3c8f1d09404a0bfe1bd743dd366b6b868e4a`); evidence/checks/AC-05/driver.sh (SHA-256 `1c6462cacead2ef3d90a756a7662ddc51db7af052a82c2ce19eb73b1101949dd`); evidence/checks/AC-05/exit-codes.json (SHA-256 `7817b8a98d96ea50043638ac9f01666e90b0222b923c5f6aa6784957c0272ff8`); evidence/checks/AC-05/observed.txt (SHA-256 `a2e8fcc076539c266c180d82914f024e1e2a0fdff42d4cc62afe925876b60954`); evidence/checks/AC-05/run.log (SHA-256 `ebed075837d4118f966010731657eb9181941a1825f526534179c94b62ea6951`); evidence/checks/AC-05/summary.txt (SHA-256 `ba5540df236946af091a5534bde836dd7b21e4647c048e04ac9b6c4d9eb234ec`); evidence/checks/AC-05/work/feeds.yaml (SHA-256 `ed97e77e7405ddea913885bc6463282f6b6d49d50f150937e43e8528807732bc`); evidence/checks/AC-05/work/samples/good-blog.xml (SHA-256 `f7edb6a5dc63805ac0db2657e33aceff81548d142253d7ea790a7cb530873413`); evidence/checks/AC-05/work/samples/steelers-depot.xml (SHA-256 `615c87ec02b1d61ed22821e8d253a2f366e134b0fba7a842fba9e108f94b03d6`); evidence/checks/AC-05/work/site/data/feed.json (SHA-256 `2285bc83f158463cd24d22b1323835491394e641fa98203e0e09a9e4e370f2bb`); evidence/checks/AC-05/work/state/items.json (SHA-256 `79e71dca09f560d6b02d7aba6d9e4fbbd8aee59207742471403cca834cceaa21`); evidence/checks/AC-05/work/summary.txt (SHA-256 `ba5540df236946af091a5534bde836dd7b21e4647c048e04ac9b6c4d9eb234ec`).
- AC-06 (scenario): pass. Evidence: evidence/checks/AC-06/01-python3.log (SHA-256 `4937076cf8d6072bcd2a64097c1c7dc780521eb53348582db6efd2f8218f9e11`); evidence/checks/AC-06/02-feed-engine.log (SHA-256 `720f3b7935119eb3fa02cfb6e92b06ac41df99850eb1e3848a6e1eac2cc643ad`); evidence/checks/AC-06/driver.sh (SHA-256 `f6326364885a0ee4a3a3952b40cab91e5010a899eaf86e3189f2992b197c9973`); evidence/checks/AC-06/exit-codes.json (SHA-256 `aa133a1c5b3955ce11e98f731c0fe2f001b52fb00b7dbe42a27c2a2364b15d9d`); evidence/checks/AC-06/observed.txt (SHA-256 `2fc84bd2111d43222dc0ee78eb8587c0f0664063aab0a7f30319a7e5eba4a7b3`); evidence/checks/AC-06/run.log (SHA-256 `325c074d8fb6d236a994b208f0cc4eb46c98d9e6f17f41e12ef01183bb7f7513`); evidence/checks/AC-06/summary.txt (SHA-256 `acef4532232ca2634c06a12151ab02edf0337308401bf763e90247a2429771aa`); evidence/checks/AC-06/work/feeds.yaml (SHA-256 `ebbba142d473c73ce9a9009fd10749c4130a15da9c257a358d511941a7076229`); evidence/checks/AC-06/work/samples/reddit-nfl.xml (SHA-256 `e6d551dd9ebc1bf6f90a64cdbf9a12c597c0567abcd4beab95236db6d5887c6b`); evidence/checks/AC-06/work/samples/steelers-depot.xml (SHA-256 `a3f798a51ed416044a792b3020fad802a99c9442ace3c92481781f2c2fe517b1`); evidence/checks/AC-06/work/site/data/feed.json (SHA-256 `9b78cbe3ac0b7a303b9061c3eb96dc95a77acc8555d819f267b20b96a4a2dc15`); evidence/checks/AC-06/work/state/items.json (SHA-256 `79e71dca09f560d6b02d7aba6d9e4fbbd8aee59207742471403cca834cceaa21`); evidence/checks/AC-06/work/summary.txt (SHA-256 `acef4532232ca2634c06a12151ab02edf0337308401bf763e90247a2429771aa`).
- AC-07 (scenario): pass. Evidence: evidence/checks/AC-07/01-python3.log (SHA-256 `9fc443e4d2f3bb65be1357a077363dddf2a7dee9809d968cfcd647c56de342c6`); evidence/checks/AC-07/02-feed-engine.log (SHA-256 `11badb03f1d135eec8227b9f410efa6a5a212f66c6972c81e203f21e45ea85e5`); evidence/checks/AC-07/driver.sh (SHA-256 `b2b5f85271e5b650eb4b5fabc1fe895375dd60a4d5e8bfe986fb42729c73a295`); evidence/checks/AC-07/exit-codes.json (SHA-256 `672efaa15118ad0b4e181f53de0a382f51bb2bd0b6f490c5a4afcb9e29ff5241`); evidence/checks/AC-07/observed.txt (SHA-256 `373d2d49e505ac401c599daaa20ed553068f221f4ee590b388ce34bbef5dc4fb`); evidence/checks/AC-07/run.log (SHA-256 `079c3a299ed951d3dfc2de7500f3fd9d30442228e73a7c5802c9f50fa3aa81d8`); evidence/checks/AC-07/summary.txt (SHA-256 `cef83c9306b1a045ac913168749731898553d5683b7ddb15bc1eefbe34ad1f8c`); evidence/checks/AC-07/work/feeds.yaml (SHA-256 `d376b61765159d2265a30e3649be19e5d43d4b818364fa585dde7143c4b3ab5d`); evidence/checks/AC-07/work/samples/b1.xml (SHA-256 `5b742330d6eb4614adf159d1f81d6cd8bb8a0c0dbab10b7546237b6d526a33d1`); evidence/checks/AC-07/work/samples/b2.xml (SHA-256 `7fed6f37feb70e3a4f6637a14c28423cd44af833c52f40f28d3fb944031788b8`); evidence/checks/AC-07/work/samples/b3.xml (SHA-256 `88034b2682ad52d8e1e665db92b6558f5e1e6d07952536a113eb259a023738e2`); evidence/checks/AC-07/work/samples/b4.xml (SHA-256 `f3fc36fdb370c22b920912895e54af60511b300e6e66534a2466beb87eaa9ac3`); evidence/checks/AC-07/work/samples/b5.xml (SHA-256 `1fd5c655598bc87766252363490578f9f01eea1071e3d071fd103d627d519058`); evidence/checks/AC-07/work/samples/b6.xml (SHA-256 `4bc06b7222acd4db57f8f02996e72059d556131abee0fd8e7960d3e9a154c0b1`); evidence/checks/AC-07/work/samples/b7.xml (SHA-256 `f9a1ad029e83e61b32413262638fe57bfa03feb907a430029a09fcfb76855de2`); evidence/checks/AC-07/work/samples/b8.xml (SHA-256 `7053488a3675360b9dca4ad7712dff5d1f99ed0f416f2a29de1f8174a094f86c`); evidence/checks/AC-07/work/samples/b9.xml (SHA-256 `dd0b06d8a2a05efc6a61c92541ac85d1bde526100899842fd9a429c27543c0d4`); evidence/checks/AC-07/work/samples/reddit-a.xml (SHA-256 `529ca40e2abdef991c281ee4286b67ad032a5fb535495304696febb45db1477a`); evidence/checks/AC-07/work/samples/reddit-b.xml (SHA-256 `21ade20230119afa2bd53eb8ae9992176ed82e15232961b8f97f36cb642c0075`); evidence/checks/AC-07/work/samples/reddit-c.xml (SHA-256 `35817f164aee97ddbfd7449f7ca926de430cb7320eb14d02ed7f050253006146`).
- AC-08 (scenario): pass. Evidence: evidence/checks/AC-08/01-python3.log (SHA-256 `5c8e2199f0ad67555b94b29e24b3a9185b628910f58354c828209735ebe196e6`); evidence/checks/AC-08/02-sh.log (SHA-256 `73dc2a0e5772a8cf50452cf6571572ebc00aba36078c3ada95a98c4ad86a22cf`); evidence/checks/AC-08/03-python3.log (SHA-256 `a60eda4a0677d81846ce2e36dbf1639a72157e810f12fc32b70a062b2e5290de`); evidence/checks/AC-08/04-sh.log (SHA-256 `409b1a32ac1da987b3e7e420358474d48e0cb1a765a87ffb4f39563413c694dc`); evidence/checks/AC-08/05-python3.log (SHA-256 `89daff6a43ce597c4cc25830f3457403d79a0eea682e888f2ccb9bbf1d3d9306`); evidence/checks/AC-08/06-sh.log (SHA-256 `ea90088d00030f7f8a06796ddd4c8d6f09adb8ccf7d0703a5613c4da0eb004e5`); evidence/checks/AC-08/07-python3.log (SHA-256 `7cfc0c88968e6014af7960da9d68f4194214e4f218e35154a91b21f7004a5b00`); evidence/checks/AC-08/08-sh.log (SHA-256 `55e8ffda81e5b1c70e20205f33d56f9d52745553e7cd4fc6117d888bbf075e8d`); evidence/checks/AC-08/09-python3.log (SHA-256 `fd76d38ae7c3afd73c91267b4ffffe6713f8029931f7f2242377ba1d6a897f63`); evidence/checks/AC-08/10-sh.log (SHA-256 `6813ef983d32d2c72e8637254849fcc9efc0ebac7f6a0fbd9591378e4b7faed6`); evidence/checks/AC-08/11-python3.log (SHA-256 `ae36795568c0225d719ba94f5184aada276990c8436f00b1bc895131a50e5fee`); evidence/checks/AC-08/12-sh.log (SHA-256 `e9e49296e64d9547553d99d975ff2bdc87a2b88d1f7325d8f42833f8f709bdfb`); evidence/checks/AC-08/13-python3.log (SHA-256 `5741c6436236ec8123a6803cc70acb7041f9ef3fbfe35dd4a26915822dfde324`); evidence/checks/AC-08/14-sh.log (SHA-256 `9bea68600cedae0214b2638a947be50baf8a670f4f2dc6b887a3d3a50a4fa548`); evidence/checks/AC-08/15-python3.log (SHA-256 `00c771c25038ee3f6b0d974901ab1db8c1541e293807995466796ba21aa35f21`); evidence/checks/AC-08/16-sh.log (SHA-256 `9f17ea05afd3e21249a49a30a465808819394f823be1371a2661069385d5623e`); evidence/checks/AC-08/17-python3.log (SHA-256 `b6193e052b5f22abbad76dada4ce82c9b66cf0a7f33783246c06f58eb7983135`); evidence/checks/AC-08/18-sh.log (SHA-256 `52ce34e33534dbf73a87fb76ccf24b5171273405121941c4db43f2d1b26ca5df`); evidence/checks/AC-08/driver.sh (SHA-256 `0e6540c58639f7a15dc7d230b08ae09893934eb2930f897fcacd1389cf291536`); evidence/checks/AC-08/exit-codes.json (SHA-256 `b1cd69e32457d687793f5ec6788e67196af958eded9092aafae5b65cbd525068`).
- AC-09 (scenario): pass. Evidence: evidence/checks/AC-09/01-python3.log (SHA-256 `3dd80342131909af6479ed2a1784cf0ea980a7f745347e29d744b13580edc5d0`); evidence/checks/AC-09/02-sh.log (SHA-256 `bf5a1549ef7f95f7b55b0df7d7ad223bf871056a8611b6269e199055e9a1f45b`); evidence/checks/AC-09/driver.sh (SHA-256 `87a856baf852a7d63b1d21f1247ab56b12cdd12d988e0fa02158813d2575451c`); evidence/checks/AC-09/exit-codes.json (SHA-256 `52bc6152bc10a939f01de36e8248d042d5713f6abd172986955ba55835d280a7`); evidence/checks/AC-09/message.txt (SHA-256 `02dc775e430d49a5e35149082f59441b4c5b1fcc982b88c4f039a0be75313eac`); evidence/checks/AC-09/observed.txt (SHA-256 `0dbb043c7a8ebb835e851e00b8989bc5c35a05c815b56e27a108cd2155e0baa9`); evidence/checks/AC-09/run.log (SHA-256 `28d67892eaa02e30af6fa455e0e73836599663ee4afc12925f2af6ae386262d1`); evidence/checks/AC-09/work/feeds.yaml (SHA-256 `38e7a230f9e61954589e6dc805174a8eacfb39d1ddb19d068d45cfe31db56285`); evidence/checks/AC-09/work/msg.txt (SHA-256 `02dc775e430d49a5e35149082f59441b4c5b1fcc982b88c4f039a0be75313eac`); evidence/checks/AC-09/work/samples/steelers-depot.xml (SHA-256 `a6639638456efe7ddb50ff61beb082fbfaa912c29364cf8f19e4774a7e67ccee`).
- AC-10 (scenario): pass. Evidence: evidence/checks/AC-10/01-python3.log (SHA-256 `f8c542ee9d6c4b1b06eae22e88c48ab161b18d228a7c8ad79932fcd87313d323`); evidence/checks/AC-10/02-sh.log (SHA-256 `4b56927e41ec659d2b1893b81d55d84d1efb5d7304b03f1c7c9b5a765274480a`); evidence/checks/AC-10/03-python3.log (SHA-256 `343b3a219c872e588bd1c6a70104dfabc758a8360fedab5cee43d856f23c76f9`); evidence/checks/AC-10/04-sh.log (SHA-256 `3a34ae7808bd098479b769108a79d9c76707c14a5b1923f93705c6b425beeddb`); evidence/checks/AC-10/05-feed-engine.log (SHA-256 `cf9fae6079fcb7fba893db8abb6c5389920ff848a9b182eb0faa704188469748`); evidence/checks/AC-10/driver.sh (SHA-256 `4b98bb7db2c671195c22bfc090908f777e837b0fdc1de563467b620a6dc26115`); evidence/checks/AC-10/exit-codes.json (SHA-256 `8ee27a598b72e17725ee380d1eee9a4cde323fdd24431d118724ef324784a90a`); evidence/checks/AC-10/first-run.txt (SHA-256 `578986ce7838bb0ba3c178041e7409c8a2884ad0ce421990d8bb623899d06b0b`); evidence/checks/AC-10/observed.txt (SHA-256 `34e7fad6023d010329cb8f47b2a5de998630b15c42276c3724b994b001e48a2b`); evidence/checks/AC-10/run.log (SHA-256 `ffcd347ff6fab5752d5a59b3cb199192ef2c7497a2a3d7735e5792a57d1074dc`); evidence/checks/AC-10/second-run.txt (SHA-256 `d78ae49a5106828204bc8bd06e229cabc719b565bcf16b0e940ebcbc6dba68d4`); evidence/checks/AC-10/status.txt (SHA-256 `70de6045d2bb5150519e4e5650c777f71d3662eda833799cc5f18e69deabca1b`); evidence/checks/AC-10/summary.txt (SHA-256 `28101debcec1930bc454b1d0c781a4dc811e2c7216d98371c7246dc70424fb45`); evidence/checks/AC-10/work/feeds.yaml (SHA-256 `7d493ace5ad418569664e05261e88579434b6581f263491e158c8e03be713b55`); evidence/checks/AC-10/work/first-feed.json (SHA-256 `f195f30730d74e0e3bd549fadac64acab1df0f19dfdf8ff3953a1729b86ac1b4`); evidence/checks/AC-10/work/first.txt (SHA-256 `578986ce7838bb0ba3c178041e7409c8a2884ad0ce421990d8bb623899d06b0b`); evidence/checks/AC-10/work/interests.md (SHA-256 `e16a3542be57cc44c5766369998995d12763582745d94328529d7405eb46bdd2`); evidence/checks/AC-10/work/samples/good-blog.xml (SHA-256 `07dd7028dc59636161cdd93e9e9718cacc02641b97d12404cc5d7fb98c8838ae`); evidence/checks/AC-10/work/samples/steelers-depot.xml (SHA-256 `07fb00d9b0e78e6370ced19d261440aee68f6296b4c0ffef68d6f3a9dd6a76a9`); evidence/checks/AC-10/work/second.txt (SHA-256 `d78ae49a5106828204bc8bd06e229cabc719b565bcf16b0e940ebcbc6dba68d4`).
- AC-11 (scenario): pass. Evidence: evidence/checks/AC-11/01-sh.log (SHA-256 `f2c64568824dbb805dc3045b0f02f3ff30a9e932da4018dd04d992ea5bf59746`); evidence/checks/AC-11/check-stderr.txt (SHA-256 `488acbdc7e38f45ebcbd19b2a3f883f71e9bc65d43e06f64ae697a988afa4606`); evidence/checks/AC-11/driver.sh (SHA-256 `4eff9173d184fb120ed5396e176fef6a4865f0b614adfb581791a8acf8e845d4`); evidence/checks/AC-11/exit-codes.json (SHA-256 `ed9d1fa53a2e823c88c63c248a13cb0ad042bebb6b5f7e3f3cb52fcc202a9c92`); evidence/checks/AC-11/feeds.yaml (SHA-256 `42cdea141060f6d66e774b2e015ac31ed46c840dd75c19e370cf4abd1db38e74`); evidence/checks/AC-11/observed.txt (SHA-256 `1289441482387d0b82596fe9a5e0a90a829bc499124c5dd82e891a005cc2e8d8`); evidence/checks/AC-11/run.log (SHA-256 `55586a181a84084dbabb16dc32d14e79c0b56d93618bb7a7b588d49837a17896`); evidence/checks/AC-11/work/err.txt (SHA-256 `488acbdc7e38f45ebcbd19b2a3f883f71e9bc65d43e06f64ae697a988afa4606`); evidence/checks/AC-11/work/feeds.yaml (SHA-256 `42cdea141060f6d66e774b2e015ac31ed46c840dd75c19e370cf4abd1db38e74`); evidence/checks/AC-11/work/interests.md (SHA-256 `e16a3542be57cc44c5766369998995d12763582745d94328529d7405eb46bdd2`).
- AC-12 (scenario): pass. Evidence: evidence/checks/AC-12/01-python3.log (SHA-256 `14d902c1d0646a17b543834b917a2b747f34396c4ca6c84c005b763a971aca5c`); evidence/checks/AC-12/02-sh.log (SHA-256 `a8d227ed0e47b7d8af870afedf2215f95618137ddc766554700cfba1e934adf4`); evidence/checks/AC-12/driver.sh (SHA-256 `5d97d6d8b1db6cd04a1672388a26bb6bbd1bb3a55d8a1e79ab20deeb5ec9baec`); evidence/checks/AC-12/exit-codes.json (SHA-256 `9739a89b04d5c9c4951b7f455f2fa10b2099aa0fd59a2d3eaddc172856392789`); evidence/checks/AC-12/message.txt (SHA-256 `21267c0a8ec8ee96110b32a326fb8e60676dabb28a41829090d0b2f98d1f5b67`); evidence/checks/AC-12/observed.txt (SHA-256 `2ec708d3b4f1cfbc43e767821faacc578c9c2c62fee69136f81db3b2de3caf64`); evidence/checks/AC-12/run.log (SHA-256 `cfdd0a1a1b925e6ceea65811739e913800c09d2c0c6967d815f95147a92e476c`); evidence/checks/AC-12/work/feeds.yaml (SHA-256 `9be995e161531df46e54f95b62ecb721e4165e61eab2347503641741e09c3ce0`); evidence/checks/AC-12/work/msg.txt (SHA-256 `21267c0a8ec8ee96110b32a326fb8e60676dabb28a41829090d0b2f98d1f5b67`); evidence/checks/AC-12/work/samples/good-blog.xml (SHA-256 `83629634974a5b26d1aab6f3776331d3143dfa340e216fd89e2a5d50e91e82b0`).
- R1 (matrix rule): pass. Evidence: evidence/checks/R1/tests.log (SHA-256 `a51fe9ee695425cd6ab21291f6520b84a28bd66e8fe7acdd01bcee7f56a72662`).
- R2 (matrix rule): pass. Evidence: evidence/checks/R2/tests.log (SHA-256 `29f4359d9ecb3cfb4008c0f6d21f373211f8c7c9221845a38ca10d41eabb02d3`).
- R3 (matrix rule): pass. Evidence: evidence/checks/R3/tests.log (SHA-256 `01de8ea038ab1d996ef9a0aff4d9a614df184317cfead3c8c4d5d9597fdf0909`).
- R4 (matrix rule): pass. Evidence: evidence/checks/R4/tests.log (SHA-256 `7b72ea4366b33005f4a9947094e2aecee01bdf38bd5a1875fd9713b18cedab9e`).
- R5 (matrix rule): pass. Evidence: evidence/checks/R5/tests.log (SHA-256 `b1f0274f56aa0426aaffe120e1eef82d80a5d14189e20ea44198ee69465bb4be`).

Other evidence files from this run:

- evidence/check.py (SHA-256 `0103ed48263397299fc182416c0b2eef4256a6c8367301cd298d9915a6896ed0`)
- evidence/contract-check.log (SHA-256 `f0d73917e6a5cf87f7e4fcfa855c5f32ed5d9f51b49cb142671a24694682be64`)
- evidence/gen.py (SHA-256 `91c9ee66381b2f094f7e9fbff2e5809dba532110a81e9b33f38f7af922ba5b90`)
- evidence/test-suite.log (SHA-256 `05eb9b6f05a86a15bf826f550bbe7d3e1362434d449f90421b1124648fd4f1ed`)
- evidence/tests-run.log (SHA-256 `05eb9b6f05a86a15bf826f550bbe7d3e1362434d449f90421b1124648fd4f1ed`)

## Review

### Round 1: REJECTED

Risk tier Medium; 1 approvals, 2 needed; reviewed commit `9a810411ca100c76e1a4471a34a4bb870f02358f`; decided 2026-12-17T04:36:44+00:00.

Votes:

- architecture: REJECT
- product: REJECT
- security: APPROVE

Findings:

- architecture, blocker: **New tests copy scaffolding that already exists instead of reusing it** CLAUDE.md 'Reuse before you copy' says to search for an existing helper before writing one and to call or move it, with shared test helpers going in conftest.py or shared_scaffolding. The plan cites this rule itself for write_source_list. Places that break it: (1) &lt;redacted>.py line 49 defines refresh_command(now) with the same signature, docstring and body as refresh_command in test_slice037_settings.py line 63, which test_slice040_ac08 already imports from there. (2) &lt;redacted>.py defines its own NOW and EARLIER_FEED constants and its own write_source_list(folder) (line 15). The shared_scaf… (cut) Cites: CLAUDE.md: Reuse before you copy. File: engine/tests/&lt;redacted>.py:49.
- architecture, note, nit: **Shared fixtures imported from other slices' test modules** The new tests import helpers such as blog_feed, blog_link, reddit_thread, refresh, subreddit_source, snapshot and prepare from test_slice037_decision_matrix, test_slice037_reddit_limits, test_slice014_decision_matrix and test_slice037_settings. That reuses code, but it ties slice 040 tests to the layout of other slices' test files. Moving the helpers that three or more slices now use into shared_scaffolding.py would survive a refactor of those slices better. This pattern already existed before this ticket, so it is not a blocker. File: no file.
- architecture, note, nit: **AC-02 test builds its own entry generator** &lt;redacted>.py defines entries(), its own NOW and its own title scheme, where the neighbouring AC-03 to AC-05 tests use blog_feed and blog_link. The docstring explains the one-word titles, so this is a style point only. File: no file.
- product, blocker: **Out-of-range source_share and reddit_share are not named in file order** FR-05 says the system SHALL name each out-of-range setting in file order, joined by "; ". setting_range_problems walks the settings mapping with a fixed tuple, 'for name, lowest in (("source_share", 1), ("reddit_share", 0))', so source_share is always reported before reddit_share whatever order they are written in. With 'reddit_share: 150' written above 'source_share: 150', the refresh says "source_share must be a whole number from 1 to 100, not 150; reddit_share must be a whole number from 0 to 100, not 150", which is not file order. The docstring and the plan's T16 say the keys are walked i… (cut) Cites: FR-05. File: engine/src/feed_engine/config.py:158.
- product, note, important: **Driven AC-07 evidence never reaches the per-source limit of 9** The verifier's own note on AC-07 says the driven run held at most 5 items from any one source, so no source reached 9. That run shows the Reddit limit of 15 and 60 items, but it would look the same if the per-source cap were missing for Reddit sources. The slice's Then line, no more than 9 from any one source, is only proven by the builder's unit test &lt;redacted>.py. That test does bind the cap: 9 posts from sub0, then 6 from sub1. So the requirement is covered, but the end-to-end evidence is weaker than the scenario. File: evidence/checks/AC-07/observed.txt.
- product, note, nit: **An empty source_share is reported as "not None"** For an empty source_share (AC-08), the verifier saw "source_share must be a whole number from 1 to 100, not None" and asked a reviewer to confirm that is intended. The spec says only "with the value as written", and its assumptions treat an empty source_share like an empty reddit_share, which already reads "None" in the shipped max_items wording. So it is consistent with shipped behaviour; if a nicer word is wanted, that is a spec change, not a defect here. File: no file.
- product, note, nit: **AC-10 status-line assertion is built from config_note** &lt;redacted>.py asserts 'f" · {config_note}".endswith(" · Using last good config")', which only restates config_note ending in that text. The real check is the strict config_note comparison in the R3 matrix test, and the feed contents are asserted against the last good settings, so the requirement is covered. The verifier also did not drive the reader app to see the status line. File: no file.
- security, note, important: **source_share and reddit_share problems are listed in a fixed order, not file order** FR-05 says each out-of-range setting is named 'in file order'. setting_range_problems walks the top-level keys in file order, but inside settings it loops over the fixed tuple (source_share, reddit_share). If a source list writes reddit_share above source_share and both are out of range, the reason names source_share first, against FR-05, and the settings check lists them in the same order. This only changes the order of text in the refusal line, with no security effect, and AC-08, AC-09 and R2 only cover source_share before sources, so no test fails. Iterating value.items() and testing the k… (cut) Cites: FR-05. File: engine/src/feed_engine/config.py:157.

Security scan: nothing flagged.

### Round 2: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `49ea7d6c6884ca0ed78683fef13591cdf2254340`; decided 2026-12-17T04:51:14+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, nit: **AC-02 test still defines its own NOW** engine/tests/&lt;redacted>.py line 19 redefines NOW as datetime(2026, 11, 24, 12, 0, tzinfo=UTC), the same value as shared_scaffolding.NOW that the other slice-040 tests import. Importing it would finish the reuse cleanup begun this round. Many older test files do the same, so this is polish only. File: engine/tests/&lt;redacted>.py:19.
- architecture, note, nit: **AC-10 keeps its own source_list helper** &lt;redacted>.py still has its own source_list(source_share, depot_max_items). It differs in shape from shared_scaffolding.write_source_list (two sources, multi-line text that the test compares byte for byte with last_good_config), so I accept it; a shared helper could take it later if a third test needs this layout. File: no file.

Security scan: nothing flagged.

## Build

Revision 1 was the last build. Tests seen failing before their code was written: 14.

Built in 2 lanes at the same time, each in its own worktree from commit `9a810411ca100c76e1a4471a34a4bb870f02358f`, then joined onto the ticket's branch, one commit per task in the plan's order, ending at commit `9a810411ca100c76e1a4471a34a4bb870f02358f`.

- Before the lanes, on the ticket's branch: T01, T02, T03, T04, T05, T06, T07, T08, T09, T10, T11, T12, T13, T14, T15.
- Lane L1 held T16.
- Lane L2 held T17.
- The whole test suite on the joined result: passed.
- Time: the lanes took 129.0 seconds (about 2 min) of wall time, and their own times add up to 227.0 seconds (about 4 min). The whole build took 2588.0 seconds (about 43 min) from start to finish, and its tasks' recorded times add up to 2560.0 seconds (about 43 min). A summed time is not what a build one task at a time would have taken; that build was not run.

Overrides the builder recorded, each with its reason:

- T14, red-not-attributed: The 29 failures are the already-committed T02 to T13 tests whose code (T15 to T17) is still to come; T14's own test (AC-12, INV-04) guards the shipped max_items reason and passes on shipped code, and the write_source_list move only relocates a helper, so nothing in this task's files fails
- T15, test-amended: engine/tests/test_slice026_scenarios.py, engine/tests/&lt;redacted>.py: T17's premise change: the shipped tests whose fixture puts more than 9 items of one source into a 60-item feed (test_refresh, test_scenarios, test_slice006, test_slice007, test_slice015 page deadline and scenarios, test_slice026, test_slice037 matrix and reddit limits) get source_share 100, no assertion changed. Also &lt;redacted>: its other three sources have 10 items each, so the source limit of 9 (INV-01, AC-03 spec) holds each to 9; the test wrongly asserted 10 each and 39 items, corrected to 9 each and 36
- T15, files-outside-plan: docs/architecture.md, engine/src/feed_engine/config_check.py, engine/src/feed_engine/rank.py, engine/src/feed_engine/refresh.py, engine/tests/test_refresh.py, engine/tests/test_scenarios.py, engine/tests/test_slice006_scenarios.py, engine/tests/test_slice007_scenarios.py, engine/tests/test_slice015_page_deadline.py, engine/tests/test_slice015_scenarios.py, engine/tests/test_slice037_decision_matrix.py, engine/tests/test_slice037_reddit_limits.py, feeds.yaml: Built the behaviour of lane tasks T16 and T17 in this step (config.py setting_range_problems, config_check.py, rank.py, refresh.py, feed… (cut)
- T16 (lane L1), impl-already-done: T15 already implemented setting_range_problems in config.py (source_share, reddit_share and every source's max_items in file order, judged after window_hours and max_items) and load_config and config_check._located already both call it; the committed slice040 AC-08..AC-12 tests name every spec ID
- T17 (lane L2), impl-already-done: The lane's checkout already holds every change T17 names, committed before this step and unchanged by me: source_limit and the per-source cap in keep_within_limits (rank.py), per-source limits min(feed source limit, own max_items) in run_refresh (refresh.py), source_share 100 in the shipped tests of SLICE-001/006/007/015/026/037, the source_share comments in feeds.yaml and the architecture note in docs/architecture.md. Committed tests test_slice040_ac01..ac07 and test_slice040_decision_matrix name FR-01..FR-04, INV-01, INV-02, INV-05 and AC-01..AC-07.
- R1-T03, test-amended: engine/tests/&lt;redacted>.py, engine/tests/&lt;redacted>.py, engine/tests/&lt;redacted>.py, engine/tests/test_slice040_fr05_file_order.py: Reuse review blocker: ac09, ac10, ac12 and the fr05 test now import refresh_command, EARLIER_FEED and write_earlier_feed from test_slice037_settings and use shared_scaffolding.write_source_list (new source_max_items and reddit_share arguments) instead of their own copies; same assertions, the feed file now sits at site/data/feed.json and ac09 names source example-blog

## Size

What this change adds and deletes, by kind of file, from where its branch leaves the main branch, to the commit this record is added on top of; this record is not counted. 93 lines of product code in 4 files. The other 1,623 lines are tests (1,429), this slice's spec and MACH's records (189), docs (1) and other files (4).

- Product code: 93 lines in 4 files (59 added, 34 deleted)
- Tests: 1,429 lines in 25 files (1,396 added, 33 deleted)
- This slice's spec and MACH's records: 189 lines in 1 file (189 added, 0 deleted)
- Docs: 1 line in 1 file (1 added, 0 deleted)
- Other files: 4 lines in 1 file (3 added, 1 deleted)
- In all: 1,716 lines in 32 files (1,648 added, 68 deleted)

## Commits

- Approved by review: `49ea7d6c6884ca0ed78683fef13591cdf2254340`
- This record was added on top of: `49ea7d6c6884ca0ed78683fef13591cdf2254340`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.

## For MACH

Facts for release qualification, read by MACH from the main branch. Do not edit: a record changed after it landed no longer counts.

<!-- mach:change-record version=2 -->
```json
{
 "blockers": [],
 "blockers_recorded": 0,
 "commits": {
  "approved": "49ea7d6c6884ca0ed78683fef13591cdf2254340",
  "base": "49ea7d6c6884ca0ed78683fef13591cdf2254340",
  "revalidated": null
 },
 "contracts": [],
 "depends_on": [],
 "epic_id": null,
 "issue": null,
 "review": {
  "blockers": 0,
  "exceptions": [],
  "head": "49ea7d6c6884ca0ed78683fef13591cdf2254340",
  "human_approval": null,
  "human_approval_required": false,
  "outcome": "APPROVED",
  "risk": "Medium",
  "round": 2
 },
 "revision": null,
 "size": {
  "files": 32,
  "added": 1648,
  "deleted": 68,
  "lines": 1716,
  "product": {
   "files": 4,
   "added": 59,
   "deleted": 34,
   "lines": 93
  },
  "tests": {
   "files": 25,
   "added": 1396,
   "deleted": 33,
   "lines": 1429
  },
  "contracts": {
   "files": 0,
   "added": 0,
   "deleted": 0,
   "lines": 0
  },
  "migrations": {
   "files": 0,
   "added": 0,
   "deleted": 0,
   "lines": 0
  },
  "records": {
   "files": 1,
   "added": 189,
   "deleted": 0,
   "lines": 189
  },
  "generated": {
   "files": 0,
   "added": 0,
   "deleted": 0,
   "lines": 0
  },
  "config": {
   "files": 0,
   "added": 0,
   "deleted": 0,
   "lines": 0
  },
  "docs": {
   "files": 1,
   "added": 1,
   "deleted": 0,
   "lines": 1
  },
  "other": {
   "files": 1,
   "added": 3,
   "deleted": 1,
   "lines": 4
  }
 },
 "slice_id": "SLICE-040",
 "spec": {
  "path": "specs/slices/SLICE-040-no-single-source-can-take-over-my-feed.md",
  "sha256": "c73d389b805a9458027a1e7b032d6bd746aec4ae2e36bcdc5288fed6506c8214"
 },
 "ticket_id": "LOCAL-033",
 "verification": {
  "checks": {
   "AC-01": {
    "evidence": [
     "checks/AC-01/01-python3.log",
     "checks/AC-01/02-feed-engine.log",
     "checks/AC-01/driver.sh",
     "checks/AC-01/exit-codes.json",
     "checks/AC-01/observed.txt",
     "checks/AC-01/run.log",
     "checks/AC-01/summary.txt",
     "checks/AC-01/work/feeds.yaml",
     "checks/AC-01/work/samples/b1.xml",
     "checks/AC-01/work/samples/b2.xml",
     "checks/AC-01/work/samples/b3.xml",
     "checks/AC-01/work/samples/b4.xml",
     "checks/AC-01/work/samples/b5.xml",
     "checks/AC-01/work/samples/b6.xml",
     "checks/AC-01/work/samples/b7.xml",
     "checks/AC-01/work/samples/b8.xml",
     "checks/AC-01/work/samples/steelers-depot.xml",
     "checks/AC-01/work/site/data/feed.json",
     "checks/AC-01/work/state/items.json",
     "checks/AC-01/work/summary.txt"
    ],
    "note": "Drove feed-engine refresh in sample-feeds mode: max_items 60, no source_share, steelers-depot with 25 items ranked above all others, 70 other items (none over 9 per source). Feed holds 60 items, exactly 9 from steelers-depot (its items 1-9, the newest), the other 51 are the 51 best-ranked of the 70…",
    "result": "pass"
   },
   "AC-02": {
    "evidence": [
     "checks/AC-02/01-python3.log",
     "checks/AC-02/02-feed-engine.log",
     "checks/AC-02/driver.sh",
     "checks/AC-02/exit-codes.json",
     "checks/AC-02/observed.txt",
     "checks/AC-02/run.log",
     "checks/AC-02/summary.txt",
     "checks/AC-02/work/feeds.yaml",
     "checks/AC-02/work/samples/o1.xml",
     "checks/AC-02/work/samples/o2.xml",
     "checks/AC-02/work/samples/o3.xml",
     "checks/AC-02/work/samples/simon-willison.xml",
     "checks/AC-02/work/site/data/feed.json",
     "checks/AC-02/work/state/items.json",
     "checks/AC-02/work/summary.txt"
    ],
    "note": "max_items 60, source_share 15, simon-willison max_items 4 with 10 items, 20 others (9, 9, 2). Feed has 24 items: exactly 4 from simon-willison (its top 4) and all 20 others. AC-02/summary.txt.",
    "result": "pass"
   },
   "AC-03": {
    "evidence": [
     "checks/AC-03/01-python3.log",
     "checks/AC-03/02-feed-engine.log",
     "checks/AC-03/driver.sh",
     "checks/AC-03/exit-codes.json",
     "checks/AC-03/observed.txt",
     "checks/AC-03/run.log",
     "checks/AC-03/summary.txt",
     "checks/AC-03/work/feeds.yaml",
     "checks/AC-03/work/samples/hacker-news.xml",
     "checks/AC-03/work/samples/o1.xml",
     "checks/AC-03/work/samples/o2.xml",
     "checks/AC-03/work/site/data/feed.json",
     "checks/AC-03/work/state/items.json",
     "checks/AC-03/work/summary.txt"
    ],
    "note": "max_items 60, no source_share, hacker-news max_items 15 with 20 items, 10 other items. Exactly 9 from hacker-news (its top 9), all 10 others kept (19 total). AC-03/summary.txt.",
    "result": "pass"
   },
   "AC-04": {
    "evidence": [
     "checks/AC-04/01-python3.log",
     "checks/AC-04/02-feed-engine.log",
     "checks/AC-04/driver.sh",
     "checks/AC-04/exit-codes.json",
     "checks/AC-04/observed.txt",
     "checks/AC-04/run.log",
     "checks/AC-04/summary.txt",
     "checks/AC-04/work/feeds.yaml",
     "checks/AC-04/work/samples/good-blog.xml",
     "checks/AC-04/work/samples/steelers-depot.xml",
     "checks/AC-04/work/site/data/feed.json",
     "checks/AC-04/work/state/items.json",
     "checks/AC-04/work/summary.txt"
    ],
    "note": "source_share 15, steelers-depot 30 items, good-blog 5 items. Feed holds 14 items: the 9 highest-ranked from steelers-depot and all 5 from good-blog. AC-04/summary.txt.",
    "result": "pass"
   },
   "AC-05": {
    "evidence": [
     "checks/AC-05/01-python3.log",
     "checks/AC-05/02-feed-engine.log",
     "checks/AC-05/driver.sh",
     "checks/AC-05/exit-codes.json",
     "checks/AC-05/observed.txt",
     "checks/AC-05/run.log",
     "checks/AC-05/summary.txt",
     "checks/AC-05/work/feeds.yaml",
     "checks/AC-05/work/samples/good-blog.xml",
     "checks/AC-05/work/samples/steelers-depot.xml",
     "checks/AC-05/work/site/data/feed.json",
     "checks/AC-05/work/state/items.json",
     "checks/AC-05/work/summary.txt"
    ],
    "note": "max_items 5, source_share 15, steelers-depot 4 items ranked above, good-blog 4 items. Feed holds 2 items: the best of steelers-depot and the best of good-blog. AC-05/summary.txt.",
    "result": "pass"
   },
   "AC-06": {
    "evidence": [
     "checks/AC-06/01-python3.log",
     "checks/AC-06/02-feed-engine.log",
     "checks/AC-06/driver.sh",
     "checks/AC-06/exit-codes.json",
     "checks/AC-06/observed.txt",
     "checks/AC-06/run.log",
     "checks/AC-06/summary.txt",
     "checks/AC-06/work/feeds.yaml",
     "checks/AC-06/work/samples/reddit-nfl.xml",
     "checks/AC-06/work/samples/steelers-depot.xml",
     "checks/AC-06/work/site/data/feed.json",
     "checks/AC-06/work/state/items.json",
     "checks/AC-06/work/summary.txt"
    ],
    "note": "max_items 60, source_share 100, reddit_share 25, reddit-nfl 25 posts ranked above, steelers-depot 70 items. Feed holds 60 items: the 15 best Reddit posts and the 45 best steelers-depot items. AC-06/summary.txt.",
    "result": "pass"
   },
   "AC-07": {
    "evidence": [
     "checks/AC-07/01-python3.log",
     "checks/AC-07/02-feed-engine.log",
     "checks/AC-07/driver.sh",
     "checks/AC-07/exit-codes.json",
     "checks/AC-07/observed.txt",
     "checks/AC-07/run.log",
     "checks/AC-07/summary.txt",
     "checks/AC-07/work/feeds.yaml",
     "checks/AC-07/work/samples/b1.xml",
     "checks/AC-07/work/samples/b2.xml",
     "checks/AC-07/work/samples/b3.xml",
     "checks/AC-07/work/samples/b4.xml",
     "checks/AC-07/work/samples/b5.xml",
     "checks/AC-07/work/samples/b6.xml",
     "checks/AC-07/work/samples/b7.xml",
     "checks/AC-07/work/samples/b8.xml",
     "checks/AC-07/work/samples/b9.xml",
     "checks/AC-07/work/samples/reddit-a.xml",
     "checks/AC-07/work/samples/reddit-b.xml",
     "checks/AC-07/work/samples/reddit-c.xml"
    ],
    "note": "No source_share, reddit_share 25, seven Reddit sources with 25 posts each ranked above, nine blog sources with 80 items in all. Feed holds 60 items, 15 Reddit items (at most 15), no source above 5 and so none above 9. AC-07/summary.txt.",
    "result": "pass"
   },
   "AC-08": {
    "evidence": [
     "checks/AC-08/01-python3.log",
     "checks/AC-08/02-sh.log",
     "checks/AC-08/03-python3.log",
     "checks/AC-08/04-sh.log",
     "checks/AC-08/05-python3.log",
     "checks/AC-08/06-sh.log",
     "checks/AC-08/07-python3.log",
     "checks/AC-08/08-sh.log",
     "checks/AC-08/09-python3.log",
     "checks/AC-08/10-sh.log",
     "checks/AC-08/11-python3.log",
     "checks/AC-08/12-sh.log",
     "checks/AC-08/13-python3.log",
     "checks/AC-08/14-sh.log",
     "checks/AC-08/15-python3.log",
     "checks/AC-08/16-sh.log",
     "checks/AC-08/17-python3.log",
     "checks/AC-08/18-sh.log",
     "checks/AC-08/driver.sh",
     "checks/AC-08/exit-codes.json"
    ],
    "note": "No last good settings; source_share in turn 0, 101, -1, 15.5, true, lots, empty, 100000000000000000000. Each refresh exited 2 with the one line 'The source list feeds.yaml is not usable: source_share must be a whole number from 1 to 100, not &lt;value>' with the value as written; for empty the line sa…",
    "result": "pass"
   },
   "AC-09": {
    "evidence": [
     "checks/AC-09/01-python3.log",
     "checks/AC-09/02-sh.log",
     "checks/AC-09/driver.sh",
     "checks/AC-09/exit-codes.json",
     "checks/AC-09/message.txt",
     "checks/AC-09/observed.txt",
     "checks/AC-09/run.log",
     "checks/AC-09/work/feeds.yaml",
     "checks/AC-09/work/msg.txt",
     "checks/AC-09/work/samples/steelers-depot.xml"
    ],
    "note": "source_share 200 and steelers-depot max_items 0, no last good settings: refused with the one line 'The source list feeds.yaml is not usable: source_share must be a whole number from 1 to 100, not 200; source steelers-depot max_items must be a whole number from 1 to 60, not 0'.",
    "result": "pass"
   },
   "AC-10": {
    "evidence": [
     "checks/AC-10/01-python3.log",
     "checks/AC-10/02-sh.log",
     "checks/AC-10/03-python3.log",
     "checks/AC-10/04-sh.log",
     "checks/AC-10/05-feed-engine.log",
     "checks/AC-10/driver.sh",
     "checks/AC-10/exit-codes.json",
     "checks/AC-10/first-run.txt",
     "checks/AC-10/observed.txt",
     "checks/AC-10/run.log",
     "checks/AC-10/second-run.txt",
     "checks/AC-10/status.txt",
     "checks/AC-10/summary.txt",
     "checks/AC-10/work/feeds.yaml",
     "checks/AC-10/work/first-feed.json",
     "checks/AC-10/work/first.txt",
     "checks/AC-10/work/interests.md",
     "checks/AC-10/work/samples/good-blog.xml",
     "checks/AC-10/work/samples/steelers-depot.xml",
     "checks/AC-10/work/second.txt"
    ],
    "note": "A first valid refresh (with interests.md) saved last good settings (steelers-depot max_items 5). Then feeds.yaml set source_share 100000000000000000000 and steelers-depot max_items 61. The refresh exited 0, wrote a valid feed built from the last good settings (5 from steelers-depot, 4 from good-blo…",
    "result": "pass"
   },
   "AC-11": {
    "evidence": [
     "checks/AC-11/01-sh.log",
     "checks/AC-11/check-stderr.txt",
     "checks/AC-11/driver.sh",
     "checks/AC-11/exit-codes.json",
     "checks/AC-11/feeds.yaml",
     "checks/AC-11/observed.txt",
     "checks/AC-11/run.log",
     "checks/AC-11/work/err.txt",
     "checks/AC-11/work/feeds.yaml",
     "checks/AC-11/work/interests.md"
    ],
    "note": "check-config on a feeds.yaml with source_share 150 on line 5 and steelers-depot max_items 61 on line 14 printed 'feeds.yaml line 5: source_share must be a whole number from 1 to 100, not 150' and 'feeds.yaml line 14: source steelers-depot max_items must be a whole number from 1 to 60, not 61' on st…",
    "result": "pass"
   },
   "AC-12": {
    "evidence": [
     "checks/AC-12/01-python3.log",
     "checks/AC-12/02-sh.log",
     "checks/AC-12/driver.sh",
     "checks/AC-12/exit-codes.json",
     "checks/AC-12/message.txt",
     "checks/AC-12/observed.txt",
     "checks/AC-12/run.log",
     "checks/AC-12/work/feeds.yaml",
     "checks/AC-12/work/msg.txt",
     "checks/AC-12/work/samples/good-blog.xml"
    ],
    "note": "window_hours 36, max_items 61, source_share 150, no last good settings: refused with exactly 'The source list feeds.yaml is not usable: max_items must be a whole number from 1 to 60, not 61'.",
    "result": "pass"
   },
   "R1": {
    "evidence": [
     "checks/R1/tests.log"
    ],
    "note": "engine/tests/test_slice040_decision_matrix.py (cases R1-1..R1-8 in fixtures/slice040_matrix_cases.json) sets up feed max_items 61 with and without last good settings, items past a limit or not, share settings in or out of range; asserts exit 2 with exactly the shipped max_items reason, no output, n…",
    "result": "pass"
   },
   "R2": {
    "evidence": [
     "checks/R2/tests.log"
    ],
    "note": "Cases R2-1/R2-2 in test_slice040_decision_matrix.py: feed limits fine, source_share 150 and capped-blog max_items 0, no last good settings, with and without items past a limit. They assert exit 2, empty stdout, the exact one line 'The source list &lt;path> is not usable: source_share ...; source cappe…",
    "result": "pass"
   },
   "R3": {
    "evidence": [
     "checks/R3/tests.log"
    ],
    "note": "Cases R3-1/R3-2: out-of-range share and source settings with last good settings; the test asserts exit 0, a valid feed built from the last good settings (source_count 5, new-blog not read, items kept within limits and in rank order), config_note 'Using last good config' and the feed written. Suite…",
    "result": "pass"
   },
   "R4": {
    "evidence": [
     "checks/R4/tests.log"
    ],
    "note": "Cases R4-1/R4-2: nothing past a limit, settings in range, with and without last good settings; asserts every saved item appears (total equals saved plus new-blog items), no config_note, rank order and limits. Suite passed.",
    "result": "pass"
   },
   "R5": {
    "evidence": [
     "checks/R5/tests.log"
    ],
    "note": "Cases R5-1/R5-2: items past a source's limit, settings in range; asserts each source holds only its best items within min(9, own max_items), Reddit capped at 6 of reddit_share 10, other sources fill the places, fewer items than saved, rank order. Suite passed.",
    "result": "pass"
   }
  },
  "checks_recorded": 17,
  "evidence_files": [
   {
    "file": "check.py",
    "sha256": "0103ed48263397299fc182416c0b2eef4256a6c8367301cd298d9915a6896ed0"
   },
   {
    "file": "checks/AC-01/01-python3.log",
    "sha256": "36ad8155e4fa39d92a1c845cbc1153cbad68c6eca1a400c2284eccdb188d93f6"
   },
   {
    "file": "checks/AC-01/02-feed-engine.log",
    "sha256": "740139dd73bee3632666d2a860fd5d58414cca9bb3fb5c1189750760c0944492"
   },
   {
    "file": "checks/AC-01/driver.sh",
    "sha256": "b7a98f8de4bf8108448fb7ebd9d99cd0e5780faf980515ee198a4167f96a9982"
   },
   {
    "file": "checks/AC-01/exit-codes.json",
    "sha256": "6c7224177bdbe80e329d4026281bde1e590899de5961c9da1ad51a057cbc3aeb"
   },
   {
    "file": "checks/AC-01/observed.txt",
    "sha256": "12240105f857de2628fd986ac52358f215f2562f800d8b487cdf5d046f3030ba"
   },
   {
    "file": "checks/AC-01/run.log",
    "sha256": "9e01ab67547a70c3f66046044d1a4a7a986e2e12055817270398d50901f5df2e"
   },
   {
    "file": "checks/AC-01/summary.txt",
    "sha256": "d1d3901284bc1bc9d21ac7f7543360fbe42e32605d88e3095aedd49b3a99f517"
   },
   {
    "file": "checks/AC-01/work/feeds.yaml",
    "sha256": "1516343c3bb594c59f6fc75ed09e76e36769ac2b0715fa0f90f775436c769ce4"
   },
   {
    "file": "checks/AC-01/work/samples/b1.xml",
    "sha256": "0543c604c6032d735790c118089e925a9cb550cee74fcb1a7d2c53d2d5974a34"
   },
   {
    "file": "checks/AC-01/work/samples/b2.xml",
    "sha256": "ba5d45e2cb12f03bc5f68eaf1deac84625c73a61bc1ee5409f276918030ab070"
   },
   {
    "file": "checks/AC-01/work/samples/b3.xml",
    "sha256": "c22d7f5f4568a57a26097365242668e368769e3f5052d38adf5af73f108da89c"
   },
   {
    "file": "checks/AC-01/work/samples/b4.xml",
    "sha256": "e36ca06e00095276dc6eb2605882d9d7cff5ed484da8667955c3ce7e59c1f2b5"
   },
   {
    "file": "checks/AC-01/work/samples/b5.xml",
    "sha256": "f7eed927728dbd4ce5932e94e4127c592e1ba29bb94a7a4c58b84cf797adfd29"
   },
   {
    "file": "checks/AC-01/work/samples/b6.xml",
    "sha256": "cfc5bc5abab033f322ddf36e3495004165710965c46df2cfb321029f17267535"
   },
   {
    "file": "checks/AC-01/work/samples/b7.xml",
    "sha256": "3859795f53733aabe412a05772f52aaf863e9f84e0e8ac244b49f2f7a92912c4"
   },
   {
    "file": "checks/AC-01/work/samples/b8.xml",
    "sha256": "049cb8436d7b906c9d7cf6ef08161e2ab9adff52ed07e8abc0893daa58f6f5e5"
   },
   {
    "file": "checks/AC-01/work/samples/steelers-depot.xml",
    "sha256": "494cc903ef418387198206fc12a3dee2603509ac3450ec71123604a88a344471"
   },
   {
    "file": "checks/AC-01/work/site/data/feed.json",
    "sha256": "87320c86203f8e76ced57ad5a3d0dd955790c5d0fe1647065c8923b889e8475f"
   },
   {
    "file": "checks/AC-01/work/state/items.json",
    "sha256": "79e71dca09f560d6b02d7aba6d9e4fbbd8aee59207742471403cca834cceaa21"
   },
   {
    "file": "checks/AC-01/work/summary.txt",
    "sha256": "d1d3901284bc1bc9d21ac7f7543360fbe42e32605d88e3095aedd49b3a99f517"
   },
   {
    "file": "checks/AC-02/01-python3.log",
    "sha256": "fb896445dd7df5ea4b010d0d77cb35fd183d00faf81433ff19311eaa4f482765"
   },
   {
    "file": "checks/AC-02/02-feed-engine.log",
    "sha256": "72a79d81ce0658135d496af65ce15137b84c1ddb2957502b4743ecdf61471f5a"
   },
   {
    "file": "checks/AC-02/driver.sh",
    "sha256": "e8cacab862972fd40342dcafd092930e3ca522ea3458687feab3c9506f247d58"
   },
   {
    "file": "checks/AC-02/exit-codes.json",
    "sha256": "f6644e628bc1231e692a2c6542c19106be798fea2003f826ca69188cee9c4130"
   },
   {
    "file": "checks/AC-02/observed.txt",
    "sha256": "55c75429c81a048c72cf806213961e323267f1f60545397abc71d2f9a49df281"
   },
   {
    "file": "checks/AC-02/run.log",
    "sha256": "33d9981fbe158ea8d803d8f25eaf625ed134b8b47df7f18b34f2fac5060b200b"
   },
   {
    "file": "checks/AC-02/summary.txt",
    "sha256": "03e0edb93a0aa1e20105dc1addbe1f6dce42f4d2cba2ddaef34f61dc5eff237d"
   },
   {
    "file": "checks/AC-02/work/feeds.yaml",
    "sha256": "d7e8e2c11193d6075c76ee55b937458e1c623a1560503406d6b7c25193b61f81"
   },
   {
    "file": "checks/AC-02/work/samples/o1.xml",
    "sha256": "eb2e324db2dea5476551883ebdaf9b381ffa9e67e46633100b76311f2c2f15c2"
   },
   {
    "file": "checks/AC-02/work/samples/o2.xml",
    "sha256": "1f0994d5c3ed98966478f4655d00493ebb385946746781f0a6d876ef9a6c8b47"
   },
   {
    "file": "checks/AC-02/work/samples/o3.xml",
    "sha256": "c1fa5393fcff5861605bd237557658976d5c76e649d7f2d1382457c8a1fc2a4c"
   },
   {
    "file": "checks/AC-02/work/samples/simon-willison.xml",
    "sha256": "85846b53f87e9d609813ed621f1e9c0a8d3caddcc4470db4b49154bb655678ba"
   },
   {
    "file": "checks/AC-02/work/site/data/feed.json",
    "sha256": "1cc684935dac10c591074d2d87e9aebee6f073fe029dc56056bc8ee9bdc3068c"
   },
   {
    "file": "checks/AC-02/work/state/items.json",
    "sha256": "79e71dca09f560d6b02d7aba6d9e4fbbd8aee59207742471403cca834cceaa21"
   },
   {
    "file": "checks/AC-02/work/summary.txt",
    "sha256": "03e0edb93a0aa1e20105dc1addbe1f6dce42f4d2cba2ddaef34f61dc5eff237d"
   },
   {
    "file": "checks/AC-03/01-python3.log",
    "sha256": "ab87b0b98d02c37e93d8b9417f0b2a495e120726ebc4d51742c18c5118039748"
   },
   {
    "file": "checks/AC-03/02-feed-engine.log",
    "sha256": "779ac782e6b020e122b58dd930df927fa80f019249f47e2382b71e6c086b6602"
   },
   {
    "file": "checks/AC-03/driver.sh",
    "sha256": "01099b9925834f8dd9a19e24b1d61de28c2928c6f09223c3d488fa818414f87b"
   },
   {
    "file": "checks/AC-03/exit-codes.json",
    "sha256": "b88d29e7daaa903c819c23513bc7a43b59b87a1e461b7fd716215883122862c0"
   },
   {
    "file": "checks/AC-03/observed.txt",
    "sha256": "d00e4ad634136a4a7069810d980e40a82fa61f9da730caba44c9b54ff1209487"
   },
   {
    "file": "checks/AC-03/run.log",
    "sha256": "f240f6fc544b8146a6fcdc54f5f7c32d4a6fb6969729199b1b3439e9fb94f0e4"
   },
   {
    "file": "checks/AC-03/summary.txt",
    "sha256": "498b4f9763d9d7ddeb734154fb6fe48cf1e6521008ff13efe0f1234daee26f7d"
   },
   {
    "file": "checks/AC-03/work/feeds.yaml",
    "sha256": "cf99f4c24ba79cc0f68bfe8a703117cd3f7711c9c3d2870d31119a0fdaf4a162"
   },
   {
    "file": "checks/AC-03/work/samples/hacker-news.xml",
    "sha256": "c87fb6d8239adb9ee0afda86b31501394ed9f8725de173a78f0a49199b79974d"
   },
   {
    "file": "checks/AC-03/work/samples/o1.xml",
    "sha256": "a542fca879ce427c0c0ce86f8aba2ecdfd000cb6f1c6e7dc43e2f2b2946b84b5"
   },
   {
    "file": "checks/AC-03/work/samples/o2.xml",
    "sha256": "fa0a8d8139aed03474d669c1b336a993e060fe11f9febfdabf2038cee422d28a"
   },
   {
    "file": "checks/AC-03/work/site/data/feed.json",
    "sha256": "69aac867bc7861dc0037507f7b204577ea0814835b9ebae9994fd94ca0304b96"
   },
   {
    "file": "checks/AC-03/work/state/items.json",
    "sha256": "79e71dca09f560d6b02d7aba6d9e4fbbd8aee59207742471403cca834cceaa21"
   },
   {
    "file": "checks/AC-03/work/summary.txt",
    "sha256": "498b4f9763d9d7ddeb734154fb6fe48cf1e6521008ff13efe0f1234daee26f7d"
   },
   {
    "file": "checks/AC-04/01-python3.log",
    "sha256": "3718e44c9acae843ad01c3ec3cc93d4e6986f4f4d9073064839a13f35cd84fea"
   },
   {
    "file": "checks/AC-04/02-feed-engine.log",
    "sha256": "52bd5c20d8475bffa9da89e4778640a5147ed1a6d520bed6658504cfd0a040d3"
   },
   {
    "file": "checks/AC-04/driver.sh",
    "sha256": "d42dcac945ba62acd1cbd4f46b0af65fff8b12d59df57ed6ca3e3feb0f67619e"
   },
   {
    "file": "checks/AC-04/exit-codes.json",
    "sha256": "683055c6851d87e9aa26c6ecb7b6288c0b9345013e92bb656af15f4363919637"
   },
   {
    "file": "checks/AC-04/observed.txt",
    "sha256": "c21f14e833cf16527cb20bfd54384103bc33e786e3c18db6d60e31f240f4b2f7"
   },
   {
    "file": "checks/AC-04/run.log",
    "sha256": "6565f14dfb6bacdc1c9bb5bcf3fb8745777d0effd8bea825ee8f682712cabfc7"
   },
   {
    "file": "checks/AC-04/summary.txt",
    "sha256": "03a27cb9b3302dfcc38c475d3748ff1450eab296212d493a270f4c027e2cb770"
   },
   {
    "file": "checks/AC-04/work/feeds.yaml",
    "sha256": "074dc62570f14b01bff777d29af36da16304ed48d547cd81d2ec4852b628fd77"
   },
   {
    "file": "checks/AC-04/work/samples/good-blog.xml",
    "sha256": "9cb1ab941045964b0c27019e7eb29f183e120b072fd84d044d4358f89d5ef58b"
   },
   {
    "file": "checks/AC-04/work/samples/steelers-depot.xml",
    "sha256": "1bae782c308d9404cd97cc9cc66093ae1b1d765f955d8a87943b90365319ed8f"
   },
   {
    "file": "checks/AC-04/work/site/data/feed.json",
    "sha256": "46370be24fc0c6041431ad361345269f12eda003aa81d8add1822f67f7b04285"
   },
   {
    "file": "checks/AC-04/work/state/items.json",
    "sha256": "79e71dca09f560d6b02d7aba6d9e4fbbd8aee59207742471403cca834cceaa21"
   },
   {
    "file": "checks/AC-04/work/summary.txt",
    "sha256": "03a27cb9b3302dfcc38c475d3748ff1450eab296212d493a270f4c027e2cb770"
   },
   {
    "file": "checks/AC-05/01-python3.log",
    "sha256": "c8f194ea8107820e8d19b3ea9adad8b093dc28e8f10a980c5c3935404eed0fa6"
   },
   {
    "file": "checks/AC-05/02-feed-engine.log",
    "sha256": "ff482f3d559998d55f23480f3c4b3c8f1d09404a0bfe1bd743dd366b6b868e4a"
   },
   {
    "file": "checks/AC-05/driver.sh",
    "sha256": "1c6462cacead2ef3d90a756a7662ddc51db7af052a82c2ce19eb73b1101949dd"
   },
   {
    "file": "checks/AC-05/exit-codes.json",
    "sha256": "7817b8a98d96ea50043638ac9f01666e90b0222b923c5f6aa6784957c0272ff8"
   },
   {
    "file": "checks/AC-05/observed.txt",
    "sha256": "a2e8fcc076539c266c180d82914f024e1e2a0fdff42d4cc62afe925876b60954"
   },
   {
    "file": "checks/AC-05/run.log",
    "sha256": "ebed075837d4118f966010731657eb9181941a1825f526534179c94b62ea6951"
   },
   {
    "file": "checks/AC-05/summary.txt",
    "sha256": "ba5540df236946af091a5534bde836dd7b21e4647c048e04ac9b6c4d9eb234ec"
   },
   {
    "file": "checks/AC-05/work/feeds.yaml",
    "sha256": "ed97e77e7405ddea913885bc6463282f6b6d49d50f150937e43e8528807732bc"
   },
   {
    "file": "checks/AC-05/work/samples/good-blog.xml",
    "sha256": "f7edb6a5dc63805ac0db2657e33aceff81548d142253d7ea790a7cb530873413"
   },
   {
    "file": "checks/AC-05/work/samples/steelers-depot.xml",
    "sha256": "615c87ec02b1d61ed22821e8d253a2f366e134b0fba7a842fba9e108f94b03d6"
   },
   {
    "file": "checks/AC-05/work/site/data/feed.json",
    "sha256": "2285bc83f158463cd24d22b1323835491394e641fa98203e0e09a9e4e370f2bb"
   },
   {
    "file": "checks/AC-05/work/state/items.json",
    "sha256": "79e71dca09f560d6b02d7aba6d9e4fbbd8aee59207742471403cca834cceaa21"
   },
   {
    "file": "checks/AC-05/work/summary.txt",
    "sha256": "ba5540df236946af091a5534bde836dd7b21e4647c048e04ac9b6c4d9eb234ec"
   },
   {
    "file": "checks/AC-06/01-python3.log",
    "sha256": "4937076cf8d6072bcd2a64097c1c7dc780521eb53348582db6efd2f8218f9e11"
   },
   {
    "file": "checks/AC-06/02-feed-engine.log",
    "sha256": "720f3b7935119eb3fa02cfb6e92b06ac41df99850eb1e3848a6e1eac2cc643ad"
   },
   {
    "file": "checks/AC-06/driver.sh",
    "sha256": "f6326364885a0ee4a3a3952b40cab91e5010a899eaf86e3189f2992b197c9973"
   },
   {
    "file": "checks/AC-06/exit-codes.json",
    "sha256": "aa133a1c5b3955ce11e98f731c0fe2f001b52fb00b7dbe42a27c2a2364b15d9d"
   },
   {
    "file": "checks/AC-06/observed.txt",
    "sha256": "2fc84bd2111d43222dc0ee78eb8587c0f0664063aab0a7f30319a7e5eba4a7b3"
   },
   {
    "file": "checks/AC-06/run.log",
    "sha256": "325c074d8fb6d236a994b208f0cc4eb46c98d9e6f17f41e12ef01183bb7f7513"
   },
   {
    "file": "checks/AC-06/summary.txt",
    "sha256": "acef4532232ca2634c06a12151ab02edf0337308401bf763e90247a2429771aa"
   },
   {
    "file": "checks/AC-06/work/feeds.yaml",
    "sha256": "ebbba142d473c73ce9a9009fd10749c4130a15da9c257a358d511941a7076229"
   },
   {
    "file": "checks/AC-06/work/samples/reddit-nfl.xml",
    "sha256": "e6d551dd9ebc1bf6f90a64cdbf9a12c597c0567abcd4beab95236db6d5887c6b"
   },
   {
    "file": "checks/AC-06/work/samples/steelers-depot.xml",
    "sha256": "a3f798a51ed416044a792b3020fad802a99c9442ace3c92481781f2c2fe517b1"
   },
   {
    "file": "checks/AC-06/work/site/data/feed.json",
    "sha256": "9b78cbe3ac0b7a303b9061c3eb96dc95a77acc8555d819f267b20b96a4a2dc15"
   },
   {
    "file": "checks/AC-06/work/state/items.json",
    "sha256": "79e71dca09f560d6b02d7aba6d9e4fbbd8aee59207742471403cca834cceaa21"
   },
   {
    "file": "checks/AC-06/work/summary.txt",
    "sha256": "acef4532232ca2634c06a12151ab02edf0337308401bf763e90247a2429771aa"
   },
   {
    "file": "checks/AC-07/01-python3.log",
    "sha256": "9fc443e4d2f3bb65be1357a077363dddf2a7dee9809d968cfcd647c56de342c6"
   },
   {
    "file": "checks/AC-07/02-feed-engine.log",
    "sha256": "11badb03f1d135eec8227b9f410efa6a5a212f66c6972c81e203f21e45ea85e5"
   },
   {
    "file": "checks/AC-07/driver.sh",
    "sha256": "b2b5f85271e5b650eb4b5fabc1fe895375dd60a4d5e8bfe986fb42729c73a295"
   },
   {
    "file": "checks/AC-07/exit-codes.json",
    "sha256": "672efaa15118ad0b4e181f53de0a382f51bb2bd0b6f490c5a4afcb9e29ff5241"
   },
   {
    "file": "checks/AC-07/observed.txt",
    "sha256": "373d2d49e505ac401c599daaa20ed553068f221f4ee590b388ce34bbef5dc4fb"
   },
   {
    "file": "checks/AC-07/run.log",
    "sha256": "079c3a299ed951d3dfc2de7500f3fd9d30442228e73a7c5802c9f50fa3aa81d8"
   },
   {
    "file": "checks/AC-07/summary.txt",
    "sha256": "cef83c9306b1a045ac913168749731898553d5683b7ddb15bc1eefbe34ad1f8c"
   },
   {
    "file": "checks/AC-07/work/feeds.yaml",
    "sha256": "d376b61765159d2265a30e3649be19e5d43d4b818364fa585dde7143c4b3ab5d"
   },
   {
    "file": "checks/AC-07/work/samples/b1.xml",
    "sha256": "5b742330d6eb4614adf159d1f81d6cd8bb8a0c0dbab10b7546237b6d526a33d1"
   },
   {
    "file": "checks/AC-07/work/samples/b2.xml",
    "sha256": "7fed6f37feb70e3a4f6637a14c28423cd44af833c52f40f28d3fb944031788b8"
   },
   {
    "file": "checks/AC-07/work/samples/b3.xml",
    "sha256": "88034b2682ad52d8e1e665db92b6558f5e1e6d07952536a113eb259a023738e2"
   },
   {
    "file": "checks/AC-07/work/samples/b4.xml",
    "sha256": "f3fc36fdb370c22b920912895e54af60511b300e6e66534a2466beb87eaa9ac3"
   },
   {
    "file": "checks/AC-07/work/samples/b5.xml",
    "sha256": "1fd5c655598bc87766252363490578f9f01eea1071e3d071fd103d627d519058"
   },
   {
    "file": "checks/AC-07/work/samples/b6.xml",
    "sha256": "4bc06b7222acd4db57f8f02996e72059d556131abee0fd8e7960d3e9a154c0b1"
   },
   {
    "file": "checks/AC-07/work/samples/b7.xml",
    "sha256": "f9a1ad029e83e61b32413262638fe57bfa03feb907a430029a09fcfb76855de2"
   },
   {
    "file": "checks/AC-07/work/samples/b8.xml",
    "sha256": "7053488a3675360b9dca4ad7712dff5d1f99ed0f416f2a29de1f8174a094f86c"
   },
   {
    "file": "checks/AC-07/work/samples/b9.xml",
    "sha256": "dd0b06d8a2a05efc6a61c92541ac85d1bde526100899842fd9a429c27543c0d4"
   },
   {
    "file": "checks/AC-07/work/samples/reddit-a.xml",
    "sha256": "529ca40e2abdef991c281ee4286b67ad032a5fb535495304696febb45db1477a"
   },
   {
    "file": "checks/AC-07/work/samples/reddit-b.xml",
    "sha256": "21ade20230119afa2bd53eb8ae9992176ed82e15232961b8f97f36cb642c0075"
   },
   {
    "file": "checks/AC-07/work/samples/reddit-c.xml",
    "sha256": "35817f164aee97ddbfd7449f7ca926de430cb7320eb14d02ed7f050253006146"
   },
   {
    "file": "checks/AC-07/work/samples/reddit-d.xml",
    "sha256": "a13c06c6ffbd3ad5f8c60dd23e1e4ab93ece34133e540dbdf1cbe2c712a6d6ed"
   },
   {
    "file": "checks/AC-07/work/samples/reddit-e.xml",
    "sha256": "099efc57ab9097477383d38d9c1f2c7bc1ecd5c2e9f0d5975861ca5ac2ee14a0"
   },
   {
    "file": "checks/AC-07/work/samples/reddit-f.xml",
    "sha256": "da11b90e0fbcda5555fce75a568c114e6f764c116ad76678a7106b6a3e36e842"
   },
   {
    "file": "checks/AC-07/work/samples/reddit-g.xml",
    "sha256": "dbc67049ee97f7b197fdd3180c7e7582df7ac92464b306df794f154e9c41ba85"
   },
   {
    "file": "checks/AC-07/work/site/data/feed.json",
    "sha256": "7078a51ef9fd6d7c2c0593092db07166fa2d0ecb163e76d3c4e993d97b18753b"
   },
   {
    "file": "checks/AC-07/work/state/items.json",
    "sha256": "79e71dca09f560d6b02d7aba6d9e4fbbd8aee59207742471403cca834cceaa21"
   },
   {
    "file": "checks/AC-07/work/summary.txt",
    "sha256": "cef83c9306b1a045ac913168749731898553d5683b7ddb15bc1eefbe34ad1f8c"
   },
   {
    "file": "checks/AC-08/01-python3.log",
    "sha256": "5c8e2199f0ad67555b94b29e24b3a9185b628910f58354c828209735ebe196e6"
   },
   {
    "file": "checks/AC-08/02-sh.log",
    "sha256": "73dc2a0e5772a8cf50452cf6571572ebc00aba36078c3ada95a98c4ad86a22cf"
   },
   {
    "file": "checks/AC-08/03-python3.log",
    "sha256": "a60eda4a0677d81846ce2e36dbf1639a72157e810f12fc32b70a062b2e5290de"
   },
   {
    "file": "checks/AC-08/04-sh.log",
    "sha256": "409b1a32ac1da987b3e7e420358474d48e0cb1a765a87ffb4f39563413c694dc"
   },
   {
    "file": "checks/AC-08/05-python3.log",
    "sha256": "89daff6a43ce597c4cc25830f3457403d79a0eea682e888f2ccb9bbf1d3d9306"
   },
   {
    "file": "checks/AC-08/06-sh.log",
    "sha256": "ea90088d00030f7f8a06796ddd4c8d6f09adb8ccf7d0703a5613c4da0eb004e5"
   },
   {
    "file": "checks/AC-08/07-python3.log",
    "sha256": "7cfc0c88968e6014af7960da9d68f4194214e4f218e35154a91b21f7004a5b00"
   },
   {
    "file": "checks/AC-08/08-sh.log",
    "sha256": "55e8ffda81e5b1c70e20205f33d56f9d52745553e7cd4fc6117d888bbf075e8d"
   },
   {
    "file": "checks/AC-08/09-python3.log",
    "sha256": "fd76d38ae7c3afd73c91267b4ffffe6713f8029931f7f2242377ba1d6a897f63"
   },
   {
    "file": "checks/AC-08/10-sh.log",
    "sha256": "6813ef983d32d2c72e8637254849fcc9efc0ebac7f6a0fbd9591378e4b7faed6"
   },
   {
    "file": "checks/AC-08/11-python3.log",
    "sha256": "ae36795568c0225d719ba94f5184aada276990c8436f00b1bc895131a50e5fee"
   },
   {
    "file": "checks/AC-08/12-sh.log",
    "sha256": "e9e49296e64d9547553d99d975ff2bdc87a2b88d1f7325d8f42833f8f709bdfb"
   },
   {
    "file": "checks/AC-08/13-python3.log",
    "sha256": "5741c6436236ec8123a6803cc70acb7041f9ef3fbfe35dd4a26915822dfde324"
   },
   {
    "file": "checks/AC-08/14-sh.log",
    "sha256": "9bea68600cedae0214b2638a947be50baf8a670f4f2dc6b887a3d3a50a4fa548"
   },
   {
    "file": "checks/AC-08/15-python3.log",
    "sha256": "00c771c25038ee3f6b0d974901ab1db8c1541e293807995466796ba21aa35f21"
   },
   {
    "file": "checks/AC-08/16-sh.log",
    "sha256": "9f17ea05afd3e21249a49a30a465808819394f823be1371a2661069385d5623e"
   },
   {
    "file": "checks/AC-08/17-python3.log",
    "sha256": "b6193e052b5f22abbad76dada4ce82c9b66cf0a7f33783246c06f58eb7983135"
   },
   {
    "file": "checks/AC-08/18-sh.log",
    "sha256": "52ce34e33534dbf73a87fb76ccf24b5171273405121941c4db43f2d1b26ca5df"
   },
   {
    "file": "checks/AC-08/driver.sh",
    "sha256": "0e6540c58639f7a15dc7d230b08ae09893934eb2930f897fcacd1389cf291536"
   },
   {
    "file": "checks/AC-08/exit-codes.json",
    "sha256": "b1cd69e32457d687793f5ec6788e67196af958eded9092aafae5b65cbd525068"
   },
   {
    "file": "checks/AC-08/message--1.txt",
    "sha256": "f36cd615c974a86245f3a82fe8ab854233058d4141c2724e17414ab00c2033a8"
   },
   {
    "file": "checks/AC-08/message-0.txt",
    "sha256": "93667476219457c653271f62408ca269190fd6755e21ea59a14c2f9d6e79aeee"
   },
   {
    "file": "checks/AC-08/message-100000000000000000000.txt",
    "sha256": "b0830ef51393770640eabcaf3f9e4a7ea95d0c083f3d5c46f002745415bfd49d"
   },
   {
    "file": "checks/AC-08/message-101.txt",
    "sha256": "c401799d5bb079cbf6c476a887dd5e25dfae8664b2b4715472d76849f223e3d2"
   },
   {
    "file": "checks/AC-08/message-15.5.txt",
    "sha256": "ff1411a2a3a943c13b55a648a3c03cf7610062d5d7619acd8696058afadff4bc"
   },
   {
    "file": "checks/AC-08/message-EMPTY.txt",
    "sha256": "e5803ac2b8aba4ca22ca18359811294959b68bf7042c23af376b83262881ca81"
   },
   {
    "file": "checks/AC-08/message-lots.txt",
    "sha256": "ab0d0df8753c88bf67dfb6d045893bf0303f2d5b86b5806f114ee9fa04a16501"
   },
   {
    "file": "checks/AC-08/message-true.txt",
    "sha256": "810719d0b760c7a5d30809cb8d12c11d7b36c99d651969525eca5d3d190a2b8b"
   },
   {
    "file": "checks/AC-08/message-window-hours-empty-shipped.txt",
    "sha256": "b760b81d21b78023372441c84cf256e5ea348a30e28af003bfcd9d25231c8955"
   },
   {
    "file": "checks/AC-08/observed.txt",
    "sha256": "058be02b44738e8c7920cf5c390ffaadedf8f1d0777b8483257b3d82cdce2524"
   },
   {
    "file": "checks/AC-08/run.log",
    "sha256": "9f9c301fc84089471205afb6fccd72fe578c63796224e9063bed33b61169fd5b"
   },
   {
    "file": "checks/AC-08/work/feeds.yaml",
    "sha256": "65319052280dae6faa0d44402166df2fddc2bb441a3db8a26ac558abe2af2392"
   },
   {
    "file": "checks/AC-08/work/msg--1.txt",
    "sha256": "f36cd615c974a86245f3a82fe8ab854233058d4141c2724e17414ab00c2033a8"
   },
   {
    "file": "checks/AC-08/work/msg-0.txt",
    "sha256": "93667476219457c653271f62408ca269190fd6755e21ea59a14c2f9d6e79aeee"
   },
   {
    "file": "checks/AC-08/work/msg-100000000000000000000.txt",
    "sha256": "b0830ef51393770640eabcaf3f9e4a7ea95d0c083f3d5c46f002745415bfd49d"
   },
   {
    "file": "checks/AC-08/work/msg-101.txt",
    "sha256": "c401799d5bb079cbf6c476a887dd5e25dfae8664b2b4715472d76849f223e3d2"
   },
   {
    "file": "checks/AC-08/work/msg-15.5.txt",
    "sha256": "ff1411a2a3a943c13b55a648a3c03cf7610062d5d7619acd8696058afadff4bc"
   },
   {
    "file": "checks/AC-08/work/msg-EMPTY.txt",
    "sha256": "e5803ac2b8aba4ca22ca18359811294959b68bf7042c23af376b83262881ca81"
   },
   {
    "file": "checks/AC-08/work/msg-lots.txt",
    "sha256": "ab0d0df8753c88bf67dfb6d045893bf0303f2d5b86b5806f114ee9fa04a16501"
   },
   {
    "file": "checks/AC-08/work/msg-true.txt",
    "sha256": "810719d0b760c7a5d30809cb8d12c11d7b36c99d651969525eca5d3d190a2b8b"
   },
   {
    "file": "checks/AC-08/work/msg-window-empty.txt",
    "sha256": "b760b81d21b78023372441c84cf256e5ea348a30e28af003bfcd9d25231c8955"
   },
   {
    "file": "checks/AC-08/work/samples/good-blog.xml",
    "sha256": "83629634974a5b26d1aab6f3776331d3143dfa340e216fd89e2a5d50e91e82b0"
   },
   {
    "file": "checks/AC-08/work/site/data/feed.json",
    "sha256": "e94be05e86e68b26be9221600ca7360e6647118ced8d6cfcd1f278053eece105"
   },
   {
    "file": "checks/AC-09/01-python3.log",
    "sha256": "3dd80342131909af6479ed2a1784cf0ea980a7f745347e29d744b13580edc5d0"
   },
   {
    "file": "checks/AC-09/02-sh.log",
    "sha256": "bf5a1549ef7f95f7b55b0df7d7ad223bf871056a8611b6269e199055e9a1f45b"
   },
   {
    "file": "checks/AC-09/driver.sh",
    "sha256": "87a856baf852a7d63b1d21f1247ab56b12cdd12d988e0fa02158813d2575451c"
   },
   {
    "file": "checks/AC-09/exit-codes.json",
    "sha256": "52bc6152bc10a939f01de36e8248d042d5713f6abd172986955ba55835d280a7"
   },
   {
    "file": "checks/AC-09/message.txt",
    "sha256": "02dc775e430d49a5e35149082f59441b4c5b1fcc982b88c4f039a0be75313eac"
   },
   {
    "file": "checks/AC-09/observed.txt",
    "sha256": "0dbb043c7a8ebb835e851e00b8989bc5c35a05c815b56e27a108cd2155e0baa9"
   },
   {
    "file": "checks/AC-09/run.log",
    "sha256": "28d67892eaa02e30af6fa455e0e73836599663ee4afc12925f2af6ae386262d1"
   },
   {
    "file": "checks/AC-09/work/feeds.yaml",
    "sha256": "38e7a230f9e61954589e6dc805174a8eacfb39d1ddb19d068d45cfe31db56285"
   },
   {
    "file": "checks/AC-09/work/msg.txt",
    "sha256": "02dc775e430d49a5e35149082f59441b4c5b1fcc982b88c4f039a0be75313eac"
   },
   {
    "file": "checks/AC-09/work/samples/steelers-depot.xml",
    "sha256": "a6639638456efe7ddb50ff61beb082fbfaa912c29364cf8f19e4774a7e67ccee"
   },
   {
    "file": "checks/AC-10/01-python3.log",
    "sha256": "f8c542ee9d6c4b1b06eae22e88c48ab161b18d228a7c8ad79932fcd87313d323"
   },
   {
    "file": "checks/AC-10/02-sh.log",
    "sha256": "4b56927e41ec659d2b1893b81d55d84d1efb5d7304b03f1c7c9b5a765274480a"
   },
   {
    "file": "checks/AC-10/03-python3.log",
    "sha256": "343b3a219c872e588bd1c6a70104dfabc758a8360fedab5cee43d856f23c76f9"
   },
   {
    "file": "checks/AC-10/04-sh.log",
    "sha256": "3a34ae7808bd098479b769108a79d9c76707c14a5b1923f93705c6b425beeddb"
   },
   {
    "file": "checks/AC-10/05-feed-engine.log",
    "sha256": "cf9fae6079fcb7fba893db8abb6c5389920ff848a9b182eb0faa704188469748"
   },
   {
    "file": "checks/AC-10/driver.sh",
    "sha256": "4b98bb7db2c671195c22bfc090908f777e837b0fdc1de563467b620a6dc26115"
   },
   {
    "file": "checks/AC-10/exit-codes.json",
    "sha256": "8ee27a598b72e17725ee380d1eee9a4cde323fdd24431d118724ef324784a90a"
   },
   {
    "file": "checks/AC-10/first-run.txt",
    "sha256": "578986ce7838bb0ba3c178041e7409c8a2884ad0ce421990d8bb623899d06b0b"
   },
   {
    "file": "checks/AC-10/observed.txt",
    "sha256": "34e7fad6023d010329cb8f47b2a5de998630b15c42276c3724b994b001e48a2b"
   },
   {
    "file": "checks/AC-10/run.log",
    "sha256": "ffcd347ff6fab5752d5a59b3cb199192ef2c7497a2a3d7735e5792a57d1074dc"
   },
   {
    "file": "checks/AC-10/second-run.txt",
    "sha256": "d78ae49a5106828204bc8bd06e229cabc719b565bcf16b0e940ebcbc6dba68d4"
   },
   {
    "file": "checks/AC-10/status.txt",
    "sha256": "70de6045d2bb5150519e4e5650c777f71d3662eda833799cc5f18e69deabca1b"
   },
   {
    "file": "checks/AC-10/summary.txt",
    "sha256": "28101debcec1930bc454b1d0c781a4dc811e2c7216d98371c7246dc70424fb45"
   },
   {
    "file": "checks/AC-10/work/feeds.yaml",
    "sha256": "7d493ace5ad418569664e05261e88579434b6581f263491e158c8e03be713b55"
   },
   {
    "file": "checks/AC-10/work/first-feed.json",
    "sha256": "f195f30730d74e0e3bd549fadac64acab1df0f19dfdf8ff3953a1729b86ac1b4"
   },
   {
    "file": "checks/AC-10/work/first.txt",
    "sha256": "578986ce7838bb0ba3c178041e7409c8a2884ad0ce421990d8bb623899d06b0b"
   },
   {
    "file": "checks/AC-10/work/interests.md",
    "sha256": "e16a3542be57cc44c5766369998995d12763582745d94328529d7405eb46bdd2"
   },
   {
    "file": "checks/AC-10/work/samples/good-blog.xml",
    "sha256": "07dd7028dc59636161cdd93e9e9718cacc02641b97d12404cc5d7fb98c8838ae"
   },
   {
    "file": "checks/AC-10/work/samples/steelers-depot.xml",
    "sha256": "07fb00d9b0e78e6370ced19d261440aee68f6296b4c0ffef68d6f3a9dd6a76a9"
   },
   {
    "file": "checks/AC-10/work/second.txt",
    "sha256": "d78ae49a5106828204bc8bd06e229cabc719b565bcf16b0e940ebcbc6dba68d4"
   },
   {
    "file": "checks/AC-10/work/site/data/feed.json",
    "sha256": "97b20814a8aa61a1d0ffde33c6433bbac9498b4432ebfa354d03951d0df0864e"
   },
   {
    "file": "checks/AC-10/work/state/items.json",
    "sha256": "216b0ace924d056c5b554a636cd31b4ef2af06ac85945e82d38573814157b277"
   },
   {
    "file": "checks/AC-10/work/status.txt",
    "sha256": "70de6045d2bb5150519e4e5650c777f71d3662eda833799cc5f18e69deabca1b"
   },
   {
    "file": "checks/AC-10/work/summary.txt",
    "sha256": "28101debcec1930bc454b1d0c781a4dc811e2c7216d98371c7246dc70424fb45"
   },
   {
    "file": "checks/AC-11/01-sh.log",
    "sha256": "f2c64568824dbb805dc3045b0f02f3ff30a9e932da4018dd04d992ea5bf59746"
   },
   {
    "file": "checks/AC-11/check-stderr.txt",
    "sha256": "488acbdc7e38f45ebcbd19b2a3f883f71e9bc65d43e06f64ae697a988afa4606"
   },
   {
    "file": "checks/AC-11/driver.sh",
    "sha256": "4eff9173d184fb120ed5396e176fef6a4865f0b614adfb581791a8acf8e845d4"
   },
   {
    "file": "checks/AC-11/exit-codes.json",
    "sha256": "ed9d1fa53a2e823c88c63c248a13cb0ad042bebb6b5f7e3f3cb52fcc202a9c92"
   },
   {
    "file": "checks/AC-11/feeds.yaml",
    "sha256": "42cdea141060f6d66e774b2e015ac31ed46c840dd75c19e370cf4abd1db38e74"
   },
   {
    "file": "checks/AC-11/observed.txt",
    "sha256": "1289441482387d0b82596fe9a5e0a90a829bc499124c5dd82e891a005cc2e8d8"
   },
   {
    "file": "checks/AC-11/run.log",
    "sha256": "55586a181a84084dbabb16dc32d14e79c0b56d93618bb7a7b588d49837a17896"
   },
   {
    "file": "checks/AC-11/work/err.txt",
    "sha256": "488acbdc7e38f45ebcbd19b2a3f883f71e9bc65d43e06f64ae697a988afa4606"
   },
   {
    "file": "checks/AC-11/work/feeds.yaml",
    "sha256": "42cdea141060f6d66e774b2e015ac31ed46c840dd75c19e370cf4abd1db38e74"
   },
   {
    "file": "checks/AC-11/work/interests.md",
    "sha256": "e16a3542be57cc44c5766369998995d12763582745d94328529d7405eb46bdd2"
   },
   {
    "file": "checks/AC-12/01-python3.log",
    "sha256": "14d902c1d0646a17b543834b917a2b747f34396c4ca6c84c005b763a971aca5c"
   },
   {
    "file": "checks/AC-12/02-sh.log",
    "sha256": "a8d227ed0e47b7d8af870afedf2215f95618137ddc766554700cfba1e934adf4"
   },
   {
    "file": "checks/AC-12/driver.sh",
    "sha256": "5d97d6d8b1db6cd04a1672388a26bb6bbd1bb3a55d8a1e79ab20deeb5ec9baec"
   },
   {
    "file": "checks/AC-12/exit-codes.json",
    "sha256": "9739a89b04d5c9c4951b7f455f2fa10b2099aa0fd59a2d3eaddc172856392789"
   },
   {
    "file": "checks/AC-12/message.txt",
    "sha256": "21267c0a8ec8ee96110b32a326fb8e60676dabb28a41829090d0b2f98d1f5b67"
   },
   {
    "file": "checks/AC-12/observed.txt",
    "sha256": "2ec708d3b4f1cfbc43e767821faacc578c9c2c62fee69136f81db3b2de3caf64"
   },
   {
    "file": "checks/AC-12/run.log",
    "sha256": "cfdd0a1a1b925e6ceea65811739e913800c09d2c0c6967d815f95147a92e476c"
   },
   {
    "file": "checks/AC-12/work/feeds.yaml",
    "sha256": "9be995e161531df46e54f95b62ecb721e4165e61eab2347503641741e09c3ce0"
   },
   {
    "file": "checks/AC-12/work/msg.txt",
    "sha256": "21267c0a8ec8ee96110b32a326fb8e60676dabb28a41829090d0b2f98d1f5b67"
   },
   {
    "file": "checks/AC-12/work/samples/good-blog.xml",
    "sha256": "83629634974a5b26d1aab6f3776331d3143dfa340e216fd89e2a5d50e91e82b0"
   },
   {
    "file": "checks/R1/tests.log",
    "sha256": "a51fe9ee695425cd6ab21291f6520b84a28bd66e8fe7acdd01bcee7f56a72662"
   },
   {
    "file": "checks/R2/tests.log",
    "sha256": "29f4359d9ecb3cfb4008c0f6d21f373211f8c7c9221845a38ca10d41eabb02d3"
   },
   {
    "file": "checks/R3/tests.log",
    "sha256": "01de8ea038ab1d996ef9a0aff4d9a614df184317cfead3c8c4d5d9597fdf0909"
   },
   {
    "file": "checks/R4/tests.log",
    "sha256": "7b72ea4366b33005f4a9947094e2aecee01bdf38bd5a1875fd9713b18cedab9e"
   },
   {
    "file": "checks/R5/tests.log",
    "sha256": "b1f0274f56aa0426aaffe120e1eef82d80a5d14189e20ea44198ee69465bb4be"
   },
   {
    "file": "contract-check.log",
    "sha256": "f0d73917e6a5cf87f7e4fcfa855c5f32ed5d9f51b49cb142671a24694682be64"
   },
   {
    "file": "gen.py",
    "sha256": "91c9ee66381b2f094f7e9fbff2e5809dba532110a81e9b33f38f7af922ba5b90"
   },
   {
    "file": "test-suite.log",
    "sha256": "05eb9b6f05a86a15bf826f550bbe7d3e1362434d449f90421b1124648fd4f1ed"
   },
   {
    "file": "tests-run.log",
    "sha256": "05eb9b6f05a86a15bf826f550bbe7d3e1362434d449f90421b1124648fd4f1ed"
   }
  ],
  "head": "49ea7d6c6884ca0ed78683fef13591cdf2254340",
  "status": "PASS"
 },
 "version": 2
}
```
