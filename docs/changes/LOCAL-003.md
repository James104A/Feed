# Change record: LOCAL-003

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-003
- Title: SLICE-003: Feed installs on my home screen like an app
- Slice: SLICE-003, revision 1
- Epic: EPIC-001
- Spec: specs/slices/SLICE-003-feed-installs-on-my-home-screen-like-an.md
- Risk tier: Medium
- App type: web

## Why

> # Intent: Feed installs on my home screen like an app
>
> - **Ticket:** LOCAL-003 (local)
> - **Slice:** SLICE-003 at specs/slices/SLICE-003-feed-installs-on-home-screen.md
> - **Mode:** Interactive (Product Studio, approved by a product manager)
> - **PRD:** PRD-01 (sha256 &lt;redacted>), lines 34-39
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** The reader's habit is tapping an app icon; a website in a browser tab can't sit where Instagram was.
> - **Who it is for:** Reader
> - **Success looks like:** Feed sits on the home screen, opens full screen, works offline with the last feed and shows newer feeds without a manual reload.
>
> ## Goal ancestry
>
> - **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
> - **Epic:** EPIC-001: A live feed on my phone
> - **Ticket:** LOCAL-003: Feed installs on my home screen like an app
> - **Slice:** SLICE-003: Feed installs on the home screen, opens full screen, works offline and picks up newer feeds.
>
> ## Constraints
>
> - Feed must open without browser bars from the icon (INV-01).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Ordinary product behavior with no sign-in, money or personal data.
>
> ## Deferred work
>
> - Restoring scroll position and opened items after leaving (SLICE-009)
> - A stale banner when the feed is old (SLICE-011)

## Effects on shipped behaviour

Shipped rules read at commit `13ff5ae071f49fd03c85424405ece6faf4f107d0`.

- None: this slice changes no shipped behaviour.

## Plan

Tasks, in the plan's order:

- T01 [test] The site describes itself as an installable full-screen app: 'web/public/manifest.webmanifest' parses as JSON with 'name' and 'short_name' "Feed", 'display' "standalone", 'start_url' and 'scope' "./", a 'theme_color' and 'background_color' in '#rrggbb' form, and PNG icons declared at "192x192" and… (cut) (done)
- T02 [impl] Add the web manifest, the two icons, the iOS meta tags and a dependency-free icon generator: 'web/scripts/make-icons.mjs' (Node built-ins only, 'node:zlib' for PNG deflate) draws a dark square with a white block letter "F" inside the central safe zone and writes 'web/public/icons/icon-192.png' and… (cut) (done)
- T03 [test] The feed store keeps one saved copy of the feed on the phone: over jsdom's 'localStorage' (cleared before each test), 'createFeedStore(storage)' returns null when nothing is saved; 'saveFeed(feed, savedAt)' then 'readSavedFeed()' returns that feed and time; a second 'saveFeed' replaces the first (I… (cut) (done)
- T04 [impl] Implement the feed store: 'createFeedStore(storage: Storage | null)' with 'readSavedFeed(): { feed: Feed; savedAt: string } | null' and 'saveFeed(feed: Feed, savedAt: Date): void', reading and merging the 'feed:v1' object, validating with 'readFeed' from 'web/src/features/feed/feed.ts', and swallow… (cut) (done)
- T05 [test] Decision matrix R1 to R3, one table-driven test over all 4 cases of 'decision_matrix.cases' (R1-1, R1-2, R2-1, R3-1), each rendering '&lt;App>' with an injected 'fetchFeedFile', 'isOnline', 'store' ('createFeedStore(localStorage)', cleared before each case) and fixed 'now'. R1-1 (online, saved copy of… (cut) (done)
- T06 [test] AC-02 Feed works offline after one visit: a 12-item fixture 'web/e2e/fixtures/feed-ac02.json' (validated with 'feedSchemaErrors' in this test file) is served online to a first '&lt;App>'; after unmounting, a second '&lt;App>' with the same store and 'isOnline' returning false shows the same 12 cards, in… (cut) (done)
- T07 [test] AC-04 Offline before any visit explains itself: with an empty store and 'isOnline' returning false, '&lt;App>' shows exactly "You're offline and Feed hasn't been saved yet. Connect once to save it.", no card, and does not show the SLICE-002 message "Couldn't load your feed. Pull down or reopen Feed to… (cut) (done)
- T08 [impl] Open the feed online or from the saved copy: 'openFeed({ fetchFeedFile, store, isOnline, now })' returns 'fresh' (online and 'loadFeed' succeeded; the copy is saved), 'saved' (offline with a saved copy), 'offline-empty' (offline, nothing saved) or 'failed' (online but the file could not be loaded o… (cut) (done)
- T09 [test] AC-03 Coming back picks up a newer feed: with a mutable injected clock, '&lt;App>' opens online at 9:00am showing a feed generated at 9:00am; the fetch is switched to a feed generated at 9:30am with a different first item; 'document.visibilityState' is stubbed to "visible" and a 'visibilitychange' eve… (cut) (done)
- T10 [impl] Check again on return: 'FeedPage' records the time of its last load (the open, and each check) from 'now()', listens to 'visibilitychange' on 'document', and when the page becomes visible more than 10 minutes (600 000 ms, strictly greater) after the last load, online, and with no check already runn… (cut) (done)
- T11 [test] Service worker rules, as pure functions: 'shellUrls(html, scopeUrl)' returns the scope URL, 'manifest.webmanifest', both icons and every './assets/...' script and stylesheet referenced by the built 'index.html' (given as a string with hashed names), resolved against the scope, with no duplicates; '… (cut) (done)
- T12 [test] The page registers the service worker: 'registerServiceWorker(nav)' calls 'nav.serviceWorker.register("./sw.js", { scope: "./" })' once when 'serviceWorker' is supported, does nothing when it is not, and never throws when registration rejects — 'web/src/features/offline/registerServiceWorker.test.t… (cut) (done)
- T13 [test] AC-02 in a real phone browser, against the built site: the first visit is served the 12-item fixture 'web/e2e/fixtures/feed-ac02.json' through 'page.route("**/data/feed.json", ...)'; the test waits for 'navigator.serviceWorker.ready', then 'context.setOffline(true)' and 'page.reload()'; the page lo… (cut) (done)
- T14 [impl] Hand-written service worker in TypeScript, built as its own Vite entry: 'web/src/sw/logic.ts' holds the pure rules of T11; 'web/src/sw/sw.ts' uses them — on 'install' it fetches the scope URL with 'cache: "reload"', stores that response and 'shellUrls(...)' in 'SHELL_CACHE', and calls 'skipWaiting(… (cut) (done)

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

Review loop 0, at commit `71bd7f158bd3141e93e52d947b3c79992d781ab1`, recorded 2026-11-25T04:07:04+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/ac-01-installable-page.png (SHA-256 `d54cb38dafb4bda8876b5546cf8b99d7889907cc77904062faa4c8438a8227f0`); evidence/browser-run.log (SHA-256 `b627778248998c3c3e01a5000e41918fd7c1e9a15ec20bc0a9cd58894891ce52`).
- AC-02 (scenario): pass. Evidence: evidence/ac-02-r2-offline-saved-copy.png (SHA-256 `eaa55eb0bf0465875352ed058d61c924ac5968a202b8abd7bfb74decc0f34f79`); evidence/browser-run.log (SHA-256 `b627778248998c3c3e01a5000e41918fd7c1e9a15ec20bc0a9cd58894891ce52`).
- AC-03 (scenario): pass. Evidence: evidence/ac-03-after-0945.png (SHA-256 `a0a7f7d335f62fd0c80daaa5639c5239893be898c14682f9b82dd943f99c4db7`); evidence/ac-03-before-0900.png (SHA-256 `25c621ecf9d0b14c1033de1e886c09a5b86e529cd71a269042f38e9858f28c2b`); evidence/browser-run.log (SHA-256 `b627778248998c3c3e01a5000e41918fd7c1e9a15ec20bc0a9cd58894891ce52`).
- AC-04 (scenario): pass. Evidence: evidence/ac-04-r3-offline-never-saved.png (SHA-256 `56485e888dddfa8cf0d12517549e6387b9d6a5bc900a237c672bc0dc5f18cad9`); evidence/browser-run.log (SHA-256 `b627778248998c3c3e01a5000e41918fd7c1e9a15ec20bc0a9cd58894891ce52`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/browser-run.log (SHA-256 `b627778248998c3c3e01a5000e41918fd7c1e9a15ec20bc0a9cd58894891ce52`); evidence/neighbour-1-cards-390.png (SHA-256 `8febdeacc5961ff1f95fbe2897f8d8f6c39b2cdd3a4716f751a0be0cecd7d9ea`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/neighbour-2-engine.log (SHA-256 `fa3bd9d4cd89c4fcc7dce592a39deba1b4fae9b3fe8f0c3e0fdc0371ee54cfc9`).
- R1 (matrix rule): pass. Evidence: evidence/browser-run.log (SHA-256 `b627778248998c3c3e01a5000e41918fd7c1e9a15ec20bc0a9cd58894891ce52`); evidence/r1-online-first-visit.png (SHA-256 `9c484e67acaa60459b91b9bfb8298c6403133309f28fe0b2ea7f38944f3c1a86`); evidence/r1-online-with-saved-copy.png (SHA-256 `9a37a59394f6e287cf44680f28a2be36a80828ad1585e377e76fe63a1a7230b5`).
- R2 (matrix rule): pass. Evidence: evidence/ac-02-r2-offline-saved-copy.png (SHA-256 `eaa55eb0bf0465875352ed058d61c924ac5968a202b8abd7bfb74decc0f34f79`); evidence/browser-run.log (SHA-256 `b627778248998c3c3e01a5000e41918fd7c1e9a15ec20bc0a9cd58894891ce52`).
- R3 (matrix rule): pass. Evidence: evidence/ac-04-r3-offline-never-saved.png (SHA-256 `56485e888dddfa8cf0d12517549e6387b9d6a5bc900a237c672bc0dc5f18cad9`); evidence/browser-run.log (SHA-256 `b627778248998c3c3e01a5000e41918fd7c1e9a15ec20bc0a9cd58894891ce52`).

Shipped scenarios of neighbouring slices proven again, read at commit `fe55ec4482c48f823f00d07f066c6e3477284512`:

- NEIGHBOUR-1: SLICE-002 AC-01 "The reader sees readable cards on a phone" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-001 AC-01 "Recent items from two sources become one newest-first feed" (a recently shipped slice of the same epic): pass.

Other evidence files from this run:

- evidence/browser-checks.cjs (SHA-256 `05cad09a6cc6012dda2be9b1e4d6aaa7de83e4442ad29c5720b1e99231e374b5`)
- evidence/browser-driver.py (SHA-256 `ee3aa50539b7d54470ccdae2b54ecdf0febc6368fb9434b4886cf939b098a40c`)
- evidence/browser-results.json (SHA-256 `7c66fdd07a1bfbf54e52a231295234712ed2ed439f57447672225b81fa0fe47d`)
- evidence/contract-check.log (SHA-256 `156f768d2e7753fc382f3b52139bd3506dd35c59491cb48af769d15ef03da10b`)
- evidence/engine-help.log (SHA-256 `31bd2bf96b47a23d69c5a95a93a34784aa7d239586aa4f491ef7a4c2c1b71137`)
- evidence/engine-help.py (SHA-256 `4f85d4a23d2d49c856734dfaa7e05e6ed64adcf5090100c15903efd346575422`)
- evidence/engine-refresh.py (SHA-256 `e0f5a73181539ceae9aa78c235a2e7db6b996d1c424618f0e8c78ab47d37c494`)
- evidence/engine-sample/example-blog.xml (SHA-256 `99b857b12fd9fa8105ce34cf2e6f4092a39d35ad72caed640f0b3b7308e2d530`)
- evidence/engine-sample/example-sports.xml (SHA-256 `2dc81585c7454e48644da61657ec16d8135e3fde1210f1454197fe592adaa769`)
- evidence/engine-sample/feed.json (SHA-256 `570b45019552b373accbb1cb22e7b79029a7de6bb531c0be8431ffd72417bae8`)
- evidence/engine-sample/feeds.yaml (SHA-256 `6b91b4c77046e224042416721fed79064eebb509192ba36370a6394092394732`)
- evidence/test-suite.log (SHA-256 `b7d02cc5c8d66c2b3c81c1f1ed73340e2ffab8fc6ae2c77e846be17001bdb183`)
- evidence/video-ac01/&lt;email> (SHA-256 `fc767ae88ba102a6dcde37012e3183219bc939ac083c1001e14cc27714ebbe11`)
- evidence/video-ac01/&lt;email> (SHA-256 `1250479186a81888b450aebbfd4a696d0fd6a69311b1e91518d182987c01bec2`)
- evidence/video-ac02-r1-r2/&lt;email> (SHA-256 `48acab37471df0a653f809bf8a9bf4f885752f057c67770336ee7625198b20be`)
- evidence/video-ac02-r1-r2/&lt;email> (SHA-256 `a9b88327081aee2deca40fa7ee28a4f0ba934a5c58258ca26ca1549e7fcff694`)
- evidence/video-ac03/&lt;email> (SHA-256 `2b7ba75d57d062a3951eeff9e34a4888ca8df49bec7182468cf95732c04d33c7`)
- evidence/video-ac03/&lt;email> (SHA-256 `764a748c14aaed16ad4572cb04f2cd67b3ad192665e5eb865393b89fb7d5f500`)
- evidence/video-ac04-r3/&lt;email> (SHA-256 `51e040a10031ad7a1698345cd6ef5cf52af144749bab0272b78fbcfa0b81537d`)
- evidence/video-ac04-r3/&lt;email> (SHA-256 `acf56174506ac4dad310b0f6c5ae6e8c516b2b5c49369bdd2661cfdb393324e0`)
- evidence/video-neighbour1/&lt;email> (SHA-256 `0f73cd3dfbbe3fe0517bfa22415f2ba048f4a665e785f0d1123ce418bfb3d951`)
- evidence/video-neighbour1/&lt;email> (SHA-256 `68411f621d459044e40cc10ce895ed24b44306eb611893a4c7671c838e7df2da`)

## Review

### Round 1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `71bd7f158bd3141e93e52d947b3c79992d781ab1`; decided 2026-11-25T04:08:29+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, important: **Cached manifest and icons are never refreshed after the first install** requestKind classifies manifest.webmanifest and both icons as 'asset', and answerAsset is cache-first, so once they are in feed-shell-v1 nothing replaces them: savePage only writes the page and prunes URLs, and installShell runs only when sw.js itself changes. sw.js contains no hashed references, so a later deploy that changes only the manifest or an icon leaves installed phones with the old copies until SHELL_CACHE is bumped by hand. Not a spec break today, but worth knowing; either refresh these three files in savePage or note in logic.ts that SHELL_CACHE must be bumped whenever they change. File: web/src/sw/sw.ts:62.
- architecture, note, important: **The worker's install, activate and prune paths have no test of their own** logic.ts is unit-tested well, but sw.ts (install precache, deleteOtherCaches on activate, stale-asset pruning in savePage, the navigation fallback when nothing is cached) is exercised only by the single Playwright offline test, which covers the happy path. A cache that never shrinks or an activate that deletes the wrong cache would not be caught. Consider an e2e or a small fake-Cache unit test. Also, sw.js sits outside dist/assets/ so the 150 KB check (ADR-0002) does not count it; the plan states this, and it is about 0.9 KB gzip, so it is fine for now. File: web/src/sw/sw.ts.
- architecture, note, nit: **Builder deviation on T13 accepted with a reservation** The red-not-attributed deviation is sound: Vitest stopped the run before Playwright, so offline.spec.ts was never seen failing. The verify station later ran it against the built site and it passes, which covers the risk, but the test's own red was never observed. File: no file.
- architecture, note, nit: **savedAt is stored and returned but nothing in production reads it** SavedFeed.savedAt is written by saveFeed and returned by readSavedFeed, but FeedPage and openFeed only use .feed; only tests read the timestamp. It is a small, plausible hook for SLICE-011's stale banner, but today it is unused data. Keep it if that slice will use it. File: web/src/features/offline/storage.ts:11.
- product, note, important: **Saved copy is shown only when the browser reports offline, not when the feed cannot be reached** openFeed shows the saved copy only if isOnline() (navigator.onLine) is false. When onLine is true but nothing is reachable (weak signal, captive Wi-Fi, a tunnel), the feed fetch fails and the page shows SLICE-002's 'Couldn't load your feed...' error even though a saved copy exists. This is a deliberate, documented choice in plan.md (kept so SLICE-002's shipped load-error rule is unchanged) and it is consistent with the spec's literal wording of FR-03, but it falls short of the intent's 'still shows the last feed offline' for a common phone situation. No test or evidence exercises 'onLine true… (cut) Cites: FR-03. File: web/src/features/offline/openFeed.ts:30.
- product, note, nit: **AC-04 evidence needed the page shell supplied by request interception** The verifier recorded that a fresh browser with no network cannot load any page (net::ERR_INTERNET_DISCONNECTED), so AC-04's Given ('never opened Feed on this phone') was shown as 'no feed saved, page code present' with the shell handed over by interception and the feed request failing. The message text and absence of cards and of the saved-copy note are verified exactly, and plan.md explains the interpretation. Worth knowing that the literal Given cannot be reproduced on a real device other than where the page code is present without a saved feed (e.g. iOS home-screen storage kept apart from… (cut) Cites: AC-04. File: evidence/browser-run.log.
- product, note, nit: **Build deviation T13: the Playwright offline test was never seen failing** The builder recorded red-not-attributed for T13 because Vitest failed first in make test. I judge the reason acceptable: the e2e test reloads offline and requires the service worker's saved page, so with no worker the reload would fail and the test would catch a broken FR-02/FR-03. The verifier's independent browser run (AC-02, R1, R2) also shows the same behaviour. Cites: FR-02. File: web/e2e/offline.spec.ts.
- product, note, nit: **Hard-coded theme colour in index.html, duplicated in the manifest** styling_findings flags &lt;meta name="theme-color" content="#ffffff">. A meta tag and a manifest cannot use design tokens, the value matches the light theme background as plan.md states, and a test (ac01-installable) keeps the two in step, so this is acceptable; dark mode theming is deferred to SLICE-016. File: web/index.html:8.
- security, note, nit: **Flaky connection is not treated like offline** The shell navigation in web/src/sw/sw.ts (answerNavigation) is network-first with no timeout, and openFeed treats only navigator.onLine === false as offline. On a connection that is up but stalled or failing, the page can hang until the browser times out, and a failed feed fetch while onLine is true shows SLICE-002's load error even when a saved copy exists. The spec (FR-03, FR-05) only covers a reported offline state, and openFeed's header comment says this is deliberate, so this is not a blocker. A timeout that falls back to the saved page, and a saved-copy fallback on fetch failure, would… (cut) File: web/src/sw/sw.ts:35.
- security, note, nit: **sw.ts header comment about taking over at next open is imprecise** installShell calls self.skipWaiting(), so a new worker activates immediately and controls already-open pages, even though clients.claim() is not called. The header comment says a new worker takes over at the next open. Behavior is harmless here because the cache name is unchanged and old assets are only dropped on the next navigation, but the comment should match what the code does. File: web/src/sw/sw.ts:2.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 9.

Overrides the builder recorded, each with its reason:

- T13, red-not-attributed: make test runs Vitest before Playwright. Vitest is already red from the committed T11 and T12 tests, whose imports (./logic and ./registerServiceWorker) are only implemented in T14, so the run stops before offline.spec is reached. This test is not what fails, and I have not seen it fail; it needs the service worker that T14 adds.

## Commits

- Approved by review: `71bd7f158bd3141e93e52d947b3c79992d781ab1`
- Brought up to date with the main branch (at `41defdee274a32120f58dec9a8b6316cdc16baeb`) and tested again: `53b95fea24490ac5a5dbac57d17325151f30f22d`
- This record was added on top of: `53b95fea24490ac5a5dbac57d17325151f30f22d`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
