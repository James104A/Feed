# Change record: LOCAL-027

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. Each evidence file is named here with its SHA-256. The files themselves are kept after cleanup, in the project's local archive (`.factory/archive/`), only when the project keeps archives or a person decided something on this ticket; a file that was kept can be checked against its hash here.

## Ticket

- Ticket: LOCAL-027
- Title: A broken source link cannot stop the refresh
- Slice: SLICE-035
- Spec: specs/slices/SLICE-035-a-broken-source-link-cannot-stop-the-refresh.md
- Risk tier: Medium
- App type: library

## Why

> # Intent: A broken source link cannot stop the refresh
>
> - **Ticket:** LOCAL-027 (local)
> - **Slice:** SLICE-035 at specs/slices/SLICE-035-a-broken-source-link-cannot-stop-the-refresh.md
> - **Mode:** Headless
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** One source link in the reader's source list that the web reader refuses (an invalid address, a port that is not a number, an emoji host name, a huge port), or a source read that breaks in a way the web reader does not report as a failed fetch, stops the whole refresh, so the reader gets no new feed at all instead of one failing source.
> - **Who it is for:** The reader.
> - **Success looks like:** The refresh always completes; the broken source is listed as failing with a one-line reason naming only the kind of error, and every other source is published as usual (FR-01 to FR-03, INV-01, INV-02).
>
> ## Goal ancestry
>
> - **Goal:** Not stated.
> - **Epic:** Not stated.
> - **Ticket:** LOCAL-027: Fix: a malformed source link in feeds.yaml must not crash the refresh
> - **Slice:** SLICE-035: A source whose link is refused or whose read breaks is listed as failing, and the refresh completes and writes the feed from the other sources.
>
> ## Constraints
>
> - No other behaviour change: sources read today keep their items and reasons (INV-04), and every earlier engine check still passes except the one SLICE-034 check this slice replaces (INV-03).
> - The failing reason names only the kind of error, never the link or the error's text, and stays one line of at most 300 characters (INV-02).
> - A value from outside, such as a 5,000-digit port, is tested through the refresh itself (CLAUDE.md, "Bound what comes from outside"; AC-04, AC-07).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Ordinary refresh behaviour for failing sources; no sign-in, money, personal data or contract that others build against changes.
>
> ## Deferred work
>
> - None.

## Effects on shipped behaviour

Shipped rules read at commit `cfb101d59d5fd2dfbe53e77e6a440de80bce5ed3`.

- SLICE-001/FR-04: kept, proven again by AC-10. Note: "A source that cannot be reached or read is still left out and listed with its one-line reason."
- SLICE-001/FR-07: kept, proven again by AC-07. Note: "The feed file still records which sources failed."
- SLICE-001/R1: kept, proven again by AC-01. Note: "An unreadable source is listed as failing and the other sources still appear."
- SLICE-011/FR-02: kept, proven again by AC-01. Note: "Each failing source still carries its last error, now including a refused link."
- SLICE-012/FR-04: kept, proven again by AC-08. Note: "A subreddit Reddit refuses is still listed as failing and the refresh continues."
- SLICE-012/R3: kept, proven again by AC-08. Note: "The rest of the feed still appears when Reddit cannot be read."
- SLICE-026/INV-05: kept, proven again by AC-04. Note: "The new reason is exactly one line."
- SLICE-034/FR-02: kept, proven again by AC-09. Note: "A page read that breaks in an unreported way still counts as a failed lookup, now for every kind of error."
- SLICE-034/FR-04: kept, proven again by AC-11. Note: "The wall-clock test still uses a clock a given-up read cannot move."
- SLICE-034/INV-03: replaced, by FR-01 in this slice. Note: "The ticket asks for exactly this change; SLICE-034 kept the source read unchanged only to defer it to SLICE-035. Reasons for sources read today are kept by INV-04."
- SLICE-034/R1: kept, proven again by AC-12. Note: "A kept result is still shown with no message."
- SLICE-034/R3: kept, proven again by AC-09. Note: "Such an item is still shown with no picture and the result kept."

## Plan

Tasks, in the plan's order:

- T01 [test] Decision matrix R1 to R3, one parameterized test over all 4 cases of 'decision_matrix.cases' (R1-1, R1-2, R2-1, R3-1): R1 cases use the source link "https://999.1.1.1/feed.xml" (R1-1 with a transport whose answer also breaks), R2-1 a requestable link whose answer breaks with 'Broken(httpx.StreamCon… (cut) (done)
- T02 [test] AC-01: source "broken-blog" at "https://999.1.1.1/feed.xml" next to "good-blog"; refresh completes, feed valid, "broken-blog" failing with "The source could not be fetched (InvalidURL)", "good-blog"'s item present, and the transport saw no request for the broken link — 'engine/tests/test_slice035_s… (cut) (done)
- T03 [test] AC-02: the same with "https://example.com:abc/feed.xml" — 'engine/tests/test_slice035_scenarios.py' (AC-02, FR-01, FR-03, INV-01, INV-02) (done)
- T04 [test] AC-03: the same with "https://😀.example/feed.xml" — 'engine/tests/test_slice035_scenarios.py' (AC-03, FR-01, FR-03, INV-01, INV-02) (done)
- T05 [test] AC-04: the same with "https://example.com:" + 5,000 nines + "/feed.xml" through 'run_refresh' (CLAUDE.md "Bound what comes from outside"); also asserts the reason is one line, at most 300 characters, and holds no digit — 'engine/tests/test_slice035_scenarios.py' (AC-04, FR-01, FR-03, INV-01, INV-02) (done)
- T06 [test] AC-05: "broken-blog" at "https://example.com/feed.xml" answers 200 with 'Broken(httpx.StreamConsumed())'; "broken-blog" failing with "The source could not be fetched (StreamConsumed)", "good-blog"'s item present, feed valid — 'engine/tests/test_slice035_scenarios.py' (AC-05, FR-02, FR-03, INV-01, I… (cut) (done)
- T07 [test] AC-06: parameterized over 'web_reader_error_kinds(outside_failed_fetch=True)' plus 'FutureError'; the transport handler raises 'an_error(kind)'; each refresh completes with a valid feed holding "good-blog"'s item and "broken-blog" failing with "The source could not be fetched (&lt;kind name>)", one li… (cut) (done)
- T08 [test] AC-07: the refresh command ('feed_engine.cli.main', live mode, 'feed_engine.cli.HttpFetcher' monkeypatched to an 'HttpFetcher' on a mock transport serving "good-blog"'s feed and 404 for anything else) with a source list of four sources whose links are the values of 'BROKEN_LINKS' (this uses the con… (cut) (done)
- T09 [test] AC-08: 'RedditReader(RedditCredentials("test-id", "test-secret"), client)' on a mock transport whose every answer is 200 with 'Broken(httpx.StreamConsumed())', over 'STEELERS' plus "good-blog" (blog read by 'fake_fetcher'); refresh completes, feed valid, "reddit-steelers" failing with "Reddit refus… (cut) (done)
- T10 [test] AC-09: parameterized over 'web_reader_error_kinds(outside_failed_fetch=False)' plus 'FutureError'; one blog item at "https://example.com/post/1", never looked up, its page request raising 'an_error(kind)' through 'Pages' and slice034's 'refresh'; each refresh completes, feed valid, item has no pict… (cut) (done)
- T11 [test] AC-10: "broken-blog" at "https://999.1.1.1/feed.xml", "example-blog" answering 404, "other-blog" raising 'httpx.ConnectError', and "good-blog"; asserts the exact failing map {"broken-blog": "The source could not be fetched (InvalidURL)", "example-blog": "The source answered with HTTP status 404", "… (cut) (done)
- T12 [test] AC-13: replace SLICE-034's pinned check '&lt;redacted>' (it asserts 'pytest.raises(httpx.InvalidURL)') by '&lt;redacted>': 'HttpFetcher.fetch' of source "bad" at "https://999.1.1.1/feed.xml" raises 'FetchError' with "The source could not be fetched (InvalidURL)" and the recording transport saw no request… (cut) (done)
- T13 [impl] In '_read', after the existing 'httpx.HTTPError' branch, turn any exception whose class comes from the 'httpx' package ('type(error).__module__' is 'httpx' or starts with 'httpx.') into 'FetchError(f"The source could not be fetched ({type(error).__name__})")', re-raising every other exception uncha… (cut) (done)
- T14 [test] AC-11: in '&lt;redacted>', run each hostile page a second time on a fresh 'HostileServer' whose given-up read stops at once ('released' set as soon as the refresh returns) and assert the two measured lookup times are equal, besides the existing checks (none removed). Test-only change to shipped behavi… (cut) (done)
- T15 [test] AC-12: in 'test_decision_matrix_r1_to_r4', assert 'feed["status"]["sources_failing"] == []' for every R1 case ("No message shown"), and remove the unread 'outcome' and 'side_effects' fields of 'Case' and their values in 'CASES' (no check reads them, so none is removed); the module docstring keeps s… (cut) (done)
- R1-T01 [test] AC-06: a kind a later version adds on top of one of the web reader's kinds, defined outside the httpx package (e.g. a subclass of httpx.StreamError or httpx.InvalidURL), lists the source as failing with 'The source could not be fetched (&lt;kind>)' through run_refresh (finding 1) (AC-06, FR-01, FR-02,… (cut) (done)
- R1-T02 [test] AC-09: a page read that breaks with a kind a later version adds on top of any of the web reader's kinds, defined outside the httpx package (e.g. a subclass of httpx.StreamError), is a failed lookup through run_refresh: item shown with no picture, kept lookup no picture (finding 2) (AC-09, FR-05, IN… (cut) (done)
- R1-T03 [impl] In fetch.py, decide that an error is of the web reader's own kinds by its class or any class it derives from coming from the httpx package (the class's MRO), not only its own class; the one helper serves source, Reddit and page reads alike (findings 1 and 2) (AC-06, AC-09, FR-01, FR-02, FR-05, INV-… (cut) (done)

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

### Run 1 of 2: FAIL_WITH_EVIDENCE

Review loop 0, at commit `d9119a02b2f0563d43231b39d33dcee330a9a6cc`, recorded 2026-12-11T02:25:32+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-1/checks/AC-01/driver.sh (SHA-256 `009c996709519d3a57a73552399baf7eec8b5b51651c834dd003153cc8e94642`); evidence/previous-1/checks/AC-01/feed.json (SHA-256 `5ff8db01f2faa34ffd0dc903df64d5c5836e02b8ed56a18da8ee436ad320a7f5`); evidence/previous-1/checks/AC-01/feeds.yaml (SHA-256 `890233b89f819acf316747c82a7a36495c6206e63e6198e4533d95421a87c8db`); evidence/previous-1/checks/AC-01/observed.txt (SHA-256 `2a60f4668484899cb129d1fd16df1ce4286ee5894121743bb659fde56e614951`); evidence/previous-1/checks/AC-01/refresh.exit (SHA-256 `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa`); evidence/previous-1/checks/AC-01/refresh.out (SHA-256 `74df6221d6912947f0d589522f17c680b8ef5471c4fe8bcb0ff762d27c5852c1`); evidence/previous-1/checks/AC-01/run.log (SHA-256 `d7f6ef0ad95bdf732c9bef0ff4552c446b62b69a933eb07e42d2f68bd98113e7`); evidence/previous-1/checks/AC-01/state/items.json (SHA-256 `fce4a01f265f3a2c5ec20ab5643c4a768c78055742345a16533a23f5eac1dbfb`).
- AC-02 (scenario): pass. Evidence: evidence/previous-1/checks/AC-02/driver.sh (SHA-256 `4dc968ab8a087041bb9ffbd60ed6cc92442daee53660f143c539f8c83d1c7414`); evidence/previous-1/checks/AC-02/feed.json (SHA-256 `5ff8db01f2faa34ffd0dc903df64d5c5836e02b8ed56a18da8ee436ad320a7f5`); evidence/previous-1/checks/AC-02/feeds.yaml (SHA-256 `783c7055f85cdce681928553dfe0d794bce9868c80458dde2a39907f9926781a`); evidence/previous-1/checks/AC-02/observed.txt (SHA-256 `a4ae987baafc41b72704796687883acd8d351a16d52cf53515d67661f062fefc`); evidence/previous-1/checks/AC-02/refresh.exit (SHA-256 `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa`); evidence/previous-1/checks/AC-02/refresh.out (SHA-256 `690844f555e770c661d973fa4802785e85168119be7c8b3d47da243289b37a88`); evidence/previous-1/checks/AC-02/run.log (SHA-256 `1c7beca584d40cb05f8ca132d643415e544bbc0b3a3d2ebfbeaf82676e67929f`); evidence/previous-1/checks/AC-02/state/items.json (SHA-256 `fce4a01f265f3a2c5ec20ab5643c4a768c78055742345a16533a23f5eac1dbfb`).
- AC-03 (scenario): pass. Evidence: evidence/previous-1/checks/AC-03/driver.sh (SHA-256 `41b73169a88294a184199897e0b5ce6ac47336de36fe16f7c2970037f1d3d741`); evidence/previous-1/checks/AC-03/feed.json (SHA-256 `5ff8db01f2faa34ffd0dc903df64d5c5836e02b8ed56a18da8ee436ad320a7f5`); evidence/previous-1/checks/AC-03/feeds.yaml (SHA-256 `4f29dccd99d9da578578b8b57ccbce7adcfa9083a379fa4b500c8422c5de8f26`); evidence/previous-1/checks/AC-03/observed.txt (SHA-256 `3ff573167baef7b22942c910446f8667e9e916b499e82ce19a3eee20233755ce`); evidence/previous-1/checks/AC-03/refresh.exit (SHA-256 `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa`); evidence/previous-1/checks/AC-03/refresh.out (SHA-256 `6d99f12ae0db5cf9000720c816b0c34bef925114f7f6281297a1d08d2499ec36`); evidence/previous-1/checks/AC-03/run.log (SHA-256 `0bcdadea40b4e59b55a088eb2671f2ecd5585c062b77ee646e2fb31826b25951`); evidence/previous-1/checks/AC-03/state/items.json (SHA-256 `fce4a01f265f3a2c5ec20ab5643c4a768c78055742345a16533a23f5eac1dbfb`).
- AC-04 (scenario): pass. Evidence: evidence/previous-1/checks/AC-04/driver.sh (SHA-256 `b962dd456943db3090492c6704adba9554e024f4e2182191f7ca4dac859b308c`); evidence/previous-1/checks/AC-04/feed.json (SHA-256 `5ff8db01f2faa34ffd0dc903df64d5c5836e02b8ed56a18da8ee436ad320a7f5`); evidence/previous-1/checks/AC-04/feeds.yaml (SHA-256 `c0fe399a1d5aa3a5bba3c79b1f8e3cbbfd4941b99c6d14b3903a66ac098e4537`); evidence/previous-1/checks/AC-04/observed.txt (SHA-256 `51787814581eb4f5439fcd5a49e3bf92ab338447da2396b892acd31a0326dea7`); evidence/previous-1/checks/AC-04/refresh.exit (SHA-256 `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa`); evidence/previous-1/checks/AC-04/refresh.out (SHA-256 `450111c73494310258d45f400c8320cc5f9bc8babfe3d21a7e0c1394f8446b6a`); evidence/previous-1/checks/AC-04/run.log (SHA-256 `412f08a5e6ed37fcf5c0e0225017ede494a9527fc59b80b1669b5d9b24a37278`); evidence/previous-1/checks/AC-04/state/items.json (SHA-256 `fce4a01f265f3a2c5ec20ab5643c4a768c78055742345a16533a23f5eac1dbfb`).
- AC-05 (scenario): pass. Evidence: evidence/previous-1/checks/AC-05/consumer-output.txt (SHA-256 `d50d156a8e419b914c428bb4c1975e49ec6e98e706fc85c3dd61f76db3b24821`); evidence/previous-1/checks/AC-05/driver.sh (SHA-256 `f95fb22ec0815052bf49394f0ca51d586015a3781af42a04dc041e1c81a52cbc`); evidence/previous-1/checks/AC-05/observed.txt (SHA-256 `9dea51f8682d251e765b52a49418c953b200210440646adc291902c6fd74b05d`); evidence/previous-1/checks/AC-05/run.log (SHA-256 `41a6ade7be2da4d4c0f617b704c52b12c710f42920e71923f269b8be786023d3`).
- AC-06 (scenario): fail. Spec: every web reader error kind, and a kind a later version adds, lists the source as failing with a one-line reason naming the kind. Observed: every httpx class (CloseError, CookieConflict, DecodingError, InvalidURL, LocalProtocolError, ProxyError, Stream* etc) and a new HTTPError subclass gave… (cut) Evidence: evidence/previous-1/checks/AC-06/consumer-output.txt (SHA-256 `fd3bd9f598bb800a91485d3a454950915d9b8ff13ce4d7a857f917b2a6269a51`); evidence/previous-1/checks/AC-06/driver.sh (SHA-256 `01d0eb0ec4cd5469e69e7bdc1941ef0d067936790da5fa94a810ce72c52e0da1`); evidence/previous-1/checks/AC-06/observed.txt (SHA-256 `c28e764c170e3f0d1aee7fdeca9f17a47d696a6121fab4551607eec1620e0f8d`); evidence/previous-1/checks/AC-06/run.log (SHA-256 `9d2699182711df8b170c56e9a447c07ff5751ded41e7cad5d59db0b3e61ded82`).
- AC-07 (scenario): pass. Evidence: evidence/previous-1/checks/AC-07/driver.sh (SHA-256 `7cb112f12191fb7e43fd05edd321080187b2a342de54d0ab0168470703bc4dd0`); evidence/previous-1/checks/AC-07/feed.json (SHA-256 `775155bce258bf076ea0b4886458265e97830d0104bc394cf734cc1c30ab2c06`); evidence/previous-1/checks/AC-07/feeds.yaml (SHA-256 `10e2873bae5dc026b19a8b4955d98b7593cc006f713ffea47df9d268b35d7a5e`); evidence/previous-1/checks/AC-07/observed.txt (SHA-256 `843f2aac2bd7b3c37e55d30aefb7cadd2fc208eb0474585461c6dafa8ec44650`); evidence/previous-1/checks/AC-07/refresh.exit (SHA-256 `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa`); evidence/previous-1/checks/AC-07/refresh.out (SHA-256 `d104c9ae3b630eeee6e1e2890b9cbb182299dc413df6cd51929613eddd4d19a7`); evidence/previous-1/checks/AC-07/run.log (SHA-256 `62e79745bbc6492f474046af238c380e12601abdc6c10c32cd8f4ded6bbff8ec`); evidence/previous-1/checks/AC-07/state/items.json (SHA-256 `fce4a01f265f3a2c5ec20ab5643c4a768c78055742345a16533a23f5eac1dbfb`).
- AC-08 (scenario): pass. Evidence: evidence/previous-1/checks/AC-08/consumer-output.txt (SHA-256 `ec5965ddf888f308b2f0ddd54717c3679bb64ca1ce5c4744a864dd63c4ab9af5`); evidence/previous-1/checks/AC-08/driver.sh (SHA-256 `d4c427aa358d7abacd0f08b41875287bdbe3862a8a93ecee06583478677e9d4a`); evidence/previous-1/checks/AC-08/observed.txt (SHA-256 `3c5658158b3b002a39420eca740a41f69a8294e631cdb6d03080aee0f5b460ff`); evidence/previous-1/checks/AC-08/run.log (SHA-256 `8813ee6118e7bd29ccb89ad05c9b31f4486ce23c80d25fed3804606a08acfdf1`).
- AC-09 (scenario): fail. Spec: any web reader error kind in a page read, including one a later version adds, counts as a failed lookup. Observed: all existing httpx kinds and a new HTTPError subclass left the refresh complete, the feed valid, the item with no picture and a kept no-picture result. A newly added httpx.Stream… (cut) Evidence: evidence/previous-1/checks/AC-09/consumer-output.txt (SHA-256 `a2f55ece4d623019dd82340e92a175f55e49df793b23e777f9710388ab975e4d`); evidence/previous-1/checks/AC-09/driver.sh (SHA-256 `a032f0f8fb466b64a06f05fc34e50a1d1a2043ea177d17da4461e8e155b640f2`); evidence/previous-1/checks/AC-09/observed.txt (SHA-256 `9e7eb355ac88dc2b1b61df4784dc6053669e67671f80ea3b3c7a05d872df5e22`); evidence/previous-1/checks/AC-09/run.log (SHA-256 `be2306720dce375aefdd4441802e8f02ddec79f2b174321fd42a45ff93595732`).
- AC-10 (scenario): pass. Evidence: evidence/previous-1/checks/AC-10/driver.sh (SHA-256 `b0c4ac1ce920f28d27c999c25c9f956ff9b82a6e29785a0a4c66c45f96f5409f`); evidence/previous-1/checks/AC-10/feed.json (SHA-256 `8485e35ab86555506125474936ccf7e396b41ac40eebbe54a843ef99e83b6fa3`); evidence/previous-1/checks/AC-10/feeds.yaml (SHA-256 `77e60bac2709ac76fd19410316c51f3421d7894f50710c66acf29f86970f8a9d`); evidence/previous-1/checks/AC-10/observed.txt (SHA-256 `835070a690bc12214ea24a25f2653acfcef869fe18a3d4749a8cf3632cc91067`); evidence/previous-1/checks/AC-10/refresh.exit (SHA-256 `9a271f2a916b0b6ee6cecb2426f0b3206ef074578be55d9bc94f6f3fe3ab86aa`); evidence/previous-1/checks/AC-10/refresh.out (SHA-256 `6621126e666d653e70c19e7c1acf74db22a0f8f1b8f285e3af006c19bae988a0`); evidence/previous-1/checks/AC-10/run.log (SHA-256 `7997e9c2ff14fd565dff75d0e2319a6a93b7f88fa3b410c2544d6e10815f9131`); evidence/previous-1/checks/AC-10/state/items.json (SHA-256 `fce4a01f265f3a2c5ec20ab5643c4a768c78055742345a16533a23f5eac1dbfb`).
- AC-12 (scenario): pass. Evidence: evidence/previous-1/checks/AC-12/consumer-output.txt (SHA-256 `4536578e8961f08be37afac866392295a35bb200cae706555cbff5060f200112`); evidence/previous-1/checks/AC-12/driver.sh (SHA-256 `f7e93baf271f0e1c6be3b2a28ad104f74cc2f9101f875c7391011da9fcc1d869`); evidence/previous-1/checks/AC-12/observed.txt (SHA-256 `812f0d91c788da28f515547375f55f0554986d21ea68399ae22ab6e4d34b2e55`); evidence/previous-1/checks/AC-12/run.log (SHA-256 `57b3bcb905176ba6c82f9c5791ca93d1e15b72fd5b5beb8298f47b644a55a793`).
- AC-13 (scenario): pass. Evidence: evidence/previous-1/checks/AC-13/consumer-output.txt (SHA-256 `e7a7eb0bfceba5d09d864cc134d44285f9b1e2393eba235aced2db3b1e93d075`); evidence/previous-1/checks/AC-13/driver.sh (SHA-256 `d44d4052c51e67fa4a2eb50e69fcd88668b7d671b9d59f05363afe9bdc0afb10`); evidence/previous-1/checks/AC-13/observed.txt (SHA-256 `97f4f8933d7964741484860d3ef2174c8751bfad1f6c157b819d081cf91cc409`); evidence/previous-1/checks/AC-13/run.log (SHA-256 `3c8af8a8a16ec392bfd118718e50564f0f136dda750e44d9976e24b2b856eaaf`).
- R1 (matrix rule): pass. Evidence: evidence/previous-1/checks/R1/tests.log (SHA-256 `ec4434efe8092395f0b2fe19ab61870bdcc9fe2019df7d82270c70e1754ba69b`).
- R2 (matrix rule): pass. Evidence: evidence/previous-1/checks/R2/tests.log (SHA-256 `3630a97b4f98677651b6bd0329d59d26745cb63c4e118bc942eb10b7c1855d63`).
- R3 (matrix rule): pass. Evidence: evidence/previous-1/checks/R3/tests.log (SHA-256 `bd7711a16cdef93cd0b75209d439045b827fb048d3bfbfaba1ffaee8404d1dd9`).
- Not proven: AC-11.

Failures recorded by the verifier:

- AC-06 (scenario): Spec: every web reader error kind, and a kind a later version adds, lists the source as failing with a one-line reason naming the kind. Observed: every httpx class (CloseError, CookieConflict, DecodingError, InvalidURL, LocalProtocolError, ProxyError, Stream* etc) and a new HTTPEr… (cut)
- AC-09 (scenario): Spec: any web reader error kind in a page read, including one a later version adds, counts as a failed lookup. Observed: all existing httpx kinds and a new HTTPError subclass left the refresh complete, the feed valid, the item with no picture and a kept no-picture result. A newly… (cut)
- AC-11 (scenario): not proven. It was not driven (the app could not be driven here: AC-11 needs the four hostile article pages of the SLICE-015 wall-clock test; the verifier may not read the builder's tests and a faithful stand-in could not be built from the spec text alone), and no test names it.

Other evidence files from this run:

- evidence/previous-1/__pycache__/lib.cpython-313.pyc (SHA-256 `6dc539e88a1545c00f4764079fc3c25c721e7999bd6a388db4008874754b1189`)
- evidence/previous-1/ac05_06.py (SHA-256 `9750527b2a1c6aed3eb1c2af765e34f96935c2034cfa82032dfc1b225885e4c9`)
- evidence/previous-1/ac08_13.py (SHA-256 `ae97d5e40e5392581b1e677965557f269da8eb14436a08f95771309212906f2f`)
- evidence/previous-1/ac09_12.py (SHA-256 `e5ee2e7691387ffb3f5dfea441e883c14128d6e334c2accb7de6fb7b11b40cf2`)
- evidence/previous-1/ac11.py (SHA-256 `e2d0a20d6207f2d5c6b1015f2fe384597c973c5d7b36a76f0013537d1e905396`)
- evidence/previous-1/common.sh (SHA-256 `d00e09515521497b5cb3c204517a06a4935b7169d27405e87b333757dc7e9e20`)
- evidence/previous-1/contract-check.log (SHA-256 `9781489e5c663bd7b4f0b2596a7c40507ac03eb6cc82e176959f5e932e2d7026`)
- evidence/previous-1/findings.md (SHA-256 `3a609a3b8dc0ee6b7e2f6d8d4e5ceab3c10b4f5af6622c4edf771e002a19ec98`)
- evidence/previous-1/lib.py (SHA-256 `2f9356d6d63f96b8c9251b50f46f1ea9e7580f1ddb2d39539452215558499b89`)
- evidence/previous-1/pycommon.sh (SHA-256 `5ae8c167290e2bb356bdd906ff411ddcf8269fdc016b23dcf0c88460986605d4`)
- evidence/previous-1/srv.py (SHA-256 `a9521533ed6e8fa244180dd5ae2d70131f4b189e0bba4c55ceb4d561c9297259`)
- evidence/previous-1/test-suite.log (SHA-256 `a6d1c9b1990f951d19316d98346dcecdd712e40015f4d75ca34f9155ee1b0410`)
- evidence/previous-1/tests-run.log (SHA-256 `a6d1c9b1990f951d19316d98346dcecdd712e40015f4d75ca34f9155ee1b0410`)

### Run 2 of 2: PASS

Review loop 1, at commit `cb547759212f4af7717b1b87c11a4121f82c190c`, recorded 2026-12-11T02:37:05+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/checks/AC-01/driver.sh (SHA-256 `36b85a9a04e069b7793aca22a49b3c4e0d5b3500ef54a30b675a4538498ab0d0`); evidence/checks/AC-01/observed.txt (SHA-256 `0a7a9de0e1b5c00b82067b1daf02d8577f031638aae3f7b0b04e5a04b549c357`); evidence/checks/AC-01/run.log (SHA-256 `df790d5f6a599b1aef57ae941a75e05c623ad99f166199f5460e4cc916ddb6fc`); evidence/checks/AC-01/transcript.txt (SHA-256 `a1519b7fcc8937e99553aac004330f92ad0b905b8fac51ceaaa755187aa80312`).
- AC-02 (scenario): pass. Evidence: evidence/checks/AC-02/driver.sh (SHA-256 `b97a93f7636e971fb30191d870dc49954aafc0d1f7f88c5a73beb522131c88c4`); evidence/checks/AC-02/observed.txt (SHA-256 `02f118b67db40eb1a6dbc5ccaad0e2bfd5e78599200aefd6761792db32ffbf51`); evidence/checks/AC-02/run.log (SHA-256 `2a51cf80c166ff643eb07131113951c2ba1c14b57cc6495a406f3879bb246744`); evidence/checks/AC-02/transcript.txt (SHA-256 `624d00c175f0ac259fdc7089cd7e5efbe8a167c2556bc3f73d7a352890c46e88`).
- AC-03 (scenario): pass. Evidence: evidence/checks/AC-03/driver.sh (SHA-256 `310ae559b32f70347749dcc9119384c6056fbb49707054108d3af29a6abbcee6`); evidence/checks/AC-03/observed.txt (SHA-256 `95b199eeafb04804b015ab6212305f1a026de703071b1a9e20a398d2a89be65d`); evidence/checks/AC-03/run.log (SHA-256 `71b3dfa885c85f865210ad512b1b799113620005bb09c02ee037f9b27d44b91b`); evidence/checks/AC-03/transcript.txt (SHA-256 `966363fb5d4a14de0d513d9c302c4849b17f8f43163ae7ad69d74227fcb52c76`).
- AC-04 (scenario): pass. Evidence: evidence/checks/AC-04/driver.sh (SHA-256 `21cb582e9475fda9cbb5537e84fa6877503939da27e4e93342b11dd2999462df`); evidence/checks/AC-04/observed.txt (SHA-256 `b374d446301bc474770cfadecf422fa1b08230bbd0215b947be931fc07364125`); evidence/checks/AC-04/run.log (SHA-256 `1866d16a4c7062563cd0d45b374b46a31fc57be2cb84b5e004ef2e70e67c8d8a`); evidence/checks/AC-04/transcript.txt (SHA-256 `af6339cb15e404b7a2906936c8ceb0c4cd44a17db3d9b6b39313f81ef2d86c6f`).
- AC-05 (scenario): pass. Evidence: evidence/checks/AC-05/driver.sh (SHA-256 `506ccd1b4e2ac245eddec7a974d3cdd448f2cdcb3b9f44d92f8ca69892f93eb9`); evidence/checks/AC-05/observed.txt (SHA-256 `7833a3c37afe8f873be8ff908e192e3779fcb05adfa1281dda83c123552fd2c2`); evidence/checks/AC-05/run.log (SHA-256 `6811423a3ff17a54d9aa0e124dc46fa3a55233cecf73fef40774d9274b0c478f`); evidence/checks/AC-05/transcript.txt (SHA-256 `fb5434646f9388efc2ca618c98da8ee8fb969c40ccc755b60b0a6faf6a176b23`).
- AC-06 (scenario): pass. Evidence: evidence/checks/AC-06/driver.sh (SHA-256 `e14873cb7ebb523b8baca685ab274b0c6156b4f79c9280749d422e3c24d62723`); evidence/checks/AC-06/observed.txt (SHA-256 `4670e230218115918342dc75b9dca5cdd2d2d6b5480e8c6d7adadb579d96f38d`); evidence/checks/AC-06/run.log (SHA-256 `bfb978469c3830eca701acde655ed473bbef412527b8e9bf07d9ffe15862562b`); evidence/checks/AC-06/transcript.txt (SHA-256 `ddcb3d44effb9def22d5b885917b45456010be63d915bd00c407ad9668b3bfb1`).
- AC-07 (scenario): pass. Evidence: evidence/checks/AC-07/driver.sh (SHA-256 `5fc0e94abce894a7fffd9371e32ad376c52f3ca783800d6fc75a74ce42d35acc`); evidence/checks/AC-07/exit.txt (SHA-256 `19eaf43821a7660ec323a87c8457bf74823beb296c39f5e01aa8a683aa50f061`); evidence/checks/AC-07/failing.txt (SHA-256 `96432bb7900acbef17502b43a6f116911482892e6df81d32fb2f208d123f6019`); evidence/checks/AC-07/feed.json (SHA-256 `42b08d8b5d1fba44090a3552e57fe8fbb4b2e065dc96eaae925e23e87f99ede3`); evidence/checks/AC-07/feeds.yaml (SHA-256 `3930abe6593961e121ee98f79f328031c68f267ec54c08d03525112853cf055b`); evidence/checks/AC-07/observed.txt (SHA-256 `0417b30e2d117565f7e1351c3c9a1be783daf872acd34bb76340009d8ebd5bd8`); evidence/checks/AC-07/run.log (SHA-256 `881837dbd6dccf94facda38d145a6615d16d487162e18593c1cbebf0e8529ffd`); evidence/checks/AC-07/server.log (SHA-256 `b28231abbf462427e3b8d60a61575e1c291a6d82f7f58b20cb3816e3426c2cc3`); evidence/checks/AC-07/site/feed.xml (SHA-256 `306596d5587559d3cb45bcb428c8875ae4de961f349199c4e396380cf0f11364`); evidence/checks/AC-07/state/items.json (SHA-256 `5fd141c51b15221c44930c69f191527ab63af41064861701b84e26d84c26604c`); evidence/checks/AC-07/stdout.txt (SHA-256 `93152c4b11aa054e30acaa76ba77d2ce2bf98d6a19307419dd6222cb16cf0184`).
- AC-08 (scenario): pass. Evidence: evidence/checks/AC-08/driver.sh (SHA-256 `2ee85659528c146a1aa53aeb19d07e97be767b636517b2d0602d091050547ace`); evidence/checks/AC-08/observed.txt (SHA-256 `65db465fc3af414a0ae2d0f27997ccbd402e17c4c87ab64e681ec3277e7d9942`); evidence/checks/AC-08/run.log (SHA-256 `669fab2a01edd458655353e44cf922bd2503db5365527c01f36dd8e45dbba6de`); evidence/checks/AC-08/transcript.txt (SHA-256 `bf452fc4ca5fd9c8b27af67ca775e4c5f8c301683c68cce201937dd6f429771d`).
- AC-09 (scenario): pass. Evidence: evidence/checks/AC-09/driver.sh (SHA-256 `198bc08bde3c334a99b761d4037d9f5d3a8c7e5c4018bfe72876143f498a2d3e`); evidence/checks/AC-09/observed.txt (SHA-256 `31fcb19e2a805abfa99225e17092357ec1e0b3c5e03ae47da4cab6ba0579432e`); evidence/checks/AC-09/run.log (SHA-256 `3a64631a204b60b8a573ad4be9e56f5bcfc35e24198c261418d1aa8148a7fcd8`); evidence/checks/AC-09/transcript.txt (SHA-256 `4c8c97295d8af1b6e8e06a37c211fbb16fcf795a1d070659999a30865cc7d1ce`).
- AC-10 (scenario): pass. Evidence: evidence/checks/AC-10/driver.sh (SHA-256 `7ce578530bc8d9aa95e750c2f78c7cd836db961b5ed4ee18a95c872caa7a5d58`); evidence/checks/AC-10/observed.txt (SHA-256 `41465acd3d3d04bf1479775e54387bea4aacdf1d4b9050f065894dd546553111`); evidence/checks/AC-10/run.log (SHA-256 `613d3c7114df978f971922b31305864f4522010af36b866981f80cbeee4d06ff`); evidence/checks/AC-10/transcript.txt (SHA-256 `c896ad0e1ce4a8209c6a54cea6ea9036de0aad3ed8e117bbea82b5b2775f8e41`).
- AC-11 (scenario): pass. Evidence: evidence/checks/AC-11/01-python.log (SHA-256 `d34f045bad13bdc05ada9af95aef3056c6bb1dc45da4883ffc61b465abb91f47`); evidence/checks/AC-11/driver.sh (SHA-256 `11c373e283e5ee8ef0d13ebee3405ab4a83e432aa3a3f380808be90da7b21f96`); evidence/checks/AC-11/exit-codes.json (SHA-256 `4a93a8f4b47b32b6218dc0deabc1cdfda9cb36c35b7c642442bbfb6708cf6099`); evidence/checks/AC-11/observed.txt (SHA-256 `99d2f4647a22f6ddcdacffaabc95159547ea2dda4167b53075bcf1d6e7aa4efe`); evidence/checks/AC-11/run.log (SHA-256 `37f3c0a3f8fe7f92e9c178fb6670b1ed1bbceb29d4b5994b5bf077df943f1e4f`).
- AC-12 (scenario): pass. Evidence: evidence/checks/AC-12/01-python.log (SHA-256 `272d467204bd07830a54af130d51129589de4a4a73c8ab64fcdc4c889cf96b14`); evidence/checks/AC-12/driver.sh (SHA-256 `51816bfc36d781e99d8bb20ab238c608c2ad82493dea828da59b138155857cb6`); evidence/checks/AC-12/exit-codes.json (SHA-256 `dfebf1376303615fd5ae50bee3d793e3bdc55ef785a80e1af96a02dc80465d11`); evidence/checks/AC-12/observed.txt (SHA-256 `9950513d83f000f0eb1352b72ca0711f9d125111fb89b1473bf4051c0a6599eb`); evidence/checks/AC-12/run.log (SHA-256 `bbe92c9431b7994aaee0e0d8d5c52d146bf17270ed139c72dc7fcf38f51c68b3`).
- AC-13 (scenario): pass. Evidence: evidence/checks/AC-13/driver.sh (SHA-256 `ff957c4484c59ee84eb2a92360b6df74be7120f5dc721915a8ba6d09ccc60f3a`); evidence/checks/AC-13/observed.txt (SHA-256 `8d74993a647407e4170b436688afd379772d68c7e8e79cbdc5d26eed46a1bb60`); evidence/checks/AC-13/run.log (SHA-256 `2feaa6d7052620e5d3160d9734960866cb51d3aff6229b1c8436692a8b4c0366`); evidence/checks/AC-13/transcript.txt (SHA-256 `dac8407577ff1b3a23c3372a9f72e2aef4cbb317e9ecfa5573f63fc797536429`).
- R1 (matrix rule): pass. Evidence: evidence/checks/R1/tests.log (SHA-256 `3388712b38e6e17586fd7b94fd0e27f20e95371917ab726495a5f603087954a2`).
- R2 (matrix rule): pass. Evidence: evidence/checks/R2/tests.log (SHA-256 `1437f2920b4b6aca4f1d079e381f4b82e5dd7db35e515c2f12d2a7ac1208f1af`).
- R3 (matrix rule): pass. Evidence: evidence/checks/R3/tests.log (SHA-256 `c8053bcae87636e461c66b7072f8eb07d8687c1cc6a0cf8f4284836642761587`).

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `f2c1441aceb765ab41d4c799229c21690d6ffbff71ec0c81b3ff8f8f6cda94ab`)
- evidence/scen.py (SHA-256 `f9c74cf22b3e9c506abec3fa835713ce7f2762c05ec719d3f65ee7f5d2b16586`)
- evidence/test-suite.log (SHA-256 `27410f3dda1e4581e89d54e1ab7d56eb84e62197a5c9d18d97ee72aa4eb9b000`)
- evidence/tests-run.log (SHA-256 `27410f3dda1e4581e89d54e1ab7d56eb84e62197a5c9d18d97ee72aa4eb9b000`)

## Review

### Round 2: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `cb547759212f4af7717b1b87c11a4121f82c190c`; decided 2026-12-11T02:38:13+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, nit: **The 'httpx.HTTPError' branch in '_read' is now a second copy of the new branch** '_read' now ends with two 'except' branches that raise the same 'FetchError(f"The source could not be fetched ({type(error).__name__})")': one for 'httpx.HTTPError', one for any other error '_from_httpx' accepts. 'httpx.HTTPError' and every subclass already satisfy '_from_httpx' (its MRO contains an httpx class), so the earlier branch adds nothing once TimeoutException and ConnectError have been handled before it. Dropping the 'httpx.HTTPError' branch (keeping the 'except Exception' one) would leave a single place that words this reason. Behavior is identical either way. File: engine/src/feed_engine/fetch.py:135.
- architecture, note, nit: **Test-only constants and helper reachable twice from the CLI test** 'test_slice035_cli.py' (line 40) and 'slice035_scaffolding.refresh_sources' (line 82) and 'test_slice035_scenarios.py' (lines 164 and 223) each build the same good-blog feed with 'rss("Good Blog", [{**one_post(GOOD_POST), "title": GOOD_TITLE}])'. A single 'good_blog_feed(rss)' helper in 'slice035_scaffolding.py' would remove the four copies (CLAUDE.md, 'Reuse before you copy'). Small and test-only, so not a blocker. File: engine/tests/slice035_scaffolding.py:82.
- product, note, nit: **Page-read failure wording changed from 'page' to 'source'** The fetch_page wrapper used to raise 'The page could not be fetched (&lt;kind>)'. Page reads now raise the shared 'The source could not be fetched (&lt;kind>)' reason from _read. The reason is not shown to the reader (a failed lookup is kept as no picture) and no test pinned the old text, so nothing breaks. It is a small unspecified change in an internal message, worth knowing if anything later logs it. File: engine/src/feed_engine/fetch.py:233.

Security scan: nothing flagged.

## Build

Revision 1 was the last build. Tests seen failing before their code was written: 14.

Overrides the builder recorded, each with its reason:

- T13, test-amended: engine/tests/slice035_scaffolding.py, engine/tests/test_slice035_scenarios.py: The committed T01/T10 test scaffolding built its config with dataclasses.replace on feed_engine.config.Config, which is a frozen pydantic model, so every refresh_sources test, AC-08 and AC-10 failed with 'replace() should be called on dataclass instances' before reaching the behavior; changed to Config.model_copy(update=...) in slice035_scaffolding.py and test_slice035_scenarios.py, no assertion changed
- T14, test-passed-first-run: SLICE-034 T-wall-clock already makes the measured time independent of the given-up read
- T15, test-passed-first-run: SLICE-034 R1 already shows no failing source

## Commits

- Approved by review: `cb547759212f4af7717b1b87c11a4121f82c190c`
- This record was added on top of: `cb547759212f4af7717b1b87c11a4121f82c190c`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.

## For MACH

Facts for release qualification, read by MACH from the main branch. Do not edit: a record changed after it landed no longer counts.

<!-- mach:change-record version=2 -->
```json
{
 "blockers": [],
 "blockers_recorded": 0,
 "commits": {
  "approved": "cb547759212f4af7717b1b87c11a4121f82c190c",
  "base": "cb547759212f4af7717b1b87c11a4121f82c190c",
  "revalidated": null
 },
 "contracts": [],
 "depends_on": [],
 "epic_id": null,
 "issue": null,
 "review": {
  "blockers": 0,
  "exceptions": [],
  "head": "cb547759212f4af7717b1b87c11a4121f82c190c",
  "human_approval": null,
  "human_approval_required": false,
  "outcome": "APPROVED",
  "risk": "Medium",
  "round": 2
 },
 "revision": null,
 "slice_id": "SLICE-035",
 "spec": {
  "path": "specs/slices/SLICE-035-a-broken-source-link-cannot-stop-the-refresh.md",
  "sha256": "13f58a1de03cf910483d2091b89cea18caeb2cf41d268d47c7dd6c855de76dcd"
 },
 "ticket_id": "LOCAL-027",
 "verification": {
  "checks": {
   "AC-01": {
    "evidence": [
     "checks/AC-01/driver.sh",
     "checks/AC-01/observed.txt",
     "checks/AC-01/run.log",
     "checks/AC-01/transcript.txt"
    ],
    "note": "Drove run_refresh with HttpFetcher on MockTransport (engine imported from the cell checkout). broken-blog 'https://999.1.1.1/feed.xml' listed failing with exactly 'The source could not be fetched (InvalidURL)'; good-blog item present; no request sent for the broken link. See checks/AC-01/transcript…",
    "result": "pass"
   },
   "AC-02": {
    "evidence": [
     "checks/AC-02/driver.sh",
     "checks/AC-02/observed.txt",
     "checks/AC-02/run.log",
     "checks/AC-02/transcript.txt"
    ],
    "note": "Port 'abc' link: failing with exact 'The source could not be fetched (InvalidURL)', good item in feed, no request sent. checks/AC-02/transcript.txt.",
    "result": "pass"
   },
   "AC-03": {
    "evidence": [
     "checks/AC-03/driver.sh",
     "checks/AC-03/observed.txt",
     "checks/AC-03/run.log",
     "checks/AC-03/transcript.txt"
    ],
    "note": "Emoji host link: failing with exact 'The source could not be fetched (InvalidURL)', good item in feed, no request sent. checks/AC-03/transcript.txt.",
    "result": "pass"
   },
   "AC-04": {
    "evidence": [
     "checks/AC-04/driver.sh",
     "checks/AC-04/observed.txt",
     "checks/AC-04/run.log",
     "checks/AC-04/transcript.txt"
    ],
    "note": "5,000-digit port: failing with exact InvalidURL reason, one line of 44 chars with none of the digits, good item in feed. checks/AC-04/transcript.txt.",
    "result": "pass"
   },
   "AC-05": {
    "evidence": [
     "checks/AC-05/driver.sh",
     "checks/AC-05/observed.txt",
     "checks/AC-05/run.log",
     "checks/AC-05/transcript.txt"
    ],
    "note": "StreamConsumed raised both at the transport and part-way through reading the body: exact 'The source could not be fetched (StreamConsumed)', good item in feed. checks/AC-05/transcript.txt.",
    "result": "pass"
   },
   "AC-06": {
    "evidence": [
     "checks/AC-06/driver.sh",
     "checks/AC-06/observed.txt",
     "checks/AC-06/run.log",
     "checks/AC-06/transcript.txt"
    ],
    "note": "Looped over 31 error kinds: every httpx kind the reader does not already report as a failed fetch (StreamConsumed, StreamClosed, ResponseNotRead, RequestNotRead, CookieConflict, DecodingError, TooManyRedirects, InvalidURL, UnsupportedProtocol, Local/RemoteProtocolError, ProxyError, Write/Read/Close…",
    "result": "pass"
   },
   "AC-07": {
    "evidence": [
     "checks/AC-07/driver.sh",
     "checks/AC-07/exit.txt",
     "checks/AC-07/failing.txt",
     "checks/AC-07/feed.json",
     "checks/AC-07/feeds.yaml",
     "checks/AC-07/observed.txt",
     "checks/AC-07/run.log",
     "checks/AC-07/server.log",
     "checks/AC-07/site/feed.xml",
     "checks/AC-07/state/items.json",
     "checks/AC-07/stdout.txt"
    ],
    "note": "Ran 'python -m feed_engine refresh' live (no --sample-feeds) with a source list of the four broken links plus good-blog served from a local stand-in on 127.0.0.1. Exit 0; feed.json holds 'Good item one'; sources_failing is exactly b1..b4 each 'The source could not be fetched (InvalidURL)'. checks/A…",
    "result": "pass"
   },
   "AC-08": {
    "evidence": [
     "checks/AC-08/driver.sh",
     "checks/AC-08/observed.txt",
     "checks/AC-08/run.log",
     "checks/AC-08/transcript.txt"
    ],
    "note": "RedditReader with every read raising StreamConsumed: listed failing with exact 'Reddit refused or could not be reached: The source could not be fetched (StreamConsumed)'; good item in feed. checks/AC-08/transcript.txt.",
    "result": "pass"
   },
   "AC-09": {
    "evidence": [
     "checks/AC-09/driver.sh",
     "checks/AC-09/observed.txt",
     "checks/AC-09/run.log",
     "checks/AC-09/transcript.txt"
    ],
    "note": "Pictures lookups on, page read raising each of 31 kinds including the outside subclasses FutureStreamError, FutureInvalidURL and FutureHTTPError: refresh completes, item shown with no image, kept state.previews entry exists with image None, no failing source. checks/AC-09/transcript.txt.",
    "result": "pass"
   },
   "AC-10": {
    "evidence": [
     "checks/AC-10/driver.sh",
     "checks/AC-10/observed.txt",
     "checks/AC-10/run.log",
     "checks/AC-10/transcript.txt"
    ],
    "note": "InvalidURL, HTTP 404 ('The source answered with HTTP status 404'), connect error ('Could not connect to the source') and good-blog item all in one refresh, exact reasons. checks/AC-10/transcript.txt.",
    "result": "pass"
   },
   "AC-11": {
    "evidence": [
     "checks/AC-11/01-python.log",
     "checks/AC-11/driver.sh",
     "checks/AC-11/exit-codes.json",
     "checks/AC-11/observed.txt",
     "checks/AC-11/run.log"
    ],
    "note": "Audited the builder test &lt;redacted> (4 hostile pages; given-up read runs on via hurry; asserts measured time unchanged after, under 60s, equal to the run where the given-up read stops at once, item has no image, kept result None, valid feed) against the spec: every Then line is asserted. Ran it: 4…",
    "result": "pass"
   },
   "AC-12": {
    "evidence": [
     "checks/AC-12/01-python.log",
     "checks/AC-12/driver.sh",
     "checks/AC-12/exit-codes.json",
     "checks/AC-12/observed.txt",
     "checks/AC-12/run.log"
    ],
    "note": "SLICE-034 matrix test test_decision_matrix_r1_to_r4 (R1-1..R1-4 kept result cases assert shown kept image, no requests, sources_failing == [], state unchanged) run: 8 passed. checks/AC-12/01-python.log.",
    "result": "pass"
   },
   "AC-13": {
    "evidence": [
     "checks/AC-13/driver.sh",
     "checks/AC-13/observed.txt",
     "checks/AC-13/run.log",
     "checks/AC-13/transcript.txt"
    ],
    "note": "HttpFetcher.fetch of source with link https://999.1.1.1/feed.xml raises FetchError with exactly 'The source could not be fetched (InvalidURL)' (not httpx.InvalidURL); transport handler never called. checks/AC-13/transcript.txt.",
    "result": "pass"
   },
   "R1": {
    "evidence": [
     "checks/R1/tests.log"
    ],
    "note": "test_slice035_decision_matrix.py R1-1 (invalid link, read breaks) and R1-2 (invalid link, no break) assert exact 'The source could not be fetched (InvalidURL)', one line, <=300, own item not shown, good item shown, valid feed. Run: 4 passed.",
    "result": "pass"
   },
   "R2": {
    "evidence": [
     "checks/R2/tests.log"
    ],
    "note": "R2-1 (requestable link, read breaks with StreamConsumed) asserts exact 'The source could not be fetched (StreamConsumed)', own item absent, good item present, valid feed. Passes.",
    "result": "pass"
   },
   "R3": {
    "evidence": [
     "checks/R3/tests.log"
    ],
    "note": "R3-1 (requestable link, no break) asserts own item shown, no failing sources, good item present, valid feed. Passes.",
    "result": "pass"
   }
  },
  "checks_recorded": 16,
  "evidence_files": [
   {
    "file": "checks/AC-01/driver.sh",
    "sha256": "36b85a9a04e069b7793aca22a49b3c4e0d5b3500ef54a30b675a4538498ab0d0"
   },
   {
    "file": "checks/AC-01/observed.txt",
    "sha256": "0a7a9de0e1b5c00b82067b1daf02d8577f031638aae3f7b0b04e5a04b549c357"
   },
   {
    "file": "checks/AC-01/run.log",
    "sha256": "df790d5f6a599b1aef57ae941a75e05c623ad99f166199f5460e4cc916ddb6fc"
   },
   {
    "file": "checks/AC-01/transcript.txt",
    "sha256": "a1519b7fcc8937e99553aac004330f92ad0b905b8fac51ceaaa755187aa80312"
   },
   {
    "file": "checks/AC-02/driver.sh",
    "sha256": "b97a93f7636e971fb30191d870dc49954aafc0d1f7f88c5a73beb522131c88c4"
   },
   {
    "file": "checks/AC-02/observed.txt",
    "sha256": "02f118b67db40eb1a6dbc5ccaad0e2bfd5e78599200aefd6761792db32ffbf51"
   },
   {
    "file": "checks/AC-02/run.log",
    "sha256": "2a51cf80c166ff643eb07131113951c2ba1c14b57cc6495a406f3879bb246744"
   },
   {
    "file": "checks/AC-02/transcript.txt",
    "sha256": "624d00c175f0ac259fdc7089cd7e5efbe8a167c2556bc3f73d7a352890c46e88"
   },
   {
    "file": "checks/AC-03/driver.sh",
    "sha256": "310ae559b32f70347749dcc9119384c6056fbb49707054108d3af29a6abbcee6"
   },
   {
    "file": "checks/AC-03/observed.txt",
    "sha256": "95b199eeafb04804b015ab6212305f1a026de703071b1a9e20a398d2a89be65d"
   },
   {
    "file": "checks/AC-03/run.log",
    "sha256": "71b3dfa885c85f865210ad512b1b799113620005bb09c02ee037f9b27d44b91b"
   },
   {
    "file": "checks/AC-03/transcript.txt",
    "sha256": "966363fb5d4a14de0d513d9c302c4849b17f8f43163ae7ad69d74227fcb52c76"
   },
   {
    "file": "checks/AC-04/driver.sh",
    "sha256": "21cb582e9475fda9cbb5537e84fa6877503939da27e4e93342b11dd2999462df"
   },
   {
    "file": "checks/AC-04/observed.txt",
    "sha256": "b374d446301bc474770cfadecf422fa1b08230bbd0215b947be931fc07364125"
   },
   {
    "file": "checks/AC-04/run.log",
    "sha256": "1866d16a4c7062563cd0d45b374b46a31fc57be2cb84b5e004ef2e70e67c8d8a"
   },
   {
    "file": "checks/AC-04/transcript.txt",
    "sha256": "af6339cb15e404b7a2906936c8ceb0c4cd44a17db3d9b6b39313f81ef2d86c6f"
   },
   {
    "file": "checks/AC-05/driver.sh",
    "sha256": "506ccd1b4e2ac245eddec7a974d3cdd448f2cdcb3b9f44d92f8ca69892f93eb9"
   },
   {
    "file": "checks/AC-05/observed.txt",
    "sha256": "7833a3c37afe8f873be8ff908e192e3779fcb05adfa1281dda83c123552fd2c2"
   },
   {
    "file": "checks/AC-05/run.log",
    "sha256": "6811423a3ff17a54d9aa0e124dc46fa3a55233cecf73fef40774d9274b0c478f"
   },
   {
    "file": "checks/AC-05/transcript.txt",
    "sha256": "fb5434646f9388efc2ca618c98da8ee8fb969c40ccc755b60b0a6faf6a176b23"
   },
   {
    "file": "checks/AC-06/driver.sh",
    "sha256": "e14873cb7ebb523b8baca685ab274b0c6156b4f79c9280749d422e3c24d62723"
   },
   {
    "file": "checks/AC-06/observed.txt",
    "sha256": "4670e230218115918342dc75b9dca5cdd2d2d6b5480e8c6d7adadb579d96f38d"
   },
   {
    "file": "checks/AC-06/run.log",
    "sha256": "bfb978469c3830eca701acde655ed473bbef412527b8e9bf07d9ffe15862562b"
   },
   {
    "file": "checks/AC-06/transcript.txt",
    "sha256": "ddcb3d44effb9def22d5b885917b45456010be63d915bd00c407ad9668b3bfb1"
   },
   {
    "file": "checks/AC-07/driver.sh",
    "sha256": "5fc0e94abce894a7fffd9371e32ad376c52f3ca783800d6fc75a74ce42d35acc"
   },
   {
    "file": "checks/AC-07/exit.txt",
    "sha256": "19eaf43821a7660ec323a87c8457bf74823beb296c39f5e01aa8a683aa50f061"
   },
   {
    "file": "checks/AC-07/failing.txt",
    "sha256": "96432bb7900acbef17502b43a6f116911482892e6df81d32fb2f208d123f6019"
   },
   {
    "file": "checks/AC-07/feed.json",
    "sha256": "42b08d8b5d1fba44090a3552e57fe8fbb4b2e065dc96eaae925e23e87f99ede3"
   },
   {
    "file": "checks/AC-07/feeds.yaml",
    "sha256": "3930abe6593961e121ee98f79f328031c68f267ec54c08d03525112853cf055b"
   },
   {
    "file": "checks/AC-07/observed.txt",
    "sha256": "0417b30e2d117565f7e1351c3c9a1be783daf872acd34bb76340009d8ebd5bd8"
   },
   {
    "file": "checks/AC-07/run.log",
    "sha256": "881837dbd6dccf94facda38d145a6615d16d487162e18593c1cbebf0e8529ffd"
   },
   {
    "file": "checks/AC-07/server.log",
    "sha256": "b28231abbf462427e3b8d60a61575e1c291a6d82f7f58b20cb3816e3426c2cc3"
   },
   {
    "file": "checks/AC-07/site/feed.xml",
    "sha256": "306596d5587559d3cb45bcb428c8875ae4de961f349199c4e396380cf0f11364"
   },
   {
    "file": "checks/AC-07/state/items.json",
    "sha256": "5fd141c51b15221c44930c69f191527ab63af41064861701b84e26d84c26604c"
   },
   {
    "file": "checks/AC-07/stdout.txt",
    "sha256": "93152c4b11aa054e30acaa76ba77d2ce2bf98d6a19307419dd6222cb16cf0184"
   },
   {
    "file": "checks/AC-08/driver.sh",
    "sha256": "2ee85659528c146a1aa53aeb19d07e97be767b636517b2d0602d091050547ace"
   },
   {
    "file": "checks/AC-08/observed.txt",
    "sha256": "65db465fc3af414a0ae2d0f27997ccbd402e17c4c87ab64e681ec3277e7d9942"
   },
   {
    "file": "checks/AC-08/run.log",
    "sha256": "669fab2a01edd458655353e44cf922bd2503db5365527c01f36dd8e45dbba6de"
   },
   {
    "file": "checks/AC-08/transcript.txt",
    "sha256": "bf452fc4ca5fd9c8b27af67ca775e4c5f8c301683c68cce201937dd6f429771d"
   },
   {
    "file": "checks/AC-09/driver.sh",
    "sha256": "198bc08bde3c334a99b761d4037d9f5d3a8c7e5c4018bfe72876143f498a2d3e"
   },
   {
    "file": "checks/AC-09/observed.txt",
    "sha256": "31fcb19e2a805abfa99225e17092357ec1e0b3c5e03ae47da4cab6ba0579432e"
   },
   {
    "file": "checks/AC-09/run.log",
    "sha256": "3a64631a204b60b8a573ad4be9e56f5bcfc35e24198c261418d1aa8148a7fcd8"
   },
   {
    "file": "checks/AC-09/transcript.txt",
    "sha256": "4c8c97295d8af1b6e8e06a37c211fbb16fcf795a1d070659999a30865cc7d1ce"
   },
   {
    "file": "checks/AC-10/driver.sh",
    "sha256": "7ce578530bc8d9aa95e750c2f78c7cd836db961b5ed4ee18a95c872caa7a5d58"
   },
   {
    "file": "checks/AC-10/observed.txt",
    "sha256": "41465acd3d3d04bf1479775e54387bea4aacdf1d4b9050f065894dd546553111"
   },
   {
    "file": "checks/AC-10/run.log",
    "sha256": "613d3c7114df978f971922b31305864f4522010af36b866981f80cbeee4d06ff"
   },
   {
    "file": "checks/AC-10/transcript.txt",
    "sha256": "c896ad0e1ce4a8209c6a54cea6ea9036de0aad3ed8e117bbea82b5b2775f8e41"
   },
   {
    "file": "checks/AC-11/01-python.log",
    "sha256": "d34f045bad13bdc05ada9af95aef3056c6bb1dc45da4883ffc61b465abb91f47"
   },
   {
    "file": "checks/AC-11/driver.sh",
    "sha256": "11c373e283e5ee8ef0d13ebee3405ab4a83e432aa3a3f380808be90da7b21f96"
   },
   {
    "file": "checks/AC-11/exit-codes.json",
    "sha256": "4a93a8f4b47b32b6218dc0deabc1cdfda9cb36c35b7c642442bbfb6708cf6099"
   },
   {
    "file": "checks/AC-11/observed.txt",
    "sha256": "99d2f4647a22f6ddcdacffaabc95159547ea2dda4167b53075bcf1d6e7aa4efe"
   },
   {
    "file": "checks/AC-11/run.log",
    "sha256": "37f3c0a3f8fe7f92e9c178fb6670b1ed1bbceb29d4b5994b5bf077df943f1e4f"
   },
   {
    "file": "checks/AC-12/01-python.log",
    "sha256": "272d467204bd07830a54af130d51129589de4a4a73c8ab64fcdc4c889cf96b14"
   },
   {
    "file": "checks/AC-12/driver.sh",
    "sha256": "51816bfc36d781e99d8bb20ab238c608c2ad82493dea828da59b138155857cb6"
   },
   {
    "file": "checks/AC-12/exit-codes.json",
    "sha256": "dfebf1376303615fd5ae50bee3d793e3bdc55ef785a80e1af96a02dc80465d11"
   },
   {
    "file": "checks/AC-12/observed.txt",
    "sha256": "9950513d83f000f0eb1352b72ca0711f9d125111fb89b1473bf4051c0a6599eb"
   },
   {
    "file": "checks/AC-12/run.log",
    "sha256": "bbe92c9431b7994aaee0e0d8d5c52d146bf17270ed139c72dc7fcf38f51c68b3"
   },
   {
    "file": "checks/AC-13/driver.sh",
    "sha256": "ff957c4484c59ee84eb2a92360b6df74be7120f5dc721915a8ba6d09ccc60f3a"
   },
   {
    "file": "checks/AC-13/observed.txt",
    "sha256": "8d74993a647407e4170b436688afd379772d68c7e8e79cbdc5d26eed46a1bb60"
   },
   {
    "file": "checks/AC-13/run.log",
    "sha256": "2feaa6d7052620e5d3160d9734960866cb51d3aff6229b1c8436692a8b4c0366"
   },
   {
    "file": "checks/AC-13/transcript.txt",
    "sha256": "dac8407577ff1b3a23c3372a9f72e2aef4cbb317e9ecfa5573f63fc797536429"
   },
   {
    "file": "checks/R1/tests.log",
    "sha256": "3388712b38e6e17586fd7b94fd0e27f20e95371917ab726495a5f603087954a2"
   },
   {
    "file": "checks/R2/tests.log",
    "sha256": "1437f2920b4b6aca4f1d079e381f4b82e5dd7db35e515c2f12d2a7ac1208f1af"
   },
   {
    "file": "checks/R3/tests.log",
    "sha256": "c8053bcae87636e461c66b7072f8eb07d8687c1cc6a0cf8f4284836642761587"
   },
   {
    "file": "contract-check.log",
    "sha256": "f2c1441aceb765ab41d4c799229c21690d6ffbff71ec0c81b3ff8f8f6cda94ab"
   },
   {
    "file": "scen.py",
    "sha256": "f9c74cf22b3e9c506abec3fa835713ce7f2762c05ec719d3f65ee7f5d2b16586"
   },
   {
    "file": "test-suite.log",
    "sha256": "27410f3dda1e4581e89d54e1ab7d56eb84e62197a5c9d18d97ee72aa4eb9b000"
   },
   {
    "file": "tests-run.log",
    "sha256": "27410f3dda1e4581e89d54e1ab7d56eb84e62197a5c9d18d97ee72aa4eb9b000"
   }
  ],
  "head": "cb547759212f4af7717b1b87c11a4121f82c190c",
  "status": "PASS"
 },
 "version": 2
}
```
