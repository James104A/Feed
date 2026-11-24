# Change record: LOCAL-001

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-001
- Title: SLICE-001: Recent items from my sources become one feed file
- Slice: SLICE-001
- Spec: specs/slices/SLICE-001-recent-items-from-my-sources-become-one-feed.md
- Risk tier: Medium
- App type: cli

## Why

> # Intent: Recent items from my sources become one feed file
>
> - **Ticket:** LOCAL-001 (local)
> - **Slice:** SLICE-001 at specs/slices/SLICE-001-recent-items-from-my-sources-become-one-feed.md
> - **Mode:** Interactive (Product Studio, approved by a product manager)
> - **PRD:** PRD-01 (sha256 &lt;redacted>), lines 13-24
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** The reader's sources are scattered across many sites, so getting the good parts means visiting each one.
> - **Who it is for:** Reader
> - **Success looks like:** A refresh produces one feed file of recent items from all working sources, and a broken source never empties the feed.
>
> ## Goal ancestry
>
> - **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
> - **Epic:** EPIC-001: A live feed on my phone
> - **Ticket:** LOCAL-001: Recent items from my sources become one feed file
> - **Slice:** SLICE-001: Recent items from the reader's sources become one feed file of at most 60 items, newest first.
>
> ## Constraints
>
> - The feed must have a bottom, so it never holds more than 60 items (INV-01).
> - Only recent items are shown (INV-02).
> - Third-party text is shown as plain text only (INV-03).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Ordinary product behavior with no sign-in, money or personal data, but it defines the feed file every later slice reads.
>
> ## Deferred work
>
> - Cross-source duplicate and junk removal (SLICE-005)
> - Quality judging and one-line reasons (SLICE-006)
> - Ranking by quality and freshness (SLICE-007)
> - Reddit sources (SLICE-012)
> - Config checks and weekly feed link checks (SLICE-014)
> - Pictures on items (SLICE-015)

## Effects on shipped behaviour

Shipped rules read at commit `3ec42ba6973d0d0c24fdf4cd43339a39b170fa9c`.

- None: this slice changes no shipped behaviour.

## Plan

Tasks, in the plan's order:

- T01 [test] The source list loads: 'window_hours' (36) and 'max_items' (60) from 'settings', every source with its id, url, topic and optional 'paywalled' flag; sources with 'kind: reddit' are not loaded; a missing file, unreadable YAML or a list with no sources raises 'ConfigError' with a one-line reason. Add… (cut) (done)
- T02 [impl] Load and validate the source list with pydantic into a frozen 'Config' — 'engine/src/feed_engine/config.py' (FR-01) (done)
- T03 [test] Normalizing one source's bytes: an RSS 2.0 feed and an Atom feed each give items with title, link, source name (the feed's own title, falling back to the source id), topic, publish time (UTC) and teaser; a teaser with markup, a '&lt;script>' and 2,000 characters becomes plain text with no markup or sc… (cut) (done)
- T04 [impl] Plain-text conversion with the standard library HTML parser (script and style contents dropped, entities unescaped, whitespace collapsed, cut to 600 characters) and feedparser-based normalization — 'engine/src/feed_engine/text.py', 'engine/src/feed_engine/normalize.py', 'engine/pyproject.toml' (FR-… (cut) (done)
- T05 [test] Choosing the eligible items: an item published exactly 36 hours before the refresh time is kept and one published 36 hours and 1 second before is left out; a link listed twice by the same source gives one item (the first listed); the same link from two different sources is kept twice; items are ord… (cut) (done)
- T06 [impl] A pure selection function: window filter, per-source link dedupe, newest-first sort (ties broken by source id then link, for a stable order), cut to 'max_items' — 'engine/src/feed_engine/selection.py' (FR-06) (done)
- T07 [test] Fetching: the sample-feeds fetcher reads '&lt;dir>/&lt;source-id>.xml' and reports a missing sample as a failure with the reason "No sample feed saved for this source"; the HTTP fetcher (driven by an 'httpx.MockTransport', no network) returns the body on 200 and reports a timeout, a connection error and… (cut) (done)
- T08 [impl] A 'Fetcher' protocol with 'HttpFetcher' (httpx, 15-second timeout, identifying User-Agent, redirects followed) and 'SampleFeedFetcher' — 'engine/src/feed_engine/fetch.py' (FR-08) (done)
- T09 [test] Decision matrix, one parameterized test over all 8 cases of rules R1 to R4 (R1-1 to R1-4, R2-1, R2-2, R3-1, R4-1): each case builds a two-source refresh with a fake fetcher and a fixed 'now', where the source under test is readable or not and holds one entry with or without a title and web link, wi… (cut) (done)
- T10 [test] Building the feed file: 'run_refresh' reads every loaded source exactly once; the written file records 'generated_at' (the refresh time), 'item_count', 'source_count' (sources read, failing included), 'sources_failing' with id and reason, 'ai: "off"', 'next_refresh_at: null', the topics from the so… (cut) (done)
- T11 [impl] 'run_refresh(config, fetcher, now)' that fetches, normalizes (an unreadable source becomes a failing entry and never stops the run), selects and builds the feed dictionary, and 'write_feed(feed, path)' that writes it atomically (temporary file then rename) — 'engine/src/feed_engine/refresh.py', 'en… (cut) (done)
- T12 [test] The command line: 'feed-engine refresh --config &lt;yaml> --sample-feeds &lt;dir> --out &lt;path> --now &lt;iso>' exits 0, writes the file and prints one JSON line matching 'contracts/cli/feed-engine-refresh.schema.json'; a missing source list, a list with no sources, or a bad '--now' exits 2, prints a one-lin… (cut) (done)
- T13 [test] AC-01: with the saved source list naming "Example Blog" (topic AI, RSS) and "Example Sports" (topic NFL, Atom), sample-feeds mode on and each sample holding 3 entries within the last 10 hours of the given '--now', the refresh writes 6 items newest first, each with title, link, source, topic, time a… (cut) (done)
- T14 [test] AC-02: a source list naming "Example Blog" (valid sample) and "Broken Feed" (a sample of unreadable text) writes the items from "Example Blog" and lists 'broken-feed' as failing with a one-line reason; exit code 0 — 'engine/tests/test_scenarios.py', 'engine/tests/fixtures/sources-with-broken.yaml',… (cut) (done)
- T15 [test] AC-03: a source with one entry published 2 hours before '--now' and one 40 hours before gives a feed file holding only the 2-hour-old item (sample written to a temporary folder by the test) — 'engine/tests/test_scenarios.py' (AC-03, INV-02) (done)
- T16 [test] AC-04: sources together holding 75 entries within the last 36 hours give a feed file of exactly the 60 newest items — 'engine/tests/test_scenarios.py' (AC-04, INV-01, FR-02) (done)
- T17 [test] AC-05: an entry whose teaser holds page markup, a script and 2,000 characters of text gives an item whose summary has no markup or script and is at most 600 characters — 'engine/tests/test_scenarios.py' (AC-05, INV-03) (done)
- T18 [test] AC-06: one source listing "https://example.com/story" twice within the window gives one item for that link — 'engine/tests/test_scenarios.py' (AC-06, FR-06) (done)
- T19 [test] AC-07: a source with one entry with no title and one whose link starts with "mailto:" gives a feed file holding neither — 'engine/tests/test_scenarios.py' (AC-07, FR-05, INV-04) (done)
- T20 [impl] The 'refresh' subcommand: parse arguments, load the source list, pick 'SampleFeedFetcher' or 'HttpFetcher', run the refresh with '--now' or the current UTC time, write the file, print the summary line, and map 'ConfigError' and bad arguments to exit 2 — 'engine/src/feed_engine/cli.py' (FR-02, FR-08… (cut) (done)
- R1-T01 [test] A source body equal to the path of an existing local file is reported as an unreadable source and that file is not read (FR-04, INV-05) — 'engine/tests/test_normalize.py' (done)
- R1-T02 [impl] Parse source bytes through an in-memory stream so feedparser never opens them as a path (FR-04) — 'engine/src/feed_engine/normalize.py' (done)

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

Exceptions to an architecture decision, recorded by a person:

- None.

## Verification

### Run 1 of 2: PASS

Review loop 0, at commit `a44b2da1a66545583b852a9dab213898f2eb0962`, recorded 2026-11-24T19:08:56+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `963464af73f3fc6822b73339bafec8b1dd9b1bf8f887f3e55a86d0c9880842e7`); evidence/previous-1/exit-codes.json (SHA-256 `e1615efa0d328281f28972f88d1b6349769e63b88f00c255295db99aae9a1c68`).
- AC-02 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `963464af73f3fc6822b73339bafec8b1dd9b1bf8f887f3e55a86d0c9880842e7`); evidence/previous-1/exit-codes.json (SHA-256 `e1615efa0d328281f28972f88d1b6349769e63b88f00c255295db99aae9a1c68`).
- AC-03 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `963464af73f3fc6822b73339bafec8b1dd9b1bf8f887f3e55a86d0c9880842e7`); evidence/previous-1/exit-codes.json (SHA-256 `e1615efa0d328281f28972f88d1b6349769e63b88f00c255295db99aae9a1c68`).
- AC-04 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `963464af73f3fc6822b73339bafec8b1dd9b1bf8f887f3e55a86d0c9880842e7`); evidence/previous-1/exit-codes.json (SHA-256 `e1615efa0d328281f28972f88d1b6349769e63b88f00c255295db99aae9a1c68`).
- AC-05 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `963464af73f3fc6822b73339bafec8b1dd9b1bf8f887f3e55a86d0c9880842e7`); evidence/previous-1/exit-codes.json (SHA-256 `e1615efa0d328281f28972f88d1b6349769e63b88f00c255295db99aae9a1c68`).
- AC-06 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `963464af73f3fc6822b73339bafec8b1dd9b1bf8f887f3e55a86d0c9880842e7`); evidence/previous-1/exit-codes.json (SHA-256 `e1615efa0d328281f28972f88d1b6349769e63b88f00c255295db99aae9a1c68`).
- AC-07 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `963464af73f3fc6822b73339bafec8b1dd9b1bf8f887f3e55a86d0c9880842e7`); evidence/previous-1/exit-codes.json (SHA-256 `e1615efa0d328281f28972f88d1b6349769e63b88f00c255295db99aae9a1c68`).
- R1 (matrix rule): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `963464af73f3fc6822b73339bafec8b1dd9b1bf8f887f3e55a86d0c9880842e7`); evidence/previous-1/exit-codes.json (SHA-256 `e1615efa0d328281f28972f88d1b6349769e63b88f00c255295db99aae9a1c68`).
- R2 (matrix rule): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `963464af73f3fc6822b73339bafec8b1dd9b1bf8f887f3e55a86d0c9880842e7`); evidence/previous-1/exit-codes.json (SHA-256 `e1615efa0d328281f28972f88d1b6349769e63b88f00c255295db99aae9a1c68`).
- R3 (matrix rule): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `963464af73f3fc6822b73339bafec8b1dd9b1bf8f887f3e55a86d0c9880842e7`); evidence/previous-1/exit-codes.json (SHA-256 `e1615efa0d328281f28972f88d1b6349769e63b88f00c255295db99aae9a1c68`).
- R4 (matrix rule): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `963464af73f3fc6822b73339bafec8b1dd9b1bf8f887f3e55a86d0c9880842e7`); evidence/previous-1/exit-codes.json (SHA-256 `e1615efa0d328281f28972f88d1b6349769e63b88f00c255295db99aae9a1c68`).

Other evidence files from this run:

- evidence/previous-1/contract-check.log (SHA-256 `708104b9dc084eab3481a5ee5959bf9d240f99d47377919a99048d20aaa28b04`)
- evidence/previous-1/driver.py (SHA-256 `d5f4fc870fd9aa77eaa89062cc44f5254d49bf2a02bd7d1be0637c7b379f6054`)
- evidence/previous-1/test-suite.log (SHA-256 `4e202990724a6a6a83a09ba72532a5e89357b71d7b8c6c0d890630284f0c2aab`)

### Run 2 of 2: PASS

Review loop 1, at commit `e6c8e5af7b6c5bd4178abd4f3fb9c8c65a8e419b`, recorded 2026-11-24T19:15:37+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `22120d91ca91238daa4ffb7350cf96772cca85b2de8b8eaf331639e5c29bc35d`); evidence/exit-codes.json (SHA-256 `717348f069e5e0b083ff68487126e56666e28ba0f011731b410b549d7bfa4fdd`).
- AC-02 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `22120d91ca91238daa4ffb7350cf96772cca85b2de8b8eaf331639e5c29bc35d`); evidence/exit-codes.json (SHA-256 `717348f069e5e0b083ff68487126e56666e28ba0f011731b410b549d7bfa4fdd`).
- AC-03 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `22120d91ca91238daa4ffb7350cf96772cca85b2de8b8eaf331639e5c29bc35d`); evidence/exit-codes.json (SHA-256 `717348f069e5e0b083ff68487126e56666e28ba0f011731b410b549d7bfa4fdd`).
- AC-04 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `22120d91ca91238daa4ffb7350cf96772cca85b2de8b8eaf331639e5c29bc35d`); evidence/exit-codes.json (SHA-256 `717348f069e5e0b083ff68487126e56666e28ba0f011731b410b549d7bfa4fdd`).
- AC-05 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `22120d91ca91238daa4ffb7350cf96772cca85b2de8b8eaf331639e5c29bc35d`); evidence/exit-codes.json (SHA-256 `717348f069e5e0b083ff68487126e56666e28ba0f011731b410b549d7bfa4fdd`).
- AC-06 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `22120d91ca91238daa4ffb7350cf96772cca85b2de8b8eaf331639e5c29bc35d`); evidence/exit-codes.json (SHA-256 `717348f069e5e0b083ff68487126e56666e28ba0f011731b410b549d7bfa4fdd`).
- AC-07 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `22120d91ca91238daa4ffb7350cf96772cca85b2de8b8eaf331639e5c29bc35d`); evidence/exit-codes.json (SHA-256 `717348f069e5e0b083ff68487126e56666e28ba0f011731b410b549d7bfa4fdd`).
- R1 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `22120d91ca91238daa4ffb7350cf96772cca85b2de8b8eaf331639e5c29bc35d`); evidence/exit-codes.json (SHA-256 `717348f069e5e0b083ff68487126e56666e28ba0f011731b410b549d7bfa4fdd`).
- R2 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `22120d91ca91238daa4ffb7350cf96772cca85b2de8b8eaf331639e5c29bc35d`); evidence/exit-codes.json (SHA-256 `717348f069e5e0b083ff68487126e56666e28ba0f011731b410b549d7bfa4fdd`).
- R3 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `22120d91ca91238daa4ffb7350cf96772cca85b2de8b8eaf331639e5c29bc35d`); evidence/exit-codes.json (SHA-256 `717348f069e5e0b083ff68487126e56666e28ba0f011731b410b549d7bfa4fdd`).
- R4 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `22120d91ca91238daa4ffb7350cf96772cca85b2de8b8eaf331639e5c29bc35d`); evidence/exit-codes.json (SHA-256 `717348f069e5e0b083ff68487126e56666e28ba0f011731b410b549d7bfa4fdd`).

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `30bb2841470168961e0e319320baa83918f6569ee889bcad3683f424697ed5c8`)
- evidence/driver.py (SHA-256 `9110b2fdd9baf4758bd491180537540f1b369e9a7016d2f6fa373faaa423ab0e`)
- evidence/probe.log (SHA-256 `53e9eb1a73fce19bf1c0199b9d682254fa52b698a8f1a9522d3b79f74fa4fec1`)
- evidence/probe.py (SHA-256 `0baef5797c0b3f47b19bcb9507f7f314acdfc141325d1b31f2ccc714a07e6b7e`)
- evidence/test-suite.log (SHA-256 `8b575dc326cf8ced988943fab85f233200645180183f566afcad0f4a0f69cb82`)

## Review

### Round 1: REJECTED

Risk tier Medium; 2 approvals, 2 needed; reviewed commit `a44b2da1a66545583b852a9dab213898f2eb0962`; decided 2026-11-24T19:10:59+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: REJECT

Findings:

- architecture, note, important: **CLI contract hard-codes 60 items while max_items is a free setting** contracts/cli/feed-engine-refresh.schema.json caps 'item_count' at maximum 60, but 'max_items' is read from feeds.yaml (engine/src/feed_engine/config.py: '_Settings.max_items: int', no bounds) and feed.schema.json allows up to 200 items. A reader who sets max_items to 100 gets a summary line that violates the contract (and the contract is documented as additive-only, so fixing it later is awkward). Likewise 'window_hours' and 'max_items' accept zero or negative values: a negative 'max_items' makes 'eligible[:max_items]' in selection.py silently drop the newest items from the wrong end. Consid… (cut) File: engine/src/feed_engine/config.py:38.
- architecture, note, nit: **Write failures are outside the documented exit codes** cli.py '_refresh' calls 'write_feed' unguarded. An unwritable --out (permission, a file where a folder should be) raises OSError and ends in a traceback with exit 1, while the contract documents only exit 0 and 2 and says exit 2 means nothing was written. Mapping OSError to '_refuse(...)' would keep the contract's promise. File: engine/src/feed_engine/cli.py:59.
- architecture, note, nit: **docs/architecture.md invokes 'python -m feed_engine refresh', but there is no __main__.py** The architecture document describes the engine CLI as 'python -m feed_engine refresh'; the package only exposes the 'feed-engine' console script (and 'python -m feed_engine.cli'). The scheduled refresh slice will want one of them to be the documented form. The plan does not list a __main__ module, so this is only a heads-up for SLICE-004. File: engine/src/feed_engine/cli.py:80.
- architecture, note, nit: **One-line-reason helper is written twice** config.py has '_one_line' and cli.py '_refuse' repeats the same '" ".join(text.split())' normalisation. A tiny shared helper (or having ConfigError messages already one line, as they are) would avoid the second copy. File: engine/src/feed_engine/cli.py:47.
- product, note, important: **INV-01 depends on feeds.yaml max_items, not on a hard 60 limit** select_items cuts to config.max_items, which load_config reads without any upper bound. The spec's assumptions say the 60 limit comes from feeds.yaml settings, and the shipped feeds.yaml says 60, so this matches the spec. But INV-01 says the file MUST NOT contain more than 60 items, and the new CLI contract caps item_count at maximum 60. If a reader raised max_items to 100, the summary line would violate its own contract (only feed.schema.json's 200 would still hold). Consider validating max_items <= 60 in config.py, or leave it as a known gap. Not a blocker because the spec assumption explic… (cut) Cites: INV-01. File: engine/src/feed_engine/config.py:38.
- product, note, nit: **An unwritable --out path is not covered by the contract's exit codes** The CLI contract says only 0 (written) and 2 (nothing written, one-line reason on stderr). write_feed in cli.py is called outside the try block, so an unwritable or invalid --out (permission denied, parent is a file) raises an OSError traceback and exits 1. Nothing is written (the temp file is cleaned up), so no data is harmed, but the exit code and the one-line reason promised for refusals do not hold for this case. No spec requirement covers it. File: engine/src/feed_engine/cli.py:59.
- product, note, nit: **The 'no message shown' assertions for R2 and R3 are weak** test_decision_matrix asserts not status.get('ai_note') and not status.get('config_note'). Those keys do not exist in the feed schema, so the assertions can never fail. The real protection is the sources_failing == [] assertion and the verifier's empty-stderr check for R2 and R3 in consumer-run.log, which together do show that nothing is reported. Consider asserting on the whole status dict instead. Cites: R2. File: engine/tests/test_decision_matrix.py:96.
- product, note, nit: **R2 case uses an entry missing both title and link, so each half is only covered by AC-07** The R2 cases build one entry with neither title nor link. Missing-title alone and non-web-link alone are proved by AC-07 (test_scenarios.py and the verifier's AC-07 run) and by test_normalize.py, so the requirement is covered. This is only a remark on where the coverage sits. File: no file.
- security, blocker, security, medium impact: **Untrusted source bytes are passed to feedparser.parse, which opens bytes as a local file path** normalize_source calls feedparser.parse(data) with the raw HTTP response body. In the installed feedparser (engine/.venv/.../feedparser/api.py, _open_resource, lines 118-121) any argument that is not a stream and not a URL str is first tried as open(argument, 'rb'); only if that fails is it treated as feed content. So a source whose response body is exactly a path, for example the bytes of a device file such as /dev/zero (no trailing newline), makes the refresh open and read that local file. /dev/zero or a FIFO reads without end, so one hostile or hijacked source can exhaust memory or hang th… (cut) Cites: ADR-0006. File: engine/src/feed_engine/normalize.py:73.
- security, note, important, security, low impact: **HttpFetcher reads the whole response with no size limit** fetch.py line 62 returns response.content after httpx.Client.get, which buffers the entire body. The 15-second timeout is per network operation, not total, so a slow or very large response from a source is read in full into memory and then handed to feedparser. A cap (stream the response and stop at a few MB, then fail that source with a one-line reason) would keep one bad source from starving the run. Not in the spec's requirements, so a note. File: engine/src/feed_engine/fetch.py:62.
- security, note, important: **Link filter accepts an upper-case scheme that feed.schema.json rejects** _is_web_link uses urlsplit, which lower-cases the scheme, so a link such as HTTP://example.com/a passes and is written to feed.json as is. contracts/feed.schema.json requires url to match ^https?:// (case-sensitive), so one such entry from a third-party feed makes the whole feed file invalid against the contract (ADR-0010) and may be refused by the web app. Checking the original string with a case-sensitive prefix, or normalizing the scheme to lower case before storing, would close it. Also, item urls have no length cap, unlike title and teaser. I could not confirm how the web app reacts to a… (cut) File: engine/src/feed_engine/normalize.py:38.
- security, note, nit: **Settings window_hours and max_items are not range-checked** config.py takes both as plain ints. max_items above 60 would break INV-01 (the CLI contract caps item_count at 60) and a negative value slices from the end of the list. The reader owns this file, so it is a misconfiguration, not an attack; a bound (1..60) in the Settings model would make INV-01 hold by construction. File: engine/src/feed_engine/config.py:40.

Security scan: nothing flagged.

### Round 2: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `e6c8e5af7b6c5bd4178abd4f3fb9c8c65a8e419b`; decided 2026-11-24T19:16:37+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, nit: **Plan task R1-T01 cites INV-05, which the spec does not define** plan.md task R1-T01 traces the new test to (FR-04, INV-05), but spec.json has no INV-05. The builder noticed and traced the test to FR-04 in its docstring, which is the right requirement, so nothing is wrong in the code. The plan line should name FR-04 only so the traceability check is not misleading in later rounds. File: engine/tests/test_normalize.py:42.
- product, note, nit: **New test docstring cites a requirement ID the spec does not define** The docstring of &lt;redacted> mentions that the revision task cited INV-05, which the spec does not define, and says FR-04 is the requirement proved. FR-04 (a source that does not hold a readable feed is listed as failing and the feed is still built) is the right trace; the parenthetical about INV-05 is only process noise and could be dropped. File: engine/tests/test_normalize.py.

Security scan: nothing flagged.

## Build

Revision 1 was the last build. Tests seen failing before their code was written: 15.

Overrides the builder recorded, each with its reason:

- None.

## Commits

- Approved by review: `e6c8e5af7b6c5bd4178abd4f3fb9c8c65a8e419b`
- Brought up to date with the main branch (at `3d0cc07f5b78a2c0c8af85a63e9ace2b638440a1`) and tested again: `97b136b906cc8babb222d0a24faf73985d51c0a8`
- This record was added on top of: `97b136b906cc8babb222d0a24faf73985d51c0a8`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
