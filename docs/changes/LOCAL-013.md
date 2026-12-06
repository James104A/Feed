# Change record: LOCAL-013

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-013
- Title: SLICE-013: Reddit items never open the Reddit app
- Slice: SLICE-013, revision 2
- Epic: EPIC-004
- Spec: specs/slices/SLICE-013-reddit-items-never-open-the-reddit-app.md
- Risk tier: Medium
- App type: web

## Why

> # Intent: Reddit items never open the Reddit app
>
> - **Ticket:** LOCAL-013 (local)
> - **Slice:** SLICE-013 at specs/slices/SLICE-013-reddit-items-never-open-the-reddit-app.md
> - **Mode:** Interactive (Product Studio, approved by a product manager)
> - **PRD:** PRD-01 (sha256 &lt;redacted>), lines 112-116
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** Tapping a Reddit link on iPhone opens the Reddit app, dropping the reader back into the scroll Feed replaces.
> - **Who it is for:** Reader
> - **Success looks like:** No tap in Feed ever opens the Reddit app.
>
> ## Goal ancestry
>
> - **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
> - **Epic:** EPIC-004: Reddit, safely
> - **Ticket:** LOCAL-013: Reddit items never open the Reddit app
> - **Slice:** SLICE-013: Reddit items open articles or expand in the page.
>
> ## Constraints
>
> - Only normal web links are ever rendered (INV-02).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** It touches link safety on a public page.
>
> ## Deferred work
>
> - Reading Reddit comments in the page (SLICE-022)

## Effects on shipped behaviour

Shipped rules read at commit `10618c28fe62bd8da9eaf2bd9e9b07a3d76d2fc7`.

- None: this slice changes no shipped behaviour.

## Plan

Tasks, in the plan's order:

- T01 [test] Every reddit.com host goes to old Reddit. 'safeHref' turns each of these into 'https://old.reddit.com' with the same path, query and fragment: (done)
- T02 [impl] In 'safeHref', after the http(s) check, strip one trailing dot from the host. If the host is 'reddit.com' or ends with '.reddit.com' (including 'old.reddit.com'), return 'https://old.reddit.com' + 'pathname' + 'search' + 'hash'. Remove the two-host 'REDDIT_HOSTS' set; nothing else changes. — 'web/s… (cut) (done)
- T03 [test] The expanded-post memory. Each case uses 'createExpandedStore(storage)' over an in-memory 'Storage': (done)
- T04 [impl] Add 'createExpandedStore(storage: Storage | null): ExpandedStore' with 'remembered(now)', 'remember(itemId, at)' and 'forgetOld(now)', and 'MAX_REMEMBERED = 200' and 'MAX_ID_LENGTH = 64'. Reading looks at no more than the first 200 stored entries. Writing keeps the newest 200, by recorded time. Mov… (cut) (done)
- T05 [test] One table-driven test of the decision matrix, card by card. It covers rules R1 to R4, 6 cases: R1-1, R1-2, R1-3, R2-1, R3-1, R4-1. Each case renders one 'FeedCard' built with 'makeItem' for its item kind (Reddit link, Reddit text, ordinary). A "No" case sets 'url' (and 'thread_url' for the Reddit t… (cut) (done)
- T06 [test] AC-03 Odd links are never links. Three cards are rendered whose link is 'javascript:alert(1)': an ordinary item, a Reddit link post, and a Reddit text post (with 'thread_url' also 'javascript:alert(1)'). Each shows its title and summary, has no 'a' element and no button, and shows nothing more when… (cut) (done)
- T07 [impl] Text posts expand inside the card. (done)
- T08 [test] AC-01 A link post opens the article. 'App' renders a feed (checked with 'feedSchemaErrors') holding the Reddit link post. Its card's only link has 'href' exactly 'https://example.com/trade' and opens in a new tab; no element on the page links to a reddit.com host. Clicking it marks the item opened,… (cut) (done)
- T09 [test] AC-02 A text post expands in the page. Create the fixture 'web/e2e/fixtures/feed-slice013.json' holding the Reddit text post, the Reddit link post and the ordinary item. The test imports it, asserts 'feedSchemaErrors' is empty, and serves it to 'App' at a fixed 'now'. Tapping the button named 'Film… (cut) (done)
- T10 [test] Remembered for 72 hours, on this phone only. Each case renders 'App' with the T09 fixture, 'feed:v1.expanded' seeded directly, and 'now' fixed: (done)
- T11 [test] Over-limit memory does not break the page (CLAUDE.md, "Bound what comes from outside"). 'App' renders the T09 fixture with 'feed:v1.expanded' seeded with 5,000 recent entries, none for the fixture's posts. The feed renders. Tapping the text post expands it, and 'feed:v1.expanded' then holds exactly… (cut) (done)
- T12 [test] AC-04 Expanded posts stay expanded after leaving, in a phone browser against the built site. 'feed.json' is served from 'feed-slice013.json', and 'https://example.com/**' is fulfilled with a small HTML page at the context level. Every request is recorded. (done)
- T13 [impl] Remember expanded posts on the page. (done)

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

Review loop 0, at commit `fea8532286055c93ce10584a5cb60cdab1e62901`, recorded 2026-12-06T21:38:48+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/ac-01-article-opened.png (SHA-256 `3c09246db39a1e3952cf6be9ee87741ced56a00a6b9aa3d6cd4670d0932e2f5c`); evidence/consumer-run.log (SHA-256 `8f2571224afc3c3bd12475033ca6e7c6f622b9e0bf6efc0257958d78e7e931ea`).
- AC-02 (scenario): pass. Evidence: evidence/ac-02-before-tap.png (SHA-256 `def7fb33ffcb2e343c2232309d17f9188c55fa9151e10d9b3e9052a55fe65eba`); evidence/ac-02-expanded-view-thread.png (SHA-256 `a4f18306263983d21a72e896876a00700943dc9442c1b1e9be4408a17a8597d0`); evidence/consumer-run.log (SHA-256 `8f2571224afc3c3bd12475033ca6e7c6f622b9e0bf6efc0257958d78e7e931ea`).
- AC-03 (scenario): pass. Evidence: evidence/ac-03-odd-links-no-link.png (SHA-256 `a28bcb129302f093fe802b0470219b9bdffde27e5d4a10efeb04eca1e1b6105a`); evidence/consumer-run.log (SHA-256 `8f2571224afc3c3bd12475033ca6e7c6f622b9e0bf6efc0257958d78e7e931ea`).
- AC-04 (scenario): pass. Evidence: evidence/ac-04-other-phone-collapsed.png (SHA-256 `def7fb33ffcb2e343c2232309d17f9188c55fa9151e10d9b3e9052a55fe65eba`); evidence/ac-04-still-expanded-after-reload.png (SHA-256 `cef7670de54b5d80933778457ffda23de41a7f42834a85c959475072bfd31b0f`); evidence/consumer-run.log (SHA-256 `8f2571224afc3c3bd12475033ca6e7c6f622b9e0bf6efc0257958d78e7e931ea`); evidence/flow-iphone13.webm (SHA-256 `265e1092889f2694259c1b6f7e2615d1ca2ec50c654a2e56b786a719c1ee61d5`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/neighbour-1-run.log (SHA-256 `2c9b752a05b3443b417473cb170f54509eca7bb22c9634796ef9ea51484bb36f`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/consumer-run.log (SHA-256 `8f2571224afc3c3bd12475033ca6e7c6f622b9e0bf6efc0257958d78e7e931ea`); evidence/neighbour-2-cards-390.png (SHA-256 `11bc46800e66502b937a064c0cc8bda117a0d308c74c6ae994e2fe856bd310cb`).
- R1 (matrix rule): pass. Evidence: evidence/ac-03-odd-links-no-link.png (SHA-256 `a28bcb129302f093fe802b0470219b9bdffde27e5d4a10efeb04eca1e1b6105a`); evidence/consumer-run.log (SHA-256 `8f2571224afc3c3bd12475033ca6e7c6f622b9e0bf6efc0257958d78e7e931ea`).
- R2 (matrix rule): pass. Evidence: evidence/ac-01-article-opened.png (SHA-256 `3c09246db39a1e3952cf6be9ee87741ced56a00a6b9aa3d6cd4670d0932e2f5c`); evidence/consumer-run.log (SHA-256 `8f2571224afc3c3bd12475033ca6e7c6f622b9e0bf6efc0257958d78e7e931ea`).
- R3 (matrix rule): pass. Evidence: evidence/ac-02-expanded-view-thread.png (SHA-256 `a4f18306263983d21a72e896876a00700943dc9442c1b1e9be4408a17a8597d0`); evidence/consumer-run.log (SHA-256 `8f2571224afc3c3bd12475033ca6e7c6f622b9e0bf6efc0257958d78e7e931ea`).
- R4 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `8f2571224afc3c3bd12475033ca6e7c6f622b9e0bf6efc0257958d78e7e931ea`).

Shipped scenarios of neighbouring slices proven again, read at commit `d5b42f5f4f0338fc6e5e222c70a307b9b93ecb8a`:

- NEIGHBOUR-1: SLICE-012 AC-01 "Posts come in with their details" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-002 AC-01 "The reader sees readable cards on a phone" (this slice depends on it): pass.

Other evidence files from this run:

- evidence/ac-00-initial-all-posts.png (SHA-256 `def7fb33ffcb2e343c2232309d17f9188c55fa9151e10d9b3e9052a55fe65eba`)
- evidence/ac-01-after-tap-feed-unchanged.png (SHA-256 `def7fb33ffcb2e343c2232309d17f9188c55fa9151e10d9b3e9052a55fe65eba`)
- evidence/contract-check.log (SHA-256 `62c381e641941bb00f514b4dcc7954b368748de8fb5838f1b1acedb8a7800db5`)
- evidence/dist/assets/main-BIUCCeDy.js (SHA-256 `e616c4452a7ed08ff19129dcb36d07a1807e51dc02195e40405e288ad60ddaf0`)
- evidence/dist/assets/main-OVOyuhGc.css (SHA-256 `05bb319a0f3a57fde31c5c126420ab56252a68a98cd67723dc75fb395b54241a`)
- evidence/dist/icons/icon-192.png (SHA-256 `0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38`)
- evidence/dist/icons/icon-512.png (SHA-256 `3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed`)
- evidence/dist/index.html (SHA-256 `29f7ce50f14004b3eec0694e37d8a0bdb19c7a39b6ad79438ebbfe9402d3898b`)
- evidence/dist/manifest.webmanifest (SHA-256 `f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810`)
- evidence/dist/sw.js (SHA-256 `4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b`)
- evidence/drive.cjs (SHA-256 `3bc61885130ac5ef7738feeffa7c15dbaf906f8168273d4ac2b5c0dbafbd7e39`)
- evidence/driver.py (SHA-256 `81245bb692fe5e25657a3c340c25b21fe8d259fc9eaa27a8d1eaa17bcf1d6b05`)
- evidence/explore.cjs (SHA-256 `7144b1696902efc304330f2b61d82fdc45a8d3a6b82f7e8f8c82c5c76e73a947`)
- evidence/explore.log (SHA-256 `0e47f74b9dd6c957f1d2c2db4720786bafe4b4602ed601d38d7595f944a28908`)
- evidence/n1_driver.py (SHA-256 `e246f36787eea8c80c9f63a5e878af678a22cec914d220a3381927f4db8cdc27`)
- evidence/neighbour1/cert.pem (SHA-256 `89358e95b241444eefaabd094477b789d734b7e3ede139e8565c023c75a85c94`)
- evidence/neighbour1/feed.json (SHA-256 `22d5dc286af215a926ff1bd4a8ffadeea3914e08df24ef1a483e915e177191d7`)
- evidence/neighbour1/feeds.yaml (SHA-256 `6ad61e7719fa40c6d461fb93a8c477ecf25e11bc4fb65430b388d25b1acffbd1`)
- evidence/neighbour1/interests.md (SHA-256 `5235ff0a44221860f507af1fdd987ac57e4c103b37c9ea2a4449fd0be2bc9eb2`)
- evidence/neighbour1/key.pem (SHA-256 `638912b88996a4abb5af2ed7123b1be3287272fe8269fa219c53532249da2f36`)
- evidence/neighbour1/state/items.json (SHA-256 `201d38064d2ecef5030e9c99e9201fbe4f79e5c0085432a2bf7aca0491eab02e`)
- evidence/test-suite.log (SHA-256 `c810cbf34c4225da83955af19822903f1e035ed26542df4c4b710a834d566410`)
- evidence/vid/&lt;email> (SHA-256 `125a3aa11e333a05e234838820969a957e6b13b170c46404c0680adfa51fe793`)
- evidence/vid/&lt;email> (SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`)
- evidence/vid/&lt;email> (SHA-256 `c89942e06d6d518467c66e6aa54ba6081fa842590968ae0f9b1b8705a8a552b2`)
- evidence/vid/&lt;email> (SHA-256 `5e06b4cd3d9780f9441ce9078fb9c0c7323c0410c1f0c397260f9eccc4541325`)
- evidence/vid/&lt;email> (SHA-256 `265e1092889f2694259c1b6f7e2615d1ca2ec50c654a2e56b786a719c1ee61d5`)
- evidence/vid/&lt;email> (SHA-256 `b19ef2779d17735b11e6a052330c17eb59d6d778af234b180a0e6034fc9ec632`)
- evidence/vid/&lt;email> (SHA-256 `f90c13b55284db8c05035e08d58c78e9ee538a72a21c7df35195b2c4d225584d`)
- evidence/vid/&lt;email> (SHA-256 `57264d92a95675ed32038c286633429fa20ba59e693c4f4dab1c11f96035eae6`)
- evidence/vid/&lt;email> (SHA-256 `c56f0d3aeb3e70192ac0ae824328dfba8d5eb05a9c2c3a6ee7c21db3e020de8e`)
- evidence/vid/&lt;email> (SHA-256 `ec5fce00e9e4ceb28b299baf0c2cef99cb4b140edc4d900480910363cf82519b`)
- evidence/vid/&lt;email> (SHA-256 `dcd1b2a66504f8ef3eaf40af82b3420ee95390c9b6f3dc0f508a0e75bab6db18`)
- evidence/vid/&lt;email> (SHA-256 `501c68f64d1c3bc012bffc632f6586084ada9e756ceb88634b751d9aafc67c6d`)
- evidence/vid/&lt;email> (SHA-256 `0c7a086d8f45cf6a1f315116eff262f771b3de8bcc2b62451ee90fe778986ece`)
- evidence/vid/&lt;email> (SHA-256 `4f945d28762501d6312afeefe0c96df00faad6d97c981af85a607467f0c32338`)
- evidence/vid/&lt;email> (SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`)
- evidence/vid/&lt;email> (SHA-256 `9e78c5e2059bf14057387608d7e155d9504d1b4bcf4fa17793e52774427d56ee`)

## Review

### Round 1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `fea8532286055c93ce10584a5cb60cdab1e62901`; decided 2026-12-06T21:40:26+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, important: **Shipped SLICE-002 FR-03 now has an exception that the spec's "Effects on shipped behaviour" does not record** Tapping a Reddit text post used to open its original link (SLICE-002 FR-03); it now expands in place and shows no link to the original. The slice spec (specs/slices/SLICE-013-reddit-items-never-open-the-reddit-app.md) says "Effects on shipped behaviour: None". The plan acknowledges this and no SLICE-002 test breaks, but the product manager should record the row on the slice's next revision so the shipped-behaviour record stays true. File: specs/slices/SLICE-013-reddit-items-never-open-the-reddit-app.md:85.
- architecture, note, nit: **One unusable entry makes the whole expanded memory unreadable, and the next remember() overwrites it** readExpanded returns {} as soon as any of the first 200 entries has an over-long id or an unreadable time. remember() then builds its map from that empty result and writes only the new id, so one corrupt entry silently drops every other remembered post. This is what the plan's T03 asks for and the loss is small (72-hour, per-phone memory), so it is not a blocker; skipping the bad entry instead of discarding all would be gentler. File: web/src/features/reddit/storage.ts:30.
- architecture, note, nit: **readTextPost widens FeedItem with a local cast instead of declaring the fields** post.ts defines PostFields = FeedItem & { kind?: unknown; body?: unknown; thread_url?: unknown } and casts the item, so the schema fields kind, body and thread_url are known to the web app only through this one cast. The plan chose it on purpose to avoid a merge clash in feed.ts with LOCAL-014, so it is accepted; a later ticket could add the fields to FeedItem and drop the cast. File: web/src/features/reddit/post.ts:5.
- architecture, note, nit: **feed and reddit features now import each other** FeedCard (features/feed) imports features/reddit/post and TextPost, while features/reddit/post.ts imports safeHref and the FeedItem type from features/feed. There is no file-level import cycle today (the FeedItem import is type-only), but a later edit that makes feed.ts or links.ts import from reddit would create one. File: web/src/features/reddit/post.ts:2.
- architecture, note, nit: **A text post with a bad url but a good thread_url expands, which the spec's R1 does not settle** readTextPost takes the thread link from thread_url first, so a text post whose url is not a web address but whose thread_url is valid is expandable, not a plain card. The plan states this choice and the matrix test only covers the case where both links are bad, so the mixed case has no test. A contract-valid feed.json cannot carry a bad url, so it is a theoretical gap. File: web/src/features/reddit/post.ts:20.
- product, note, important: **Shipped SLICE-002 tap behaviour changes for Reddit text posts, and the spec records no effect** SLICE-002 FR-03 says tapping a card opens the item's original link. Since this change, a Reddit text post expands instead. The spec's 'Effects on shipped behaviour' is empty, so no kept row binds the panel and no scenario proves the shipped rule still holds for ordinary items next to text posts. The plan acknowledges this (final engineering decision). The suite passes and R4-1 plus NEIGHBOUR-2 show ordinary cards still link, so I am not blocking. The product manager may want to add the effect row on the slice's next revision. File: web/src/features/feed/FeedCard.tsx:66.
- product, note, important: **'View thread' on old.reddit.com is not yet shown to stay out of the Reddit app** The intent's success is that no tap ever opens the Reddit app. FR-03's link depends on the phone not handing old.reddit.com to the app, which the spec lists under Assumptions as 'still to be checked on a real device', and the verifier could only use Chromium. Link posts and ordinary items do not depend on this. ADR-0008 says to drop the thread link if the phone sends it to the app, so someone should do the real-iPhone check soon after merge. File: web/src/features/reddit/TextPost.tsx:39.
- product, note, nit: **Keyboard focus is lost when a text post expands** The overlay button is removed from the DOM on the tap (ExpandButton renders it only while closed), so a keyboard or screen-reader user who activates it loses focus to the page body and must tab through the feed again. The control is labelled and reachable, so this does not break a spec line. Keeping the button mounted (for example aria-expanded true and disabled, or moving focus to the 'View thread' link) would fix it. File: web/src/features/reddit/TextPost.tsx:40.
- product, note, nit: **A text post with an unusable thread link has an unreachable body** Per R1 the post is shown as a plain card with no link, so a text post whose thread_url (or fallback url) is not http(s) can never be expanded, and its body is never shown (the verifier observed this with a data: url and javascript: thread_url). This matches R1-2 as written, and such a feed.json is not contract-valid, so it is not a defect. Noting it in case the product manager wants the body shown without a link. File: web/src/features/reddit/post.ts:20.
- product, note, nit: **One unusable stored record wipes the whole expanded-post memory** readExpanded returns an empty map as soon as one of the first 200 entries has an over-long id or an unreadable time. The next remember() then writes a map holding only the new post, so a single corrupt record silently drops every other remembered post. It is tested and matches the plan ('read as nothing remembered'), and corruption is unlikely, so this is polish only. File: web/src/features/reddit/storage.ts:30.
- security, note, important: **Reddit short-link domains are not rewritten to old.reddit.com** safeHref rewrites reddit.com and its subdomains only, which is what INV-01 literally says. A link post whose external url is on a Reddit short-link or app-link domain (redd.it, reddit.app.link) is returned unchanged, and such domains redirect to reddit.com and can be handled as universal links by the Reddit app on a phone, which is the outcome ADR-0008 and the slice title want to avoid. I could not check on a device whether this happens, and the spec does not name these domains, so this is not a blocker. Worth knowing before merge, or a follow-up slice. File: web/src/features/feed/links.ts:14.
- security, note, nit: **Verifier's evidence folder holds a throwaway private key** evidence/neighbour1/key.pem is a private key the verifier generated for a self-signed TLS stand-in used in the NEIGHBOUR-1 run, with its cert.pem. It is not a live credential, and the evidence folder is not part of the branch's diff, so I treat it as not a secret. Delete it, or keep it out of anything published, so the evidence does not hold key material. File: evidence/neighbour1/key.pem.
- security, note, nit: **remember() overwrites an unreadable feed:v1 value** createExpandedStore.remember ignores the 'readable' flag from readStored, so when feed:v1 holds something that is not a JSON object it writes a fresh object holding only 'expanded', replacing the old value. The value was unusable anyway and no other feature's data survives in that case, so nothing real is lost; noting it in case the other stores treat an unreadable value differently. File: web/src/features/reddit/storage.ts:46.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 8.

Overrides the builder recorded, each with its reason:

- T08, test-passed-first-run: T08: AC-01 and FR-01 already hold from SLICE-002's link handling (a Reddit link post is linked to its own url); kept as a guard for this slice
- T12, red-not-attributed: make test stops earlier at the red Vitest files of T08 to T11 (the expanded post is not remembered yet), so its output never names e2e/reddit.spec.ts. Run alone with 'cd web && npm run build && npm run e2e -- e2e/reddit.spec.ts' it fails at e2e/reddit.spec.ts:60: after the reload the text post is not expanded (the body's second paragraph is not on the page), because the page does not yet remember expanded posts.
- T13, test-amended: web/src/features/reddit/fr05-remembered.test.tsx: Owner-approved 2026-12-06: the FR-05/INV-03 offline test compared all of feed:v1 byte for byte, but SLICE-016 (merged) records every open as a visit; the test now ignores the visits field and still asserts the saved copy and expanded-post memory are unchanged.

## Commits

- Approved by review: `fea8532286055c93ce10584a5cb60cdab1e62901`
- Brought up to date with the main branch (at `d5b42f5f4f0338fc6e5e222c70a307b9b93ecb8a`) and tested again: `e0aaf92d7746747b4cd97ddeb1ce656edff94405`
- This record was added on top of: `e0aaf92d7746747b4cd97ddeb1ce656edff94405`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
