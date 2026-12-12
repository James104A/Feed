# Change record: LOCAL-028

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. Each evidence file is named here with its SHA-256. The files themselves are kept after cleanup, in the project's local archive (`.factory/archive/`), only when the project keeps archives or a person decided something on this ticket; a file that was kept can be checked against its hash here.

## Ticket

- Ticket: LOCAL-028
- Title: Feeds are asked for as a feed reader
- Slice: SLICE-036
- Spec: specs/slices/SLICE-036-feeds-are-asked-for-as-a-feed-reader.md
- Risk tier: Medium
- App type: library

## Why

> # Intent: Feeds are asked for as a feed reader
>
> - **Ticket:** LOCAL-028 (local)
> - **Slice:** SLICE-036 at specs/slices/SLICE-036-feeds-are-asked-for-as-a-feed-reader.md
> - **Mode:** Headless
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** On the first live refresh on GitHub's servers, all three free newsletters on substack.com addresses failed while four newsletters on their own domains, read from the same servers, succeeded; the refresh asks for every feed with a bare identity and without saying it wants a feed, which hosts that turn away unknown visitors refuse.
> - **Who it is for:** Reader
> - **Success looks like:** The next live refresh on GitHub's servers lists none of stealing-signals, clouded-judgement and fintech-business-weekly as failing; any source still refused stays listed with a one-line reason and the refresh completes (FR-04, FR-05, FR-07).
>
> ## Goal ancestry
>
> - **Goal:** Not stated.
> - **Epic:** Not stated.
> - **Ticket:** LOCAL-028: Fix: Substack feeds on *.substack.com fail on the GitHub Actions refresh
> - **Slice:** SLICE-036: Every feed is asked for the way feed readers ask for one, so hosts that turn away unknown visitors serve it, and a source still refused is listed as failing while the refresh completes.
>
> ## Constraints
>
> - Polite fetching: the identity still names Feed and links to the project, and each feed is asked for at most once per refresh (docs/prd.md NFR-7; INV-01, INV-03).
> - One identity and one set of feed formats for every source, with no per-source setting, so no new reader setting needs a limit (INV-02).
> - Automated checks never use the network and never contact Reddit (ADR-0004, SLICE-012/INV-01).
> - The Reddit public feed read is part of this change so that LOCAL-029 reuses it (FR-02).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** It changes how the refresh asks sources for their feeds, ordinary product behaviour, and touches no sign-in, money, stored data or published contract.
>
> ## Deferred work
>
> - Reddit read by its public feed as the normal path, with a cap on Reddit's share of the feed (SLICE-037, ticket LOCAL-029)
> - Request settings for a single source in the source list (SLICE-038)
> - Another route to a feed whose host refuses the refresh's servers whatever the request says, or dropping the source (SLICE-039)

## Effects on shipped behaviour

Shipped rules read at commit `802fd618c8fd00d41eb2b785f7028657182c4f84`.

- SLICE-001/FR-04: kept, proven again by AC-02. Note: "A source its host refuses is still left out and listed with a one-line reason."
- SLICE-001/FR-07: kept, proven again by AC-10. Note: "The feed file still records which sources failed."
- SLICE-001/R1: kept, proven again by AC-04. Note: "A source that gives no readable feed is still listed as failing and the other sources still appear."
- SLICE-012/FR-03: kept, proven again by AC-05. Note: "With no Reddit keys, each subreddit's public top-of-day feed is still read."
- SLICE-012/FR-04: kept, proven again by AC-06. Note: "A subreddit Reddit refuses is still listed as failing and the refresh continues."
- SLICE-012/R3: kept, proven again by AC-06. Note: "The rest of the feed still appears when Reddit cannot be read."
- SLICE-014/FR-04: kept, proven again by AC-08. Note: "The weekly link check still reports which links work and which fail."
- SLICE-026/INV-05: kept, proven again by AC-10. Note: "Every reason for a refused source is still one line."
- SLICE-035/INV-04: kept, proven again by AC-02. Note: "A source the host refuses keeps today's reason, "The source answered with HTTP status &lt;status>"."

## Plan

Tasks, in the plan's order:

- T01 [contract] Create the shared test scaffolding with its full bodies, and add 'FEED_ACCEPT', 'FEED_HEADERS' and a 'read_feed' stub that raises 'NotImplementedError' (no caller uses it yet), exactly as the Interfaces section names them — 'engine/tests/slice036_scaffolding.py', 'engine/src/feed_engine/fetch.py' (done)
- T02 [test] The decision matrix: one table-driven test of rules R1 to R6, 9 cases: R1-1; R2-1; R3-1; R4-1; R5-1, R5-2; R6-1 to R6-3, each asserting its outcome, its exact message and its side effects, a refusal changing nothing. Source feed cases run 'run_refresh' through 'refresh_sources' with a 'RecordingHos… (cut) (done)
- T03 [test] Scenario AC-01, A newsletter whose host serves only feed readers is read: "stealing-signals" at https://bengretch.substack.com/feed served by 'feed_reader_only'; its item is in the feed, it is not failing, and its one request was 'asked_as_feed_reader' — 'engine/tests/test_slice036_ac01_reader_host… (cut) (done)
- T04 [test] Scenario AC-02, A source its host turns away stays failing and the refresh completes: "clouded-judgement" 'turned_away(403)' beside "good-blog"; reason "The source answered with HTTP status 403", good-blog's item present, feed valid, exactly one request to the host — 'engine/tests/test_slice036_ac0… (cut) (done)
- T05 [test] Scenario AC-03, A source whose host asks the refresh to slow down stays failing: "fintech-business-weekly" 'turned_away(429)'; reason "The source answered with HTTP status 429", one request — 'engine/tests/test_slice036_ac03_slow_down.py' (AC-03, FR-04, FR-07, INV-03) (done)
- T06 [test] Scenario AC-04, A source that answers with a check that the visitor is a person stays failing: "clouded-judgement" answers 200 with 'PERSON_CHECK_PAGE'; reason "The source did not return a readable RSS or Atom feed", feed valid — 'engine/tests/test_slice036_ac04_person_check.py' (AC-04, FR-05, FR-0… (cut) (done)
- T07 [test] Scenario AC-05, A subreddit's public feed is asked for as a feed reader: no keys, "steelers" public feed answered from the saved 'steelers-top-day.rss' only when 'asked_as_feed_reader'; its post is in the feed and the feed request was asked as a feed reader — 'engine/tests/test_slice036_ac05_reddit… (cut) (done)
- T08 [test] Scenario AC-06, A subreddit Reddit turns away stays failing and the refresh completes: no keys, 'RedditStandIn(refusing=True)' beside "good-blog"; reason "Reddit refused or could not be reached: The source answered with HTTP status 403", one public feed request — 'engine/tests/&lt;redacted>.py' (AC-06… (cut) (done)
- T09 [test] Scenario AC-07, Requests that are not feed reads carry the identity and ask for no feed formats: one refresh with picture lookups on (article page "https://example.com/post/1" with a preview picture) and Reddit keys set (stand-in sign-in and listing); each of those requests carries 'READER_IDENTITY… (cut) (done)
- T10 [test] Scenario AC-08, The weekly link check asks as a feed reader and reports a refused link: 'check_links' with a 'LinkFetcher' on a mock transport; "stealing-signals" served by 'feed_reader_only' is working, "clouded-judgement" 'turned_away(403)' is failing with "The source answered with HTTP status 40… (cut) (done)
- T11 [test] Scenario AC-09, Every source is asked for the same way: "go-long" and "net-interest" on two hosts; both requests carry the same User-Agent and the same Accept, equal to 'READER_IDENTITY' and naming every 'FEED_FORMATS' entry — 'engine/tests/&lt;redacted>.py' (AC-09, INV-02) (done)
- T12 [test] Scenario AC-10, The refresh command completes with all three newsletters turned away: the refresh command with 'feed_engine.cli.HttpFetcher' replaced by an 'HttpFetcher' on a mock transport (as 'test_slice035_cli.py' does) and the three newsletters 'turned_away(403)'; the command succeeds, the writ… (cut) (done)
- T13 [impl] Ask every feed as a feed reader: set 'USER_AGENT' to the reader identity, implement 'read_feed' ('read_url' with 'FEED_HEADERS'), and read a source's feed ('HttpFetcher.fetch'), a link-check feed ('LinkFetcher.fetch') and a subreddit's public feed ('RedditReader.posts') through it; article pages, t… (cut) (done)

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

Review loop 0, at commit `6f053fb868c7eb678dd30b997e03106e96a2b34f`, recorded 2026-12-12T05:37:59+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/checks/AC-01/01-env.log (SHA-256 `8a378ef2e91cfd9350aeeba023a93dad8a3a8bc67f57ca23fe701f4c478b4e10`); evidence/checks/AC-01/driver.sh (SHA-256 `61d8ffccc8267f22e90107b72cd42e842cf06051324316b81dc13c9fec221f9e`); evidence/checks/AC-01/exit-codes.json (SHA-256 `bcd841c8587ba217b5dc231fc9335eafccc000e9163444e42011e3b5f0d38948`); evidence/checks/AC-01/observed.txt (SHA-256 `3f9f62f80425709a219e8d87154435c426feb9ff6fc95c56ab54446452888389`); evidence/checks/AC-01/run.log (SHA-256 `8aca5a253cf256cb7e95d90ee040e993963fa2f1a90fb6dc68bbe34c63cae05f`).
- AC-02 (scenario): pass. Evidence: evidence/checks/AC-02/01-env.log (SHA-256 `cc618582c72dae5781700ad636994c4eec271c5777cb5e15d55133d5dca315e1`); evidence/checks/AC-02/driver.sh (SHA-256 `96aa634c4781a7de857ce4c9f5c6ee9b525e45579d1ded3d8861313c15fee37e`); evidence/checks/AC-02/exit-codes.json (SHA-256 `00cb12d884cc1d13c0deb00840efaaffd84937d4998290940a46b15f35f808c3`); evidence/checks/AC-02/observed.txt (SHA-256 `93186b42e15e1948edbda2810873a1be626e5916a11ed9a8b292fffe40aa2d1f`); evidence/checks/AC-02/run.log (SHA-256 `31c7e6cd5d4556a43ac52f99c427637b065132f115867dae7759fd34e5077029`).
- AC-03 (scenario): pass. Evidence: evidence/checks/AC-03/01-env.log (SHA-256 `18e5b9082f90cfaef15edc2527c9f9b8e176c45993e2bc2f62be268fca336ce9`); evidence/checks/AC-03/driver.sh (SHA-256 `02703c09f0731c66d504f4dbea83bfa1b9522407e37631d8089a54ece44f63be`); evidence/checks/AC-03/exit-codes.json (SHA-256 `ed8fc6da7a065f78afb4d116b8980611ff19f96b1aa4d26bc27686669ccacd56`); evidence/checks/AC-03/observed.txt (SHA-256 `2bedfec3cfb329b50e4ce6b5b7787685fd6fbc7adc0a5e13a4de8774ba6ec1f6`); evidence/checks/AC-03/run.log (SHA-256 `e243b456f249b5c19ec5c75f97f2fcf232d55a76df00e2b2b2b50d2253376e17`).
- AC-04 (scenario): pass. Evidence: evidence/checks/AC-04/01-env.log (SHA-256 `8677c025183aaa29d7b74cbb531b6b62282e768292c2d8a585a5e231e60b07f9`); evidence/checks/AC-04/driver.sh (SHA-256 `8f365d6ec36ee459cf072fff5c85505e53db8946ff9ddfc10fc3b939ed73fcc9`); evidence/checks/AC-04/exit-codes.json (SHA-256 `3ccc58cba23957491db7ca15a550df31d8b12d10e3d34b6f7523e5aca5071b50`); evidence/checks/AC-04/observed.txt (SHA-256 `0979412acd3326d92327cfe2580321bb2a0baf6fc1e8f6c4d0932c365ecfcd2d`); evidence/checks/AC-04/run.log (SHA-256 `2b798c9c0354363c9a349f6ad7b301b9aea3e35c99b4d8c9c528c64712e76596`).
- AC-05 (scenario): pass. Evidence: evidence/checks/AC-05/01-env.log (SHA-256 `f914a0b7a60fa169a4701bda6eef3b5e1712fbfb8ca2b6f2d0ae5b0b9f673e69`); evidence/checks/AC-05/driver.sh (SHA-256 `666ef2a233669361252b563dd2f3ddccf17646203df1fbe26cd9511090f6ca53`); evidence/checks/AC-05/exit-codes.json (SHA-256 `0bfc11dbe99d5b01d5adc49c7ac61965df3ab8e2400d28813445300182ff7427`); evidence/checks/AC-05/observed.txt (SHA-256 `3a3b53374bd531d5a54959f9cea03518343b0f3d55ade370f1dfdca333d01e84`); evidence/checks/AC-05/run.log (SHA-256 `c9f9da1796a8256b0baaceebf8603b214ff6e4befc2b4167988c718c3fb4628d`).
- AC-06 (scenario): pass. Evidence: evidence/checks/AC-06/01-env.log (SHA-256 `84b7d8a3f3a93c892dadb6460247d0ed698b414e1d142fa9b993b2a01b431ee3`); evidence/checks/AC-06/driver.sh (SHA-256 `acd7445d127667fce54ffdbc9a1a1a7f03056f917430ec7784e92e9984ba5d60`); evidence/checks/AC-06/exit-codes.json (SHA-256 `109a9c46eca14ac16dafe46c16a7d1e25f704bb9bdebcc6a2a4c905cddc701e8`); evidence/checks/AC-06/observed.txt (SHA-256 `77eb9b29d5e1336f7d2d1066128a3d9769f33108d6c7209ab6381327d59aef84`); evidence/checks/AC-06/run.log (SHA-256 `4c35cc45e8dfe7bb5067b14477648ff063df8bea0e132d7f249ef8467c86fa5e`).
- AC-07 (scenario): pass. Evidence: evidence/checks/AC-07/01-env.log (SHA-256 `9b192e91038fa0a4df69ccd14e4818b3352a447d0722bfd1ba23b71fa2ed3b07`); evidence/checks/AC-07/driver.sh (SHA-256 `2a4a4bf5e5d0b1f63d807524c5e52437255c355743d9426ed306d366e0751a40`); evidence/checks/AC-07/exit-codes.json (SHA-256 `513b83e3d91a8ae0b5c0d954268bbff3326715e872fd3a86d161ad7f2c9cbbb1`); evidence/checks/AC-07/observed.txt (SHA-256 `3f3a6449037df29e96fcdd6a20a9097752c62e5afbc8cf9bd190849278da5c3a`); evidence/checks/AC-07/run.log (SHA-256 `012b5da00a66335987e93716900bba8e1b86e97fd9b1e7d77bf2f7d6535de59f`).
- AC-08 (scenario): pass. Evidence: evidence/checks/AC-08/01-env.log (SHA-256 `4f34141b162b57d710e67de728e58fb4a798397f342a17fb518acceff7c696e6`); evidence/checks/AC-08/driver.sh (SHA-256 `fdcc6c3cddecb59eb0c228f7f042d3920263e8f9cbbe648aef42b8dd89b5fc03`); evidence/checks/AC-08/exit-codes.json (SHA-256 `e62b88a444f19fdeda7c2c17802a07a1e9c899afe1374e760212c88a27439b07`); evidence/checks/AC-08/observed.txt (SHA-256 `fdde722f250c551c2fbba41cdfe99d5b8eb37f2d80627386c28f9034f18b9d9b`); evidence/checks/AC-08/run.log (SHA-256 `1cf09068096df6ee38d642b80516e7a56107051ce07edacd25c14bd1c2d58aa7`).
- AC-09 (scenario): pass. Evidence: evidence/checks/AC-09/01-env.log (SHA-256 `04778ab1d3e65f3ba2fe3ce8e831f570ed44e532d6a8583927643ba92e78ebf5`); evidence/checks/AC-09/driver.sh (SHA-256 `67c66bed3a6eeed62dcc0d80257c9e970ed5fbc8d131f77c0c793722ebfdda20`); evidence/checks/AC-09/exit-codes.json (SHA-256 `39bce2909b9765c66bc846a8164578dcfc4744ba3f543ff4c78b4eb89306d64d`); evidence/checks/AC-09/observed.txt (SHA-256 `a5c13cf3a4db9355394264f638fd5878ab53ff90ec4fa89f599937c45282e6e7`); evidence/checks/AC-09/run.log (SHA-256 `1e54b7c3a09cfdca11e8f7f911b1a4a4b6772f8cf499cad7343dd154bc9eb173`).
- AC-10 (scenario): pass. Evidence: evidence/checks/AC-10/01-env.log (SHA-256 `73d621c76961eeb300a978de90315d3c3c5d9d096d28d58f358160638f43c45b`); evidence/checks/AC-10/driver.sh (SHA-256 `694b8c2bba471449c1d45a1cb57b4dc18cc8af53187c8d36b8fa16b63b1a3311`); evidence/checks/AC-10/exit-codes.json (SHA-256 `7d6e059772efe791589a5c8ea4635c419e3d9cd8a5a34847079790b563f40bdd`); evidence/checks/AC-10/observed.txt (SHA-256 `7ce17bc0ca9b685002a3813c6123bf709f0fca06dc4b5007938a2e07624c29ef`); evidence/checks/AC-10/run.log (SHA-256 `593cec8a508e11381561b749c52a3152bae03d51676830b036402c029344a4a4`).
- R1 (matrix rule): pass. Evidence: evidence/checks/R1/tests.log (SHA-256 `85abf7cbff218ffe4f51b07eea6b33080d6e0dd967f14f2194a73b45df97eab1`).
- R2 (matrix rule): pass. Evidence: evidence/checks/R2/tests.log (SHA-256 `f5c0c6254ac38fb8b93a2ed3cc061db3c657c86d35bb5dba712fd715392b446b`).
- R3 (matrix rule): pass. Evidence: evidence/checks/R3/tests.log (SHA-256 `c79f065d4077757e4a9f96045b0af9675876a42c56bad387282b3b8d24234bb6`).
- R4 (matrix rule): pass. Evidence: evidence/checks/R4/tests.log (SHA-256 `71ce6ca7fdf1f728cc69b33a47567ab32ab7b7fffe01f9da6119de0875072a37`).
- R5 (matrix rule): pass. Evidence: evidence/checks/R5/tests.log (SHA-256 `e69d7756279f6ee88028ee8af22937657b1433a2dfdd5fe30a62c17646b9c1d1`).
- R6 (matrix rule): pass. Evidence: evidence/checks/R6/tests.log (SHA-256 `c0d0f09985ca8a4d840e279b27522554b01276cdf8fd4203daef28a6ceccd589`).

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `86a99c84a273ffb0cca54fa503d987685bb343c3a3f254cc532b336a33124367`)
- evidence/scenarios.py (SHA-256 `0719addb6a79ee74e2dfbd580d276cc3c073d7c17e3ff9f744b09eb683eaf098`)
- evidence/test-suite.log (SHA-256 `9b94c32b7b779ff26a4cdba8ec956a7dfdc722f0a0c5d71ada55478325b8c8c2`)
- evidence/tests-run.log (SHA-256 `9b94c32b7b779ff26a4cdba8ec956a7dfdc722f0a0c5d71ada55478325b8c8c2`)

## Review

### Round 1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `6f053fb868c7eb678dd30b997e03106e96a2b34f`; decided 2026-12-12T05:39:16+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, nit: **feed_reader_only repeats the check inside feed_readers_only** In engine/tests/slice036_scaffolding.py, feed_reader_only(content) and the deviation-added feed_readers_only(serve) both gate on asked_as_feed_reader(request) and otherwise answer 403 b'forbidden'. feed_reader_only could be one line: return feed_readers_only(lambda request: httpx.Response(200, content=content)). That keeps one copy of the gate, as CLAUDE.md's 'Reuse before you copy' asks. The builder's reason for adding feed_readers_only (T02 and T07 share one copy) is sound; only the second copy of the gate is left. File: engine/tests/slice036_scaffolding.py:61.
- architecture, note, nit: **Browser-style User-Agent is now also sent on the Reddit OAuth calls** The spec (FR-03, INV-01) requires the new 'Mozilla/5.0 (compatible; feed-engine/...; +repo)' identity on every request, including the Reddit sign-in and listing, so the code is correct against the spec and ADR-0008 sets no User-Agent rule. Reddit's API rules ask for a descriptive, non-browser User-Agent, so the owner may want to watch the first live run with Reddit keys. Nothing to change in this ticket. File: engine/src/feed_engine/fetch.py:18.
- product, note, nit: **Driven checks' observed.txt only restates 'every step seen'** The observed.txt files for the driven checks (for example AC-07, AC-08 and AC-10) hold only 'scenario completed with every step seen'. The real observations (request lines, reasons, exit code) are in each check's 01-env.log, which I read for AC-01 and found convincing. A reader of the summary alone cannot tell what was observed, but nothing is missing from the evidence folder. File: evidence/checks/AC-07/observed.txt.
- security, note, nit: **Browser-style User-Agent on Reddit API requests** INV-01 requires the Mozilla-style identity on every request, including the Reddit sign-in and OAuth listing. Reddit's API rules ask for a descriptive, unique agent, so a browser-like one may be rate-limited more harshly. The spec decides this and the identity still names feed-engine and the project URL, so this is only a risk to watch after the first live refresh. File: engine/src/feed_engine/fetch.py:18.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 11.

Overrides the builder recorded, each with its reason:

- T02, files-outside-plan: engine/tests/slice036_scaffolding.py: Adds feed_readers_only(serve) to the shared SLICE-036 scaffolding: the 'feed-reader check before the RedditStandIn's routes' that T02 and T07 both need, so the two tests share one copy (CLAUDE.md: reuse before you copy) instead of each writing its own

## Commits

- Approved by review: `6f053fb868c7eb678dd30b997e03106e96a2b34f`
- Brought up to date with the main branch (at `fc158ce41d42e48bbf242c292f77fe037578ec73`) and tested again: `9dd87c9569923327dcad1a27c308e3b7216d5c2e`
- This record was added on top of: `9dd87c9569923327dcad1a27c308e3b7216d5c2e`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.

## For MACH

Facts for release qualification, read by MACH from the main branch. Do not edit: a record changed after it landed no longer counts.

<!-- mach:change-record version=2 -->
```json
{
 "blockers": [],
 "blockers_recorded": 0,
 "commits": {
  "approved": "6f053fb868c7eb678dd30b997e03106e96a2b34f",
  "base": "9dd87c9569923327dcad1a27c308e3b7216d5c2e",
  "revalidated": "9dd87c9569923327dcad1a27c308e3b7216d5c2e"
 },
 "contracts": [],
 "depends_on": [],
 "epic_id": null,
 "issue": null,
 "review": {
  "blockers": 0,
  "exceptions": [],
  "head": "6f053fb868c7eb678dd30b997e03106e96a2b34f",
  "human_approval": null,
  "human_approval_required": false,
  "outcome": "APPROVED",
  "risk": "Medium",
  "round": 1
 },
 "revision": null,
 "slice_id": "SLICE-036",
 "spec": {
  "path": "specs/slices/SLICE-036-feeds-are-asked-for-as-a-feed-reader.md",
  "sha256": "46f78ccb405dd5f6979dd9e45a77ef8345d12accefcbc070bfd5cad68c12deb6"
 },
 "ticket_id": "LOCAL-028",
 "verification": {
  "checks": {
   "AC-01": {
    "evidence": [
     "checks/AC-01/01-env.log",
     "checks/AC-01/driver.sh",
     "checks/AC-01/exit-codes.json",
     "checks/AC-01/observed.txt",
     "checks/AC-01/run.log"
    ],
    "note": "Local MockTransport host serving the feed only to a request with the reader User-Agent and the RSS/Atom/XML Accept (403 otherwise). run_refresh put the 'Signals item' in the feed, no failing sources, and the one request carried 'Mozilla/5.0 (compatible; feed-engine/0.1.0; +https://github.com/James1…",
    "result": "pass"
   },
   "AC-02": {
    "evidence": [
     "checks/AC-02/01-env.log",
     "checks/AC-02/driver.sh",
     "checks/AC-02/exit-codes.json",
     "checks/AC-02/observed.txt",
     "checks/AC-02/run.log"
    ],
    "note": "clouded-judgement host answered 403 to everything: listed failing with exactly 'The source answered with HTTP status 403'; good-blog item in the feed; host asked once. See checks/AC-02/01-env.log.",
    "result": "pass"
   },
   "AC-03": {
    "evidence": [
     "checks/AC-03/01-env.log",
     "checks/AC-03/driver.sh",
     "checks/AC-03/exit-codes.json",
     "checks/AC-03/observed.txt",
     "checks/AC-03/run.log"
    ],
    "note": "fintech-business-weekly host answered 429: failing with 'The source answered with HTTP status 429'; good-blog item present; host asked once.",
    "result": "pass"
   },
   "AC-04": {
    "evidence": [
     "checks/AC-04/01-env.log",
     "checks/AC-04/driver.sh",
     "checks/AC-04/exit-codes.json",
     "checks/AC-04/observed.txt",
     "checks/AC-04/run.log"
    ],
    "note": "Host answered 200 with a verify-you-are-human HTML page: failing with 'The source did not return a readable RSS or Atom feed'; good-blog item present; feed serialises as JSON.",
    "result": "pass"
   },
   "AC-05": {
    "evidence": [
     "checks/AC-05/01-env.log",
     "checks/AC-05/driver.sh",
     "checks/AC-05/exit-codes.json",
     "checks/AC-05/observed.txt",
     "checks/AC-05/run.log"
    ],
    "note": "No Reddit keys; stand-in served the public .rss only to the reader identity plus feed Accept. The 'Steelers post' appeared, subreddit not failing, the single public-feed request carried identity and feed Accept.",
    "result": "pass"
   },
   "AC-06": {
    "evidence": [
     "checks/AC-06/01-env.log",
     "checks/AC-06/driver.sh",
     "checks/AC-06/exit-codes.json",
     "checks/AC-06/observed.txt",
     "checks/AC-06/run.log"
    ],
    "note": "Reddit public feed answered 403: failing with exactly 'Reddit refused or could not be reached: The source answered with HTTP status 403'; good-blog item present; public feed asked once.",
    "result": "pass"
   },
   "AC-07": {
    "evidence": [
     "checks/AC-07/01-env.log",
     "checks/AC-07/driver.sh",
     "checks/AC-07/exit-codes.json",
     "checks/AC-07/observed.txt",
     "checks/AC-07/run.log"
    ],
    "note": "With Reddit keys set (synthetic), picture lookups on: article page, Reddit sign-in and listing requests all carried the reader User-Agent and Accept '*/*' (no feed formats); preview picture pic.jpg shown; subreddit post in the feed. The first run of my own stand-in failed because my listing JSON wa…",
    "result": "pass"
   },
   "AC-08": {
    "evidence": [
     "checks/AC-08/01-env.log",
     "checks/AC-08/driver.sh",
     "checks/AC-08/exit-codes.json",
     "checks/AC-08/observed.txt",
     "checks/AC-08/run.log"
    ],
    "note": "check_links with LinkFetcher on a mock transport: stealing-signals reported working; clouded-judgement failing with 'The source answered with HTTP status 403'.",
    "result": "pass"
   },
   "AC-09": {
    "evidence": [
     "checks/AC-09/01-env.log",
     "checks/AC-09/driver.sh",
     "checks/AC-09/exit-codes.json",
     "checks/AC-09/observed.txt",
     "checks/AC-09/run.log"
    ],
    "note": "Two hosts go-long and net-interest each asked once, with an identical User-Agent and Accept (the reader identity and the feed formats).",
    "result": "pass"
   },
   "AC-10": {
    "evidence": [
     "checks/AC-10/01-env.log",
     "checks/AC-10/driver.sh",
     "checks/AC-10/exit-codes.json",
     "checks/AC-10/observed.txt",
     "checks/AC-10/run.log"
    ],
    "note": "feed_engine.cli.main refresh with all three newsletters answering 403: exit 0, valid feed JSON written with the good-blog item, and each of the three listed failing with 'The source answered with HTTP status 403'.",
    "result": "pass"
   },
   "R1": {
    "evidence": [
     "checks/R1/tests.log"
    ],
    "note": "test_slice036_decision_matrix.py R1-1 builds a feed host that serves only reader-identity feed requests, runs a refresh, and asserts the item appears, no failures, and every request was a feed-reader ask. The full suite passed (make test exit 0). Corroborated by my driven AC-01.",
    "result": "pass"
   },
   "R2": {
    "evidence": [
     "checks/R2/tests.log"
    ],
    "note": "R2-1 refuses with a status; asserts failing == {own-blog: 'The source answered with HTTP status &lt;status>'}, own item absent, good-blog item present, valid feed, host asked once. Corroborated by AC-02 and AC-03.",
    "result": "pass"
   },
   "R3": {
    "evidence": [
     "checks/R3/tests.log"
    ],
    "note": "R3-1 answers 200 with a person-check page; asserts the exact message 'The source did not return a readable RSS or Atom feed', own item absent, good-blog present, valid feed. Corroborated by AC-04.",
    "result": "pass"
   },
   "R4": {
    "evidence": [
     "checks/R4/tests.log"
    ],
    "note": "R4-1 runs RedditReader(None) against a public-feed-only-for-feed-readers stand-in; asserts both posts appear, no failures, one request to the public feed, asked as a feed reader. Corroborated by AC-05.",
    "result": "pass"
   },
   "R5": {
    "evidence": [
     "checks/R5/tests.log"
    ],
    "note": "R5-1 and R5-2 (refused and person-check page) assert failing == {steelers: 'Reddit refused or could not be reached: &lt;reason>'}, no steelers posts, good-blog present, valid feed. Corroborated by AC-06.",
    "result": "pass"
   },
   "R6": {
    "evidence": [
     "checks/R6/tests.log"
    ],
    "note": "R6-1..3 drive an article page fetch (Feed, Refused raising the exact status message, Not a feed bytes unchanged) and the Reddit sign-in and listing (including refused and not-a-feed cases), asserting the exact request sequence, carries_identity and not asks_for_feed_formats on each, and results use…",
    "result": "pass"
   }
  },
  "checks_recorded": 16,
  "evidence_files": [
   {
    "file": "checks/AC-01/01-env.log",
    "sha256": "8a378ef2e91cfd9350aeeba023a93dad8a3a8bc67f57ca23fe701f4c478b4e10"
   },
   {
    "file": "checks/AC-01/driver.sh",
    "sha256": "61d8ffccc8267f22e90107b72cd42e842cf06051324316b81dc13c9fec221f9e"
   },
   {
    "file": "checks/AC-01/exit-codes.json",
    "sha256": "bcd841c8587ba217b5dc231fc9335eafccc000e9163444e42011e3b5f0d38948"
   },
   {
    "file": "checks/AC-01/observed.txt",
    "sha256": "3f9f62f80425709a219e8d87154435c426feb9ff6fc95c56ab54446452888389"
   },
   {
    "file": "checks/AC-01/run.log",
    "sha256": "8aca5a253cf256cb7e95d90ee040e993963fa2f1a90fb6dc68bbe34c63cae05f"
   },
   {
    "file": "checks/AC-02/01-env.log",
    "sha256": "cc618582c72dae5781700ad636994c4eec271c5777cb5e15d55133d5dca315e1"
   },
   {
    "file": "checks/AC-02/driver.sh",
    "sha256": "96aa634c4781a7de857ce4c9f5c6ee9b525e45579d1ded3d8861313c15fee37e"
   },
   {
    "file": "checks/AC-02/exit-codes.json",
    "sha256": "00cb12d884cc1d13c0deb00840efaaffd84937d4998290940a46b15f35f808c3"
   },
   {
    "file": "checks/AC-02/observed.txt",
    "sha256": "93186b42e15e1948edbda2810873a1be626e5916a11ed9a8b292fffe40aa2d1f"
   },
   {
    "file": "checks/AC-02/run.log",
    "sha256": "31c7e6cd5d4556a43ac52f99c427637b065132f115867dae7759fd34e5077029"
   },
   {
    "file": "checks/AC-03/01-env.log",
    "sha256": "18e5b9082f90cfaef15edc2527c9f9b8e176c45993e2bc2f62be268fca336ce9"
   },
   {
    "file": "checks/AC-03/driver.sh",
    "sha256": "02703c09f0731c66d504f4dbea83bfa1b9522407e37631d8089a54ece44f63be"
   },
   {
    "file": "checks/AC-03/exit-codes.json",
    "sha256": "ed8fc6da7a065f78afb4d116b8980611ff19f96b1aa4d26bc27686669ccacd56"
   },
   {
    "file": "checks/AC-03/observed.txt",
    "sha256": "2bedfec3cfb329b50e4ce6b5b7787685fd6fbc7adc0a5e13a4de8774ba6ec1f6"
   },
   {
    "file": "checks/AC-03/run.log",
    "sha256": "e243b456f249b5c19ec5c75f97f2fcf232d55a76df00e2b2b2b50d2253376e17"
   },
   {
    "file": "checks/AC-04/01-env.log",
    "sha256": "8677c025183aaa29d7b74cbb531b6b62282e768292c2d8a585a5e231e60b07f9"
   },
   {
    "file": "checks/AC-04/driver.sh",
    "sha256": "8f365d6ec36ee459cf072fff5c85505e53db8946ff9ddfc10fc3b939ed73fcc9"
   },
   {
    "file": "checks/AC-04/exit-codes.json",
    "sha256": "3ccc58cba23957491db7ca15a550df31d8b12d10e3d34b6f7523e5aca5071b50"
   },
   {
    "file": "checks/AC-04/observed.txt",
    "sha256": "0979412acd3326d92327cfe2580321bb2a0baf6fc1e8f6c4d0932c365ecfcd2d"
   },
   {
    "file": "checks/AC-04/run.log",
    "sha256": "2b798c9c0354363c9a349f6ad7b301b9aea3e35c99b4d8c9c528c64712e76596"
   },
   {
    "file": "checks/AC-05/01-env.log",
    "sha256": "f914a0b7a60fa169a4701bda6eef3b5e1712fbfb8ca2b6f2d0ae5b0b9f673e69"
   },
   {
    "file": "checks/AC-05/driver.sh",
    "sha256": "666ef2a233669361252b563dd2f3ddccf17646203df1fbe26cd9511090f6ca53"
   },
   {
    "file": "checks/AC-05/exit-codes.json",
    "sha256": "0bfc11dbe99d5b01d5adc49c7ac61965df3ab8e2400d28813445300182ff7427"
   },
   {
    "file": "checks/AC-05/observed.txt",
    "sha256": "3a3b53374bd531d5a54959f9cea03518343b0f3d55ade370f1dfdca333d01e84"
   },
   {
    "file": "checks/AC-05/run.log",
    "sha256": "c9f9da1796a8256b0baaceebf8603b214ff6e4befc2b4167988c718c3fb4628d"
   },
   {
    "file": "checks/AC-06/01-env.log",
    "sha256": "84b7d8a3f3a93c892dadb6460247d0ed698b414e1d142fa9b993b2a01b431ee3"
   },
   {
    "file": "checks/AC-06/driver.sh",
    "sha256": "acd7445d127667fce54ffdbc9a1a1a7f03056f917430ec7784e92e9984ba5d60"
   },
   {
    "file": "checks/AC-06/exit-codes.json",
    "sha256": "109a9c46eca14ac16dafe46c16a7d1e25f704bb9bdebcc6a2a4c905cddc701e8"
   },
   {
    "file": "checks/AC-06/observed.txt",
    "sha256": "77eb9b29d5e1336f7d2d1066128a3d9769f33108d6c7209ab6381327d59aef84"
   },
   {
    "file": "checks/AC-06/run.log",
    "sha256": "4c35cc45e8dfe7bb5067b14477648ff063df8bea0e132d7f249ef8467c86fa5e"
   },
   {
    "file": "checks/AC-07/01-env.log",
    "sha256": "9b192e91038fa0a4df69ccd14e4818b3352a447d0722bfd1ba23b71fa2ed3b07"
   },
   {
    "file": "checks/AC-07/driver.sh",
    "sha256": "2a4a4bf5e5d0b1f63d807524c5e52437255c355743d9426ed306d366e0751a40"
   },
   {
    "file": "checks/AC-07/exit-codes.json",
    "sha256": "513b83e3d91a8ae0b5c0d954268bbff3326715e872fd3a86d161ad7f2c9cbbb1"
   },
   {
    "file": "checks/AC-07/observed.txt",
    "sha256": "3f3a6449037df29e96fcdd6a20a9097752c62e5afbc8cf9bd190849278da5c3a"
   },
   {
    "file": "checks/AC-07/run.log",
    "sha256": "012b5da00a66335987e93716900bba8e1b86e97fd9b1e7d77bf2f7d6535de59f"
   },
   {
    "file": "checks/AC-08/01-env.log",
    "sha256": "4f34141b162b57d710e67de728e58fb4a798397f342a17fb518acceff7c696e6"
   },
   {
    "file": "checks/AC-08/driver.sh",
    "sha256": "fdcc6c3cddecb59eb0c228f7f042d3920263e8f9cbbe648aef42b8dd89b5fc03"
   },
   {
    "file": "checks/AC-08/exit-codes.json",
    "sha256": "e62b88a444f19fdeda7c2c17802a07a1e9c899afe1374e760212c88a27439b07"
   },
   {
    "file": "checks/AC-08/observed.txt",
    "sha256": "fdde722f250c551c2fbba41cdfe99d5b8eb37f2d80627386c28f9034f18b9d9b"
   },
   {
    "file": "checks/AC-08/run.log",
    "sha256": "1cf09068096df6ee38d642b80516e7a56107051ce07edacd25c14bd1c2d58aa7"
   },
   {
    "file": "checks/AC-09/01-env.log",
    "sha256": "04778ab1d3e65f3ba2fe3ce8e831f570ed44e532d6a8583927643ba92e78ebf5"
   },
   {
    "file": "checks/AC-09/driver.sh",
    "sha256": "67c66bed3a6eeed62dcc0d80257c9e970ed5fbc8d131f77c0c793722ebfdda20"
   },
   {
    "file": "checks/AC-09/exit-codes.json",
    "sha256": "39bce2909b9765c66bc846a8164578dcfc4744ba3f543ff4c78b4eb89306d64d"
   },
   {
    "file": "checks/AC-09/observed.txt",
    "sha256": "a5c13cf3a4db9355394264f638fd5878ab53ff90ec4fa89f599937c45282e6e7"
   },
   {
    "file": "checks/AC-09/run.log",
    "sha256": "1e54b7c3a09cfdca11e8f7f911b1a4a4b6772f8cf499cad7343dd154bc9eb173"
   },
   {
    "file": "checks/AC-10/01-env.log",
    "sha256": "73d621c76961eeb300a978de90315d3c3c5d9d096d28d58f358160638f43c45b"
   },
   {
    "file": "checks/AC-10/driver.sh",
    "sha256": "694b8c2bba471449c1d45a1cb57b4dc18cc8af53187c8d36b8fa16b63b1a3311"
   },
   {
    "file": "checks/AC-10/exit-codes.json",
    "sha256": "7d6e059772efe791589a5c8ea4635c419e3d9cd8a5a34847079790b563f40bdd"
   },
   {
    "file": "checks/AC-10/observed.txt",
    "sha256": "7ce17bc0ca9b685002a3813c6123bf709f0fca06dc4b5007938a2e07624c29ef"
   },
   {
    "file": "checks/AC-10/run.log",
    "sha256": "593cec8a508e11381561b749c52a3152bae03d51676830b036402c029344a4a4"
   },
   {
    "file": "checks/R1/tests.log",
    "sha256": "85abf7cbff218ffe4f51b07eea6b33080d6e0dd967f14f2194a73b45df97eab1"
   },
   {
    "file": "checks/R2/tests.log",
    "sha256": "f5c0c6254ac38fb8b93a2ed3cc061db3c657c86d35bb5dba712fd715392b446b"
   },
   {
    "file": "checks/R3/tests.log",
    "sha256": "c79f065d4077757e4a9f96045b0af9675876a42c56bad387282b3b8d24234bb6"
   },
   {
    "file": "checks/R4/tests.log",
    "sha256": "71ce6ca7fdf1f728cc69b33a47567ab32ab7b7fffe01f9da6119de0875072a37"
   },
   {
    "file": "checks/R5/tests.log",
    "sha256": "e69d7756279f6ee88028ee8af22937657b1433a2dfdd5fe30a62c17646b9c1d1"
   },
   {
    "file": "checks/R6/tests.log",
    "sha256": "c0d0f09985ca8a4d840e279b27522554b01276cdf8fd4203daef28a6ceccd589"
   },
   {
    "file": "contract-check.log",
    "sha256": "86a99c84a273ffb0cca54fa503d987685bb343c3a3f254cc532b336a33124367"
   },
   {
    "file": "scenarios.py",
    "sha256": "0719addb6a79ee74e2dfbd580d276cc3c073d7c17e3ff9f744b09eb683eaf098"
   },
   {
    "file": "test-suite.log",
    "sha256": "9b94c32b7b779ff26a4cdba8ec956a7dfdc722f0a0c5d71ada55478325b8c8c2"
   },
   {
    "file": "tests-run.log",
    "sha256": "9b94c32b7b779ff26a4cdba8ec956a7dfdc722f0a0c5d71ada55478325b8c8c2"
   }
  ],
  "head": "6f053fb868c7eb678dd30b997e03106e96a2b34f",
  "status": "PASS"
 },
 "version": 2
}
```
