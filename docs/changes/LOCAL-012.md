# Change record: LOCAL-012

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-012
- Title: SLICE-012: My subreddits' best posts are in the feed
- Slice: SLICE-012, revision 1
- Epic: EPIC-004
- Spec: specs/slices/SLICE-012-my-subreddits-best-posts-are-in-the-feed.md
- Risk tier: Medium
- App type: cli

## Why

> # Intent: My subreddits' best posts are in the feed
>
> - **Ticket:** LOCAL-012 (local)
> - **Slice:** SLICE-012 at specs/slices/SLICE-012-my-subreddits-best-posts-are-in-the-feed.md
> - **Mode:** Interactive (Product Studio, approved by a product manager)
> - **PRD:** PRD-01 (sha256 &lt;redacted>), lines 103-111
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** Reddit often blocks cloud servers, and several of the reader's interests live there.
> - **Who it is for:** Reader
> - **Success looks like:** The reader's subreddits' top posts appear, or the source is marked failing without breaking the feed.
>
> ## Goal ancestry
>
> - **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
> - **Epic:** EPIC-004: Reddit, safely
> - **Ticket:** LOCAL-012: My subreddits' best posts are in the feed
> - **Slice:** SLICE-012: Top-of-day posts from listed subreddits are fetched.
>
> ## Constraints
>
> - Automated checks must never contact Reddit (INV-01).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** It uses the reader's Reddit keys but changes no money, permissions or personal data.
>
> ## Deferred work
>
> - Showing text posts in the page without opening Reddit (SLICE-013)
> - Reddit pictures on cards (SLICE-015)

## Effects on shipped behaviour

Shipped rules read at commit `befb9b8a645828957c2f1ef333bc4b940dcfb35e`.

- None: this slice changes no shipped behaviour.

## Plan

Tasks, in the plan's order:

- T01 [test] A Reddit source loads from the source list: '{ id: reddit-steelers, kind: reddit, subreddit: steelers, min_score: 50 }' under topic 'steelers' becomes a 'Source' with id 'reddit-steelers', topic 'steelers', kind 'reddit', 'subreddit == "steelers"', 'min_score == 50', 'paywalled' false and url 'http… (cut) (done)
- T02 [impl] Load Reddit sources. The only lines this ticket adds to 'config.py' (LOCAL-014 changes config loading in parallel; nothing else in the file moves): in 'class Source', after 'kind: str = "feed"', add 'subreddit: str | None = None'; in 'class _RawSource', after 'prior: float = 0.0', add 'subreddit: s… (cut) (done)
- T03 [test] The feed file carries a post's kind, text, picture and thread: 'build_feed' given an 'Item' with 'kind="text"', a 4,000-character 'body', 'image="https://preview.example/p.jpg"' and 'thread_url="https://old.reddit.com/r/steelers/comments/abc/x/"' writes 'kind: "text"', 'body', 'image' and 'thread_u… (cut) (done)
- T04 [impl] 'Item' gains 'kind: str = "link"', 'body: str | None = None', 'image: str | None = None' and 'thread_url: str | None = None' (after 'also_covered_by', so every existing keyword construction still works); 'build_feed' writes '"kind": item.kind' instead of the fixed '"link"' and adds 'body', 'image'… (cut) (done)
- T05 [test] Reddit answers become items (pure parsing, no network). Saved examples: 'steelers-top-day.json' is a Listing with two 't3' posts — a link post "Film room: how the line held up in the fourth quarter" to 'https://steelersdepot.com/2026/11/film-room-line/', score 812, 'num_comments' 140, 'preview.imag… (cut) (done)
- T06 [impl] Add the Reddit adapter's parsing: 'feed_engine/sources/__init__.py' (package marker, docstring only) and 'feed_engine/sources/reddit.py' with 'parse_listing(source: Source, data: bytes) -> list[Item]' and 'parse_feed(source: Source, data: bytes) -> list[Item]', small pure functions per ADR-0006: ti… (cut) (done)
- T07 [test] Reaching Reddit, simulated with 'httpx.MockTransport' (ADR-0004). A shared stand-in in 'engine/tests/reddit_stand_in.py' builds the transport from the saved examples and records every request: 'POST https://www.reddit.com/api/v1/access_token' answers 'token.json' ('{"access_token": "test-token", "t… (cut) (done)
- T08 [impl] Add 'RedditCredentials' (frozen dataclass: client id and secret, with a 'repr' that hides the secret), 'credentials_from_env(env: Mapping[str, str]) -> RedditCredentials | None' and 'RedditReader(credentials: RedditCredentials | None, client: httpx.Client | None = None)' with 'posts(source) -> list… (cut) (done)
- T09 [test] One table-driven test of the decision matrix through 'run_refresh(config, fetcher, NOW, reddit=reader)', parameterized over all 4 cases of rules R1 to R3 (R1-1, R2-1, R3-1, R3-2). The source list has 'reddit-steelers' ('kind: reddit', 'subreddit: steelers', topic 'steelers') and 'example-blog' (top… (cut) (done)
- T10 [test] AC-01 Posts come in with their details: keys set up, the stand-in serving 'steelers-top-day.json', a refresh through 'run_refresh'; the link post appears with 'engagement == {"score": 812, "comments": 140}', 'kind == "link"' and its external url, and the text post appears with its score and comment… (cut) (done)
- T11 [test] AC-02 No keys falls back to the public feed: no credentials, the stand-in serving 'nfl-top-day.rss' for source 'reddit-nfl' ('subreddit: nfl', topic 'nfl'), a refresh through 'run_refresh'; the 5 posts' titles are exactly the feed's items from 'reddit-nfl', nothing is failing, and the stand-in saw… (cut) (done)
- T12 [test] AC-03 A refusal does not stop the refresh: keys set up, the stand-in refusing every request, and 'example-blog' served by the 'FakeFetcher'; after one 'run_refresh' the subreddit 'reddit-steelers' is listed in 'status.sources_failing' with its one-line reason, the blog's items are in the feed, and… (cut) (done)
- T13 [test] AC-04 Checks never contact Reddit: a new autouse fixture in 'conftest.py', 'no_reddit_keys', removes 'REDDIT_CLIENT_ID' and 'REDDIT_CLIENT_SECRET' from the environment for every test (the existing autouse guard already fails any 'httpx' request not sent through a 'MockTransport'); the scenario test… (cut) (done)
- T14 [test] The refresh command picks the way in: with '--sample-feeds' absent, 'REDDIT_CLIENT_ID=test-id' and 'REDDIT_CLIENT_SECRET=&lt;redacted> set, and 'feed_engine.cli.HttpFetcher' and 'feed_engine.cli.RedditReader' replaced by recorders (the blog read from a 'FakeFetcher', the reader returning no posts), 'm… (cut) (done)
- T15 [impl] Read Reddit in every refresh: 'run_refresh' gains 'reddit: RedditReader | None = None' and reads each source through one small helper — a feed source as today; a Reddit source through 'reddit.posts(source)' when a reader is given, otherwise 'parse_feed(source, fetcher.fetch(source))' (sample-feeds… (cut) (done)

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

Review loop 0, at commit `ce38a88e868ba8e4e16a142443fddd206feb33f4`, recorded 2026-12-02T01:59:12+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/exit-codes.json (SHA-256 `fa617f12515fc6cef990c3242fbc28d6a2e4be87776a76c1df499670766c7304`); evidence/reddit-run.log (SHA-256 `467da01b51cb20927fdb75cb603a46790884f2eb28f426f1983131ece5f68a5d`).
- AC-02 (scenario): pass. Evidence: evidence/exit-codes.json (SHA-256 `fa617f12515fc6cef990c3242fbc28d6a2e4be87776a76c1df499670766c7304`); evidence/reddit-run.log (SHA-256 `467da01b51cb20927fdb75cb603a46790884f2eb28f426f1983131ece5f68a5d`).
- AC-03 (scenario): pass. Evidence: evidence/exit-codes.json (SHA-256 `fa617f12515fc6cef990c3242fbc28d6a2e4be87776a76c1df499670766c7304`); evidence/reddit-run.log (SHA-256 `467da01b51cb20927fdb75cb603a46790884f2eb28f426f1983131ece5f68a5d`).
- AC-04 (scenario): pass. Evidence: evidence/exit-codes.json (SHA-256 `fa617f12515fc6cef990c3242fbc28d6a2e4be87776a76c1df499670766c7304`); evidence/reddit-run.log (SHA-256 `467da01b51cb20927fdb75cb603a46790884f2eb28f426f1983131ece5f68a5d`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/exit-codes.json (SHA-256 `fa617f12515fc6cef990c3242fbc28d6a2e4be87776a76c1df499670766c7304`); evidence/reddit-run.log (SHA-256 `467da01b51cb20927fdb75cb603a46790884f2eb28f426f1983131ece5f68a5d`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/exit-codes.json (SHA-256 `fa617f12515fc6cef990c3242fbc28d6a2e4be87776a76c1df499670766c7304`); evidence/reddit-run.log (SHA-256 `467da01b51cb20927fdb75cb603a46790884f2eb28f426f1983131ece5f68a5d`).
- R1 (matrix rule): pass. Evidence: evidence/exit-codes.json (SHA-256 `fa617f12515fc6cef990c3242fbc28d6a2e4be87776a76c1df499670766c7304`); evidence/reddit-run.log (SHA-256 `467da01b51cb20927fdb75cb603a46790884f2eb28f426f1983131ece5f68a5d`).
- R2 (matrix rule): pass. Evidence: evidence/exit-codes.json (SHA-256 `fa617f12515fc6cef990c3242fbc28d6a2e4be87776a76c1df499670766c7304`); evidence/reddit-run.log (SHA-256 `467da01b51cb20927fdb75cb603a46790884f2eb28f426f1983131ece5f68a5d`).
- R3 (matrix rule): pass. Evidence: evidence/exit-codes.json (SHA-256 `fa617f12515fc6cef990c3242fbc28d6a2e4be87776a76c1df499670766c7304`); evidence/reddit-run.log (SHA-256 `467da01b51cb20927fdb75cb603a46790884f2eb28f426f1983131ece5f68a5d`).

Shipped scenarios of neighbouring slices proven again, read at commit `5770bc5a262073e1e3396b0cd70eb36062ee9afa`:

- NEIGHBOUR-1: SLICE-001 AC-02 "A broken source does not stop the feed" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-001 AC-03 "Old items are left out" (this slice depends on it): pass.

Other evidence files from this run:

- evidence/configs/ac01-steelers-keys.yaml (SHA-256 `06e596701ad0cae486c0afe3056a232c5c00bd51d00bc8bbcd5b817c293becf5`)
- evidence/configs/ac02-nfl-nokeys.yaml (SHA-256 `b17fe434ebd692c3c59b721944fcb57213d1fdaf71839397893383ff1e0543e8`)
- evidence/configs/ac03-refused-keys.yaml (SHA-256 `96da9f656a7aae572bc58db0676dc5a80a7707120d9c052662e39270078cf4c2`)
- evidence/configs/extra-keys-api-refused-rss-ok.yaml (SHA-256 `b17fe434ebd692c3c59b721944fcb57213d1fdaf71839397893383ff1e0543e8`)
- evidence/configs/neighbour1-broken-source.yaml (SHA-256 `bd28b1009289a2228c477f5798d5702bd52fdcfa6f31b9db0453bdb1e1f0d1d8`)
- evidence/configs/neighbour2-old-items.yaml (SHA-256 `56af24d879266906599cdaaf9b698bee3a2cedea7fcf6e82b7ce5d49bc6693f1`)
- evidence/configs/r1-own-data.yaml (SHA-256 `c057f11a9941b3247a394b2be3712abcc761bf0e14f2fd7ecc954740d6ab71ad`)
- evidence/configs/r2-own-data.yaml (SHA-256 `d393a74dd489ea42cb27a18a3383fa55e80d0a7a5f64a7f3600ed227d71bfc6f`)
- evidence/configs/r3-refused-blankkeys.yaml (SHA-256 `96da9f656a7aae572bc58db0676dc5a80a7707120d9c052662e39270078cf4c2`)
- evidence/configs/r3-refused-nokeys.yaml (SHA-256 `96da9f656a7aae572bc58db0676dc5a80a7707120d9c052662e39270078cf4c2`)
- evidence/configs/state/items.json (SHA-256 `97f4a1581b62f0eb7e2e5eed767e293f70fc1ba932ab1e950dac56bc23ce542b`)
- evidence/contract-check.log (SHA-256 `e5354509eac6cae6784c45c4bd7d40784a8be4f14bc1cd3ca03d066331561935`)
- evidence/driver.py (SHA-256 `1dcf43f7a5cafdae5c76196e9fa49d0167856ee96c170b3313c508e43b605de4`)
- evidence/explore.log (SHA-256 `03da9928e9b3795741de02948feecc0c3127ccb27dac430c614f9cf3e2a50313`)
- evidence/explore.py (SHA-256 `9b63e9a2ed965fbfb80ae462b0c1d7a31ecef91b551e5e903f7371bc76a346a3`)
- evidence/out/ac01-steelers-keys-feed.json (SHA-256 `564163fb7c7a13630b264e1b26f6d1ba282db99b3d412d2b4c4df387208b4d3d`)
- evidence/out/ac02-nfl-nokeys-feed.json (SHA-256 `d5a73a7164e4b98b08db4a3e85e12093ef3fd0ab40360581301d54224489aae4`)
- evidence/out/ac03-refused-keys-feed.json (SHA-256 `a9f33d4cb032109ab8de12c5986b4cedcadf9291b020fb3757cdd9920ef357fb`)
- evidence/out/extra-keys-api-refused-rss-ok-feed.json (SHA-256 `d5a73a7164e4b98b08db4a3e85e12093ef3fd0ab40360581301d54224489aae4`)
- evidence/out/neighbour1-broken-source-feed.json (SHA-256 `dc4323362ebe418a3180f072db959aa0f13881910147e15f9eca2fbcda0a1026`)
- evidence/out/neighbour2-old-items-feed.json (SHA-256 `d2e60a297a2b392934c0478d1f736e16529498dc18cc6991efbd2e7c7e149baf`)
- evidence/out/r1-own-data-feed.json (SHA-256 `9a4f880a4f95979fbfa150121fe373746d00cb60d9d069a37b715ccebc5d698d`)
- evidence/out/r2-own-data-feed.json (SHA-256 `03e977fe989e907dab38eddcf4f020d7455511f8aee4dcacaf11d3a1b71f0d42`)
- evidence/out/r3-refused-blankkeys-feed.json (SHA-256 `a9f33d4cb032109ab8de12c5986b4cedcadf9291b020fb3757cdd9920ef357fb`)
- evidence/out/r3-refused-nokeys-feed.json (SHA-256 `a9f33d4cb032109ab8de12c5986b4cedcadf9291b020fb3757cdd9920ef357fb`)
- evidence/samples-old/age-source.xml (SHA-256 `39be7442b319e0a2350fbb7cf18f20895c0a2611685658f9711c5f22d9bee376`)
- evidence/standin.py (SHA-256 `7d002db8982518ed056148c1aca17fe4755b03643a77d7abd417710e9941824e`)
- evidence/test-suite.log (SHA-256 `cbb81c0bcf3f1d5dfe4c41e598687ed84f1f8b91d8ca51280ae3568a1ef0092e`)

## Review

### Round 1: APPROVED

Risk tier Medium; 2 approvals, 2 needed; reviewed commit `ce38a88e868ba8e4e16a142443fddd206feb33f4`; decided 2026-12-02T02:00:47+00:00.

Votes:

- architecture: REJECT
- product: APPROVE
- security: APPROVE

Findings:

- architecture, blocker: **Over-limit Reddit values are bounded in code but never tested through run_refresh or the CLI** CLAUDE.md 'Bound what comes from outside' requires that when code reads a size, count, number or duration from a network response it applies an explicit limit, and that a test sends a value over that limit through the public entry point (run_refresh or the CLI) and asserts the refresh still completes. sources/reddit.py reads score and num_comments from Reddit's answer and limits them with MAX_COUNT = 999_999_999 in _count (lines 43 and 64-68), and reads the answer body through the 5 MB cap in read_url. A search of engine/tests/test_slice012_*.py finds no test that gives a post a score or comm… (cut) Cites: CLAUDE.md rule: Bound what comes from outside. File: engine/src/feed_engine/sources/reddit.py:43.
- architecture, note, nit: **Five private names are imported across modules from normalize.py** sources/reddit.py imports _REMOVED_MARKS, _is_picture, _is_web_link, _lower_case_scheme and _published_at from feed_engine.normalize. Reuse is right (no copy), but underscore-prefixed names are that module's internals; renaming any of them will now break a second module. Consider exposing them without the underscore, or moving them to a small shared module. File: engine/src/feed_engine/sources/reddit.py:26.
- architecture, note, nit: **Item kind is inferred from thread_url inside _make_item** _make_item sets kind to 'text' when thread_url is set, so the two fields are coupled implicitly: a future caller that passes a thread_url for a link post would silently change its kind. Passing kind explicitly from _listing_item and _entry_item, where is_text is already known, would make the contract's kind rule visible at the call site. File: engine/src/feed_engine/sources/reddit.py:101.
- architecture, note, nit: **A Reddit source's url is 'never fetched' only because of how the CLI is wired** config.py gives a Reddit source the informational url https://old.reddit.com/r/&lt;subreddit>/, and the plan says it is never fetched. run_refresh's _read_source, when no reader is passed, calls fetcher.fetch(source) for a Reddit source, so any caller that supplies an HttpFetcher and no reader would fetch that HTML page and fail at parse_feed. cli._refresh avoids this, but the docstring of run_refresh only mentions sample feeds and fakes; naming the caveat there would help the next maintainer. File: engine/src/feed_engine/refresh.py:40.
- architecture, note, nit: **reddit.py holds two parsers, an HTML reader and the network reader in one 350-line module** The size is reviewable and the plan named this single file (ADR-0008 path), so this is not a defect; if a second adapter or the SLICE-013 text handling arrives, splitting the Atom parsing (_EntryContent and parse_feed) from the reader would keep the module easy to test. File: engine/src/feed_engine/sources/reddit.py:188.
- product, note, important: **With keys, an API failure's reason is lost when the public feed also fails** RedditReader.posts swallows the API's FetchError/SourceUnreadable and then reports only the public-feed error in the failure reason. For a reader with keys whose token &lt;redacted> wrong (401 at the token &lt;redacted> and whose RSS is blocked (403), sources_failing shows only 'HTTP status 403', which hides that the keys themselves are being refused. The spec gives no message text, so this is not a spec break; worth knowing for the reader who has to debug a failing subreddit. File: engine/src/feed_engine/sources/reddit.py:342.
- product, note, nit: **AC-04 evidence only exercises tests whose names contain 'reddit'** The verifier ran 'pytest -k reddit' (19 tests) under a socket recorder. The slice012 tests are named slice012, so the selection likely catches them through file or fixture names only; the project's own autouse guard in conftest.py is what covers the rest of the suite. The recorder was shown to work with a probe lookup, so the evidence is sound for what it ran. File: no file.
- security, note, important, security, low impact: **Deeply nested JSON from Reddit escapes the failing-source handling and aborts the refresh** parse_listing catches only ValueError, KeyError and TypeError around json.loads, and _access_token catches FetchError, ValueError, KeyError and TypeError. A 200 answer (under the 5 MB cap) made of a few thousand nested brackets makes json.loads raise RecursionError, which is a RuntimeError and not a ValueError (checked with a 100,000-bracket string). Nothing in RedditReader.posts or refresh._read_source catches it, so one malformed Reddit answer ends the whole run with a traceback instead of marking r/&lt;sub> failing and continuing, which FR-04 and AC-03 describe for a refusal. It needs a misbe… (cut) Cites: FR-04. File: engine/src/feed_engine/sources/reddit.py:177.
- security, note, important: **reddit.com link rewrite covers only five hosts, so other Reddit hosts can still reach the app** ADR-0008 says any other reddit.com URL is rewritten to old.reddit.com, but _REDDIT_HOSTS is the fixed set reddit.com, www., new., m. and np. Hosts such as fr.reddit.com or other language subdomains, i.reddit.com, out.reddit.com, and Reddit's own redd.it short links in a link post's external URL, pass through unchanged and may open the Reddit app on iOS, which the ADR exists to prevent. The plan chose this list on purpose and the ADR itself leaves the on-device behaviour as an open point, so I did not block. Consider matching any host equal to or ending in .reddit.com, and deciding what to do… (cut) File: engine/src/feed_engine/sources/reddit.py:45.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 10.

Overrides the builder recorded, each with its reason:

- None.

## Commits

- Approved by review: `ce38a88e868ba8e4e16a142443fddd206feb33f4`
- This record was added on top of: `ce38a88e868ba8e4e16a142443fddd206feb33f4`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
