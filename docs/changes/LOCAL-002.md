# Change record: LOCAL-002

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-002
- Title: SLICE-002: A phone-first feed page I enjoy opening
- Slice: SLICE-002, revision 1
- Epic: EPIC-001
- Spec: specs/slices/SLICE-002-a-phone-first-feed-page-i-enjoy-opening.md
- Risk tier: Medium
- App type: web

## Why

> # Intent: A phone-first feed page I enjoy opening
>
> - **Ticket:** LOCAL-002 (local)
> - **Slice:** SLICE-002 at specs/slices/SLICE-002-phone-first-feed-page.md
> - **Mode:** Interactive (Product Studio, approved by a product manager)
> - **PRD:** PRD-01 (sha256 &lt;redacted>), lines 25-33
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** Social apps are pleasant to open; a plain list of links would not pull the reader away from them.
> - **Who it is for:** Reader
> - **Success looks like:** On a phone the reader sees readable cards, can open any article in one tap, knows how fresh the feed is, and reaches a clear end.
>
> ## Goal ancestry
>
> - **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
> - **Epic:** EPIC-001: A live feed on my phone
> - **Ticket:** LOCAL-002: A phone-first feed page I enjoy opening
> - **Slice:** SLICE-002: The reader sees the feed as readable phone-first cards with a status line and a clear end.
>
> ## Constraints
>
> - Feed text is third-party and must never run as page markup (INV-01).
> - The page must stay small enough to open in under a second on a phone (INV-03).
> - Paywalled publishers' content is limited to their teaser (INV-04).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Ordinary product behavior on a public page with no sign-in or personal data.
>
> ## Deferred work
>
> - Installing Feed on the home screen and offline use (SLICE-003)
> - Unseen-first ordering and the seen divider (SLICE-008)
> - Topic chips (SLICE-010)
> - A stale banner and the list of failing sources (SLICE-011)
> - Expanding Reddit text posts in the page (SLICE-013)
> - Pictures on cards (SLICE-015)
> - Dark mode and visit stats (SLICE-016)

## Effects on shipped behaviour

Shipped rules read at commit `c69b9d310284db2c76b325bab30fe3a24bdc3c5f`.

- None: this slice changes no shipped behaviour.

## Plan

Tasks, in the plan's order:

- T01 [test] Formatting helpers: 'formatAge(publishedAt, now)' returns minutes below one hour ("42m", floor, at least "1m", also for a future timestamp), whole hours below one day ("3h"), and whole days beyond ("2d"); 'formatClock(date)' returns the device's local time as hour without leading zero, two-digit mi… (cut) (done)
- T02 [impl] Pure formatting functions, no clock read inside them — 'web/src/features/feed/format.ts' (FR-02, FR-05) (done)
- T03 [test] Link sanitizer: 'safeHref(url)' returns http and https URLs unchanged, returns null for any other scheme (javascript:, data:, relative, empty), and rewrites a 'reddit.com' or 'www.reddit.com' URL to the same path on 'old.reddit.com' (ADR-0006, ADR-0008) — 'web/src/features/feed/links.test.ts' (FR-0… (cut) (done)
- T04 [impl] 'safeHref' using the URL parser — 'web/src/features/feed/links.ts' (FR-03) (done)
- T05 [test] Size guard: after the production build, the gzip size of every '.js' and '.css' file in 'web/dist/assets' totals at most 150 KB (153600 bytes); the test reads the built files from Node inside the Playwright runner and needs no page. The budget is already met by the current page, so this test is exp… (cut) (done)
- T06 [test] Phone scenario on the built site (iPhone 13 profile, 390 px wide, 'timezoneId' America/New_York, 'page.clock.setFixedTime'): 'page.route' answers '**/data/feed.json' with a 3-item fixture whose first item is "Steelers sign a new kicker" from "Example Sports", topic id 'nfl' with label "NFL", publis… (cut) (done)
- T07 [test] One table-driven Vitest test over all 8 cases of the decision matrix (rules R1 to R4: R1-1, R1-2, R1-3, R1-4, R2-1, R2-2, R3-1, R4-1), rendering '&lt;App fetchFeedFile={...} now={...} />' with an injected fetch and a fixed clock. R1 cases are four load failures, each built over the case's would-be con… (cut) (done)
- T08 [test] Tapping a card opens the original: a card for "https://example.com/story" is a link whose 'href' is "https://example.com/story" with 'target="_blank"' and 'rel="noopener noreferrer"' — 'web/src/features/feed/ac02-open-original.test.tsx' (FR-03, AC-02) (done)
- T09 [test] A paywalled item with the teaser "A short teaser." shows a "Paywall" badge and only "A short teaser."; its 'body' and 'why' texts are not shown — 'web/src/features/feed/ac03-paywall.test.tsx' (FR-04, INV-04, AC-03) (done)
- T10 [test] An item titled "&lt;b>Bold&lt;/b> &lt;script>alert(1)&lt;/script>" shows exactly those characters as text in its card, the card contains no 'b' or 'script' element, and no script runs — 'web/src/features/feed/ac06-plain-text.test.tsx' (INV-01, AC-06) (done)
- T11 [test] A missing feed file (HTTP 404) shows "Couldn't load your feed. Pull down or reopen Feed to try again." — 'web/src/features/feed/ac07-missing-feed.test.tsx' (FR-07, AC-07) (done)
- T12 [test] A feed with no items and a next refresh at 7:00am shows "Nothing new worth your time right now" and "Next refresh ~7:00am" — 'web/src/features/feed/ac08-empty-feed.test.tsx' (FR-08, AC-08) (done)
- T13 [impl] The feed page: TypeScript types mirroring the schema and a 'readFeed(json)' structural check that returns null for anything unreadable; 'loadFeed(fetchFeedFile)' fetching 'data/feed.json' with 'cache: "no-cache"'; 'FeedCard' (shadcn 'Card' and 'Badge', the whole card one link through 'safeHref', te… (cut) (done)
- T14 [test] A feed built at 2:04pm local with 'status.item_count' 42, 'status.source_count' 27 and 2 entries in 'status.sources_failing' shows the status line "Updated 2:04pm · 42 items · 27 sources · 2 failing"; the same feed with no failing source shows "Updated 2:04pm · 42 items · 27 sources" with no failin… (cut) (done)
- T15 [impl] 'StatusLine' above the cards whenever the feed loaded, including an empty feed — 'web/src/features/feed/StatusLine.tsx', 'web/src/features/feed/FeedPage.tsx' (FR-05, AC-04) (done)
- T16 [test] A feed with 5 items and a next refresh at 2:30pm local: after the fifth card the page shows "That's everything worth your time right now" and "Next refresh ~2:30pm"; after scrolling the window to the bottom, no sixth card appears and the injected fetch was called exactly once — 'web/src/features/fe… (cut) (done)
- T17 [impl] 'FeedEnd' after the last card, with the next refresh time when 'next_refresh_at' is set; no pagination or further loading — 'web/src/features/feed/FeedEnd.tsx', 'web/src/features/feed/FeedPage.tsx' (FR-06, AC-05) (done)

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

Proposed by this ticket:

- ADR-0011: Validate web test fixtures against the feed.json schema with Ajv (digest `71e785bb2718603c9f74c689981ecda3fa0e2b73a38ff4aeb6e4eecb2c6df6cb`)

Exceptions to an architecture decision, recorded by a person:

- None.

## Verification

### Run 1 of 1: PASS

Review loop 0, at commit `72fe7565d126dc70681f567903d87ab4716d4023`, recorded 2026-11-24T19:16:58+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/ac-01-cards-phone.png (SHA-256 `ce2d0edc97085806c8cb0dc7b4b97f4671252ea12f84eb9e394e008b253a774c`); evidence/run.log (SHA-256 `88e3c9069b4e9eaab129613f6e674d6a86628bbb9c4cd15df4663cb4321ebd4a`).
- AC-02 (scenario): pass. Evidence: evidence/ac-02-original-page-after-tap.png (SHA-256 `ee537c869da2c07025332640294d1122ffae2247714d2c4e020b44a83b57f5cb`); evidence/run.log (SHA-256 `88e3c9069b4e9eaab129613f6e674d6a86628bbb9c4cd15df4663cb4321ebd4a`).
- AC-03 (scenario): pass. Evidence: evidence/ac-03-paywall-card.png (SHA-256 `a0e1e63460808bc8567f8e4570d9d1f5b2946876fa1b5bbd7c185851431e19a1`); evidence/run.log (SHA-256 `88e3c9069b4e9eaab129613f6e674d6a86628bbb9c4cd15df4663cb4321ebd4a`).
- AC-04 (scenario): pass. Evidence: evidence/ac-04-status-line.png (SHA-256 `851247d7b4438d7bc37f21d2caf331169b3c43070eec924ca053387ad7d319e5`); evidence/run.log (SHA-256 `88e3c9069b4e9eaab129613f6e674d6a86628bbb9c4cd15df4663cb4321ebd4a`).
- AC-05 (scenario): pass. Evidence: evidence/ac-05-feed-end.png (SHA-256 `eb5fc66a3444cb0ff295227cddb1e44e7232eca8c98d4a365dae1397ed3a0b1b`); evidence/run.log (SHA-256 `88e3c9069b4e9eaab129613f6e674d6a86628bbb9c4cd15df4663cb4321ebd4a`).
- AC-06 (scenario): pass. Evidence: evidence/ac-06-markup-as-text.png (SHA-256 `8137ac28c4cc75a4799d0d9dcc372a6613a63450653cb9cd19c421fa0f021b85`); evidence/run.log (SHA-256 `88e3c9069b4e9eaab129613f6e674d6a86628bbb9c4cd15df4663cb4321ebd4a`).
- AC-07 (scenario): pass. Evidence: evidence/ac-07-missing-feed.png (SHA-256 `c903b5733167cf4ddaaffe44b40a8abfdec8cec2acad1c3cc6728d15422f2cf5`); evidence/run.log (SHA-256 `88e3c9069b4e9eaab129613f6e674d6a86628bbb9c4cd15df4663cb4321ebd4a`).
- AC-08 (scenario): pass. Evidence: evidence/ac-08-empty-feed.png (SHA-256 `ef9954ff05ab5a84be2979f28d4d3891be7b30b1ecba1b3e7b9632c609c3eb39`); evidence/run.log (SHA-256 `88e3c9069b4e9eaab129613f6e674d6a86628bbb9c4cd15df4663cb4321ebd4a`).
- AC-09 (scenario): pass. Evidence: evidence/run.log (SHA-256 `88e3c9069b4e9eaab129613f6e674d6a86628bbb9c4cd15df4663cb4321ebd4a`).
- R1 (matrix rule): pass. Evidence: evidence/r1-unloadable-feed.png (SHA-256 `c903b5733167cf4ddaaffe44b40a8abfdec8cec2acad1c3cc6728d15422f2cf5`); evidence/run.log (SHA-256 `88e3c9069b4e9eaab129613f6e674d6a86628bbb9c4cd15df4663cb4321ebd4a`).
- R2 (matrix rule): pass. Evidence: evidence/r2-empty-feed.png (SHA-256 `78b4bcf35a40384ffd5bd6b1ddbe40e6abbf8efe9c51841bb6f7c4c27070c94e`); evidence/run.log (SHA-256 `88e3c9069b4e9eaab129613f6e674d6a86628bbb9c4cd15df4663cb4321ebd4a`).
- R3 (matrix rule): pass. Evidence: evidence/ac-03-paywall-card.png (SHA-256 `a0e1e63460808bc8567f8e4570d9d1f5b2946876fa1b5bbd7c185851431e19a1`); evidence/run.log (SHA-256 `88e3c9069b4e9eaab129613f6e674d6a86628bbb9c4cd15df4663cb4321ebd4a`).
- R4 (matrix rule): pass. Evidence: evidence/ac-01-cards-phone.png (SHA-256 `ce2d0edc97085806c8cb0dc7b4b97f4671252ea12f84eb9e394e008b253a774c`); evidence/run.log (SHA-256 `88e3c9069b4e9eaab129613f6e674d6a86628bbb9c4cd15df4663cb4321ebd4a`).

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `1c1b7c74cb668c0cc6fb3c097c2c02cdd86406e36c357f7b2fb08b69b3e92833`)
- evidence/driver.py (SHA-256 `004ee314706bb6a59a33097fd532bf5240fb5cc21f8eea38bda62bb23f016694`)
- evidence/site-ac01/assets/index-ByTRkRyK.css (SHA-256 `26f75195214f3d03ba693c5bf053543d528b3c9c20d87728df925f446471e56a`)
- evidence/site-ac01/assets/index-hIUH2sTP.js (SHA-256 `7ef4951c11339fde8e658d88b305dcf4a26f706146fe47c4eb1cd4fc5d7b2488`)
- evidence/site-ac01/data/feed.json (SHA-256 `3f34e2237cf56676f45f24afbebe32ca77c92f0228799c32020ea0a97c1d1283`)
- evidence/site-ac01/index.html (SHA-256 `75f4a1bd779b6b640411627710c5e3f1562aebb5354fcabfef8ce9045c0d04a7`)
- evidence/site-ac02/assets/index-ByTRkRyK.css (SHA-256 `26f75195214f3d03ba693c5bf053543d528b3c9c20d87728df925f446471e56a`)
- evidence/site-ac02/assets/index-hIUH2sTP.js (SHA-256 `7ef4951c11339fde8e658d88b305dcf4a26f706146fe47c4eb1cd4fc5d7b2488`)
- evidence/site-ac02/data/feed.json (SHA-256 `2f18777695061e0b836a1839376851c10fb7e0dd0ed03dc0d3cc331f12d13e19`)
- evidence/site-ac02/index.html (SHA-256 `75f4a1bd779b6b640411627710c5e3f1562aebb5354fcabfef8ce9045c0d04a7`)
- evidence/site-ac03/assets/index-ByTRkRyK.css (SHA-256 `26f75195214f3d03ba693c5bf053543d528b3c9c20d87728df925f446471e56a`)
- evidence/site-ac03/assets/index-hIUH2sTP.js (SHA-256 `7ef4951c11339fde8e658d88b305dcf4a26f706146fe47c4eb1cd4fc5d7b2488`)
- evidence/site-ac03/data/feed.json (SHA-256 `93821c3fcd6e2105812d79c4dd05d26862b7dc131fb2839c4e3ee8a690c8e2c0`)
- evidence/site-ac03/index.html (SHA-256 `75f4a1bd779b6b640411627710c5e3f1562aebb5354fcabfef8ce9045c0d04a7`)
- evidence/site-ac04/assets/index-ByTRkRyK.css (SHA-256 `26f75195214f3d03ba693c5bf053543d528b3c9c20d87728df925f446471e56a`)
- evidence/site-ac04/assets/index-hIUH2sTP.js (SHA-256 `7ef4951c11339fde8e658d88b305dcf4a26f706146fe47c4eb1cd4fc5d7b2488`)
- evidence/site-ac04/data/feed.json (SHA-256 `35f5e29917ad15fb1b70153e7524c00dbe1f2381913ae281fa8b1e2e07309c2a`)
- evidence/site-ac04/index.html (SHA-256 `75f4a1bd779b6b640411627710c5e3f1562aebb5354fcabfef8ce9045c0d04a7`)
- evidence/site-ac05/assets/index-ByTRkRyK.css (SHA-256 `26f75195214f3d03ba693c5bf053543d528b3c9c20d87728df925f446471e56a`)
- evidence/site-ac05/assets/index-hIUH2sTP.js (SHA-256 `7ef4951c11339fde8e658d88b305dcf4a26f706146fe47c4eb1cd4fc5d7b2488`)
- evidence/site-ac05/data/feed.json (SHA-256 `ea1f8d5f85d330525447100e3bce76d1ee38ccf688c0c0c76430e8d6fc208ea5`)
- evidence/site-ac05/index.html (SHA-256 `75f4a1bd779b6b640411627710c5e3f1562aebb5354fcabfef8ce9045c0d04a7`)
- evidence/site-ac06/assets/index-ByTRkRyK.css (SHA-256 `26f75195214f3d03ba693c5bf053543d528b3c9c20d87728df925f446471e56a`)
- evidence/site-ac06/assets/index-hIUH2sTP.js (SHA-256 `7ef4951c11339fde8e658d88b305dcf4a26f706146fe47c4eb1cd4fc5d7b2488`)
- evidence/site-ac06/data/feed.json (SHA-256 `a7cbe91fa626ba4bd752fb321edc529c480b4ae2303245312b5c96914b762fd5`)
- evidence/site-ac06/index.html (SHA-256 `75f4a1bd779b6b640411627710c5e3f1562aebb5354fcabfef8ce9045c0d04a7`)
- evidence/site-ac07/assets/index-ByTRkRyK.css (SHA-256 `26f75195214f3d03ba693c5bf053543d528b3c9c20d87728df925f446471e56a`)
- evidence/site-ac07/assets/index-hIUH2sTP.js (SHA-256 `7ef4951c11339fde8e658d88b305dcf4a26f706146fe47c4eb1cd4fc5d7b2488`)
- evidence/site-ac07/index.html (SHA-256 `75f4a1bd779b6b640411627710c5e3f1562aebb5354fcabfef8ce9045c0d04a7`)
- evidence/site-ac08/assets/index-ByTRkRyK.css (SHA-256 `26f75195214f3d03ba693c5bf053543d528b3c9c20d87728df925f446471e56a`)
- evidence/site-ac08/assets/index-hIUH2sTP.js (SHA-256 `7ef4951c11339fde8e658d88b305dcf4a26f706146fe47c4eb1cd4fc5d7b2488`)
- evidence/site-ac08/data/feed.json (SHA-256 `b2eca0d6c0601fed75741aed15c72a9fc2099e5e336f833728644084ba668303`)
- evidence/site-ac08/index.html (SHA-256 `75f4a1bd779b6b640411627710c5e3f1562aebb5354fcabfef8ce9045c0d04a7`)
- evidence/site-r1/assets/index-ByTRkRyK.css (SHA-256 `26f75195214f3d03ba693c5bf053543d528b3c9c20d87728df925f446471e56a`)
- evidence/site-r1/assets/index-hIUH2sTP.js (SHA-256 `7ef4951c11339fde8e658d88b305dcf4a26f706146fe47c4eb1cd4fc5d7b2488`)
- evidence/site-r1/data/feed.json (SHA-256 `0fb1db0e71e178183d7581080c63c2b80630b1e60c182cae9fd866701a751329`)
- evidence/site-r1/index.html (SHA-256 `75f4a1bd779b6b640411627710c5e3f1562aebb5354fcabfef8ce9045c0d04a7`)
- evidence/site-r2/assets/index-ByTRkRyK.css (SHA-256 `26f75195214f3d03ba693c5bf053543d528b3c9c20d87728df925f446471e56a`)
- evidence/site-r2/assets/index-hIUH2sTP.js (SHA-256 `7ef4951c11339fde8e658d88b305dcf4a26f706146fe47c4eb1cd4fc5d7b2488`)
- evidence/site-r2/data/feed.json (SHA-256 `28f7aad57c74c3c1f86197946505f8411793fb3ff53a55e07c965349b7cfa147`)
- evidence/site-r2/index.html (SHA-256 `75f4a1bd779b6b640411627710c5e3f1562aebb5354fcabfef8ce9045c0d04a7`)
- evidence/test-suite.log (SHA-256 `3a2c45e59770ad527b3fe80fc3e144403cd7efd8c74dbda54e634cdb6d36652d`)
- evidence/trace-ac01.zip (SHA-256 `bde5d8ba3b7d21cc255fb07902284fa93d42b3e1787a6a7e40bd9ff78d8956bc`)
- evidence/trace-ac02.zip (SHA-256 `d423dbb9eb9f580ab87adcc84c08207ab8db56794acc90fec5bbfa25ea64cb99`)
- evidence/trace-ac03.zip (SHA-256 `4fccae021f3bb8bcdb26cf23823d761aea915d06a5ea1a9941f0b6bb68c8f1d4`)
- evidence/trace-ac04.zip (SHA-256 `79522a537201dd271ad2bfbc9606ead4c529ec1c26c7fe88b8a5907cc14aa074`)
- evidence/trace-ac05.zip (SHA-256 `942310ae5943b4d1ec13a3f47bbfe0ee12c3651a96a2983abdb8c0b26e4f068d`)
- evidence/trace-ac06.zip (SHA-256 `d3a4d9db105e92b0a640373b403a6d88d43754127e59db02be3c6b9c6770dda8`)
- evidence/trace-ac07.zip (SHA-256 `2b8e18adabcadba876f61deaad3706dcbd69654262541cb1fc40c6b473ed2ae1`)
- evidence/trace-ac08.zip (SHA-256 `52ef0ab377d8fd7be014b482dd1395a1525fe63aaf24f7bef489dbf41794d3f2`)
- evidence/trace-r1.zip (SHA-256 `f6c4940de2cc50f4f8286d4c18bf937bc4360f85611013fdedb7bd4822926ed4`)
- evidence/trace-r2.zip (SHA-256 `2cb050c5c7c9ce2b794d83265826c095d40797302b2a10e95e0f2adda0ce39a0`)
- evidence/verify.cjs (SHA-256 `362c26b69240f1c541ceaf6cb165a367f3d4ffceb19b76ded7c6a430a3d0a429`)
- evidence/video-ac01/&lt;email> (SHA-256 `4701762da1dd12f510d6e8f5b915e0560c555b542a286edf28d49e066a63b190`)

## Review

### Round 1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `72fe7565d126dc70681f567903d87ab4716d4023`; decided 2026-11-24T19:19:12+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, important: **safeHref rewrites only reddit.com and www.reddit.com to old.reddit.com** ADR-0008 says 'Any other reddit.com URL is rewritten to old.reddit.com' and its purpose is to never link into the Reddit app. links.ts uses a two-entry set (reddit.com, www.reddit.com), so other Reddit hosts a feed might carry (for example m.reddit.com, np.reddit.com, or the redd.it short domain) pass through unchanged and could open the app on iOS. The plan and links.test.ts define the narrower behaviour on purpose, so this is not a defect against the spec, and I could not show that the engine does not already normalise these URLs, so it is not a blocker. Consider either widening the host ch… (cut) Cites: ADR-0008. File: web/src/features/feed/links.ts:1.
- architecture, note, nit: **Proposed ADR-0011 is thinner than the accepted ADRs** The accepted ADRs all carry a decision-makers field in the front matter; ADR-0011 omits it. The file name is also cut off mid-phrase ('...feed-json-schema-with.md'). The decision itself (Ajv 8 as a pinned, test-only devDependency, strict:false and validateFormats:false, format keywords unchecked) is sound and its consequences are stated honestly. A person accepts it, so this is only for tidiness. File: docs/adr/0011-validate-web-test-fixtures-against-the-feed-json-schema-with.md:1.
- architecture, note, nit: **Tests select cards through the shadcn data-slot attribute** matrix.test.tsx and ac05-clear-end.test.tsx count cards with querySelectorAll('[data-slot="card"]'), which couples them to the vendored Card component's internal markup rather than to the page's public structure. Cards are list items with a link, so counting listitems (or links) would survive a swap of the card component. File: web/src/features/feed/matrix.test.tsx:84.
- architecture, note, nit: **Exports with no outside user** FEED_PATH and readFeed are exported from feed.ts but used only inside that file. Not dead code, but the exports widen the module's surface for nothing; keep them private unless a later slice needs them. File: web/src/features/feed/feed.ts:30.
- architecture, note, nit: **Next-refresh markup written twice** The 'Next refresh ~...' paragraph is rendered inline in the empty state of FeedPage and again inside FeedEnd. Small today; if more states show it, a shared piece would avoid drift. File: web/src/features/feed/FeedPage.tsx:54.
- product, note, important: **Paywall teaser guarantee rests on the engine filling summary from the teaser** INV-04 is met only because the card renders item.summary for every item and the plan assumes the engine fills summary from the publisher's teaser for paywalled items. The tests and evidence prove body and why are never rendered, which is what this slice controls, but nothing here checks that summary itself is a teaser. If the engine ever put a longer AI summary in summary for a paywalled item, this page would show it. Worth confirming the engine slice enforces this. File: web/src/features/feed/FeedCard.tsx:26.
- product, note, nit: **Reddit links are rewritten to old.reddit.com, which the spec does not mention** FR-03 and AC-02 say the item's original link opens in a new tab. safeHref rewrites reddit.com and www.reddit.com to old.reddit.com. This follows ADR-0008 and is named in the plan and unit-tested in links.test.ts, so it is not a blocker, but the verifier's AC-02 evidence only covers an example.com link, so the rewrite is not shown on a real run. File: web/src/features/feed/links.ts:15.
- product, note, nit: **Unspecified loading text and no-link fallback** The page shows 'Loading your feed...' while fetching, and renders a card with no link when the URL is not http(s). Neither is in the spec. Both are small, safe and in the plan, so this is only a heads-up that the behaviour exists without a requirement ID. File: web/src/features/feed/FeedPage.tsx:34.
- security, note, important: **Reddit link rewrite covers only reddit.com and www.reddit.com** safeHref rewrites only the exact hosts reddit.com and www.reddit.com to old.reddit.com. ADR-0008 says any other reddit.com URL is rewritten to old.reddit.com, and its purpose is that a tap never opens the Reddit app. Hosts such as m.reddit.com, np.reddit.com, new.reddit.com or a trailing-dot reddit.com. pass through unchanged, and a feed item with such a URL (the engine's schema only requires ^https?://) could open the app. This is a privacy and product-intent gap, not an exploitable security hole; the sanitiser still blocks non-http(s) schemes. Consider rewriting any host ending in .reddit.c… (cut) File: web/src/features/feed/links.ts:1.
- security, note, nit: **Unparseable timestamps render as NaN text** readFeed only checks that generated_at and published_at are strings, so a string that is not a date makes formatAge return "NaNm" and formatClock return "12:NaNpm". The engine validates its output against the schema (formats are not enforced by the schema validator either), so this only matters if feed.json is malformed; the page does not crash and renders text only. Treating an invalid date as unreadable (FR-07) would be more robust. File: web/src/features/feed/feed.ts:69.

Security scan and its answers (never a value):

- Dependency npm ajv 8.17.1 (added, development only): answered acceptable, "ajv 8.17.1 is the well-known JSON Schema validator, spelled correctly, pinned exactly, MIT, a devDependency used only from test code (ADR-0011 explains why Ajv 6 from ESLint cannot load the 2020-12 schema). Not in the shipped bundle. The lock file hoists Ajv 8 to the top level and keeps Ajv 6 neste… (cut)".
- Dependencies were not checked against a vulnerability database.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 11.

Overrides the builder recorded, each with its reason:

- T05, test-passed-first-run: T05 is a size guard; the current page already meets the 150 KB gzip budget (plan T05), so it passes first and must stay green for every later task

## Commits

- Approved by review: `72fe7565d126dc70681f567903d87ab4716d4023`
- Brought up to date with the main branch (at `5493760aef924550d2fc0b649cbc006d074be53c`) and tested again: `acd893853f347f1f330e69c778414e18e58ace48`
- This record was added on top of: `acd893853f347f1f330e69c778414e18e58ace48`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
