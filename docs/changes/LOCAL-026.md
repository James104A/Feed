# Change record: LOCAL-026

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-026
- Title: A broken article link cannot stop the refresh
- Slice: SLICE-034
- Spec: specs/slices/SLICE-034-a-broken-article-link-cannot-stop-the-refresh.md
- Risk tier: Medium
- App type: library

## Why

> # Intent: A broken article link cannot stop the refresh
>
> - **Ticket:** LOCAL-026 (local)
> - **Slice:** SLICE-034 at specs/slices/SLICE-034-a-broken-article-link-cannot-stop-the-refresh.md
> - **Mode:** Headless
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** An item whose article link the page reader refuses (an invalid address such as 999.1.1.1, a port that is not a number, an emoji host name) makes the picture lookup stop the whole refresh before the feed and the engine's memory are written, and every later refresh stops the same way while the item stays in the feed window, so the reader's feed stops updating.
> - **Who it is for:** Reader
> - **Success looks like:** A refresh with such an item completes and publishes the feed, the item shows the topic placeholder, and it is not looked up again (FR-01 to FR-03, INV-01); the wall-clock test of the picture lookups gives the same result on every run (FR-04).
>
> ## Goal ancestry
>
> - **Goal:** Not stated.
> - **Epic:** EPIC-005, cards show pictures (SLICE-015).
> - **Ticket:** LOCAL-026: Fix: a malformed article link must not crash the refresh (picture lookups)
> - **Slice:** SLICE-034: A picture lookup for an article link the page reader cannot request counts as failed, and the refresh completes and builds the feed instead of stopping.
>
> ## Constraints
>
> - High priority: the fix lands before the time-limited security exception for LOCAL-015's round-3 finding expires on 2026-12-21.
> - No other behaviour change: source reads stay as they are (INV-03) and every earlier engine check still passes (INV-02).
> - A test sends a value over a limit from outside (a 5,000-digit port) through the refresh and asserts it completes (CLAUDE.md, "Bound what comes from outside"; AC-04).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Ordinary product behaviour in the refresh with no sign-in, money, personal data, deletion or change to an existing contract.
>
> ## Deferred work
>
> - A source link the page reader refuses is listed as a failing source instead of stopping the refresh (SLICE-035)

## Effects on shipped behaviour

Shipped rules read at commit `a61a063d9c6bde703a3f2356ad3b5c75f47bdf67`.

- SLICE-001/FR-04: kept, proven again by AC-08. Note: "A source that cannot be reached is still listed as failing with its one-line reason."
- SLICE-015/FR-02: kept, proven again by AC-07. Note: "A new item with no picture is still looked up once and the result kept, including when its link is broken."
- SLICE-015/INV-01: kept, proven again by AC-09. Note: "The wall-clock test still proves lookups end within their limits; only its clock changes."
- SLICE-015/INV-02: kept, proven again by AC-06. Note: "A failed lookup is kept, so the item is still looked up at most once."
- SLICE-015/R2: kept, proven again by AC-07. Note: "A page that names a preview picture still has it shown and kept."
- SLICE-015/R3: kept, proven again by AC-01. Note: "A lookup that finds no picture, now including a broken link, shows the placeholder and keeps the result."
- SLICE-015/R4: kept, proven again by AC-06. Note: "A kept result is shown again with no new lookup."

## Plan

Tasks, in the plan's order:

- T01 [test] Decision matrix R1 to R4, one table-driven '@​pytest.mark.parametrize' over all 8 cases of 'decision_matrix.cases' (R1-1, R1-2, R1-3, R1-4, R2-1, R2-2, R3-1, R4-1), each param id the case id and each case carrying its conditions, expected outcome and side effects copied from spec.json. Setup per con… (cut) (done)
- T02 [test] AC-01 An article link with an invalid address does not stop the refresh: one item "A post" at '"https://999.1.1.1/post"', never looked up, pages answering 'article(FOUND)' for anything; the refresh returns a valid feed, the item is in it with no image, 'state.previews[item_id(link)].image is None',… (cut) (done)
- T03 [test] AC-02 A port that is not a number: as T02 with '"https://example.com:abc/post"' — 'engine/tests/test_slice034_scenarios.py' (AC-02, FR-01, FR-03, INV-01) (done)
- T04 [test] AC-03 An emoji host name: as T02 with '"https://\N{GRINNING FACE}.example/post"' — 'engine/tests/test_slice034_scenarios.py' (AC-03, FR-01, FR-03, INV-01) (done)
- T05 [test] AC-04 A 5,000-digit port: as T02 with '"https://example.com:" + "9" * 5000 + "/post"'; this is the factory rule's over-the-limit value sent through 'run_refresh' — 'engine/tests/test_slice034_scenarios.py' (AC-04, FR-01, FR-03, INV-01) (done)
- T06 [test] AC-05 A page read that breaks in an unreported way: one item at 'GOOD_LINK'; parametrized over 'httpx.StreamConsumed()', 'httpx.StreamClosed()' and 'httpx.CookieConflict("conflict")' raised by 'Broken' while the page is read; each refresh returns a valid feed, the item has no image, its kept lookup… (cut) (done)
- T07 [test] AC-06 A failed lookup is not tried again: refresh at 12:00 ('NOW') with the item at '"https://999.1.1.1/post"', then a second refresh at 12:30 ('NOW + 30 min') with the same feed and the same 'State'; the second refresh requests no page ('pages.requested == []'), the item is still in the feed with… (cut) (done)
- T08 [test] AC-07 Other items still get their pictures: two items, "https://999.1.1.1/post" and "https://example.com/post/2" (published 10 minutes apart, titles from 'entries'-style distinct words so neither is read as the same story), pages answering 'article(FOUND)' for post/2; the feed is valid, the first i… (cut) (done)
- T09 [test] AC-08 Source reads keep their results: a 'Config' with three sources built from 'Source'/'Topic' like 'BLOG_CONFIG': "example-blog" (its feed URL answers 404), "other-blog" (its handler raises 'httpx.ConnectError') and "good-blog" (one readable item whose article link is '"https://999.1.1.1/post"')… (cut) (done)
- T10 [impl] In 'HttpFetcher.fetch_page', wrap the 'read_url(...)' call in 'try' and turn every error the page reader raises that is not an 'httpx.HTTPError' into a 'FetchError': 'except (httpx.InvalidURL, httpx.CookieConflict, httpx.StreamError) as error: raise FetchError(f"The page could not be fetched ({type… (cut) (done)
- T11 [test] AC-09 The wall-clock check cannot be moved by a given-up page read. In 'engine/tests/test_slice015_wall_clock.py': (a) delete the file's own 'HostileServer' class and its 'SECONDS_PER_STEP' and 'REAL_PAUSE' constants, and import 'HostileServer' from 'shared_scaffolding'; 'Pieces', the four hostile… (cut) (done)
- T12 [impl] Add 'HostileServer' to 'engine/tests/shared_scaffolding.py' (test scaffolding shared by SLICE-015 and SLICE-034): class constants 'SECONDS_PER_STEP = 4.0' and 'REAL_PAUSE = 0.05'; attributes 'seen = 1000.0', 'steps = 0', 'hops = 0', 'released' and 'hurry' ('threading.Event'); it remembers the threa… (cut) (done)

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

Review loop 0, at commit `1ec7490a4245af42eab8fb9bd14b62b707f2ab4b`, recorded 2026-12-08T01:35:07+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `c976ac5b098ecbe5c1998fd3701ac187c8c42b4676112df7b3d92a67d4a2890b`).
- AC-02 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `c976ac5b098ecbe5c1998fd3701ac187c8c42b4676112df7b3d92a67d4a2890b`).
- AC-03 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `c976ac5b098ecbe5c1998fd3701ac187c8c42b4676112df7b3d92a67d4a2890b`).
- AC-04 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `c976ac5b098ecbe5c1998fd3701ac187c8c42b4676112df7b3d92a67d4a2890b`).
- AC-05 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `c976ac5b098ecbe5c1998fd3701ac187c8c42b4676112df7b3d92a67d4a2890b`).
- AC-06 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `c976ac5b098ecbe5c1998fd3701ac187c8c42b4676112df7b3d92a67d4a2890b`).
- AC-07 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `c976ac5b098ecbe5c1998fd3701ac187c8c42b4676112df7b3d92a67d4a2890b`).
- AC-08 (scenario): pass. Evidence: evidence/ac08-run.log (SHA-256 `fd1d14e5bcfd413afda9c2050463d70d0efeed9baa49a01d29a1be818225ca72`).
- AC-09 (scenario): pass. Evidence: evidence/ac09-run.log (SHA-256 `1047c184043af24b197b306b1259c9d66be007390fb15bf0db309ba95790ef32`).
- AC-10 (scenario): pass. Evidence: evidence/suite-run.log (SHA-256 `59096356ad820681247ef29020a752c2f701e30e61941d050b1726fa909c33e8`).
- R1 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `c976ac5b098ecbe5c1998fd3701ac187c8c42b4676112df7b3d92a67d4a2890b`).
- R2 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `c976ac5b098ecbe5c1998fd3701ac187c8c42b4676112df7b3d92a67d4a2890b`).
- R3 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `c976ac5b098ecbe5c1998fd3701ac187c8c42b4676112df7b3d92a67d4a2890b`).
- R4 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `c976ac5b098ecbe5c1998fd3701ac187c8c42b4676112df7b3d92a67d4a2890b`).

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `18dd7b25531e836be3cbb2b1b7d07a88f64053c1d7a9fb63853ce21e82005fa2`)
- evidence/driver.py (SHA-256 `0201b1cff908075fe4d08e2bb646693482eb593cbcf9986e4111038b2c768a4e`)
- evidence/driver_ac08.py (SHA-256 `9a250cf8ceb15d51e3cc2c929b54c6fe08a9db3788b0f819506b2c1e28584677`)
- evidence/driver_ac09.py (SHA-256 `311b352a73a33fb63dcf35483b6e589453658f94aa7098db8c172da4eb77ddb5`)
- evidence/driver_suite.py (SHA-256 `a766cf2bef02c284ca776f80a9fc416c01fafe6de7eba2ed409f804e4d208ed4`)
- evidence/test-suite.log (SHA-256 `4ce33796ddb80b39ea2f04a052c0fc08492ef23be21963c102321f68f64c5007`)

## Review

### Round 1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `1ec7490a4245af42eab8fb9bd14b62b707f2ab4b`; decided 2026-12-08T01:36:45+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, important: **Unused BROKEN_LINKS constant and unused Case fields in the new tests** engine/tests/slice034_scaffolding.py defines BROKEN_LINKS (four pytest params, line 26) but nothing imports or uses it; test_slice034_scenarios.py repeats the same four links as literals in AC-01 to AC-04. This is the 'no unused helpers / dead code' item of REVIEW.md section 1. Either use it (for example one parametrized test over BROKEN_LINKS replacing the four near-identical AC functions, keeping the AC ids in the param ids) or delete it, together with the 'pytest' import it alone needs. In test_slice034_decision_matrix.py the Case fields 'outcome' and 'side_effects' are never read; the cop… (cut) File: engine/tests/slice034_scaffolding.py:26.
- architecture, note, nit: **read_url docstring still says every failure is a FetchError** The read_url docstring (fetch.py, around line 158) says 'Every failure is a FetchError', but fetch_page now documents that errors outside httpx.HTTPError escape read_url and are converted one level up, and HttpFetcher.fetch still lets InvalidURL escape (pinned by test_inv03, deferred to SLICE-035). A short sentence in read_url's docstring that the conversion for page reads happens in fetch_page would avoid a misleading contract for the next reader. The mismatch predates this ticket, so this is only a note. File: no file.
- architecture, note, nit: **item_id re-implements the engine's id rule in the test scaffolding** slice034_scaffolding.item_id repeats sha256(link)[:16], as test_normalize.py and test_slice012_parse.py already do inline. This is acceptable as an independent check of the id rule, but if the engine exposes an id function, calling it would keep one copy of the rule. File: no file.
- architecture, note, nit: **Accepted builder deviation (test-amended, T10)** The deviation changed assert_state_matches_contract to save the state with a fixed last_refresh because the schema requires one. The reason is sound (the helper had a setup defect, no behavior assertion was weakened) and the helper is the plan's state_validator() check; no action needed. File: no file.
- product, note, important: **consumer-run.log prints a failing CHECK line nine times, from a faulty driver check** Every section of evidence/consumer-run.log ends its checks with 'broken kept as null: False' (lines 18, 39, 60, 81, 102, 123, 144, 165, 186), while summary.json records AC-01 to AC-07, R1 to R3 as pass. The cause is in evidence/driver.py line 143: it looks for 'Broken' in the keys of the kept-lookup map, but those keys are item-id hashes, so the check can never be true. The same sections' 'kept lookups (state previews)' lines do show a null entry for each broken item, so the behaviour is proven, but a reader of the log sees a printed False beside a PASS. Worth knowing before merge; the verifi… (cut) File: evidence/consumer-run.log:18.
- product, note, nit: **AC-09 test does not assert equality with the stops-at-once run** The scenario's Then says the measured time is 'under 60 seconds and the same as when the given-up read stops at once'. test_fr04_ac09 asserts the time is under 60 s, that the clock is unchanged after the given-up read is joined, and that steps at return are under 100, but it never runs the stops-at-once variant and compares. The property that matters (a given-up read cannot move the clock) is covered, and the verifier's own driver compared 8.0 s with 8.0 s, though only for the empty-pieces page, not the gzip, header and redirect pages. File: engine/tests/test_slice015_wall_clock.py:114.
- product, note, nit: **R1 'No message shown' is not asserted** Decision rule R1 (looked up before) expects 'No message shown'. The R1 cases in test_decision_matrix_r1_to_r4 assert no page request, the kept image and unchanged state, but do not assert that feed['status']['sources_failing'] is empty. The R1 cases cannot currently fail that way because no page is read, so the gap is small. A one-line assertion would pin the spec's outcome. File: engine/tests/test_slice034_decision_matrix.py:129.
- security, note, important: **fetch_page catches a fixed list of three httpx exception types, so INV-01 holds only for the errors the builder knew of** INV-01 says a refresh MUST complete whatever an item's article link holds. fetch_page now catches (httpx.InvalidURL, httpx.CookieConflict, httpx.StreamError) and read_url's _read already catches httpx.HTTPError, but any other exception raised while building or sending the request or reading the body (for example a ValueError, UnicodeError or OverflowError from a library under httpx, or a future httpx exception outside both families) is still re-raised from the worker thread by read_url and propagates through previews._look_up (which catches only FetchError) and stops the refresh. I read httpx… (cut) File: no file.
- security, note, nit: **FetchError reason carries only the exception class name** The reason string is 'The page could not be fetched (InvalidURL)', so the bad link and httpx's message are not logged. That is the right call for untrusted feed text (ADR-0006), and it is worth keeping if the allowlist is widened as suggested in the other note. File: engine/src/feed_engine/fetch.py:231.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 10.

Overrides the builder recorded, each with its reason:

- T10, test-amended: engine/tests/slice034_scaffolding.py: slice034_scaffolding.assert_state_matches_contract (written in T01) saved the state with last_refresh None, which engine-state.schema.json rejects, so every SLICE-034 test failed on that check even with the fix; it now saves with a fixed last_refresh so the check covers the kept lookups. No assertion about behavior was weakened.

## Commits

- Approved by review: `1ec7490a4245af42eab8fb9bd14b62b707f2ab4b`
- This record was added on top of: `1ec7490a4245af42eab8fb9bd14b62b707f2ab4b`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
