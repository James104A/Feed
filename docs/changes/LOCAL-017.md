# Change record: LOCAL-017

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-017
- Title: Bad settings and hostile sources cannot break my feed
- Slice: SLICE-026
- Spec: specs/slices/SLICE-026-bad-settings-and-hostile-sources-cannot-break-my-feed.md
- Risk tier: Medium
- App type: cli

## Why

> # Intent: Bad settings and hostile sources cannot break my feed
>
> - **Ticket:** LOCAL-017 (local)
> - **Slice:** SLICE-026 at specs/slices/SLICE-026-bad-settings-and-hostile-sources-cannot-break-my-feed.md
> - **Mode:** Headless
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** A typo in the reader's settings, a source that sends an enormous response, or one entry with an upper-case link can today break the 60-item bottom, drop the newest items, starve the refresh, or make the whole feed file invalid; an unwritable output path ends in a crash report instead of the documented refusal. These came out of LOCAL-001's review and the owner agreed to fix them.
> - **Who it is for:** Reader
> - **Success looks like:** Every refresh either writes a valid feed file of at most 60 items or is refused with one plain-English line, and one bad source only ever fails itself.
>
> ## Goal ancestry
>
> - **Goal:** Cut the reader's combined Instagram and Reddit time by half within four weeks, with a feed worth opening instead.
> - **Epic:** A live feed on my phone (EPIC-001)
> - **Ticket:** LOCAL-017: Harden the feed engine against bad settings and hostile sources
> - **Slice:** SLICE-026: The refresh either writes a valid feed file of at most 60 items or is refused with one plain-English line, whatever the settings say or a source sends.
>
> ## Constraints
>
> - The feed file must stay valid against the published feed format that the page reads (INV-04).
> - The 60-item bottom of the feed promised by SLICE-001 must hold for every accepted setting (INV-01).
> - A refused refresh must never damage the feed file the page is already showing (INV-06).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Ordinary product behaviour in the refresh engine, with no sign-in, money or personal data; the plan may raise it if the command's published contract has to change.
>
> ## Deferred work
>
> - Checking settings when they are saved, and falling back to the last good settings (SLICE-014)

## Effects on shipped behaviour

Shipped rules read at commit `13ff5ae071f49fd03c85424405ece6faf4f107d0`.

- SLICE-001/FR-02: kept, proven again by AC-11. Note: "The feed file is still written newest first when it can be written."
- SLICE-001/FR-03: kept, proven again by AC-08. Note: "Each item still carries its link, with only the scheme's letter case changed."
- SLICE-001/FR-04: kept, proven again by AC-06. Note: "An oversized source is one more way a source fails; the other sources still appear."
- SLICE-001/FR-05: kept, proven again by AC-13. Note: "An entry without a web link is still left out, whatever its letter case."
- SLICE-001/FR-06: kept, proven again by AC-09. Note: "Repeated links from one source still give one item, comparing schemes in lower case."
- SLICE-001/FR-07: kept, proven again by AC-06. Note: "The oversized source is recorded among the failing sources."
- SLICE-001/INV-01: kept, proven again by AC-04. Note: "The 60-item cap now holds for every accepted setting."
- SLICE-001/INV-02: kept, proven again by AC-12. Note: "How the window is applied is unchanged; this slice only refuses settings outside 1 to 168."
- SLICE-001/INV-04: kept, proven again by AC-08. Note: "Links are still normal website links, now always with a lower-case scheme."
- SLICE-001/R1: kept, proven again by AC-06. Note: "An unreadable source is still listed as failing while the others appear."
- SLICE-001/R4: kept, proven again by AC-08. Note: "A recent entry with a title and web link is still shown."
- SLICE-002/FR-03: kept, proven again by AC-08. Note: "A card still opens the item's original link; a lower-case scheme names the same web address."
- SLICE-002/FR-05: kept, proven again by AC-06. Note: "An oversized source is counted in the status line's failing sources like any other failing source."
- SLICE-002/FR-07: kept, proven again by AC-01. Note: "A refused refresh leaves the earlier feed file in place, so the page still loads it."

## Plan

Tasks, in the plan's order:

- T01 [test] 'load_config' refuses window_hours of 0, 169, -1, 36.5, "36" (text) and true with 'ConfigError' whose message is exactly "The source list &lt;path> is not usable: window_hours must be a whole number from 1 to 168, not &lt;value>" (value rendered as written in YAML: '0', '169', '-1', '36.5', '36', 'true')… (cut) (done)
- T02 [test] 'load_config' refuses max_items of 0, 61, -5, 60.5, "60" (text) and false with the exact message "The source list &lt;path> is not usable: max_items must be a whole number from 1 to 60, not &lt;value>", and accepts 1 and 60 — 'engine/tests/test_settings_ranges.py' (FR-02, INV-01, INV-05) (done)
- T03 [test] With window_hours 200 and max_items -5, 'load_config' raises one 'ConfigError' whose message is the single line "The source list &lt;path> is not usable: window_hours must be a whole number from 1 to 168, not 200; max_items must be a whole number from 1 to 60, not -5" (window_hours first) — 'engine/te… (cut) (done)
- T04 [test] AC-01: with 'feeds.yaml' (window_hours 36, max_items 61) in the working folder and an earlier feed file at '--out', 'main(["refresh", "--config", "feeds.yaml", ...])' returns 2, stderr is exactly the one line "The source list feeds.yaml is not usable: max_items must be a whole number from 1 to 60,… (cut) (done)
- T05 [test] AC-02: window_hours 0 and max_items 60 return 2 with the one line "The source list feeds.yaml is not usable: window_hours must be a whole number from 1 to 168, not 0" and no feed file is created — 'engine/tests/test_slice026_scenarios.py' (AC-02, FR-01, INV-02, INV-05, INV-06) (done)
- T06 [test] AC-03: window_hours 200 and max_items -5 return 2 with the one line naming both settings, window_hours first — 'engine/tests/test_slice026_scenarios.py' (AC-03, FR-03, INV-01, INV-02, INV-05) (done)
- T07 [test] AC-04: window_hours 168, max_items 60, sample feeds with 75 entries published within the last 100 hours: the feed file holds exactly the 60 newest items and validates against 'contracts/feed.schema.json' — 'engine/tests/test_slice026_scenarios.py' (AC-04, INV-01, INV-02) (done)
- T08 [test] AC-05: window_hours 1, max_items 1, entries published 10, 20 and 30 minutes and 2 hours before '--now': the feed file holds only the 10-minute-old entry — 'engine/tests/test_slice026_scenarios.py' (AC-05, INV-01, INV-02) (done)
- T09 [test] AC-12: window_hours 36, entries 2 and 40 hours old: only the 2-hour-old item is in the feed file — 'engine/tests/test_slice026_scenarios.py' (AC-12, INV-02) (done)
- T10 [impl] Range-check both settings in 'config.py': strict whole numbers (booleans, fractions and text refused), window_hours 1 to 168 and max_items 1 to 60, collected into one 'ConfigError' line in the order window_hours then max_items, with the value rendered as written in YAML; a missing setting keeps tod… (cut) (done)
- T11 [test] 'HttpFetcher' (httpx 'MockTransport', streamed body in 64 KB chunks): a 5,000,000-byte body is returned whole; a 5,000,001-byte body raises 'FetchError("The source sent more than 5 MB")'; a body generator of 50 MB is consumed no further than 5,000,001 bytes plus one chunk; a 'Content-Length' above… (cut) (done)
- T12 [test] 'SampleFeedFetcher': a 5,000,000-byte sample is returned whole; a 5,000,001-byte sample raises 'FetchError("The source sent more than 5 MB")' — 'engine/tests/test_source_size.py' (FR-04, INV-03) (done)
- T13 [test] AC-06: sample feeds "Example Blog" (valid, 3 recent entries) and "Big Feed" (a valid feed padded to 5,000,001 bytes): exit 0, the feed file holds the Example Blog items, 'sources_failing' lists 'big-feed' with "The source sent more than 5 MB", and the summary line lists 'big-feed' — 'engine/tests/t… (cut) (done)
- T14 [test] AC-07: a valid sample feed exactly 5,000,000 bytes long with one entry published 1 hour before '--now': that entry is in the feed file and no source is failing — 'engine/tests/test_slice026_scenarios.py' (AC-07, INV-03) (done)
- T15 [impl] Cap every source read at 5,000,000 bytes: 'HttpFetcher' uses 'client.stream', refuses an oversized 'Content-Length', and stops reading once the running total passes the cap; 'SampleFeedFetcher' reads at most cap + 1 bytes and refuses more; both raise 'FetchError("The source sent more than 5 MB")' —… (cut) (done)
- T16 [test] 'main(["refresh", ...])' with '--out' under a parent that is a file, and with '--out' naming an existing folder: returns 2, stderr is one line starting "Cannot write the feed file &lt;path>: " with no traceback, stdout is empty, the parent file and the folder are unchanged, and no temporary file is le… (cut) (done)
- T17 [test] AC-10: '--out out/feed.json' where 'out' is a file: refused with one line starting "Cannot write the feed file out/feed.json: ", no summary, and 'out' unchanged — 'engine/tests/test_slice026_scenarios.py' (AC-10, FR-06, INV-05, INV-06) (done)
- T18 [impl] Catch 'OSError' from 'write_feed' in the 'refresh' command and refuse with "Cannot write the feed file &lt;path>: &lt;reason>" (the error's 'strerror', else its text) and exit 2 — 'engine/src/feed_engine/cli.py' (FR-06, AC-10, INV-05, INV-06) (done)
- T19 [test] AC-11: in a temporary folder with sample feeds, 'subprocess.run([sys.executable, "-m", "feed_engine", "refresh", ...])' exits 0, prints the same summary line and writes the same feed file bytes as 'main(["refresh", ...])' with the same arguments and '--now' — 'engine/tests/test_slice026_scenarios.p… (cut) (done)
- T20 [impl] Add the package's module entry point, which calls 'feed_engine.cli.main' and exits with its result — 'engine/src/feed_engine/__main__.py' (FR-07, AC-11) (done)
- T21 [test] One parameterized test over every case in 'spec.json' 'decision_matrix.cases' (rules R1 to R7, 32 cases), each run through 'main(["refresh", ...])' with sample feeds and a fixed '--now': R1 to R3 assert exit 2, the exact one-line message, empty stdout and an unchanged earlier feed file whatever the… (cut) (done)
- T22 [test] 'normalize_source': links "HTTP://example.com/A", "Https://example.com/b" and " HTTPS://example.com/c " become "http://example.com/A", "https://example.com/b" and "https://example.com/c" (only the scheme changes); the item id is computed from the lower-cased link; "MAILTO:&lt;email>" and "FTP://exampl… (cut) (done)
- T23 [test] AC-08: entries linking "HTTP://example.com/a" and "Https://example.com/b": the feed file holds "http://example.com/a" and "https://example.com/b" and validates against 'contracts/feed.schema.json' — 'engine/tests/test_slice026_scenarios.py' (AC-08, FR-05, INV-04) (done)
- T24 [test] AC-09: one source listing "HTTP://example.com/story" and "http://example.com/story": the feed file holds one item, linked "http://example.com/story" — 'engine/tests/test_slice026_scenarios.py' (AC-09, FR-05) (done)
- T25 [test] AC-13: an entry linked "MAILTO:&lt;email>" is not in the feed file — 'engine/tests/test_slice026_scenarios.py' (AC-13, INV-04) (done)
- T26 [impl] Lower-case a link's scheme when it is "http" or "https" in any letter case, before the web-link check, the item id and the per-source repeat check — 'engine/src/feed_engine/normalize.py' (FR-05, AC-08, AC-09, INV-04) (done)
- T27 [refactor] One shared 'one_line' helper in 'text.py', used by 'config.py' (replacing '_one_line') and 'cli.py' (replacing the inline join in '_refuse'); no behaviour change, the whole suite stays green — 'engine/src/feed_engine/text.py', 'engine/src/feed_engine/config.py', 'engine/src/feed_engine/cli.py' (INV… (cut) (done)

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

Review loop 0, at commit `34e3b6c0c363c0fcdaaa20a5ba45042f92b98e75`, recorded 2026-11-25T04:01:36+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- AC-02 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- AC-03 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- AC-04 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- AC-05 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- AC-06 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- AC-07 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- AC-08 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`); evidence/validate_schema.py (SHA-256 `f933438cf325d6bf9e78421ef704e6b689f231e004080c524cbbae942f7bba48`).
- AC-09 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- AC-10 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- AC-11 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- AC-12 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- AC-13 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- R1 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- R2 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- R3 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- R4 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- R5 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- R6 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).
- R7 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `e1004f343ac580ea8503f9aeaca6e548e60579f411fa820b9f434e8c9738da33`).

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `e1d221621e0f615e16b75c286892aa70e017e49cf0e05a34c56963a4b361ada2`)
- evidence/driver.py (SHA-256 `bb985933bd978a5c0c3d40b97f79e17ecc019748f1094f623b660695cc6f481a`)
- evidence/exit-codes.json (SHA-256 `2bb5a29e71880c8079ac7d6d2fcafb3c61a5dee6a5bdf4df9b56e16005b2a08a`)
- evidence/probe.log (SHA-256 `29e53cb68744c8ef1bb641235c9f6f191bb63610c9e7b18b85b0d41234da1f01`)
- evidence/probe.py (SHA-256 `1600e9a9188f25c9accdf5f0a266f95ce2a044273b032066acdabeb6b0bf62ca`)
- evidence/test-suite.log (SHA-256 `6927978515e834a29f48b93269f097f1b838fa1662dc67328c1f0fa70772d6e0`)

## Review

### Round 1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `34e3b6c0c363c0fcdaaa20a5ba45042f92b98e75`; decided 2026-11-25T04:03:07+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, important: **Plan's 'at most one chunk beyond the cap is ever held' does not hold for compressed responses** HttpFetcher reads with response.iter_bytes(chunk_size=CHUNK_BYTES) and checks the cap only on the chunks it yields. In the installed httpx (_models.py, iter_bytes), each raw network read is fully decompressed (decoder.decode(raw_bytes)) before it is re-chunked, so one gzip/deflate read of up to about 64 KB can expand to tens of MB in memory before the loop sees it and raises. The plan's Engineering decisions say a compressed response is counted after decompression and that at most one chunk beyond the cap is held; the second claim is only true for uncompressed bodies, and test_source_size.py… (cut) Cites: INV-03. File: engine/src/feed_engine/fetch.py:66.
- architecture, note, nit: **Exit-2 description in the CLI contract no longer lists every cause** contracts/cli/feed-engine-refresh.schema.json says exit 2 is 'bad arguments, or the source list is missing, unreadable or names no sources'. The code now also refuses out-of-range or non-whole-number settings and an unwritable feed file with exit 2. The plan consciously left the contract alone (changing an existing contract would make the ticket High risk), so this is not a defect of this change, but the contract now under-describes the command; a follow-up ticket should add the two causes. File: no file.
- architecture, note, nit: **Test scaffolding is repeated across four new test files** The one-source feeds.yaml writer exists three times (write_config in test_settings_ranges.py, prepare in test_output_refusal.py, write_source_list in test_slice026_scenarios.py) and again inline in test_slice026_decision_matrix.py, and test_slice026_scenarios.py (about 500 lines) repeats the same entry-dict, samples-folder and main([...]) boilerplate in every scenario. A shared helper in conftest.py would halve the size and keep the tests easier to maintain. Not required by any rule. File: no file.
- architecture, note, nit: **Setting values that are not numbers or booleans are not rendered 'as written in YAML'** _written() in config.py returns str(value) for everything except booleans, so an empty or null setting shows 'not None' (YAML wrote null) and a list or mapping shows Python's repr. The refusal still names the setting and is one line, so the spec's messages hold for every case the spec lists; this only matters for the plan's stated intent of echoing the YAML spelling. File: no file.
- architecture, note, nit: **cli.py keeps its own 'if __name__ == "__main__"' guard next to the new __main__.py** Two module start paths now call main(). The guard in cli.py predates this ticket, so it is not made worse, but __main__.py makes it redundant. File: no file.
- product, note, important: **A whole-valued float such as 36.0 is refused with a confusing message** The spec's precondition says a whole number is one 'with no fractional part', and the assumptions say 'fractions' are refused. In config.py, _whole_number accepts only int, so a setting written as 36.0 (a fractional part of zero) is refused with 'window_hours must be a whole number from 1 to 168, not 36.0', which reads as contradicting itself to the reader. The shipped behaviour before this ticket accepted 36.0 through pydantic's lax int coercion. No test or scenario covers it, so this is a spec ambiguity rather than a proven defect; the product owner may want to say whether 36.0 is accepted… (cut) File: engine/src/feed_engine/config.py:86.
- product, note, nit: **The HTTP size cap is proven only through a mock transport** The verifier's evidence for FR-04 and R5 uses sample-feeds mode, which the spec's assumptions explicitly allow, and the streaming limit and Content-Length pre-check in HttpFetcher are covered by test_source_size.py with httpx.MockTransport (ADR-0004 forbids the network). That is acceptable, but no evidence file shows the real HttpFetcher path against an oversized response. File: no file.
- product, note, nit: **A null setting is shown as 'None' in the refusal** A setting written as 'window_hours: null' (or left empty) is refused with '... not None', which is Python's word, not YAML's. The spec says a missing setting keeps today's refusal, and the null case is not specified, so this is only a wording point. File: engine/src/feed_engine/config.py:79.
- security, note, important, security, low impact: **The 5 MB cap is checked on decoded bytes after each chunk, and no total time limit bounds a slow source** HttpFetcher.fetch counts bytes after httpx has decoded each raw chunk (response.iter_bytes), and compares only after the whole decoded chunk is appended. A hostile source that sends Content-Encoding: gzip or deflate can turn one ~64 KB wire chunk into tens of MB in memory before the check fires (roughly 1000:1 for deflate), so INV-03 is bounded at a transient tens of MB rather than 5 MB. The worst case is finite (one chunk), so it does not break the refresh and I do not call it a blocker. Possible hardening: request Accept-Encoding: identity, or count the raw bytes with iter_raw and decode af… (cut) File: engine/src/feed_engine/fetch.py:70.
- security, note, important, security, low impact: **declared.isdigit() accepts non-ASCII digits that int() rejects** str.isdigit() is true for characters such as superscript two, and int() then raises ValueError, which is not caught by the httpx error handlers. The real transport (h11) rejects a malformed Content-Length before this code runs, so it is not reachable today; using declared.isascii() and declared.isdigit() would close it for any other transport. File: engine/src/feed_engine/fetch.py:66.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 21.

Overrides the builder recorded, each with its reason:

- None.

## Commits

- Approved by review: `34e3b6c0c363c0fcdaaa20a5ba45042f92b98e75`
- Brought up to date with the main branch (at `c196d471f823f3ecfa4e3af5cf328419b8e06ea3`) and tested again: `9a7e232f6531fa757b72d5f129d79f8871b18321`
- This record was added on top of: `9a7e232f6531fa757b72d5f129d79f8871b18321`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
