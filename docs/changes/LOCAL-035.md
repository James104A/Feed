# Change record: LOCAL-035

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. Each evidence file is named here with its SHA-256. The files themselves are kept after cleanup, in the project's local archive (`.factory/archive/`), only when the project keeps archives or a person decided something on this ticket; a file that was kept can be checked against its hash here.

## Ticket

- Ticket: LOCAL-035
- Title: One source's posts do not bunch together in my feed
- Slice: SLICE-045
- Spec: specs/slices/SLICE-045-one-sources-posts-do-not-bunch-together-in-my-feed.md
- Risk tier: Medium
- App type: cli

## Why

> # Intent: One source's posts do not bunch together in my feed
>
> - **Ticket:** LOCAL-035 (local)
> - **Slice:** SLICE-045 at specs/slices/SLICE-045-one-sources-posts-do-not-bunch-together-in-my-feed.md
> - **Mode:** Interactive
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** The feed ranks mostly by freshness, so a source that posts in bursts fills the top of the feed with its own items one after another. On 21 December 2026 the first 17 items were all from Steelers Depot.
> - **Who it is for:** Reader
> - **Success looks like:** Opening the feed shows a mix of sources from the top down, with no source's items sitting back to back while other sources still have items to show.
>
> ## Goal ancestry
>
> - **Goal:** A personal curated reading feed that replaces social-media scrolling.
> - **Epic:** Not stated.
> - **Ticket:** LOCAL-035: One source's posts don't bunch together in my feed
> - **Slice:** SLICE-045: Items from one source are spread through the published feed rather than bunched together.
>
> ## Constraints
>
> - The 15% source cap and the Reddit limit already shipped must still hold (INV-03).
> - The order must stay repeatable for the same items at the same moment (INV-02).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** Ordinary product behavior: it changes how the feed orders and chooses items, with no settings, data or security effects.
>
> ## Deferred work
>
> - Settings in the source list to change the spreading step, its floor or the neighbour rule (SLICE-046)

## Effects on shipped behaviour

Shipped rules read at commit `d44af41cf0dc304a24457bef0a7bcec1460ca76a`.

- SLICE-007/FR-01: changed, by FR-01 in this slice. Note: "Items are now ordered by the base rank times the spread multiplier for their place among their source's items, then placed so neighbours do not share a source."
- SLICE-007/INV-02: kept, proven again by AC-05. Note: "The same items at the same moment still give the same order."
- SLICE-037/INV-01: kept, proven again by AC-04. Note: "The feed still holds no more Reddit items than the Reddit limit."
- SLICE-040/FR-01: changed, by FR-02 in this slice. Note: "The feed now keeps the items with the highest spread rank, instead of the highest base rank, within the same limits."
- SLICE-040/INV-01: kept, proven again by AC-04. Note: "No source holds more items than its limit."

## Plan

Tasks, in the plan's order:

- T01 [contract] Add 'spread_multiplier', 'spread_rank' and 'place_items' to the ranking module as stubs that change nothing ('spread_multiplier' returns 1.0, 'spread_rank' returns 'list(ranked)', 'place_items' returns 'list(kept)'), and create the test helper 'assert_spread' in full as the Interfaces section says… (cut) (done)
- T02 [test] Test the decision matrix, rules R1-1, R1-2, R2-1 and R3-1, in one table-driven test read from a copy of the cell's 'matrix-cases.json': each case builds a refresh (judging stand-in giving set scores, items published at 'NOW', so base ranks are exact) whose next place meets the case's conditions, ru… (cut) (done)
- T03 [test] Scenario AC-01: judging off, "steelers-depot" 6 items 1 to 6 minutes old, "good-blog" and "simon-willison" 3 each 6 to 10 hours old; through 'run_refresh' the feed holds all 12, 'assert_spread' holds, the first item is the newest steelers item and the steelers items run newest first — 'engine/tests… (cut) (done)
- T04 [test] Scenario AC-02: the judging stand-in scores "a" 100 and 90, "b" 60, "c" 58, all published at 'NOW'; through 'run_refresh' the order is a 1.0, b 0.6, c 0.58, a 0.9 — 'engine/tests/&lt;redacted>.py' (AC-02, FR-01, FR-03) (done)
- T05 [test] Scenario AC-03: 4 "steelers-depot" items newer than 1 "good-blog" item, limits high enough to cut nothing; the order is a steelers item, the good-blog item, then the other 3 steelers items newest first — 'engine/tests/&lt;redacted>.py' (AC-03, FR-04) (done)
- T06 [test] Scenario AC-04: max_items 60, no source_share, reddit_share 25, "steelers-depot" 25 items, seven Reddit sources of 25 posts, blogs of 80 items none over 9; the feed holds 60, at most 9 per source, at most 15 Reddit, and 'assert_spread' holds — 'engine/tests/&lt;redacted>.py' (AC-04, FR-02, INV-03) (done)
- T07 [test] Scenario AC-05: the AC-01 items fed in one order and then reversed, same 'NOW', give the same list of links; expected to pass from the start, as INV-02 is shipped behaviour this slice keeps — 'engine/tests/&lt;redacted>.py' (AC-05, INV-02) (done)
- T08 [test] Scenario AC-06: max_items 3, source_share 100, the judging stand-in scores "a" 100, 90, 80 and "b" 50, all at 'NOW'; the feed is a 1.0, b 0.5, a 0.9 and not a 0.8 — 'engine/tests/&lt;redacted>.py' (AC-06, FR-01, FR-02) (done)
- T09 [impl] Spread rank, the cut by spread rank and the placement: write 'spread_multiplier', 'spread_rank' and 'place_items'; in 'run_refresh' pass 'spread_rank(every_ranked)' to 'keep_within_limits' and 'place_items' the kept list, publishing each item's base rank as 'rank_score'; describe the step in the ar… (cut) (done)

Architecture decisions in force when it was planned:

- ADR-0001: Use Python 3.12 for the engine and strict TypeScript for the web app (digest `c1c9c38501d0fd5f830db73c95bf2914518b2df54f90e652b070d7efc70845cf`)
- ADR-0002: Build the web app with React, Vite, Tailwind CSS and the shadcn/ui design system as a static PWA (digest `0dae4bd841e09b23dc628fbd03d481a0ef67afbabb1a2517bb9071260ad6a8e1`)
- ADR-0003: Keep engine state as JSON on a data branch and personal state in browser storage; no database (digest `a035bfb5b74e35971ba1a6bb67565f7968ecf0eb49996667318e52fd2571a309`)
- ADR-0004: Test with pytest, Vitest + Testing Library and a Playwright phone smoke test, always against fixtures (digest `35cefca395637e53cbc636c27316167b1b5eb5640e61436087636c3a231dc6bd`)
- ADR-0005: Run the engine on a GitHub Actions schedule and publish the static site to GitHub Pages from a public repo (digest `31273ecb9c53ec2d3555e535723eec1e7dad7232fbdb7e4c404ffd233cc14ec2`)
- ADR-0006: Lint and format with ruff and ESLint/Prettier, type-check strictly, and treat all feed and model text as untrusted (digest `b7396998372f1e0b2b04d74177084036afffb15e29f741e49e90a7036ad4d6d5`)
- ADR-0007: Score and summarize each new item once with Claude Haiku 5.5 using structured outputs, within hard cost caps (digest `7b9109fe1d192570dc1bb39642a2c858a2441580f39832151203ccdb51c58768`)
- ADR-0008: Fetch Reddit through its official API with an RSS fallback, and never link into the Reddit app (digest `4e862881332d217659c4de601d8cfc163fc743b75a5f414750d9a5a4084877c6`)
- ADR-0009: Rank by quality x freshness with engagement and coverage boosts, and put unseen items first on the device (digest `67d8b372f73bef3b0c326d09a18a77c0c3d5d3e194c30fc5aaef86465d4677a3`)
- ADR-0010: Make feed.json, described by contracts/feed.schema.json, the only interface between engine and web app (digest `40cafb56743a631d7f0ac9b1fa8b4e09d29acec89ad9e032263995e4fddb9840`)
- ADR-0011: Validate web test fixtures against the feed.json schema with Ajv (digest `b91589992e131c2ee4f47aed144f6f53fb39622c1a2d09e220ccb65aa000cd18`)
- ADR-0012: Read feeds that block GitHub through a small relay on Vercel (digest `a0053846235412cdb11a82f9a557200639b0d50753e717fab76804245eca4668`)
- ADR-0013: Publish Feed on Vercel, and keep keys in Vercel server functions (digest `3998cca34e850d55d419539293928448893830b875b33ff10e490f0a55694c2e`)

Exceptions to an architecture decision, recorded by a person:

- None.

## Verification

### Run 1 of 1: PASS

Review loop 0, at commit `e2a3bbf5646844ac0a178ac2526736fc44425d0c`, recorded 2026-12-21T15:45:29+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/checks/AC-01/01-feed-engine.log (SHA-256 `c6b0b5c70c32c52a85d888e010529ec88631cbfc8b54ec43db6576833ef4e325`); evidence/checks/AC-01/check.txt (SHA-256 `56647197854b9ccd617f03050701690dbb4f7ffcabd5f8bb2be7fc2305096828`); evidence/checks/AC-01/driver.sh (SHA-256 `6ac423164ba33c5072591f5d876f231719eceb331740a409dba79e1da7100694`); evidence/checks/AC-01/exit-codes.json (SHA-256 `0cd8cc820554f3f24006ec8693b1241f44680f20d63d659f9c7285ef3de01c00`); evidence/checks/AC-01/observed.txt (SHA-256 `1015a34cbbe4a225194234949f0d938197693131c16bcd26d753c27d6dd5b791`); evidence/checks/AC-01/order.txt (SHA-256 `fe4fb68f241db56a7e852fa317db7ab1c312cd781e33ba53a2ffb2e0c2465619`); evidence/checks/AC-01/run.log (SHA-256 `b1697bbbaee21fc08be0eea7615aac9607803e1d0352a982422aa48244f87a01`); evidence/checks/AC-01/work/check.txt (SHA-256 `56647197854b9ccd617f03050701690dbb4f7ffcabd5f8bb2be7fc2305096828`); evidence/checks/AC-01/work/feed.json (SHA-256 `a83ce4e1a23a4c3b93f72c315794010a0c46ce01f536cb95bdf8c2ca75eb5cb6`); evidence/checks/AC-01/work/feeds.yaml (SHA-256 `b33f06ac58515b3774f0720647869078d3d8cc361cca2ae18c17c8f468db78a2`); evidence/checks/AC-01/work/feeds/good-blog.xml (SHA-256 `af8f624f6a902a6ff2ad1a39f8ae463793ad734825cbca813ba0c9d42eceaae6`); evidence/checks/AC-01/work/feeds/simon-willison.xml (SHA-256 `4c5329695ca28ce02f04def789e0b471fed2278ca597e0f8622abdadee7c6bc4`); evidence/checks/AC-01/work/feeds/steelers-depot.xml (SHA-256 `6b1a124f12e666be08777c524fcc3b9b9df9ca59688c30ccd899f5ff07d610c0`); evidence/checks/AC-01/work/state/items.json (SHA-256 `8b1ea5c22c4a55905b41757ded8f6ce1de27c0bac28bac7f3260a926f765c034`).
- AC-02 (scenario): pass. Evidence: evidence/checks/AC-02/01-feed-engine.log (SHA-256 `171014658d370a246735d1fc25cf70cad1951f600881d9fd6cbb0dd7543239ed`); evidence/checks/AC-02/driver.sh (SHA-256 `1c76aa3da2c1a592be23c6cf5b002a1268a68d01d6ada2f95ea1dec58136ccab`); evidence/checks/AC-02/exit-codes.json (SHA-256 `ee372f36750413896324aecfd6e697369a029a1bba0a77928d1d6e6f67a48435`); evidence/checks/AC-02/observed.txt (SHA-256 `9df2ed3ef377b196a1a2fa4a5d6c18b08ad2641db05cc206cd6e004a3ba43890`); evidence/checks/AC-02/order.txt (SHA-256 `eb6cedff0c03d33a1636ca4c6e58588dae4bcceab96f5f109d2e106c15ee1592`); evidence/checks/AC-02/run.log (SHA-256 `d3b80b79c68945319d7c793d1f38c71b80c2c1268caa9de932e2126004b7eb70`); evidence/checks/AC-02/work/feed.json (SHA-256 `7856936a92741cda87058035dcea19d181a4a5349ebaf4db721a17158ef32fb7`); evidence/checks/AC-02/work/feeds.yaml (SHA-256 `b76c58f75b8c66ce6a4250e7130de7774e155a27c644f6d7583aec437ca12ec8`); evidence/checks/AC-02/work/feeds/a.xml (SHA-256 `95be3babd45c1520b5ffba14e7c3a4b2722bbc98b7d081e8e2dbfd208649caab`); evidence/checks/AC-02/work/feeds/b.xml (SHA-256 `db5d7619df940337afdc1498545d3be6243a86332a4fff444056422d02b80472`); evidence/checks/AC-02/work/feeds/c.xml (SHA-256 `b51950a796d0e87bf11194adea514d468a2053a0012fe267486ccc9343bf61bc`); evidence/checks/AC-02/work/state/items.json (SHA-256 `8b1ea5c22c4a55905b41757ded8f6ce1de27c0bac28bac7f3260a926f765c034`).
- AC-03 (scenario): pass. Evidence: evidence/checks/AC-03/01-feed-engine.log (SHA-256 `d232731a8323294c1239c51483c87ef7bc9005695777f0a97d0f6539905da5f7`); evidence/checks/AC-03/driver.sh (SHA-256 `cfc8b6fa40775167e1267c2784ecc9b34466d331f1ad823d6154584233039ada`); evidence/checks/AC-03/exit-codes.json (SHA-256 `78056e8995e3ed3f8c45007b06b0bdabae326429bcdfd59df74a310127649781`); evidence/checks/AC-03/observed.txt (SHA-256 `593549f968f48e55afee436348456501399a22165a2fd548068bf91848d8a0b4`); evidence/checks/AC-03/order.txt (SHA-256 `16642302de943f930cb24271ef7f4db1775fc06a156d191a4f46e13b27c91125`); evidence/checks/AC-03/run.log (SHA-256 `33cca1129b29294443482667093e1f3acc081fa40df742352e24a2ef7cc38c03`); evidence/checks/AC-03/work/feed.json (SHA-256 `277c41e70d4f8ac546cacb9f081c7da1e1d2e456fe18aed9120ad00883cd5684`); evidence/checks/AC-03/work/feeds.yaml (SHA-256 `eb3c70efdd1233c0836d80f63c8dad927b604156080c64382247494768d52e44`); evidence/checks/AC-03/work/feeds/good-blog.xml (SHA-256 `8a30b0f04633d662676fd4c4ea61b4cf0ddffe4a1cafe12e944589db4e8fd152`); evidence/checks/AC-03/work/feeds/steelers-depot.xml (SHA-256 `162eb5808c31d50ba95e76128298d45df65525a72c24f4dd19bd94ab9f526550`); evidence/checks/AC-03/work/state/items.json (SHA-256 `8b1ea5c22c4a55905b41757ded8f6ce1de27c0bac28bac7f3260a926f765c034`).
- AC-04 (scenario): pass. Evidence: evidence/checks/AC-04/01-feed-engine.log (SHA-256 `6926c236d9c612bf106492cbc98ea7c654cbe85a0d68a4716b95912abbe0db66`); evidence/checks/AC-04/check.txt (SHA-256 `d7b2e346f7ec1ae7e318105e32cb3765b497fc1dd765cd3fd1d800ba01422540`); evidence/checks/AC-04/driver.sh (SHA-256 `3d95486bb3200d29596bab09a5541ae1192ff641510b8a76819e41492b0115a8`); evidence/checks/AC-04/exit-codes.json (SHA-256 `5a1393062c26bd2f201e0ff8670fd6e0f0033e74707898e055fbe90a4bee293f`); evidence/checks/AC-04/run.log (SHA-256 `e5a7011c5b281b5887bd5c6db693ea47d3648ab2a8df602281315e17b4c0ac74`); evidence/checks/AC-04/work/check.txt (SHA-256 `d7b2e346f7ec1ae7e318105e32cb3765b497fc1dd765cd3fd1d800ba01422540`); evidence/checks/AC-04/work/feed.json (SHA-256 `0b16dab0bb457209a403c5ddfeab1078da9252a2c136dfe36cbb00115e6b4630`); evidence/checks/AC-04/work/feeds.yaml (SHA-256 `fe22a661e2e8c302b4b78b6a59806932c1d9e71eb5129d73bbf8627efb81fc46`); evidence/checks/AC-04/work/feeds/blog1.xml (SHA-256 `29451b721a9f37c560ba23c64658236c3a6032baca748bbdd278f5ba2bddb45a`); evidence/checks/AC-04/work/feeds/blog10.xml (SHA-256 `0727b2d4f57f9fec78104fc3f97ed1bce713994efbef6c2fa2950fe5c0de874b`); evidence/checks/AC-04/work/feeds/blog2.xml (SHA-256 `882c580170eed733259b7efe7375ab36c9d5eb127c3537529a6d7ab1b2a01949`); evidence/checks/AC-04/work/feeds/blog3.xml (SHA-256 `d41df8e1e03436eee98f049dd1e0e828f50d75307f4168061b9fa74eff413fbd`); evidence/checks/AC-04/work/feeds/blog4.xml (SHA-256 `752fce4e0aa027984366b14a7914212303d6db85e9714ba721b1e709e2ac4d07`); evidence/checks/AC-04/work/feeds/blog5.xml (SHA-256 `ac54b19a56ebdaf59edcc1411ae7ce38cbb133955049210409b484176d4aa750`); evidence/checks/AC-04/work/feeds/blog6.xml (SHA-256 `8b277d18c55770d0a98fc6e17cc7bf50d6f8c79300d8f46ced43af6d7f0895d1`); evidence/checks/AC-04/work/feeds/blog7.xml (SHA-256 `7048066f349a478318a7aa2f18eeb7e319ab5e6be62161462891348c64612244`); evidence/checks/AC-04/work/feeds/blog8.xml (SHA-256 `5da70315fbfe1f0e4af449faf3ea082d31e89e23baa82d7112db30d2035a58fd`); evidence/checks/AC-04/work/feeds/blog9.xml (SHA-256 `313b7a93bc53aaef854eda513357f17edc4dbf4e469d55a49011bd43057ac4bb`); evidence/checks/AC-04/work/feeds/reddit-sub1.xml (SHA-256 `97e317331fbac85e6934fdecc39fff0566883509159c444556e81ac683fbafac`); evidence/checks/AC-04/work/feeds/reddit-sub2.xml (SHA-256 `a4f50237123c84055c6739f9ec6ec27e284a94b9550fd83e7ab511a7bfecc543`).
- AC-05 (scenario): pass. Evidence: evidence/checks/AC-05/01-feed-engine.log (SHA-256 `638d5973a5b1230488e5d1ee7aea8a0e3c5c80b2d7c3c35d5e3de63aba8cddc6`); evidence/checks/AC-05/02-feed-engine.log (SHA-256 `9246b1d28387651a9f1014af5f5f15ed0990e92beb495552caf62161708ebb3c`); evidence/checks/AC-05/driver.sh (SHA-256 `8c9d911463fcddeff773129c7d318851f8b841dd11b9be767047f83c5555ba40`); evidence/checks/AC-05/exit-codes.json (SHA-256 `0567dfdc2fc079a1f8d50f409f7f47eac175d2d09a43db475dda5e4b084c4294`); evidence/checks/AC-05/observed.txt (SHA-256 `51b031a438a31d9a4d49182536841c44ffcdcce8aab208524eb1e84fa34b04aa`); evidence/checks/AC-05/order-forward.txt (SHA-256 `c0dbe42a587a479da747bf034ea5ecfbfde6a2e85f6fe441cc48448f5fc0d85f`); evidence/checks/AC-05/order-reversed.txt (SHA-256 `c0dbe42a587a479da747bf034ea5ecfbfde6a2e85f6fe441cc48448f5fc0d85f`); evidence/checks/AC-05/run.log (SHA-256 `0adb5323bc59016132afc0cd7eab5e229bdfc7f4551de2008cbc8351d0eea203`); evidence/checks/AC-05/work/c1.yaml (SHA-256 `b33f06ac58515b3774f0720647869078d3d8cc361cca2ae18c17c8f468db78a2`); evidence/checks/AC-05/work/c2.yaml (SHA-256 `0a0355234577a760941211b97f1d04309ba1825ae716ac5d1f8ba176d5f46aa1`); evidence/checks/AC-05/work/f1/good-blog.xml (SHA-256 `af8f624f6a902a6ff2ad1a39f8ae463793ad734825cbca813ba0c9d42eceaae6`); evidence/checks/AC-05/work/f1/simon-willison.xml (SHA-256 `4c5329695ca28ce02f04def789e0b471fed2278ca597e0f8622abdadee7c6bc4`); evidence/checks/AC-05/work/f1/steelers-depot.xml (SHA-256 `6b1a124f12e666be08777c524fcc3b9b9df9ca59688c30ccd899f5ff07d610c0`); evidence/checks/AC-05/work/f2/good-blog.xml (SHA-256 `fe74e557babf5587a9f1ad8d26732df810ae7da4ffd4b19cfb2f77dbe8d052b6`); evidence/checks/AC-05/work/f2/simon-willison.xml (SHA-256 `694ef00c0e53aa5ee252f8e3b917b80b0254dcdb43a95d7bf76a68eb094a210e`); evidence/checks/AC-05/work/f2/steelers-depot.xml (SHA-256 `9e80b1ec562b21ed349006582b563a68ca62c884eae87cd7efa2e9c494e38f25`); evidence/checks/AC-05/work/out1.json (SHA-256 `a83ce4e1a23a4c3b93f72c315794010a0c46ce01f536cb95bdf8c2ca75eb5cb6`); evidence/checks/AC-05/work/out2.json (SHA-256 `a83ce4e1a23a4c3b93f72c315794010a0c46ce01f536cb95bdf8c2ca75eb5cb6`); evidence/checks/AC-05/work/state/items.json (SHA-256 `8b1ea5c22c4a55905b41757ded8f6ce1de27c0bac28bac7f3260a926f765c034`).
- AC-06 (scenario): pass. Evidence: evidence/checks/AC-06/01-feed-engine.log (SHA-256 `444676857b3947ebd16700a793ca498b035067805cc52201ef393a56283bbef0`); evidence/checks/AC-06/driver.sh (SHA-256 `62082bbfda44c54afc37568bb9f38140b8e8a0d6f11fc0c998b119274cf02066`); evidence/checks/AC-06/exit-codes.json (SHA-256 `45999b5c384542d0c221a5308885637c50d445229a26bd46f65b3f3173119a3e`); evidence/checks/AC-06/observed.txt (SHA-256 `7ce6683fb3b2b362dd1a2cfdcde3a1e30b5feee635116449791df7193df4fcce`); evidence/checks/AC-06/order.txt (SHA-256 `7dae323ad2959242d40a47e0c3f1fcca47f044bf842d2a010458a911657775ce`); evidence/checks/AC-06/run.log (SHA-256 `abc6f1ee7b660bffd7ededaca1715e0e8f453672e506449026cc3e72931e2699`); evidence/checks/AC-06/work/feed.json (SHA-256 `9e6c2bb53d5ed0cca1d43869edb4ec10857ae328f3a6e435a844a01407420d72`); evidence/checks/AC-06/work/feeds.yaml (SHA-256 `a93de0c21da91e523454d98bdf401d8f49b48906f8840a1c07abf9cca461dc46`); evidence/checks/AC-06/work/feeds/a.xml (SHA-256 `46c266ebe6c6513fcb1e6ce81760ad3848c95c4749bde7a733a2c6d18141b4cc`); evidence/checks/AC-06/work/feeds/b.xml (SHA-256 `409f21948723313825d22502a50d71c17a756093fcd4aa760b4f47e3682ea19e`); evidence/checks/AC-06/work/state/items.json (SHA-256 `8b1ea5c22c4a55905b41757ded8f6ce1de27c0bac28bac7f3260a926f765c034`).
- R1 (matrix rule): pass. Evidence: evidence/checks/R1/tests.log (SHA-256 `770d4fbdb6d630083686f3b8d084b67780b501d78c9b740bd0a9ff40f713332e`).
- R2 (matrix rule): pass. Evidence: evidence/checks/R2/tests.log (SHA-256 `c3ff038b61b66c21fd5f8f0b9fbdba89c306bc36dd8a1377c4c1f4b5d24f06d4`).
- R3 (matrix rule): pass. Evidence: evidence/checks/R3/tests.log (SHA-256 `4c3f3d59003234b783f92f68dd8dc526b423e1a74454ef4c81dd923ac67b4825`).

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `825217fd872db280147f56c07d84e6bcfa502bb4f6de89773516fe3364de890a`)
- evidence/lib.sh (SHA-256 `ec8d9f94b5b34844bc22909c5202278e0bc210ef99f524defd1ffd03a560d453`)
- evidence/test-suite.log (SHA-256 `57675e693fd7a27bfcde4ed1fc6fe06a1ec3af2e7c6b7db2e4dfaff163afb929`)
- evidence/tests-run.log (SHA-256 `57675e693fd7a27bfcde4ed1fc6fe06a1ec3af2e7c6b7db2e4dfaff163afb929`)

## Review

### Round 1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `e2a3bbf5646844ac0a178ac2526736fc44425d0c`; decided 2026-12-21T15:47:02+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, nit: **Unneeded clamp in spread_multiplier** spread_multiplier uses max(0, place), but its only caller (spread_rank) passes counts from 0 upward, so the clamp can never act. It is harmless and keeps the function total; drop it or leave it, nothing breaks either way. File: engine/src/feed_engine/rank.py:117.
- product, note, important: **rank_score is no longer non-increasing down the feed, and ADR-0009 still describes a list in rank order** refresh.py now publishes each item's base rank as rank_score while the file order follows spread rank and placement, so rank_score values can rise from one item to the next (AC-02 publishes 1.0, 0.6, 0.58, 0.9). The spec states this is intended and docs/architecture.md says so, and the web code does not read rank_score or re-sort, so nothing breaks today. ADR-0009's text ("cut at max_items ... unseen items in rank order") has not changed; only people change ADRs, so someone should decide whether it needs an update. Any future consumer that assumes rank_score is sorted would be wrong. File: engine/src/feed_engine/refresh.py:136.
- product, note, nit: **Driven evidence for AC-02 and AC-06 does not show the spec's exact numbers** The verifier could not set exact base ranks through the CLI, so evidence/checks/AC-02 and AC-06 show the right shape (second item of a source drops below b and c; third item of a loses its place) with recency-based ranks, and the exact 0.54 and 0.32 spread values are proven only by test_slice045_ac02 and test_slice045_ac06, which do assert them through run_refresh. Acceptable; noted so a reader knows where the exact values are proven. File: evidence/summary.json.
- product, note, nit: **Matrix rule evidence lists no per-test result** evidence/summary.json tests_proof gives every test of R1 to R3 the result "no result in the run"; the proof rests on the whole suite having passed (exit 0, log in test-suite.log). I read test_slice045_decision_matrix.py against the cases and they assert each case's outcome, so this does not change my vote. File: evidence/summary.json.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 7.

Overrides the builder recorded, each with its reason:

- T07, red-not-attributed: AC-05 passes from the start, as the plan says (INV-02 is shipped SLICE-007 behaviour the stubs keep); the nine failures in the output are the committed T02 to T06 tests, whose code is T09

## Size

What this change adds and deletes, by kind of file, from where its branch leaves the main branch, to the commit this record is added on top of; this record is not counted. 72 lines of product code in 2 files. The other 805 lines are tests (672), this slice's spec and MACH's records (132) and docs (1).

- Product code: 72 lines in 2 files (58 added, 14 deleted)
- Tests: 672 lines in 16 files (613 added, 59 deleted)
- This slice's spec and MACH's records: 132 lines in 1 file (132 added, 0 deleted)
- Docs: 1 line in 1 file (1 added, 0 deleted)
- In all: 877 lines in 20 files (804 added, 73 deleted)

## Commits

- Approved by review: `e2a3bbf5646844ac0a178ac2526736fc44425d0c`
- This record was added on top of: `e2a3bbf5646844ac0a178ac2526736fc44425d0c`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.

## For MACH

Facts for release qualification, read by MACH from the main branch. Do not edit: a record changed after it landed no longer counts.

<!-- mach:change-record version=2 -->
```json
{
 "blockers": [],
 "blockers_recorded": 0,
 "commits": {
  "approved": "e2a3bbf5646844ac0a178ac2526736fc44425d0c",
  "base": "e2a3bbf5646844ac0a178ac2526736fc44425d0c",
  "revalidated": null
 },
 "contracts": [],
 "depends_on": [],
 "epic_id": null,
 "issue": null,
 "review": {
  "blockers": 0,
  "exceptions": [],
  "head": "e2a3bbf5646844ac0a178ac2526736fc44425d0c",
  "human_approval": null,
  "human_approval_required": false,
  "outcome": "APPROVED",
  "risk": "Medium",
  "round": 1
 },
 "revision": null,
 "size": {
  "files": 20,
  "added": 804,
  "deleted": 73,
  "lines": 877,
  "product": {
   "files": 2,
   "added": 58,
   "deleted": 14,
   "lines": 72
  },
  "tests": {
   "files": 16,
   "added": 613,
   "deleted": 59,
   "lines": 672
  },
  "contracts": {
   "files": 0,
   "added": 0,
   "deleted": 0,
   "lines": 0
  },
  "migrations": {
   "files": 0,
   "added": 0,
   "deleted": 0,
   "lines": 0
  },
  "records": {
   "files": 1,
   "added": 132,
   "deleted": 0,
   "lines": 132
  },
  "generated": {
   "files": 0,
   "added": 0,
   "deleted": 0,
   "lines": 0
  },
  "config": {
   "files": 0,
   "added": 0,
   "deleted": 0,
   "lines": 0
  },
  "docs": {
   "files": 1,
   "added": 1,
   "deleted": 0,
   "lines": 1
  },
  "other": {
   "files": 0,
   "added": 0,
   "deleted": 0,
   "lines": 0
  }
 },
 "slice_id": "SLICE-045",
 "spec": {
  "path": "specs/slices/SLICE-045-one-sources-posts-do-not-bunch-together-in-my-feed.md",
  "sha256": "d45622226b6e185199f788767bc92423965bed3f690d33c6e62c4724f7fb4887"
 },
 "ticket_id": "LOCAL-035",
 "verification": {
  "checks": {
   "AC-01": {
    "evidence": [
     "checks/AC-01/01-feed-engine.log",
     "checks/AC-01/check.txt",
     "checks/AC-01/driver.sh",
     "checks/AC-01/exit-codes.json",
     "checks/AC-01/observed.txt",
     "checks/AC-01/order.txt",
     "checks/AC-01/run.log",
     "checks/AC-01/work/check.txt",
     "checks/AC-01/work/feed.json",
     "checks/AC-01/work/feeds.yaml",
     "checks/AC-01/work/feeds/good-blog.xml",
     "checks/AC-01/work/feeds/simon-willison.xml",
     "checks/AC-01/work/feeds/steelers-depot.xml",
     "checks/AC-01/work/state/items.json"
    ],
    "note": "Ran feed-engine refresh with steelers-depot (6 items, 1 to 6 min old), good-blog and simon-willison (3 each, 6 to 6.5h old), source_share 100. feed.json held 12 items (observed.txt), adjacent same-source pairs: none, first item steelers-depot p1 (newest), steelers-depot items p1..p6 newest first. O…",
    "result": "pass"
   },
   "AC-02": {
    "evidence": [
     "checks/AC-02/01-feed-engine.log",
     "checks/AC-02/driver.sh",
     "checks/AC-02/exit-codes.json",
     "checks/AC-02/observed.txt",
     "checks/AC-02/order.txt",
     "checks/AC-02/run.log",
     "checks/AC-02/work/feed.json",
     "checks/AC-02/work/feeds.yaml",
     "checks/AC-02/work/feeds/a.xml",
     "checks/AC-02/work/feeds/b.xml",
     "checks/AC-02/work/feeds/c.xml",
     "checks/AC-02/work/state/items.json"
    ],
    "note": "Exact base ranks 1.0/0.9/0.6/0.58 cannot be set through the CLI without judging, so I used recency-based ranks: a1 0.4985, a2 0.4971, b 0.393, c 0.366. Observed order a p1, b, c, a p2 (order.txt): the second a item (spread about 0.298) fell below b and c although its base rank is nearly equal to a1…",
    "result": "pass"
   },
   "AC-03": {
    "evidence": [
     "checks/AC-03/01-feed-engine.log",
     "checks/AC-03/driver.sh",
     "checks/AC-03/exit-codes.json",
     "checks/AC-03/observed.txt",
     "checks/AC-03/order.txt",
     "checks/AC-03/run.log",
     "checks/AC-03/work/feed.json",
     "checks/AC-03/work/feeds.yaml",
     "checks/AC-03/work/feeds/good-blog.xml",
     "checks/AC-03/work/feeds/steelers-depot.xml",
     "checks/AC-03/work/state/items.json"
    ],
    "note": "steelers-depot 4 fresh items, good-blog 1 item 8h old. Observed order: steelers-depot p1, good-blog p1, steelers-depot p2, p3, p4 (order.txt), as the spec says.",
    "result": "pass"
   },
   "AC-04": {
    "evidence": [
     "checks/AC-04/01-feed-engine.log",
     "checks/AC-04/check.txt",
     "checks/AC-04/driver.sh",
     "checks/AC-04/exit-codes.json",
     "checks/AC-04/run.log",
     "checks/AC-04/work/check.txt",
     "checks/AC-04/work/feed.json",
     "checks/AC-04/work/feeds.yaml",
     "checks/AC-04/work/feeds/blog1.xml",
     "checks/AC-04/work/feeds/blog10.xml",
     "checks/AC-04/work/feeds/blog2.xml",
     "checks/AC-04/work/feeds/blog3.xml",
     "checks/AC-04/work/feeds/blog4.xml",
     "checks/AC-04/work/feeds/blog5.xml",
     "checks/AC-04/work/feeds/blog6.xml",
     "checks/AC-04/work/feeds/blog7.xml",
     "checks/AC-04/work/feeds/blog8.xml",
     "checks/AC-04/work/feeds/blog9.xml",
     "checks/AC-04/work/feeds/reddit-sub1.xml",
     "checks/AC-04/work/feeds/reddit-sub2.xml"
    ],
    "note": "max_items 60, no source_share, reddit_share 25, steelers-depot 25 items, 7 reddit sources with 25 posts each, 10 blogs with 8 items each. feed.json held 60 items, max 9 per source, 15 Reddit items, no adjacent same-source items (check.txt).",
    "result": "pass"
   },
   "AC-05": {
    "evidence": [
     "checks/AC-05/01-feed-engine.log",
     "checks/AC-05/02-feed-engine.log",
     "checks/AC-05/driver.sh",
     "checks/AC-05/exit-codes.json",
     "checks/AC-05/observed.txt",
     "checks/AC-05/order-forward.txt",
     "checks/AC-05/order-reversed.txt",
     "checks/AC-05/run.log",
     "checks/AC-05/work/c1.yaml",
     "checks/AC-05/work/c2.yaml",
     "checks/AC-05/work/f1/good-blog.xml",
     "checks/AC-05/work/f1/simon-willison.xml",
     "checks/AC-05/work/f1/steelers-depot.xml",
     "checks/AC-05/work/f2/good-blog.xml",
     "checks/AC-05/work/f2/simon-willison.xml",
     "checks/AC-05/work/f2/steelers-depot.xml",
     "checks/AC-05/work/out1.json",
     "checks/AC-05/work/out2.json",
     "checks/AC-05/work/state/items.json"
    ],
    "note": "AC-01 data run forward with sources in order, then with every sample feed's entries reversed and the source list reversed, same --now. Both gave 12 items and identical url order (order-forward.txt, order-reversed.txt, expect saw equal).",
    "result": "pass"
   },
   "AC-06": {
    "evidence": [
     "checks/AC-06/01-feed-engine.log",
     "checks/AC-06/driver.sh",
     "checks/AC-06/exit-codes.json",
     "checks/AC-06/observed.txt",
     "checks/AC-06/order.txt",
     "checks/AC-06/run.log",
     "checks/AC-06/work/feed.json",
     "checks/AC-06/work/feeds.yaml",
     "checks/AC-06/work/feeds/a.xml",
     "checks/AC-06/work/feeds/b.xml",
     "checks/AC-06/work/state/items.json"
    ],
    "note": "As for AC-02, exact ranks 1.0/0.9/0.8/0.5 are not settable through the CLI; used a with 4 fresh items (rank about 0.497 each) and b with 1 item (0.366), max_items 3, source_share 100. Observed feed: a p1, b p1, a p2 and no a p3/p4 (order.txt). Matches the scenario's shape.",
    "result": "pass"
   },
   "R1": {
    "evidence": [
     "checks/R1/tests.log"
    ],
    "note": "test_slice045_decision_matrix.py::test_the_place_is_filled_as_the_matrix_says runs cases R1-1 and R1-2 through run_refresh with set judged qualities: R1-1 (another source unplaced, best does not share the source above) asserts b1 fills place 1; R1-2 (no other source, best does not share) asserts b2…",
    "result": "pass"
   },
   "R2": {
    "evidence": [
     "checks/R2/tests.log"
    ],
    "note": "Case R2-1: a [100,90], b [50]; place 1 follows a1, best unplaced a2 shares the source, b1 is another source; the test asserts b1 fills it, valid feed written, assert_spread holds. The test also checks the case conditions match the matrix. Suite passed.",
    "result": "pass"
   },
   "R3": {
    "evidence": [
     "checks/R3/tests.log"
    ],
    "note": "Case R3-1: a [100,95,90], b [60]; place 3 follows a2 with only a3 left; the test asserts a3 fills the place, valid feed written. Conditions asserted against the matrix by test_every_case_of_the_matrix_has_a_refresh_and_none_is_left_over. Suite passed.",
    "result": "pass"
   }
  },
  "checks_recorded": 9,
  "evidence_files": [
   {
    "file": "checks/AC-01/01-feed-engine.log",
    "sha256": "c6b0b5c70c32c52a85d888e010529ec88631cbfc8b54ec43db6576833ef4e325"
   },
   {
    "file": "checks/AC-01/check.txt",
    "sha256": "56647197854b9ccd617f03050701690dbb4f7ffcabd5f8bb2be7fc2305096828"
   },
   {
    "file": "checks/AC-01/driver.sh",
    "sha256": "6ac423164ba33c5072591f5d876f231719eceb331740a409dba79e1da7100694"
   },
   {
    "file": "checks/AC-01/exit-codes.json",
    "sha256": "0cd8cc820554f3f24006ec8693b1241f44680f20d63d659f9c7285ef3de01c00"
   },
   {
    "file": "checks/AC-01/observed.txt",
    "sha256": "1015a34cbbe4a225194234949f0d938197693131c16bcd26d753c27d6dd5b791"
   },
   {
    "file": "checks/AC-01/order.txt",
    "sha256": "fe4fb68f241db56a7e852fa317db7ab1c312cd781e33ba53a2ffb2e0c2465619"
   },
   {
    "file": "checks/AC-01/run.log",
    "sha256": "b1697bbbaee21fc08be0eea7615aac9607803e1d0352a982422aa48244f87a01"
   },
   {
    "file": "checks/AC-01/work/check.txt",
    "sha256": "56647197854b9ccd617f03050701690dbb4f7ffcabd5f8bb2be7fc2305096828"
   },
   {
    "file": "checks/AC-01/work/feed.json",
    "sha256": "a83ce4e1a23a4c3b93f72c315794010a0c46ce01f536cb95bdf8c2ca75eb5cb6"
   },
   {
    "file": "checks/AC-01/work/feeds.yaml",
    "sha256": "b33f06ac58515b3774f0720647869078d3d8cc361cca2ae18c17c8f468db78a2"
   },
   {
    "file": "checks/AC-01/work/feeds/good-blog.xml",
    "sha256": "af8f624f6a902a6ff2ad1a39f8ae463793ad734825cbca813ba0c9d42eceaae6"
   },
   {
    "file": "checks/AC-01/work/feeds/simon-willison.xml",
    "sha256": "4c5329695ca28ce02f04def789e0b471fed2278ca597e0f8622abdadee7c6bc4"
   },
   {
    "file": "checks/AC-01/work/feeds/steelers-depot.xml",
    "sha256": "6b1a124f12e666be08777c524fcc3b9b9df9ca59688c30ccd899f5ff07d610c0"
   },
   {
    "file": "checks/AC-01/work/state/items.json",
    "sha256": "8b1ea5c22c4a55905b41757ded8f6ce1de27c0bac28bac7f3260a926f765c034"
   },
   {
    "file": "checks/AC-02/01-feed-engine.log",
    "sha256": "171014658d370a246735d1fc25cf70cad1951f600881d9fd6cbb0dd7543239ed"
   },
   {
    "file": "checks/AC-02/driver.sh",
    "sha256": "1c76aa3da2c1a592be23c6cf5b002a1268a68d01d6ada2f95ea1dec58136ccab"
   },
   {
    "file": "checks/AC-02/exit-codes.json",
    "sha256": "ee372f36750413896324aecfd6e697369a029a1bba0a77928d1d6e6f67a48435"
   },
   {
    "file": "checks/AC-02/observed.txt",
    "sha256": "9df2ed3ef377b196a1a2fa4a5d6c18b08ad2641db05cc206cd6e004a3ba43890"
   },
   {
    "file": "checks/AC-02/order.txt",
    "sha256": "eb6cedff0c03d33a1636ca4c6e58588dae4bcceab96f5f109d2e106c15ee1592"
   },
   {
    "file": "checks/AC-02/run.log",
    "sha256": "d3b80b79c68945319d7c793d1f38c71b80c2c1268caa9de932e2126004b7eb70"
   },
   {
    "file": "checks/AC-02/work/feed.json",
    "sha256": "7856936a92741cda87058035dcea19d181a4a5349ebaf4db721a17158ef32fb7"
   },
   {
    "file": "checks/AC-02/work/feeds.yaml",
    "sha256": "b76c58f75b8c66ce6a4250e7130de7774e155a27c644f6d7583aec437ca12ec8"
   },
   {
    "file": "checks/AC-02/work/feeds/a.xml",
    "sha256": "95be3babd45c1520b5ffba14e7c3a4b2722bbc98b7d081e8e2dbfd208649caab"
   },
   {
    "file": "checks/AC-02/work/feeds/b.xml",
    "sha256": "db5d7619df940337afdc1498545d3be6243a86332a4fff444056422d02b80472"
   },
   {
    "file": "checks/AC-02/work/feeds/c.xml",
    "sha256": "b51950a796d0e87bf11194adea514d468a2053a0012fe267486ccc9343bf61bc"
   },
   {
    "file": "checks/AC-02/work/state/items.json",
    "sha256": "8b1ea5c22c4a55905b41757ded8f6ce1de27c0bac28bac7f3260a926f765c034"
   },
   {
    "file": "checks/AC-03/01-feed-engine.log",
    "sha256": "d232731a8323294c1239c51483c87ef7bc9005695777f0a97d0f6539905da5f7"
   },
   {
    "file": "checks/AC-03/driver.sh",
    "sha256": "cfc8b6fa40775167e1267c2784ecc9b34466d331f1ad823d6154584233039ada"
   },
   {
    "file": "checks/AC-03/exit-codes.json",
    "sha256": "78056e8995e3ed3f8c45007b06b0bdabae326429bcdfd59df74a310127649781"
   },
   {
    "file": "checks/AC-03/observed.txt",
    "sha256": "593549f968f48e55afee436348456501399a22165a2fd548068bf91848d8a0b4"
   },
   {
    "file": "checks/AC-03/order.txt",
    "sha256": "16642302de943f930cb24271ef7f4db1775fc06a156d191a4f46e13b27c91125"
   },
   {
    "file": "checks/AC-03/run.log",
    "sha256": "33cca1129b29294443482667093e1f3acc081fa40df742352e24a2ef7cc38c03"
   },
   {
    "file": "checks/AC-03/work/feed.json",
    "sha256": "277c41e70d4f8ac546cacb9f081c7da1e1d2e456fe18aed9120ad00883cd5684"
   },
   {
    "file": "checks/AC-03/work/feeds.yaml",
    "sha256": "eb3c70efdd1233c0836d80f63c8dad927b604156080c64382247494768d52e44"
   },
   {
    "file": "checks/AC-03/work/feeds/good-blog.xml",
    "sha256": "8a30b0f04633d662676fd4c4ea61b4cf0ddffe4a1cafe12e944589db4e8fd152"
   },
   {
    "file": "checks/AC-03/work/feeds/steelers-depot.xml",
    "sha256": "162eb5808c31d50ba95e76128298d45df65525a72c24f4dd19bd94ab9f526550"
   },
   {
    "file": "checks/AC-03/work/state/items.json",
    "sha256": "8b1ea5c22c4a55905b41757ded8f6ce1de27c0bac28bac7f3260a926f765c034"
   },
   {
    "file": "checks/AC-04/01-feed-engine.log",
    "sha256": "6926c236d9c612bf106492cbc98ea7c654cbe85a0d68a4716b95912abbe0db66"
   },
   {
    "file": "checks/AC-04/check.txt",
    "sha256": "d7b2e346f7ec1ae7e318105e32cb3765b497fc1dd765cd3fd1d800ba01422540"
   },
   {
    "file": "checks/AC-04/driver.sh",
    "sha256": "3d95486bb3200d29596bab09a5541ae1192ff641510b8a76819e41492b0115a8"
   },
   {
    "file": "checks/AC-04/exit-codes.json",
    "sha256": "5a1393062c26bd2f201e0ff8670fd6e0f0033e74707898e055fbe90a4bee293f"
   },
   {
    "file": "checks/AC-04/run.log",
    "sha256": "e5a7011c5b281b5887bd5c6db693ea47d3648ab2a8df602281315e17b4c0ac74"
   },
   {
    "file": "checks/AC-04/work/check.txt",
    "sha256": "d7b2e346f7ec1ae7e318105e32cb3765b497fc1dd765cd3fd1d800ba01422540"
   },
   {
    "file": "checks/AC-04/work/feed.json",
    "sha256": "0b16dab0bb457209a403c5ddfeab1078da9252a2c136dfe36cbb00115e6b4630"
   },
   {
    "file": "checks/AC-04/work/feeds.yaml",
    "sha256": "fe22a661e2e8c302b4b78b6a59806932c1d9e71eb5129d73bbf8627efb81fc46"
   },
   {
    "file": "checks/AC-04/work/feeds/blog1.xml",
    "sha256": "29451b721a9f37c560ba23c64658236c3a6032baca748bbdd278f5ba2bddb45a"
   },
   {
    "file": "checks/AC-04/work/feeds/blog10.xml",
    "sha256": "0727b2d4f57f9fec78104fc3f97ed1bce713994efbef6c2fa2950fe5c0de874b"
   },
   {
    "file": "checks/AC-04/work/feeds/blog2.xml",
    "sha256": "882c580170eed733259b7efe7375ab36c9d5eb127c3537529a6d7ab1b2a01949"
   },
   {
    "file": "checks/AC-04/work/feeds/blog3.xml",
    "sha256": "d41df8e1e03436eee98f049dd1e0e828f50d75307f4168061b9fa74eff413fbd"
   },
   {
    "file": "checks/AC-04/work/feeds/blog4.xml",
    "sha256": "752fce4e0aa027984366b14a7914212303d6db85e9714ba721b1e709e2ac4d07"
   },
   {
    "file": "checks/AC-04/work/feeds/blog5.xml",
    "sha256": "ac54b19a56ebdaf59edcc1411ae7ce38cbb133955049210409b484176d4aa750"
   },
   {
    "file": "checks/AC-04/work/feeds/blog6.xml",
    "sha256": "8b277d18c55770d0a98fc6e17cc7bf50d6f8c79300d8f46ced43af6d7f0895d1"
   },
   {
    "file": "checks/AC-04/work/feeds/blog7.xml",
    "sha256": "7048066f349a478318a7aa2f18eeb7e319ab5e6be62161462891348c64612244"
   },
   {
    "file": "checks/AC-04/work/feeds/blog8.xml",
    "sha256": "5da70315fbfe1f0e4af449faf3ea082d31e89e23baa82d7112db30d2035a58fd"
   },
   {
    "file": "checks/AC-04/work/feeds/blog9.xml",
    "sha256": "313b7a93bc53aaef854eda513357f17edc4dbf4e469d55a49011bd43057ac4bb"
   },
   {
    "file": "checks/AC-04/work/feeds/reddit-sub1.xml",
    "sha256": "97e317331fbac85e6934fdecc39fff0566883509159c444556e81ac683fbafac"
   },
   {
    "file": "checks/AC-04/work/feeds/reddit-sub2.xml",
    "sha256": "a4f50237123c84055c6739f9ec6ec27e284a94b9550fd83e7ab511a7bfecc543"
   },
   {
    "file": "checks/AC-04/work/feeds/reddit-sub3.xml",
    "sha256": "6c799d694a5eba1728790783ff57182676f58faec7eff3b6f50df13881be91ea"
   },
   {
    "file": "checks/AC-04/work/feeds/reddit-sub4.xml",
    "sha256": "f9ba2bb3014d2135c9891d172426894d916e33589a3adefeb648870f7887a67a"
   },
   {
    "file": "checks/AC-04/work/feeds/reddit-sub5.xml",
    "sha256": "69d866dad48492c05e6fe6c34cd642a1e2b715e965c0b5d5fce2694e6a6fe660"
   },
   {
    "file": "checks/AC-04/work/feeds/reddit-sub6.xml",
    "sha256": "ab8004ad26169c5abf03f77d620b7c4b7e177e22fdaf809268052873ea7730e4"
   },
   {
    "file": "checks/AC-04/work/feeds/reddit-sub7.xml",
    "sha256": "1169d9d827a5109ab513e066fe003606a6b9ecc1bc362703bc5bf75b890eb5cf"
   },
   {
    "file": "checks/AC-04/work/feeds/steelers-depot.xml",
    "sha256": "20cc40e4daf844be892d7fee446d3231c92939e6753e544b4899bdf1ad59c07f"
   },
   {
    "file": "checks/AC-04/work/state/items.json",
    "sha256": "8b1ea5c22c4a55905b41757ded8f6ce1de27c0bac28bac7f3260a926f765c034"
   },
   {
    "file": "checks/AC-05/01-feed-engine.log",
    "sha256": "638d5973a5b1230488e5d1ee7aea8a0e3c5c80b2d7c3c35d5e3de63aba8cddc6"
   },
   {
    "file": "checks/AC-05/02-feed-engine.log",
    "sha256": "9246b1d28387651a9f1014af5f5f15ed0990e92beb495552caf62161708ebb3c"
   },
   {
    "file": "checks/AC-05/driver.sh",
    "sha256": "8c9d911463fcddeff773129c7d318851f8b841dd11b9be767047f83c5555ba40"
   },
   {
    "file": "checks/AC-05/exit-codes.json",
    "sha256": "0567dfdc2fc079a1f8d50f409f7f47eac175d2d09a43db475dda5e4b084c4294"
   },
   {
    "file": "checks/AC-05/observed.txt",
    "sha256": "51b031a438a31d9a4d49182536841c44ffcdcce8aab208524eb1e84fa34b04aa"
   },
   {
    "file": "checks/AC-05/order-forward.txt",
    "sha256": "c0dbe42a587a479da747bf034ea5ecfbfde6a2e85f6fe441cc48448f5fc0d85f"
   },
   {
    "file": "checks/AC-05/order-reversed.txt",
    "sha256": "c0dbe42a587a479da747bf034ea5ecfbfde6a2e85f6fe441cc48448f5fc0d85f"
   },
   {
    "file": "checks/AC-05/run.log",
    "sha256": "0adb5323bc59016132afc0cd7eab5e229bdfc7f4551de2008cbc8351d0eea203"
   },
   {
    "file": "checks/AC-05/work/c1.yaml",
    "sha256": "b33f06ac58515b3774f0720647869078d3d8cc361cca2ae18c17c8f468db78a2"
   },
   {
    "file": "checks/AC-05/work/c2.yaml",
    "sha256": "0a0355234577a760941211b97f1d04309ba1825ae716ac5d1f8ba176d5f46aa1"
   },
   {
    "file": "checks/AC-05/work/f1/good-blog.xml",
    "sha256": "af8f624f6a902a6ff2ad1a39f8ae463793ad734825cbca813ba0c9d42eceaae6"
   },
   {
    "file": "checks/AC-05/work/f1/simon-willison.xml",
    "sha256": "4c5329695ca28ce02f04def789e0b471fed2278ca597e0f8622abdadee7c6bc4"
   },
   {
    "file": "checks/AC-05/work/f1/steelers-depot.xml",
    "sha256": "6b1a124f12e666be08777c524fcc3b9b9df9ca59688c30ccd899f5ff07d610c0"
   },
   {
    "file": "checks/AC-05/work/f2/good-blog.xml",
    "sha256": "fe74e557babf5587a9f1ad8d26732df810ae7da4ffd4b19cfb2f77dbe8d052b6"
   },
   {
    "file": "checks/AC-05/work/f2/simon-willison.xml",
    "sha256": "694ef00c0e53aa5ee252f8e3b917b80b0254dcdb43a95d7bf76a68eb094a210e"
   },
   {
    "file": "checks/AC-05/work/f2/steelers-depot.xml",
    "sha256": "9e80b1ec562b21ed349006582b563a68ca62c884eae87cd7efa2e9c494e38f25"
   },
   {
    "file": "checks/AC-05/work/out1.json",
    "sha256": "a83ce4e1a23a4c3b93f72c315794010a0c46ce01f536cb95bdf8c2ca75eb5cb6"
   },
   {
    "file": "checks/AC-05/work/out2.json",
    "sha256": "a83ce4e1a23a4c3b93f72c315794010a0c46ce01f536cb95bdf8c2ca75eb5cb6"
   },
   {
    "file": "checks/AC-05/work/state/items.json",
    "sha256": "8b1ea5c22c4a55905b41757ded8f6ce1de27c0bac28bac7f3260a926f765c034"
   },
   {
    "file": "checks/AC-06/01-feed-engine.log",
    "sha256": "444676857b3947ebd16700a793ca498b035067805cc52201ef393a56283bbef0"
   },
   {
    "file": "checks/AC-06/driver.sh",
    "sha256": "62082bbfda44c54afc37568bb9f38140b8e8a0d6f11fc0c998b119274cf02066"
   },
   {
    "file": "checks/AC-06/exit-codes.json",
    "sha256": "45999b5c384542d0c221a5308885637c50d445229a26bd46f65b3f3173119a3e"
   },
   {
    "file": "checks/AC-06/observed.txt",
    "sha256": "7ce6683fb3b2b362dd1a2cfdcde3a1e30b5feee635116449791df7193df4fcce"
   },
   {
    "file": "checks/AC-06/order.txt",
    "sha256": "7dae323ad2959242d40a47e0c3f1fcca47f044bf842d2a010458a911657775ce"
   },
   {
    "file": "checks/AC-06/run.log",
    "sha256": "abc6f1ee7b660bffd7ededaca1715e0e8f453672e506449026cc3e72931e2699"
   },
   {
    "file": "checks/AC-06/work/feed.json",
    "sha256": "9e6c2bb53d5ed0cca1d43869edb4ec10857ae328f3a6e435a844a01407420d72"
   },
   {
    "file": "checks/AC-06/work/feeds.yaml",
    "sha256": "a93de0c21da91e523454d98bdf401d8f49b48906f8840a1c07abf9cca461dc46"
   },
   {
    "file": "checks/AC-06/work/feeds/a.xml",
    "sha256": "46c266ebe6c6513fcb1e6ce81760ad3848c95c4749bde7a733a2c6d18141b4cc"
   },
   {
    "file": "checks/AC-06/work/feeds/b.xml",
    "sha256": "409f21948723313825d22502a50d71c17a756093fcd4aa760b4f47e3682ea19e"
   },
   {
    "file": "checks/AC-06/work/state/items.json",
    "sha256": "8b1ea5c22c4a55905b41757ded8f6ce1de27c0bac28bac7f3260a926f765c034"
   },
   {
    "file": "checks/R1/tests.log",
    "sha256": "770d4fbdb6d630083686f3b8d084b67780b501d78c9b740bd0a9ff40f713332e"
   },
   {
    "file": "checks/R2/tests.log",
    "sha256": "c3ff038b61b66c21fd5f8f0b9fbdba89c306bc36dd8a1377c4c1f4b5d24f06d4"
   },
   {
    "file": "checks/R3/tests.log",
    "sha256": "4c3f3d59003234b783f92f68dd8dc526b423e1a74454ef4c81dd923ac67b4825"
   },
   {
    "file": "contract-check.log",
    "sha256": "825217fd872db280147f56c07d84e6bcfa502bb4f6de89773516fe3364de890a"
   },
   {
    "file": "lib.sh",
    "sha256": "ec8d9f94b5b34844bc22909c5202278e0bc210ef99f524defd1ffd03a560d453"
   },
   {
    "file": "test-suite.log",
    "sha256": "57675e693fd7a27bfcde4ed1fc6fe06a1ec3af2e7c6b7db2e4dfaff163afb929"
   },
   {
    "file": "tests-run.log",
    "sha256": "57675e693fd7a27bfcde4ed1fc6fe06a1ec3af2e7c6b7db2e4dfaff163afb929"
   }
  ],
  "head": "e2a3bbf5646844ac0a178ac2526736fc44425d0c",
  "status": "PASS"
 },
 "version": 2
}
```
