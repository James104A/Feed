# Change record: LOCAL-015

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-015
- Title: SLICE-015: Cards show pictures
- Slice: SLICE-015, revision 1
- Epic: EPIC-005
- Spec: specs/slices/SLICE-015-cards-show-pictures.md
- Risk tier: High
- App type: web

## Why

> # Intent: Cards show pictures
>
> - **Ticket:** LOCAL-015 (local)
> - **Slice:** SLICE-015 at specs/slices/SLICE-015-cards-show-pictures.md
> - **Mode:** Interactive (Product Studio, approved by a product manager)
> - **PRD:** PRD-01 (sha256 &lt;redacted>), lines 126-130
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** Text-only cards feel like a list of links, not something pleasant to open.
> - **Who it is for:** Reader
> - **Success looks like:** Most cards show a picture and the page never jumps while they load.
>
> ## Goal ancestry
>
> - **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
> - **Epic:** EPIC-005: Polish
> - **Ticket:** LOCAL-015: Cards show pictures
> - **Slice:** SLICE-015: Cards show thumbnails or topic placeholders.
>
> ## Constraints
>
> - Picture lookups are limited per refresh (INV-01).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Presentation only. (Product proposed Low; product-sourced work is reviewed at Medium or above.)
>
> ## Deferred work
>
> - A full-screen picture viewer (SLICE-024)

## Effects on shipped behaviour

Shipped rules read at commit `a09c96c8c4f681c453cb8121e8c817c17f58c02d`.

- None: this slice changes no shipped behaviour.

## Plan

Tasks, in the plan's order:

- T01 [test] The state file keeps preview lookups. A saved state with 'previews' loads back equal and validates against 'contracts/data/engine-state.schema.json'. A state with no previews is written without a 'previews' key, exactly as today. A malformed 'previews' value (wrong type, a bad item id, an 'image' t… (cut) (done)
- T02 [impl] Add a frozen 'Preview(looked_up_at, image)' dataclass and a 'previews: dict[ItemId, Preview]' field (default empty) to 'State'. 'load_state' takes 'previews' out of the document and validates it on its own, so a bad value reads as empty and never empties the rest. '_document' writes 'previews' only… (cut) (done)
- T03 [test] An article page is read within limits. Through 'httpx.MockTransport', never the network: 'HttpFetcher.fetch_page(url)' returns at most the first 512 KB of a longer page without raising; answers a non-200 status, a time-out or a failed connection with 'FetchError'; sends the engine's User-Agent; fol… (cut) (done)
- T04 [impl] Give 'read_url' keyword-only 'max_bytes', 'timeout' and 'cut_at_cap' arguments whose defaults are today's values, so every shipped caller behaves as before. Add 'HttpFetcher.fetch_page(url)' (512 KB, cut at the cap, 5 seconds) and a 'runtime_checkable' 'PageFetcher' protocol. — 'engine/src/feed_eng… (cut) (done)
- T05 [test] Finding and looking up preview pictures, as units. 'find_preview(page, page_url)' returns the first 'og:image' meta (by 'property' or 'name', any case) with entities decoded and whitespace stripped, resolved against the page URL; it returns None for no tag, an empty value, a scheme other than http(… (cut) (done)
- T06 [impl] The preview lookup module: an 'og:image' finder built on the standard library's 'html.parser', decoding at most the 512 KB read; 'look_up_previews' with 'MAX_PREVIEW_LOOKUPS = 60', 'MAX_LOOKUP_SECONDS = 60' and 'MAX_PREVIEW_URL_CHARS = 2048'; 'prune_previews'. Side effects (page fetching, the clock… (cut) (done)
- T07 [test] One table-driven test of the decision matrix through 'run_refresh': rules R1 to R4, 8 cases (R1-1 to R1-4, R2-1, R3-1, R4-1, R4-2). Each case builds one feed item with or without its own picture, a state with or without an earlier lookup (holding a picture or None), and a fake page fetcher whose ar… (cut) (done)
- T08 [test] AC-02: an item with no picture whose article has a preview, refreshed twice with the same state through 'run_refresh'. The page is fetched once, and both feeds show the preview as the item's 'image'. — 'engine/tests/test_slice015_scenarios.py' (AC-02, FR-02, INV-02) (done)
- T09 [test] AC-04: 90 eligible items with no pictures through 'run_refresh', with the setting that allows the most items. At most 60 pages are fetched, the refresh completes, and the feed is valid. — 'engine/tests/test_slice015_scenarios.py' (AC-04, INV-01) (done)
- T10 [test] Values from outside are bounded through the public entry point 'run_refresh' (CLAUDE.md, "Bound what comes from outside"). Each case asserts the refresh completes, the feed is valid, and the item has no 'image': a page whose 'og:image' comes after the first 512 KB; an 'og:image' of 2,049 characters… (cut) (done)
- T11 [test] The command looks pictures up and keeps them. A live 'refresh' (no '--sample-feeds'), with 'feed_engine.cli.HttpFetcher' replaced by a fake that serves the blog and article pages, writes the preview into 'feed.json' and a 'previews' entry into 'state/items.json' that is valid against the state cont… (cut) (done)
- T12 [impl] Wire the lookup into the refresh. 'run_refresh' takes an optional 'pictures' argument (the page fetcher, the state and the clock; None looks nothing up, as today). After ranking, it looks up the published items, sets the found pictures on them before 'build_feed', and prunes the previews against th… (cut) (done)
- T13 [test] The picture box, as a component. 'pictureOf(item)' returns the item's 'image' only when it is a string of at most 2048 characters that parses as an absolute http(s) URL; otherwise null ('javascript:', 'data:', relative, overlong, missing, null, not a string). 'Thumbnail' with a picture renders an '… (cut) (done)
- T14 [impl] 'pictureOf' and the 'Thumbnail' component. The box is a 'relative' element with Tailwind's 'aspect-video' and 'overflow-hidden'; the image is 'absolute inset-0 h-full w-full object-cover'; the placeholder uses the existing 'bg-muted' and 'text-muted-foreground' tokens. No theme or token &lt;redacted>… (cut) (done)
- T15 [test] AC-03: the page renders a feed (validated against 'contracts/feed.schema.json' with 'feedSchemaErrors', ADR-0011) holding an item in topic 'ai', labelled AI, with no picture. Its card shows the AI placeholder, and no 'img'. A second item with a picture shows its lazy thumbnail. The card's link is s… (cut) (done)
- T16 [test] AC-01 in a phone browser, against the built site. Fixture 'feed.json' with 12 items, the first with the picture 'https://example.com/a.jpg', the last with another picture and one item with a picture that fails. Pictures are served by 'page.route' from a small PNG made in the test, with the first de… (cut) (done)
- T17 [impl] Show the picture box at the top of every card: 'FeedCard' renders '&lt;Thumbnail picture={pictureOf(item)} topic={item.topic} topicLabel={topicLabel} />' above the card's text. No other web file changes; 'App.tsx', the footer, the theme and 'feed.ts' are untouched. — 'web/src/features/feed/FeedCard.ts… (cut) (done)
- R1-T01 [impl] Merge fix: LOCAL-013's decision-matrix test counts three children in a card's content, and the picture box was one of them. Render the Thumbnail as its own block above the card's content (in the Card, not in CardContent), keeping the same padding, so that test passes again and every card still show… (cut) (done)
- R1-T02 [refactor] Review blocker 1 (Reuse before you copy): move state_validator, one FakePages (per-URL pages or a default page, optional seconds per fetch and a fake clock), blank_state, article, post, the shared constants and a distinct-title entries builder into one shared helper module engine/tests/shared_scaff… (cut) (done)
- R1-T03 [test] Review blocker 4 (Bound what comes from outside, time spent): a page that answers 200 and then trickles a byte every few seconds is cut off at 5 seconds per page. Through run_refresh and the real HttpFetcher over a mock transport whose stream advances an injected clock 4 seconds per chunk: the look… (cut) (done)
- R1-T04 [impl] Give HttpFetcher an injected monotonic clock (default time.monotonic) and give read_url a total_seconds deadline checked on each chunk of the streaming loop (iterating the response without re-chunking, so a trickle is seen); fetch_page passes 5 seconds as the total deadline and a late page is a Fet… (cut) (done)
- R1-T05 [test] Review blocker 5 (R1): a picture in an RSS/Atom entry's own feed is the item's image. Units: enclosure of an image type, media:content of an image type or medium, media:thumbnail are read (first usable wins, enclosure then media:content then media:thumbnail); a non-image enclosure, javascript:, dat… (cut) (done)
- R1-T06 [impl] Read an RSS/Atom entry's own picture through the existing feedparser parsing as Item.image: normalize.py gets one bounded picture-link cleaner (unescape, strip, http(s) with a host, at most 2048 characters) that the Reddit reader's _clean_image is replaced by, so it is not written twice (R1, FR-01,… (cut) (done)
- R1-T07 [test] Review note on prune_previews (INV-02): an entry older than 72 hours is kept while its item may still be in the window. Through run_refresh with window_hours 168: refresh 1 looks the item up, refresh 2 (80 hours later) has its source fail, refresh 3 has the source back with the item still in the wi… (cut) (done)
- R1-T08 [impl] prune_previews takes the setting's window_hours (default 72, today's behaviour) and keeps an entry younger than the longer of 72 hours and the window, since its item cannot be older than its lookup; run_refresh passes config.window_hours (INV-02) — 'engine/src/feed_engine/previews.py', 'engine/src/… (cut) (done)
- R1-T09 [test] Review blocker 2 (ADR-0010, ADR-0011): web/e2e/fixtures/feed-slice015.json validates against contracts/feed.schema.json with feedSchemaErrors, like the other e2e fixtures (FR-01, AC-01) — 'web/src/features/feed/slice015-fixture.test.ts' (done)
- R1-T10 [refactor] Review blocker 3 (ADR-0010): declare image?: string | null on FeedItem, like also_covered_by, and read item.image in pictureOf with its existing run-time check and no cast (FR-01, INV-03) — 'web/src/features/feed/feed.ts', 'web/src/features/feed/picture.ts' (done)
- R2-T01 [refactor] Round-2 finding 1 (tests): move the BLOG source and its Config, and the RSS/Atom picture-feed builders, into shared_scaffolding.py and conftest.py (entry specs take optional extra markup); delete the copies in the SLICE-015 tests (FR-01, INV-01) — 'engine/tests/conftest.py', 'engine/tests/shared_sc… (cut) (done)
- R2-T02 [test] Round-2 finding 2 (test first): through run_refresh, a page that sends empty chunks, a gzip body of empty stored blocks, slow headers or a redirect chain is cut off at a wall-clock deadline and the item gets no image (INV-01, FR-03) — 'engine/tests/test_slice015_wall_clock.py' (done)
- R2-T03 [impl] Round-2 finding 2: fetch_page runs in a daemon worker and the caller waits on the injected clock up to the 5 s page deadline, then closes the response and treats the page as failed (INV-01, FR-03) — 'engine/src/feed_engine/fetch.py' (done)
- R2-T04 [test] Round-2 finding 1 (test first): https://user@/a.jpg and https://:80/a.jpg (a netloc but no host) are refused as a picture from both a feed and an article page (FR-01, FR-03) — 'engine/tests/test_slice015_picture_rule.py' (done)
- R2-T05 [impl] Round-2 finding 1: one picture-link rule (clean_picture_link, checking hostname, one 2048 constant) in normalize.py, used by previews.py instead of its own copy (FR-01, FR-03) — 'engine/src/feed_engine/normalize.py', 'engine/src/feed_engine/previews.py' (done)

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

### Run 1 of 3: PASS

Review loop 0, at commit `c04179d7308d1a06bf3670b8b4868e178facc440`, recorded 2026-12-06T21:53:00+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-1/web-run.log (SHA-256 `9ebcdc61e6284b957bc5cdb594aaf96a100122598dcf3062abb35c6736b673b6`); evidence/previous-1/web-top-dark.png (SHA-256 `5e3f4c0c2ca70454b25a5598c83e9169343d6310053867c6acb4bc9e4a1f042a`); evidence/previous-1/web-top-light.png (SHA-256 `0c8e0b8254b7f8070bea29b193a40d21e5a951e0204d31af9a0c4448c111e694`).
- AC-02 (scenario): pass. Evidence: evidence/previous-1/engine-feed-run1.json (SHA-256 `e9757f4e57f0a661cb9a0437b0ec1fe15d2ec11a6f487f52cb70a878b20eb336`); evidence/previous-1/engine-feed-run2.json (SHA-256 `e9757f4e57f0a661cb9a0437b0ec1fe15d2ec11a6f487f52cb70a878b20eb336`); evidence/previous-1/engine-run.log (SHA-256 `62259398b901f0fd707918cd7d90aca31d2c42afe75a790cbe1c0deb33b09536`); evidence/previous-1/engine-state-run1.json (SHA-256 `b7e37a59b5b7513b4fd6764de55cb1fbfea45ff8e7215aefc8c6177bf9762d61`).
- AC-03 (scenario): pass. Evidence: evidence/previous-1/web-run.log (SHA-256 `9ebcdc61e6284b957bc5cdb594aaf96a100122598dcf3062abb35c6736b673b6`); evidence/previous-1/web-top-dark.png (SHA-256 `5e3f4c0c2ca70454b25a5598c83e9169343d6310053867c6acb4bc9e4a1f042a`); evidence/previous-1/web-top-light.png (SHA-256 `0c8e0b8254b7f8070bea29b193a40d21e5a951e0204d31af9a0c4448c111e694`).
- AC-04 (scenario): pass. Evidence: evidence/previous-1/engine-feed-bulk.json (SHA-256 `f54789c89ef631856d2e4c6d9015be86f811a541dfaa0af24999791879665df8`); evidence/previous-1/engine-run.log (SHA-256 `62259398b901f0fd707918cd7d90aca31d2c42afe75a790cbe1c0deb33b09536`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/previous-1/web-neighbour-light.png (SHA-256 `3c0f535165905928b327ba10e5b2e88f8889a3c0ba6b8ea292a3627da18d8f3c`); evidence/previous-1/web-run.log (SHA-256 `9ebcdc61e6284b957bc5cdb594aaf96a100122598dcf3062abb35c6736b673b6`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/previous-1/web-neighbour-dark.png (SHA-256 `cdf01e84f5200ab0062ca2d2b57d9affd08089f56e9e2f5ae9db0a9b5b86cd22`); evidence/previous-1/web-run.log (SHA-256 `9ebcdc61e6284b957bc5cdb594aaf96a100122598dcf3062abb35c6736b673b6`); evidence/previous-1/web-top-dark.png (SHA-256 `5e3f4c0c2ca70454b25a5598c83e9169343d6310053867c6acb4bc9e4a1f042a`).
- R1 (matrix rule): pass. Evidence: evidence/previous-1/web-run.log (SHA-256 `9ebcdc61e6284b957bc5cdb594aaf96a100122598dcf3062abb35c6736b673b6`); evidence/previous-1/web-top-light.png (SHA-256 `0c8e0b8254b7f8070bea29b193a40d21e5a951e0204d31af9a0c4448c111e694`).
- R2 (matrix rule): pass. Evidence: evidence/previous-1/engine-run.log (SHA-256 `62259398b901f0fd707918cd7d90aca31d2c42afe75a790cbe1c0deb33b09536`); evidence/previous-1/engine-state-run1.json (SHA-256 `b7e37a59b5b7513b4fd6764de55cb1fbfea45ff8e7215aefc8c6177bf9762d61`); evidence/previous-1/web-run.log (SHA-256 `9ebcdc61e6284b957bc5cdb594aaf96a100122598dcf3062abb35c6736b673b6`).
- R3 (matrix rule): pass. Evidence: evidence/previous-1/engine-run.log (SHA-256 `62259398b901f0fd707918cd7d90aca31d2c42afe75a790cbe1c0deb33b09536`); evidence/previous-1/engine-state-run1.json (SHA-256 `b7e37a59b5b7513b4fd6764de55cb1fbfea45ff8e7215aefc8c6177bf9762d61`); evidence/previous-1/web-top-light.png (SHA-256 `0c8e0b8254b7f8070bea29b193a40d21e5a951e0204d31af9a0c4448c111e694`).
- R4 (matrix rule): pass. Evidence: evidence/previous-1/engine-feed-run2.json (SHA-256 `e9757f4e57f0a661cb9a0437b0ec1fe15d2ec11a6f487f52cb70a878b20eb336`); evidence/previous-1/engine-run.log (SHA-256 `62259398b901f0fd707918cd7d90aca31d2c42afe75a790cbe1c0deb33b09536`).

Shipped scenarios of neighbouring slices proven again, read at commit `3c7792ac55983f556afb3f395fd2dbbce2245493`:

- NEIGHBOUR-1: SLICE-002 AC-01 "The reader sees readable cards on a phone" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-016 AC-01 "Dark mode follows the phone" (a recently shipped slice of the same epic): pass.

Other evidence files from this run:

- evidence/previous-1/contract-check.log (SHA-256 `d12ce7d8e8a826a425d57614250d8e4845ad68332c75efeb1792fb6db937e08a`)
- evidence/previous-1/dist-verify/assets/main-B7wQMCIG.css (SHA-256 `bf3ee8e83a5178fcd619a31c1e7fb9f85ec2568daa83f32747dbe53cdfc36f48`)
- evidence/previous-1/dist-verify/assets/main-CbIuUCJs.js (SHA-256 `1b396a801aca8ff658accb7a9abfcd4bd1505d81891a17fbffcf56d213bb9351`)
- evidence/previous-1/dist-verify/icons/icon-192.png (SHA-256 `0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38`)
- evidence/previous-1/dist-verify/icons/icon-512.png (SHA-256 `3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed`)
- evidence/previous-1/dist-verify/index.html (SHA-256 `4ba9012e7f5d92541e60ea7312a91ae0ea0b19ed49ea414a8d90da30f6b665e6`)
- evidence/previous-1/dist-verify/manifest.webmanifest (SHA-256 `f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810`)
- evidence/previous-1/dist-verify/sw.js (SHA-256 `4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b`)
- evidence/previous-1/engine_driver.py (SHA-256 `441ed23a43b7dfe5696c6b7b3ae8880c96d2f9984e0c91dfb37800aade8e5af0`)
- evidence/previous-1/&lt;email> (SHA-256 `e6f43a8b73f93f6122794c4a883d8b7ec297bcdb79c4dd8fcf7db016d672e8a4`)
- evidence/previous-1/&lt;email> (SHA-256 `c891db44b25511e0cd08b5dfc9027707ec6339033ae9931c971eb849002039f2`)
- evidence/previous-1/test-suite.log (SHA-256 `a4b1e9d9e4bdde7b20250e352596ab6ebb0f238fcc337c005284cc3027dad412`)
- evidence/previous-1/web-after-scroll-top-dark.png (SHA-256 `5e3f4c0c2ca70454b25a5598c83e9169343d6310053867c6acb4bc9e4a1f042a`)
- evidence/previous-1/web-after-scroll-top-light.png (SHA-256 `0c8e0b8254b7f8070bea29b193a40d21e5a951e0204d31af9a0c4448c111e694`)
- evidence/previous-1/web-full-dark.png (SHA-256 `636db1717e8ed0d0f8ef9c541983d1be6514de952471073e9d58f84803257ec8`)
- evidence/previous-1/web-full-light.png (SHA-256 `d242dc344b336a60bedd8c40df05be59edbe8a8451a0bef80364b5d73844635c`)
- evidence/previous-1/web-mid-dark.png (SHA-256 `63239cdae65a68a2f7fb2a80483b4b0fc11db89c00c9c7f18e1161c03690e855`)
- evidence/previous-1/web-mid-light.png (SHA-256 `f2976da652737b963775f1d2a45a202458a27aed7f0e454df373107828c697cd`)
- evidence/previous-1/web_driver.js (SHA-256 `bd1d76a38fbe40979f4168f2c672c24658a0d16b4e1034752ae1e5d81733004b`)
- evidence/previous-1/web_runner.py (SHA-256 `0fa0b782d384e9a995178f68d6454a69673d59af4f451658f77a2ac239ed44f8`)

### Run 2 of 3: PASS

Review loop 1, at commit `b1418938e36a9fd804bb2e16cd53ca8f562bbe8e`, recorded 2026-12-06T23:59:40+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-2/web-dark-02-loaded.png (SHA-256 `106e13ce57b75bdb60849a3c534195c4fce21aff96e11a05e088f2662c5003ff`); evidence/previous-2/web-run.log (SHA-256 `c56f08a9c96477a08277bbf095f89c7c6ba007358567717be7d89025858739d3`).
- AC-02 (scenario): pass. Evidence: evidence/previous-2/engine-run.log (SHA-256 `6dd6bf04c737a193f61b95c10c93b8396c5f82536ede2d5cfb671aa6652b11e6`).
- AC-03 (scenario): pass. Evidence: evidence/previous-2/web-dark-02-loaded.png (SHA-256 `106e13ce57b75bdb60849a3c534195c4fce21aff96e11a05e088f2662c5003ff`); evidence/previous-2/web-light-02-loaded.png (SHA-256 `ce62b0d660841f06a519865fd802dbdc1ab0fa7de365111e986f9894d4766997`); evidence/previous-2/web-run.log (SHA-256 `c56f08a9c96477a08277bbf095f89c7c6ba007358567717be7d89025858739d3`).
- AC-04 (scenario): pass. Evidence: evidence/previous-2/engine-run.log (SHA-256 `6dd6bf04c737a193f61b95c10c93b8396c5f82536ede2d5cfb671aa6652b11e6`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/previous-2/web-neighbour1-dark.png (SHA-256 `811496d09066599322b87b06348c47f4a730ca2d18493b7ba8cbbf3bf9270dff`); evidence/previous-2/web-neighbour1-light.png (SHA-256 `2296177c9376054d972b69239f7116cbe643200a788271615af58feeeefa635a`); evidence/previous-2/web-run.log (SHA-256 `c56f08a9c96477a08277bbf095f89c7c6ba007358567717be7d89025858739d3`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/previous-2/contrast.log (SHA-256 `47cadc607bbd28c428cf4eda0d28c11199a53f27a5a17fc3b68ac38843246a26`); evidence/previous-2/web-dark-02-loaded.png (SHA-256 `106e13ce57b75bdb60849a3c534195c4fce21aff96e11a05e088f2662c5003ff`); evidence/previous-2/web-run.log (SHA-256 `c56f08a9c96477a08277bbf095f89c7c6ba007358567717be7d89025858739d3`).
- R1 (matrix rule): pass. Evidence: evidence/previous-2/engine-run.log (SHA-256 `6dd6bf04c737a193f61b95c10c93b8396c5f82536ede2d5cfb671aa6652b11e6`); evidence/previous-2/web-run.log (SHA-256 `c56f08a9c96477a08277bbf095f89c7c6ba007358567717be7d89025858739d3`).
- R2 (matrix rule): pass. Evidence: evidence/previous-2/engine-run.log (SHA-256 `6dd6bf04c737a193f61b95c10c93b8396c5f82536ede2d5cfb671aa6652b11e6`).
- R3 (matrix rule): pass. Evidence: evidence/previous-2/engine-run.log (SHA-256 `6dd6bf04c737a193f61b95c10c93b8396c5f82536ede2d5cfb671aa6652b11e6`); evidence/previous-2/web-run.log (SHA-256 `c56f08a9c96477a08277bbf095f89c7c6ba007358567717be7d89025858739d3`).
- R4 (matrix rule): pass. Evidence: evidence/previous-2/engine-run.log (SHA-256 `6dd6bf04c737a193f61b95c10c93b8396c5f82536ede2d5cfb671aa6652b11e6`).

Shipped scenarios of neighbouring slices proven again, read at commit `3c7792ac55983f556afb3f395fd2dbbce2245493`:

- NEIGHBOUR-1: SLICE-002 AC-01 "The reader sees readable cards on a phone" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-016 AC-01 "Dark mode follows the phone" (a recently shipped slice of the same epic): pass.

Other evidence files from this run:

- evidence/previous-2/bad-0as9wwg8/feed.json (SHA-256 `9397867d1093583b317468dd1b7b75913a74e326291beaa9aa6a1ff74ad63392`)
- evidence/previous-2/bad-0as9wwg8/feeds.yaml (SHA-256 `5c6febf07f5c46de85dfad61a2396cbc62e983969f4602dc849bd5071a37da3e`)
- evidence/previous-2/bad-0as9wwg8/state/items.json (SHA-256 `fad542a25dce75c03e7be9da07b15c7b240d344832ec05120980cf95ca0d98f0`)
- evidence/previous-2/bulk-c5752lby/feed.json (SHA-256 `4981c0484d1e89d910307f9fbe1afebeded335154d62684c9bb3abd6f18fbe9b`)
- evidence/previous-2/bulk-c5752lby/feeds.yaml (SHA-256 `a007232535c4f26dcc64c046fcb92bba13874f89d7b636d0b8110c165361c8eb`)
- evidence/previous-2/bulk-c5752lby/state/items.json (SHA-256 `d37a3357592183744933424fc656cfbf5022d50dc0ec08b9d1aed9104fb44c0f`)
- evidence/previous-2/contract-check.log (SHA-256 `5635d4efe10b658cb966db53bb8c52b538738e113ff8ac987b99037525f43fbe`)
- evidence/previous-2/contrast_check.js (SHA-256 `b62f238859075410a11f1bdd2404b6e1d986ca5fb9215f82d04856183ecfa67a`)
- evidence/previous-2/contrast_driver.py (SHA-256 `60dd6b6707b0d4618193e2fa485c7a758f7c78a1b30871ea5782e7b62988aaaa`)
- evidence/previous-2/dist-verify/assets/main-27qRCWOl.js (SHA-256 `359895f1729278542e89f56398de364e68801f837cbcc3dde6181b629176ef4d`)
- evidence/previous-2/dist-verify/assets/main-CRkldgsi.css (SHA-256 `b0330f600912a458acde8f422c68d35251ea5a590c326b09ac6391dbfb2b362a`)
- evidence/previous-2/dist-verify/icons/icon-192.png (SHA-256 `0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38`)
- evidence/previous-2/dist-verify/icons/icon-512.png (SHA-256 `3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed`)
- evidence/previous-2/dist-verify/index.html (SHA-256 `7738d6ebf258d18bd0b0042f93bcd8c5a9159f84026400037cfd2966f1714fee`)
- evidence/previous-2/dist-verify/manifest.webmanifest (SHA-256 `f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810`)
- evidence/previous-2/dist-verify/sw.js (SHA-256 `4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b`)
- evidence/previous-2/engine_run.py (SHA-256 `93df5c15f1ba114a4b378996f053b4a506ef4723eed06f2712ad76e6f53bafea`)
- evidence/previous-2/lookup-jra_l_27/feed.json (SHA-256 `cd4fbf0fbed21d71a993e0a2e1ef009c026f9a44822eb0065075a7a512e8884d`)
- evidence/previous-2/lookup-jra_l_27/feeds.yaml (SHA-256 `4a488e40c3df236a86481d23601b0c89ea6328f2632a8ec595bef10d356c64e0`)
- evidence/previous-2/lookup-jra_l_27/state/items.json (SHA-256 `52f4a756c81598893b758caee99be60711ca9e0d6682f3db2cc710f5825ec178`)
- evidence/previous-2/many-wixeosy2/feed.json (SHA-256 `42ad21667789ad63bcbc53e6dfae25f6f61d5b57530a22420fb145df04d7c6b0`)
- evidence/previous-2/many-wixeosy2/feeds.yaml (SHA-256 `8dbc241512bf5352dc47937835be92eaacd8ca7a8b7cbf8561057f1efdd47243`)
- evidence/previous-2/many-wixeosy2/state/items.json (SHA-256 `90ff0e58848ef00a547343b69b0e332d3e555eecd91a0558717f522f953b9d8d`)
- evidence/previous-2/prune-ea14730u/feed.json (SHA-256 `9a02d4883871e1e1c0217722e121e380599da2846b7c1f7bad840ff2a8de6d90`)
- evidence/previous-2/prune-ea14730u/feeds.yaml (SHA-256 `f1a86a942d4a234f67067e266bb50e5a5364797e98fe595833c522e650b224ae`)
- evidence/previous-2/prune-ea14730u/state/items.json (SHA-256 `ef3bf7f196b6d147a7137ec9c71bda71052747636433a1aff850f605969b2f66`)
- evidence/previous-2/rssatom-rx1sn_cs/feed.json (SHA-256 `341c56da975e8e3782de7e6b395880c1581b5a06ca5a72da2af43e2e017bad2a`)
- evidence/previous-2/rssatom-rx1sn_cs/feeds.yaml (SHA-256 `1a6dc0559e67dc096da2c8c190ca8787dfdd4e0d867d6cbafd8f99affabf369d`)
- evidence/previous-2/rssatom-rx1sn_cs/state/items.json (SHA-256 `1af6ded762b1fcfb744a0e1ba975741dcd735d511d3bbcc72f8eed80e3abad56`)
- evidence/previous-2/slow-trickle.log (SHA-256 `993c11e84f3fc5595484027b8c23d66dbfc68a4ee390b3328925ef589c1d6dd4`)
- evidence/previous-2/slow1-oi_64h14/feed.json (SHA-256 `92bda9cd902bfccb4da84eca5d9ace47019779786f5f86a7abee3bcb44e58a0a`)
- evidence/previous-2/slow1-oi_64h14/feeds.yaml (SHA-256 `a66fa6df179a261e7411ea04ae30fe4b0c7557914974ba14bd28ce1f5d6ce684`)
- evidence/previous-2/slow1-oi_64h14/state/items.json (SHA-256 `d7640274a0029ac3f82104faa3b4169f2a581cc7528487d3427566b2fcd68d1b`)
- evidence/previous-2/slow20-a5aiq2l7/feed.json (SHA-256 `01d970589a547cabaf4e26eb00215e9fd362cf7e50c65eca3bfa28d5296f077f`)
- evidence/previous-2/slow20-a5aiq2l7/feeds.yaml (SHA-256 `07849a12e7e7e265d57c426bb2db4be85a20bc5d43e3a6af6678ee448cdebc0f`)
- evidence/previous-2/slow20-a5aiq2l7/state/items.json (SHA-256 `a8ec5b0ae2119ce161919e1b60686c496c684ec8e54d8e8df556d87ab460cdc8`)
- evidence/previous-2/slow_precise.py (SHA-256 `7d9cef6a13d66179a3ac6ccf9ecf8263db6f37ea7fbb1021c1292656121414ba`)
- evidence/previous-2/smoke-g6bjfg68/feed.json (SHA-256 `5024e27c55fb33b229c90f47b53a1cb2492337eceb24b7515bcfc3c336f1f9fe`)
- evidence/previous-2/smoke-g6bjfg68/feeds.yaml (SHA-256 `a1a9f128e04440e1be1d805fd1920962a230b27557dd53dca800b4817bc3fc1c`)
- evidence/previous-2/smoke-g6bjfg68/state/items.json (SHA-256 `f9597a51d3a5c7b2d31d6f74e2102befc82511649d3555c170e1f23ae1428026`)
- evidence/previous-2/smoke-h0t_vdgo/feeds.yaml (SHA-256 `38780377bf4eb351d892d5ada3be55821b9f89169fc3ef2cecfd7eb20984d63d`)
- evidence/previous-2/smoke.log (SHA-256 `253cc633cceb31df8cfc4c433851430fda97bf237886ec08bf6ea3d4580cc07d`)
- evidence/previous-2/smoke.py (SHA-256 `9f36cab4873e188e4144315b570deb9f00735203bb37a85084a590035760ff1d`)
- evidence/previous-2/solo-cpw8_30y/feed.json (SHA-256 `9201b584b8d4d290edd5eea561a66d16ec41caf749645024f28a9ddc8ddf57b0`)
- evidence/previous-2/solo-cpw8_30y/feeds.yaml (SHA-256 `aa76d39c5003c7cd12c96f1c4f3f9820bb4169e997971b95072e1476d20686c1`)
- evidence/previous-2/solo-cpw8_30y/state/items.json (SHA-256 `d99457a17eda9f1c30a3827809c92c9d6f7e562ce7d7dd3f417cf7ce12a5ce37`)
- evidence/previous-2/standin.py (SHA-256 `a2313482c581ba738a7a91c2ec1cb9440feaeeecbda04ac610594d7c6cbac37a`)
- evidence/previous-2/test-suite.log (SHA-256 `f6cd9bf258b90ce9cd07b40be2c3bab7dc9f2dff71358d9076dcc58a4fe13bbc`)
- evidence/previous-2/videos/&lt;email> (SHA-256 `5fbf597422afa8b48d6eae15f0b40439cd37a337e1959733b7f2cd90f9398166`)
- evidence/previous-2/videos/&lt;email> (SHA-256 `c8a28014a5ab6de414a69d39bf61e2e50c2b54163b5b79c98781e55a0be44b32`)
- evidence/previous-2/web-contrast-dark.png (SHA-256 `c67ec860d051dc0caa7b9d4fb3bf9ed599f5be7f93413e8bd2d08e3ac6ec424c`)
- evidence/previous-2/web-contrast-light.png (SHA-256 `d1f2e79db760347eebc8643309f42b787de8d8757b3960c7f3c4c21076c4979f`)
- evidence/previous-2/web-dark-01-loading.png (SHA-256 `2be76aeadaaf1d8ad16d98da80630ce1c4088b9221db4e0dbe544d780b46bc4d`)
- evidence/previous-2/web-dark-03-reddit-expanded.png (SHA-256 `084f66e0ae0b9ce8a03498cca51c3749fd642904e8e154e68b4358b58bb753e0`)
- evidence/previous-2/web-dark-04-reddit2-expanded.png (SHA-256 `b7b873b58367c0cc9fc6f1475f5526847bfe3399e1172d72b86ce0870580cfbd`)
- evidence/previous-2/web-dark-05-scrolled.png (SHA-256 `61713fa41a562552f12987da2f94f63aaebfcb73fbbc23bb32104149b1de564c`)
- evidence/previous-2/web-light-01-loading.png (SHA-256 `a87a84c7995d513f739ccdfe5ddd0a55c1867c66303ab0bc17e3d680cc73fc02`)
- evidence/previous-2/web-light-03-reddit-expanded.png (SHA-256 `ffefde2a6a7066d571b1a4723cf44856b0dcd0a839e69182a00aad5c550b73a0`)
- evidence/previous-2/web-light-04-reddit2-expanded.png (SHA-256 `bb7e2c28b86754eeeecc48f737df43203fc8d19a7d7826b3fee7e77feb940738`)
- evidence/previous-2/web-light-05-scrolled.png (SHA-256 `e426d524e7f585ca55b3631e398db3f0480dc95bd78a14bb6a51c5685acc6194`)
- evidence/previous-2/web_check.js (SHA-256 `b1c9fb6c3c9471d9e9b4fe3216c4a51b93f358387988d57ed2e02757d6285e63`)
- evidence/previous-2/web_driver.py (SHA-256 `5da5ec5bff2fd1522982bad49b422b8b75878ce6d9770f4f6101a4992c46f51c`)

### Run 3 of 3: PASS

Review loop 2, at commit `4f52c2eaba4423155ca5f7482fdaf5e243dabf14`, recorded 2026-12-07T00:18:31+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/r-web.log (SHA-256 `2a423613781453c4927c82c386e9c707a43795b755da6ee3fd573d615bf52418`); evidence/video-light/&lt;email> (SHA-256 `4e228d9516a281587233e5ef95229774922205b5a643b852fbf301dbe3b7d656`); evidence/web-dark-2-after-images-load.png (SHA-256 `cb9ee1d75f9b0b1b6df8734de0587253802b75564002c6af4e3579f383503ad4`); evidence/web-light-2-after-images-load.png (SHA-256 `5232ee1abcbb64b95a95dbf0d9cdadd7995bad809cdd8ebbd2442e9bf03c2630`).
- AC-02 (scenario): pass. Evidence: evidence/r-net-timeouts.log (SHA-256 `5f8e2002f61fe63663d3c4764552725c58777b1f00e05b7af00cf3ec3d0f88d4`); evidence/r-rules.log (SHA-256 `9ea568ccd7221e6a504269fc7003346fa4be0369621a5a2bfd45733918581283`).
- AC-03 (scenario): pass. Evidence: evidence/r-web.log (SHA-256 `2a423613781453c4927c82c386e9c707a43795b755da6ee3fd573d615bf52418`); evidence/web-dark-2-after-images-load.png (SHA-256 `cb9ee1d75f9b0b1b6df8734de0587253802b75564002c6af4e3579f383503ad4`); evidence/web-light-2-after-images-load.png (SHA-256 `5232ee1abcbb64b95a95dbf0d9cdadd7995bad809cdd8ebbd2442e9bf03c2630`).
- AC-04 (scenario): pass. Evidence: evidence/r-net-timeouts.log (SHA-256 `5f8e2002f61fe63663d3c4764552725c58777b1f00e05b7af00cf3ec3d0f88d4`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/neighbour1-three-cards-390.png (SHA-256 `e4c8de68b5a76940d66a03f4478105dc800b1168fe6e0bf56d07aa1884bd6076`); evidence/r-web.log (SHA-256 `2a423613781453c4927c82c386e9c707a43795b755da6ee3fd573d615bf52418`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/r-contrast.log (SHA-256 `ef97e7e647a2ba46658a8baca8ffc7f6f395f6682bf11aa46b5fc47b24694d8f`); evidence/web-dark-2-after-images-load.png (SHA-256 `cb9ee1d75f9b0b1b6df8734de0587253802b75564002c6af4e3579f383503ad4`).
- R1 (matrix rule): pass. Evidence: evidence/r-rules.log (SHA-256 `9ea568ccd7221e6a504269fc7003346fa4be0369621a5a2bfd45733918581283`).
- R2 (matrix rule): pass. Evidence: evidence/r-rules.log (SHA-256 `9ea568ccd7221e6a504269fc7003346fa4be0369621a5a2bfd45733918581283`).
- R3 (matrix rule): pass. Evidence: evidence/r-rules.log (SHA-256 `9ea568ccd7221e6a504269fc7003346fa4be0369621a5a2bfd45733918581283`); evidence/web-light-2-after-images-load.png (SHA-256 `5232ee1abcbb64b95a95dbf0d9cdadd7995bad809cdd8ebbd2442e9bf03c2630`).
- R4 (matrix rule): pass. Evidence: evidence/r-rules.log (SHA-256 `9ea568ccd7221e6a504269fc7003346fa4be0369621a5a2bfd45733918581283`).

Shipped scenarios of neighbouring slices proven again, read at commit `3c7792ac55983f556afb3f395fd2dbbce2245493`:

- NEIGHBOUR-1: SLICE-002 AC-01 "The reader sees readable cards on a phone" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-016 AC-01 "Dark mode follows the phone" (a recently shipped slice of the same epic): pass.

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `c990926cd486a35590a724bd63cd1257bec320f5e2968b3670a6fc819ce3404f`)
- evidence/contrast.js (SHA-256 `24c7ef9fe09c6fa1fcef90f8f35b7986e76c6a14f66118c77ed950e721ec7648`)
- evidence/driver_contrast.py (SHA-256 `c0ca6c83e2b7473cd06fbda7509beef664bcbdcca2febc8dd8310500966de7cf`)
- evidence/driver_net.py (SHA-256 `d962d73a09e769e74d205fc93794feb94b843a496a16ef030d1b4508c105c839`)
- evidence/driver_rules.py (SHA-256 `7f058e7a3be999d0aeb47be22f15719b6f8005e044d2fff48def3fffbb2c86b5`)
- evidence/driver_web.py (SHA-256 `784de7f1391573b6ed52929388ff13565f2832546ea7416d5f99785de990c795`)
- evidence/pic.jpg (SHA-256 `8cfd81a77c85b9f11a8da70f5491757f8e7a10bb7d66bebee34cd1f6258a72db`)
- evidence/standin.py (SHA-256 `41b596e37090f3aef2979201e2da12defc845a019bd5d157a309610668cec3d0`)
- evidence/test-suite.log (SHA-256 `d7dfbc48e04e94ef109d2931f137bfadd987faf033cc859dd4073578d6b57315`)
- evidence/video-light/&lt;email> (SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`)
- evidence/web-dark-1-before-images-load.png (SHA-256 `c07826db2d880c1ea56b3a247a5de5c47d49987e1ab4b857363459905915d1ce`)
- evidence/web-dark-3-after-scroll-top.png (SHA-256 `cb9ee1d75f9b0b1b6df8734de0587253802b75564002c6af4e3579f383503ad4`)
- evidence/web-dark-4-reddit-collapsed.png (SHA-256 `cb9ee1d75f9b0b1b6df8734de0587253802b75564002c6af4e3579f383503ad4`)
- evidence/web-dark-5-reddit-expanded-picture.png (SHA-256 `038453da394f6c9664b717206b6c49b9d8c4dfcb1cda505c2c05a5d063a5ed1c`)
- evidence/web-dark-6-reddit-expanded-both.png (SHA-256 `81f07e15d2fe28bfce3e9110eb8ebb29f3a5c42eb9fa0c9e173af98c8e89e9af`)
- evidence/web-light-1-before-images-load.png (SHA-256 `4a063522cc08c4f01481a1c7d2716a0ff7c4f40b906d200f1b5b1956e81b1006`)
- evidence/web-light-3-after-scroll-top.png (SHA-256 `5232ee1abcbb64b95a95dbf0d9cdadd7995bad809cdd8ebbd2442e9bf03c2630`)
- evidence/web-light-4-reddit-collapsed.png (SHA-256 `5232ee1abcbb64b95a95dbf0d9cdadd7995bad809cdd8ebbd2442e9bf03c2630`)
- evidence/web-light-5-reddit-expanded-picture.png (SHA-256 `7ac6e5626b5ac9136be0f7f8d8c5762e20f9ad95d2250a36d7deb9644404fe7a`)
- evidence/web-light-6-reddit-expanded-both.png (SHA-256 `851de2dd0365514f9131099d514208b8f49b670ac3348305e17ec770cda4fbd3`)
- evidence/web-results.json (SHA-256 `0535340b2fd9a080d0ef190e5096d60041c7715491cb8723f1aac608b19463d5`)
- evidence/web_check.js (SHA-256 `d1609b451cd6746872943b1a5724d1fdd7ef667616a656943ed0aabb4fbc1c6f`)

## Review

### Round 1: REJECTED

Risk tier High; 0 approvals, 3 needed; reviewed commit `c04179d7308d1a06bf3670b8b4868e178facc440`; decided 2026-12-06T21:57:17+00:00.

Votes:

- architecture: REJECT
- product: REJECT
- security: REJECT

Findings:

- architecture, blocker: **Test scaffolding copied instead of shared (Reuse before you copy)** CLAUDE.md says a shared test helper goes in conftest.py and must not be written a second time. This change writes several second copies: (1) state_validator in engine/tests/test_slice015_state.py:24 is copied word for word from engine/tests/test_slice006_state.py:31; (2) FakePages is written twice, in test_slice015_decision_matrix.py and again, with a few extras, in test_slice015_previews.py:118, and SlowPages in test_slice015_bounds.py adds a third fake clock; (3) the helper that makes titles sharing no words (sha256 digest split into words) is written twice: entries()/title() in test_slice0… (cut) Cites: CLAUDE.md: Reuse before you copy. File: engine/tests/test_slice015_previews.py:118.
- architecture, blocker: **New e2e fixture is never validated against feed.schema.json** ADR-0010 says the web app's fixtures validate against contracts/feed.schema.json, and ADR-0011 explains why: every web fixture is checked so that a contract change that breaks one fails the web tests. Both existing e2e fixtures are checked: feed-ac01.json in web/src/features/feed/matrix.test.tsx:133 and feed-ac02.json in web/src/features/offline/ac02-offline-after-visit.test.tsx:25. The new web/e2e/fixtures/feed-slice015.json, which the AC-01 Playwright spec uses, is not imported by any test that calls feedSchemaErrors. Grep for feed-slice015 finds only pictures.spec.ts. As written the fixtur… (cut) Cites: ADR-0010. File: web/e2e/fixtures/feed-slice015.json.
- architecture, blocker: **The web reads the contract's image field through a cast, not its typed mirror** ADR-0010 says the web app's TypeScript types mirror contracts/feed.schema.json. feed.ts puts that into practice as 'Types for the fields of contracts/feed.schema.json this page reads'. This change makes the page read item.image, which the contract defines, but leaves FeedItem without the field and reaches it through '(item as { image?: unknown }).image' in picture.ts. So the page now depends on a contract field that its contract types do not declare, and the type checker cannot see a contract field the page uses. The plan left feed.ts alone to avoid a text merge with LOCAL-016. That is a sche… (cut) Cites: ADR-0010. File: web/src/features/feed/picture.ts:12.
- architecture, note, important: **Preview pruning depends on this refresh's eligible items, so a failing source can cause a second lookup** run_refresh calls prune_previews(pictures.state.previews, eligible, now) (refresh.py:118). eligible holds only items from sources that were read in this refresh. Suppose an entry is more than 72 hours old, which can happen when window_hours is above 72 (the setting allows up to 168), and its source fails or is rate-limited in one refresh. The entry is pruned. When the source comes back and the item is still in the window, the item is looked up again, which breaks INV-02. The plan's 'still eligible' exception assumes every source is read on every refresh. No test covers a failing source. A fix… (cut) File: engine/src/feed_engine/refresh.py:118.
- architecture, note, nit: **e2e spec finds the picture box by a Tailwind class** pictures.spec.ts finds the box with '.aspect-video' (lines 65 and 84). A styling refactor, such as a different ratio utility or an arbitrary aspect class, would break the AC-01 test even though the behavior is unchanged. A data attribute on the box, or locating it as the img's or placeholder's parent, would let the test survive a refactor. File: web/e2e/pictures.spec.ts:65.
- architecture, note, nit: **picture.ts cites the engine's internal state contract for its limit** The comment on MAX_PICTURE_CHARS points to contracts/data/engine-state.schema.json. Under ADR-0010 the web's only interface is feed.schema.json, and there image has no maxLength. The 2048 cap is therefore a web-side rule, and pictures from feeds or Reddit that are longer than 2048 characters are dropped silently. The comment should say so instead of pointing at an engine-internal file. File: web/src/features/feed/picture.ts:3.
- product, blocker: **A picture in a non-Reddit source's own feed is ignored, so R1 is not delivered for RSS/Atom sources** The spec's first in-scope item is 'Showing a feed or Reddit preview picture as a thumbnail'. Its outcome is 'a thumbnail from the feed or the article's preview picture', and R1 says that when the picture is in the feed (Picture in feed = Yes), whatever the lookup state, the result is 'Thumbnail shown' with side effects 'None' (cases R1-2 and R1-4 include 'Preview found = No'). The PRD (docs/prd.md FR-13: 'from the feed's image or the article's preview image') and docs/epics.md Story 5.1 AC1 ('Given a feed or Reddit preview image') read the same way. But only Reddit items ever get 'Item.image'… (cut) Cites: R1. File: engine/src/feed_engine/previews.py:100.
- product, note, important: **INV-02 can be broken when a source fails during the refresh that prunes an old preview** prune_previews (previews.py lines 112-122, called at refresh.py line 118) drops an entry more than 72 hours old unless its item is in this refresh's 'eligible' list. If the item's source fails for one refresh (FetchError or SourceUnreadable, caught at refresh.py lines 77-80), its items are not eligible for that refresh, so their old entries are pruned. When the source comes back, a still-eligible item is looked up a second time, breaking INV-02 ('at most once'). This can happen only with window_hours over 72, which the plan says the setting allows (up to 168), and it is the same case the plan… (cut) Cites: INV-02. File: engine/src/feed_engine/previews.py:121.
- product, note, important: **The AC-04 scenario test and evidence cannot fail without the 60-lookup cap** &lt;redacted> (test_slice015_scenarios.py lines 53-83) runs with max_items=60, so only 60 items are ever published and looked up. 'assert 0 < len(pages.calls) <= 60' would pass if MAX_PREVIEW_LOOKUPS were removed. The verifier says the same in evidence/summary.json AC-04 ('the 60 cap coincides with the feed cap'). INV-01 itself is proven by the unit test &lt;redacted> in test_slice015_previews.py, so this is not a gap in the requirement. But the scenario's test and evidence add no proof of the cap, and the cap is untested through the public entry point. Cites: AC-04. File: engine/tests/test_slice015_scenarios.py:81.
- product, note, nit: **Topic placeholders are not distinct for topics that share a first letter** The placeholder is the topic label's first letter (Thumbnail.tsx line 36), so NFL and News both show 'N', and any topic starting with A shows the same placeholder as AI. The spec only asks for 'a placeholder for its topic', so this meets AC-03. Still, a reader cannot tell NFL from News by the placeholder alone. The topic badge below it still names the topic. Cites: FR-03. File: web/src/features/feed/Thumbnail.tsx:36.
- security, blocker, security, medium impact: **A trickling article server can hold a lookup, and so the whole refresh, for hours** HttpFetcher.fetch_page calls read_url with timeout=PAGE_TIMEOUT_SECONDS (5.0), which httpx applies separately to connect, write and each socket read. It is not a deadline for the whole response. Nothing else limits wall-clock time: HttpFetcher() builds a default httpx.Client, and read_url's chunk loop checks only the byte count. look_up_previews checks the 60-second budget only before it starts each lookup (previews.py line 273). So a server that answers 200 and then sends one byte every 4 seconds never trips the read timeout, and it can keep one fetch_page call open until it reaches 512 KB.… (cut) Cites: CLAUDE.md: Bound what comes from outside (time spent). File: engine/src/feed_engine/fetch.py:118.
- security, note, important, security, low impact: **Article lookups fetch arbitrary feed-supplied URLs from the runner with no private-address check** fetch_page requests item.url, which is untrusted feed text, and follows up to 20 redirects (follow_redirects=True). Nothing refuses loopback, link-local (169.254.0.0/16, including cloud metadata) or private addresses, before or after a redirect. This makes blind SSRF from the GitHub Actions runner possible. The impact is limited: the only data that leaves is the og:image content of the response, which is published in the public feed.json, and only when the internal response contains such a meta tag. The refresh job also holds no write token. Consider resolving the host and refusing non-public… (cut) File: engine/src/feed_engine/fetch.py:83.
- security, note, important, security, low impact: **Thumbnails load from hosts chosen by feed and page content and send the page's origin as referrer** The img in Thumbnail.tsx loads a URL chosen by feed or article-page content, which may be any host. Each reader's browser therefore reveals its IP address, user agent and (under the default strict-origin-when-cross-origin policy) the site's origin to that host. The spec asks for pictures, so loading remote images is accepted. But adding referrerPolicy="no-referrer" to the img costs nothing and matches the noreferrer the card's link already uses. Picture hosts would then learn less about who reads the feed. File: web/src/features/feed/Thumbnail.tsx:22.

Security scan: nothing flagged.

### Round 2: REJECTED

Risk tier High; 1 approvals, 3 needed; reviewed commit `b1418938e36a9fd804bb2e16cd53ca8f562bbe8e`; decided 2026-12-07T00:02:09+00:00.

Votes:

- architecture: REJECT
- product: APPROVE
- security: REJECT

Findings:

- architecture, blocker: **New code copies the picture-link rule and test scaffolding the package already has (Reuse before you copy)** CLAUDE.md, 'Reuse before you copy', says to search the package for an existing helper or rule and call or move it instead of writing a second copy. This delta writes new copies. (1) Production code: normalize.py adds MAX_PICTURE_CHARS = 2048 and clean_picture_link() (lines 22 and 80-89), which accept an absolute http(s) link with a host of at most 2048 characters. previews.py already has that rule as MAX_PREVIEW_URL_CHARS = 2048 and _usable() (lines 23 and 47-49), and previews.py already imports from normalize. The two copies have already drifted apart. clean_picture_link checks bool(urlsplit… (cut) Cites: CLAUDE.md: Reuse before you copy. File: engine/src/feed_engine/normalize.py:80.
- architecture, note, nit: **shared_scaffolding.py's name is generic but its contents are SLICE-015 specific** engine/tests/shared_scaffolding.py holds generic helpers (state_validator, blank_state, entries, FakePages) next to SLICE-015's Reddit fixture (SOURCE for r/steelers, CONFIG, post, ARTICLE/OWN/FOUND). The existing convention is a per-slice module (slice032_scaffolding.py) or conftest.py. A later slice looking for, say, a CONFIG to reuse could pick up the steelers one by mistake. Splitting the generic helpers from the slice's own fixture would make each one's purpose clear. File: engine/tests/shared_scaffolding.py:1.
- product, note, important: **The 2048-character limit on a feed's own picture link is tested only below the public entry point** The new feed-picture reader (normalize.py _entry_picture / clean_picture_link) bounds an untrusted link from the feed at 2048 characters. Its over-limit cases (over-2048-characters, far-over-2048-characters) are tested only through normalize_source in test_slice015_feed_picture.py. No test sends a feed picture link over the limit through run_refresh or the CLI and asserts the refresh completes. The same goes for Reddit preview links, which clean_picture_link now caps for the first time. The CLAUDE.md rule 'Bound what comes from outside' asks for such a test through the public entry point. The… (cut) Cites: CLAUDE.md: Bound what comes from outside. File: engine/tests/test_slice015_feed_picture.py:105.
- product, note, nit: **A link-validation test is traced to INV-01, the 60-lookup cap** &lt;redacted> and the module docstring trace the rejection of non-image tags, other schemes, links with no host and over-long links to INV-01. INV-01 is 'A refresh MUST NOT look up more than 60 article preview pictures', which has nothing to do with whether a feed's picture link is usable. The test belongs to R1/FR-01 (which feed picture counts) and FR-03 (no usable picture means the placeholder). The wrong trace makes the requirement-to-test map misleading for INV-01. Cites: CLAUDE.md rule 3 (every test traces to a requirement ID). File: engine/tests/test_slice015_feed_picture.py:106.
- security, blocker, security, medium impact: **The page deadline only runs when a non-empty decoded chunk arrives, so a feed-supplied URL can still hold the refresh open with no time limit** Round-1 blocker 4 is not fixed everywhere it applies. read_url now checks 'clock() - started >= total_seconds' inside 'for chunk in response.iter_bytes()' (fetch.py lines 97-104). But that check runs only when iter_bytes yields something, and that leaves two gaps, both reachable from item.url, which is untrusted feed text (a Reddit user's url_overridden_by_dest). (1) Body that decodes to nothing. In the installed httpx, iter_bytes runs 'decoded = decoder.decode(raw_bytes)' and then ByteChunker.decode, which with chunk_size=None returns '[content] if content else []' (httpx/_decoders.py line 2… (cut) Cites: CLAUDE.md: Bound what comes from outside (time spent). File: engine/src/feed_engine/fetch.py:97.

Security scan: nothing flagged.

### Round 3: APPROVED

Risk tier High; 2 approvals, 3 needed; reviewed commit `4f52c2eaba4423155ca5f7482fdaf5e243dabf14`; decided 2026-12-07T00:22:04+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: REJECT

Findings:

- architecture, note, important: **A worker abandoned before the headers arrive cannot be stopped and keeps using the shared client** read_url gives up at the deadline and calls reading.abandon(). This releases the connection only when the worker has already reached attach(response). If the deadline passes during connect, a redirect hop, or slow or 1xx response headers, there is no response to close. The daemon worker keeps running inside client.stream on the HttpFetcher's shared httpx.Client until httpx's own limits end it: the 5 s per-read timeout, or the default of 20 redirects. A server that trickles headers inside the read timeout keeps it alive for the rest of the process. The caller is no longer held, so INV-01's tim… (cut) File: engine/src/feed_engine/fetch.py:193.
- architecture, note, nit: **Two slice-015 test modules still define their own example-blog Source** test_slice015_scenarios.py (line 43, a local 'blog = Source(id="example-blog", ...)') and test_slice015_fetch_page.py (line 15, 'SOURCE = Source(id="example-blog", ...)') still build the same blog source that shared_scaffolding.BLOG now holds. Neither file changed this round and the round-2 finding did not name them, so this is a note only. Importing BLOG / BLOG_CONFIG would finish the consolidation. File: engine/tests/test_slice015_scenarios.py:43.
- architecture, note, nit: **post() shadows the new thumbnail() helper and hand-writes the same markup** shared_scaffolding.post() assigns a local variable named 'thumbnail' that hides the module-level thumbnail() helper added this round, and writes the same '&lt;media:thumbnail url=...>' markup inline. Calling thumbnail(OWN) would remove the shadowing and the second copy of that markup. File: engine/tests/shared_scaffolding.py:83.
- architecture, note, nit: **MAX_PREVIEW_URL_CHARS survives only as an alias of MAX_PICTURE_CHARS** previews.py keeps 'MAX_PREVIEW_URL_CHARS = MAX_PICTURE_CHARS' for its early length check and for test_slice015_previews.py. One limit now has two names. Using MAX_PICTURE_CHARS directly in find_preview and the test would leave one name for the one rule. File: engine/src/feed_engine/previews.py:23.
- product, note, nit: **A link-validation test is still traced to INV-01, the 60-lookup cap** Round 2 raised this nit and the delta touched this test without fixing it. &lt;redacted> and its docstring ('INV-01: a non-image tag, another scheme, no host or a link over 2048 characters is no picture') trace link usability to INV-01. INV-01 is 'A refresh MUST NOT look up more than 60 article preview pictures'. The new test_slice015_picture_rule.py traces the same kind of check correctly, to R1/FR-01/FR-03. Renaming this test to R1/FR-03 would keep the requirement-to-test map accurate (CLAUDE.md rule 3). File: engine/tests/test_slice015_feed_picture.py:79.
- product, note, nit: **The wall-clock tests trace hostile-server cut-offs to INV-01** test_slice015_wall_clock.py traces its cases to 'INV-01, FR-02, FR-03'. Cutting off a slow page is a time bound from CLAUDE.md 'Bound what comes from outside', not the 60-lookup cap in INV-01. The outcome these tests assert, no image and the lookup kept as image null, is FR-02/FR-03/R3. Dropping INV-01 from the trace would make the map clearer. File: engine/tests/test_slice015_wall_clock.py:1.
- security, blocker, security, high impact: **An item URL that httpx refuses (httpx.InvalidURL) escapes the lookup and crashes every refresh** The preview lookup calls HttpFetcher.fetch_page(item.url), and item.url is untrusted feed text: a Reddit post's url_overridden_by_dest, a Hacker News RSS link (hnrss.org is in feeds.yaml), or any followed feed's entry link. Before an item is kept, its link is checked only by normalize._is_web_link, which needs an http(s) scheme and a non-empty urlsplit netloc. httpx parses URLs more strictly. httpx/_urlparse.py raises httpx.InvalidURL for a dotted-quad host that is not a valid IPv4 address (encode_host, line 361, e.g. a host of 999.1.1.1), for a non-numeric port (normalize_port, line 411, e.g… (cut) Cites: R3. File: engine/src/feed_engine/fetch.py:135.
- security, note, important, security, low impact: **Abandoned page-fetch threads keep running after the deadline when the server stalls before the headers** read_url's abandon() closes the response only if the worker has already attached one (fetch.py lines 80-86). A server that trickles its status line or headers, or sends endless 1xx answers, leaves the worker inside client.stream with nothing to close. The caller is released at 5 seconds as intended, but the daemon thread, its socket and its pooled connection stay alive until the 5-second per-read timeout fires, which a 1-byte-per-4-second trickle never triggers. It is bounded today: at most 60 lookups per refresh, under httpx's default pool limit of 100, the lookups run after every source fet… (cut) File: engine/src/feed_engine/fetch.py:190.

Approved by a person: James (Feed owner), recorded 2026-12-07T04:29:29+00:00. Their note: "Owner chose 'Accept, then fix next' on 2026-12-07: merge now, fix the InvalidURL crash in its own ticket immediately."

Security exceptions recorded by a person (the finding was accepted, not fixed):

- 3/security/1: **An item URL that httpx refuses (httpx.InvalidURL) escapes the lookup and crashes every refresh**, by James (Feed owner) at 2026-12-07T04:29:13+00:00, for commit `4f52c2eaba4423155ca5f7482fdaf5e243dabf14`, until 2026-12-21: "Accept, then fix next: merge pictures now and fix the uncaught httpx.InvalidURL crash immediately in its own high-priority ticket; Feed is not live yet."
- Approvals before the exception: 2; after: 3.

Security scan: nothing flagged.

## Build

Revision 2 was the last build. Tests seen failing before their code was written: 16.

Overrides the builder recorded, each with its reason:

- T02, test-amended: engine/tests/test_slice015_state.py: My own T01 test asserted the schema validator flags looked_up_at 'yesterday', but the installed jsonschema has no date-time format checker, so that premise was wrong in this environment; the loader behaviour under test (bad previews read as empty) is unchanged, only the schema-premise assertion for that one case is skipped
- T07, files-outside-plan: engine/src/feed_engine/previews.py: engine/src/feed_engine/previews.py: a ruff SIM105 lint finding (try/except/pass replaced by contextlib.suppress) in my own T06 code, found when running make lint before this red; no behaviour change, and make lint must pass before finish
- T11, red-not-attributed: The whole suite stops at collection: the committed T07, T08, T09 and T10 tests import Pictures from feed_engine.refresh, which T12 adds, so pytest never reaches test_slice015_cli. Its first two tests need the lookup T12 wires into the command (they read previews and image from the files the command writes), so they fail for missing behavior once the suite can collect; the other two tests describe behavior that already holds and guard against T12 looking pages up when it must not.
- T16, red-not-attributed: make test stops at the red Vitest run (slice015-ac03-placeholder.test.tsx, from T15, which waits for T17) before it reaches Playwright. Run alone as the project rule asks (npm run build, then npm run e2e -- e2e/pictures.spec.ts), e2e/pictures.spec.ts fails because the behavior is missing: the first card never requests https://example.com/a.jpg (expect(requested).toContain('/a.jpg') at pictures.spec.ts:66, received [] after 5000ms), since FeedCard renders no picture box yet.
- R1-T02, test-amended: engine/tests/test_slice015_bounds.py, engine/tests/test_slice015_cli.py, engine/tests/test_slice015_decision_matrix.py, engine/tests/test_slice015_previews.py, engine/tests/test_slice015_scenarios.py, engine/tests/test_slice015_state.py: Review blocker 1 (Reuse before you copy): the helpers copied across test modules (state_validator, FakePages, blank_state, article, post, the distinct-title entries) now live once in engine/tests/shared_scaffolding.py; only imports and helper definitions changed in the slice015 and slice006 state tests, no assertion was changed
- R1-T08, test-amended: engine/src/feed_engine/previews.py: previews.py is implementation code, not a test; the station lists it as a committed test only because an earlier [test] task committed a lint fix (SIM105) to it. This task adds the window_hours argument to prune_previews and no test is changed.
- R1-T09, test-passed-first-run: The fixture web/e2e/fixtures/feed-slice015.json already validates against the contract (the finding says it looks valid); this test only adds the missing enforcement, so it passes on its first run
- R1-T10, test-amended: web/src/features/feed/slice015-thumbnail.test.tsx: Typing image on FeedItem makes slice015-thumbnail.test.tsx's itemWithImage helper fail the type check, since it deliberately passes values of any type; it now casts its result to FeedItem. No test case or assertion changed.
- R2-T01, test-amended: engine/tests/test_slice015_bounds.py, engine/tests/test_slice015_decision_matrix.py, engine/tests/test_slice015_feed_picture.py, engine/tests/test_slice015_page_deadline.py, engine/tests/test_slice015_prune_window.py: Review round 2 blocker 1 (CLAUDE.md Reuse before you copy) requires removing the copied BLOG/Config/picture-feed builders from these tests and importing the shared ones; only setup changed, test names, parametrization ids and every assertion are unchanged
- R2-T05, test-amended: engine/src/feed_engine/previews.py: previews.py is production code, not a test: an earlier [test] task's commit also touched it, so the station lists it among the committed tests; no test file is changed by this task

## Commits

- Approved by review: `4f52c2eaba4423155ca5f7482fdaf5e243dabf14`
- Brought up to date with the main branch (at `ffa962125b57af649e768b9147f6e3231b21eda7`) and tested again: `8de95a9be6621e87d009bf3511c558466c6d0744`
- This record was added on top of: `8de95a9be6621e87d009bf3511c558466c6d0744`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
