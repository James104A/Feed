# Change record: LOCAL-031

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. Each evidence file is named here with its SHA-256. The files themselves are kept after cleanup, in the project's local archive (`.factory/archive/`), only when the project keeps archives or a person decided something on this ticket; a file that was kept can be checked against its hash here.

## Ticket

- Ticket: LOCAL-031
- Title: Feed is also published on its own Vercel address
- Slice: SLICE-041
- Spec: specs/slices/SLICE-041-feed-is-also-published-on-its-own-vercel-address.md
- Risk tier: High
- App type: cli

## Why

> # Intent: Feed is also published on its own Vercel address
>
> - **Ticket:** LOCAL-031 (local)
> - **Slice:** SLICE-041 at specs/slices/SLICE-041-feed-is-also-published-on-its-own-vercel-address.md
> - **Mode:** Headless
> - **Status:** Ready for the factory
>
> ## Why
>
> - **Problem:** Feed is published only to GitHub Pages, which shares one web address with every other Pages site on the owner's account and cannot host the server functions Feed now needs (the feed relay for sources that block GitHub, and later the interests chat). The accepted ADR-0013 moves publishing to Vercel, starting with a publish that runs alongside Pages.
> - **Who it is for:** The reader, who opens and installs Feed on their phone.
> - **Success looks like:** After a refresh, the same new feed and page are live both at the Pages address and at Feed's own Vercel address, the installed app works from the Vercel address, and no stored key reaches any step but its own.
>
> ## Goal ancestry
>
> - **Goal:** Not stated.
> - **Epic:** Not stated.
> - **Ticket:** LOCAL-031: Publish Feed on Vercel instead of GitHub Pages
> - **Slice:** SLICE-041: The new feed and page are published both to the GitHub Pages address and as a production deployment of Feed's own Vercel project, so the reader can open and install Feed at its new address while the Pages address keeps working until the cutover.
>
> ## Constraints
>
> - ADR-0013 (accepted 2026-12-12) decides Vercel as the host, the project "feed" in the team "james-frauens-projects", the Vercel CLI as the publishing tool and the GitHub Actions secret &lt;redacted> as the only place the key lives; ADR-0005's schedule, data branch, queue, ci workflow and least-privilege permissions stand (INV-01, INV-02, INV-03).
> - Every outside action and tool is fixed to one exact release (INV-04), and time spent on Vercel is bounded (INV-05).
> - Tests never use the network (ADR-0004).
> - The earlier workflow checks of SLICE-004, SLICE-030 and SLICE-032 keep holding, with the one exception James (Feed owner) approved: the stored-keys check also lists VERCEL_TOKEN, and the SLICE-030 check looks for its new form (INV-07). James also approved that the SLICE-032 check of the exact list of jobs a daytime run has also lists the Vercel publish job.
>
> ## Risk
>
> - **Tier:** High
> - **Reason:** The slice adds a deployment credential to the refresh workflow, the place where the project enforces which job and step may hold which key and which job may write, and it changes a shipped invariant (SLICE-032/INV-06).
> - **Rule:** project-enforcement-point
>
> ## Deferred work
>
> - Replacing the last GitHub Pages deployment with a link page to the new address and turning Pages off (SLICE-042)
> - The feed relay server function under /api/relay in the same Vercel project (SLICE-039, ticket LOCAL-030)

## Effects on shipped behaviour

Shipped rules read at commit `1a4cfeec867876145e52cfb8be8265a783786ee2`.

- SLICE-003/FR-01: kept, proven again by AC-09. Note: "The manifest, its icons and its full-screen display are served at the Vercel address unchanged."
- SLICE-003/FR-02: kept, proven again by AC-09. Note: "The service worker at the root of the Vercel address keeps a saved copy of the page and feed, and the phone checks for a newer one."
- SLICE-004/FR-03: kept, proven again by AC-01. Note: "A refresh still builds the feed and the page and publishes both, now to two addresses."
- SLICE-004/FR-07: kept, proven again by AC-08. Note: "A failed build leaves the last published feed in place at both addresses."
- SLICE-004/INV-04: kept, proven again by AC-02. Note: "The checks workflow names no stored key, the Vercel key included."
- SLICE-030/FR-02: kept, proven again by AC-02. Note: "The Vercel key reaches its step through a named setting read inside double quotes."
- SLICE-030/FR-05: kept, proven again by AC-05. Note: "A failed Vercel publish keeps the saved working memory and fails the refresh."
- SLICE-030/INV-01: kept, proven again by AC-03. Note: "Every outside action the Vercel publish job uses is fixed to a full commit identifier with its tag."
- SLICE-030/INV-02: kept, proven again by AC-02. Note: "No shell command holds a workflow value."
- SLICE-030/INV-03: kept, proven again by AC-08. Note: "Nothing is published to either address unless the memory was saved earlier in the run."
- SLICE-030/INV-05: kept, proven again by AC-02. Note: "The scoring key and the Reddit sign-in keys still reach only the feed-building step."
- SLICE-032/FR-08: kept, proven again by AC-01. Note: "The publish job still uploads and publishes to GitHub Pages after the save job; the Vercel publish is a further separate job. Its AC-04 check of the exact list of jobs a daytime run has also lists the Vercel publish job, as James (Feed owner) answered (INV-07)."
- SLICE-032/FR-13: kept, proven again by AC-08. Note: "A failed save publishes nothing to either address."
- SLICE-032/INV-01: kept, proven again by AC-03. Note: "The Vercel publish job runs no feed build and installs none of the page's packages."
- SLICE-032/INV-02: kept, proven again by AC-03. Note: "The Vercel publish job has no write access; only the save and keepalive jobs do."
- SLICE-032/INV-03: kept, proven again by AC-03. Note: "Any checkout in the Vercel publish job leaves no sign-in in the checkout."
- SLICE-032/INV-06: changed, by INV-07 in this slice. Note: "Answered yes by James (Feed owner): the SLICE-004 check of the stored keys the refresh workflow names also lists VERCEL_TOKEN (allowed only in the Vercel publishing step), the SLICE-030 check that looks for it looks for its new form, and every other earlier workflow check stays unchanged."

## Plan

Tasks, in the plan's order:

- T01 [contract] Create the files and the empty signatures the Interfaces section names, exactly as written there and doing nothing yet, so every test and every code task agrees on the names: a 'vercel-publish.sh' that only parses its subcommand and exits 1, and a hosting config holding only '{"version": 3}' — '.gi… (cut) (done)
- T02 [test] The decision matrix: one table-driven test of rules R1 to R7, 16 cases: R1-1 to R1-8; R2-1, R2-2; R3-1, R3-2; R4-1; R5-1; R6-1; R7-1, each asserting its outcome, its exact message and its side effects, a refusal changing nothing; built from 'matrix-cases.json', replaying 'refresh.yml' with 'simulat… (cut) (done)
- T03 [test] Scenario AC-01, A daytime refresh publishes to both addresses after the memory is saved: the 9:00am Eastern weekday guard decision, then 'simulate' shows 'save-memory' before both 'deploy' and 'vercel-deploy', conclusion success, and 'vercel-deploy' with key "test-vercel-key" calls 'vercel@​66.6.0 d… (cut) (done)
- T04 [test] Scenario AC-02, Only the Vercel publishing step receives the Vercel key: across every workflow file only 'refresh.yml' job 'vercel' step 'vercel-deploy' names 'VERCEL_TOKEN', through 'env' as '${{ secrets.VERCEL_TOKEN }}', read as '"$VERCEL_TOKEN"'/'"${VERCEL_TOKEN' inside double quotes in 'vercel-… (cut) (done)
- T05 [test] Scenario AC-03, The Vercel publish job cannot write, builds nothing and uses one fixed tool release: job 'vercel' has 'permissions' '{"contents": "read"}', no 'feed-engine refresh', 'npm ci', 'npm install', 'npm run' or '--prefix web', every 'uses' passes 'check_workflow', every checkout sets 'pers… (cut) (done)
- T06 [test] Scenario AC-04, A refresh with no Vercel key stored still publishes to Pages and does not fail: 'simulate' concludes success with 'deploy' succeeding, and 'run_deploy(token=&lt;redacted> exits 0, prints '::warning::' with the exact warning and makes no tool call — 'engine/tests/test_slice041_scenarios… (cut) (done)
- T07 [test] Scenario AC-05, A refused Vercel publish fails the refresh but keeps the memory and the Pages publish: 'run_deploy(tool="refuses")' exits 1 with the failure line and no key in its output; 'simulate' with 'vercel-deploy' failing keeps 'save-memory' and 'deploy' succeeding and concludes failure — 'en… (cut) (done)
- T08 [test] Scenario AC-06, A Vercel publish that runs past 10 minutes is stopped: 'run_deploy(tool="never-finishes", limit_seconds="1")' is stopped within a few seconds and exits 1 with the "did not finish within 1 seconds" line; 'limit_seconds' "99999999" and "abc" are reported as 600 and the publish still c… (cut) (done)
- T09 [test] Scenario AC-07, A failed Pages publish still lets the Vercel publish go ahead: 'simulate' with 'deploy' failing still runs 'vercel-deploy' to success and concludes failure — 'engine/tests/test_slice041_scenarios.py' (AC-07, FR-07, after T02) (done)
- T10 [test] Scenario AC-08, A failed save or a failed build publishes nothing anywhere: a 9:30am run with 'build-feed' failing and a 10:00am run with 'save-memory' failing skip both 'publish' and 'vercel' jobs and conclude failure, the 9:00am run being the only one with 'deploy' and 'vercel-deploy' succeeding… (cut) (done)
- T11 [test] Scenario AC-09, The installed app works at the Vercel address: 'run_prepare' on 'make_site' gives '.vercel/output/static' with exactly the site's files at the same paths, 'manifest.webmanifest' keeps 'start_url' and 'scope' "./", and 'config.json' gives 'Cache-Control: no-cache' to '/sw.js' and '/d… (cut) (done)
- T12 [test] Scenario AC-10, Every earlier workflow check still holds: change the three checks INV-07 allows (the SLICE-004 stored-keys list gains "VERCEL_TOKEN", the SLICE-030 'REPLACED_CHECKS' entry takes its new form, the SLICE-032 'JOBS' gains "vercel"), and add a test that parses the SLICE-004, SLICE-030 a… (cut) (done)
- T13 [impl] Make the site ready for Vercel: 'prepare' copies the built site file for file into '.vercel/output/static' with the hosting config beside it, the config sets the no-cache headers, and 'deploy' is written in full (key check and warning, limit, pinned tool, failure and timeout lines) — '.github/scrip… (cut) (done)
- T14 [impl] Add the 'vercel' job to the refresh workflow, needing 'refresh' and 'save', read-only, with the Vercel key in the 'vercel-deploy' step's 'env' alone and 'timeout-minutes: 10', leaving every other job as it is — '.github/workflows/refresh.yml' (FR-01, FR-02, FR-03, FR-04, FR-05, FR-06, FR-07, FR-08,… (cut) (done)
- R1-T01 [refactor] Keep the matrix test's cases inside the repository: commit a copy of the cell's matrix-cases.json as engine/tests/fixtures/slice041_matrix_cases.json and read it from there (ADR-0004; review blockers 1 and 3; FR-01, FR-02, FR-03, FR-04, FR-05, FR-07, FR-08, FR-09, FR-10, INV-01, INV-03, INV-05, INV… (cut) (done)
- R1-T02 [refactor] Reuse the shared test scaffolding: call run_at from test_slice032_scenarios instead of a second copy, and define TOOL and FAILED_LINE once in slice041_scaffolding.py (CLAUDE.md Reuse before you copy; review blocker 2; FR-01, FR-05, INV-04) — 'engine/tests/slice041_scaffolding.py', 'engine/tests/tes… (cut) (done)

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

### Run 1 of 2: PASS

Review loop 0, at commit `7aa88ec33b99d17a6f9a06f3994d64744294cade`, recorded 2026-12-12T15:24:38+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-1/checks/AC-01/driver.sh (SHA-256 `e52c6b1a5a81c88e3e1fb6ebf9f9bda587432e6af25a99ea40b6c7c67354482f`); evidence/previous-1/checks/AC-01/exit-codes.json (SHA-256 `7f23fd0fb5e65daad73481841f581dae189d56178fa66f41c3504751945489c2`); evidence/previous-1/checks/AC-01/observed.txt (SHA-256 `87d932421d4ee8401f9b74eeba50f3773011fe0a0e7226024e68cc886fbd13ff`); evidence/previous-1/checks/AC-01/run.log (SHA-256 `61aad2d7fabbd2252e8a87df4035598737b5d71a17b0114ab3ab80effc0581cd`); evidence/previous-1/checks/AC-01/sim.log (SHA-256 `355b1b46f91739b06d76bd7924bf98341bb97e45a5c19853a903597b58d47431`).
- AC-02 (scenario): pass. Evidence: evidence/previous-1/checks/AC-02/driver.sh (SHA-256 `7fe46868d48fa2253706479fddee896d32c956b85c346dd3a7ce4eba5a6c2fd8`); evidence/previous-1/checks/AC-02/exit-codes.json (SHA-256 `eea6d7c543a9ceb7057ff55e2ffc4d57eb02bb16792c50ec1cc268c2f2774dd5`); evidence/previous-1/checks/AC-02/observed.txt (SHA-256 `94d60f970f18b9c53987b5e4dddc0e59e4da6446b565044af96f50d7cd0efc96`); evidence/previous-1/checks/AC-02/run.log (SHA-256 `ca9f847ad9648d470d0994e8c2511ebfec6851a8f32f8f69d4a49bd381ade0eb`); evidence/previous-1/checks/AC-02/sim.log (SHA-256 `682fd189e49cb069601c6c0e43f3d9d5a4efd42439eb65ff78f5db90e94a192c`).
- AC-03 (scenario): pass. Evidence: evidence/previous-1/checks/AC-03/driver.sh (SHA-256 `3af85e8fde5bdf754b6164f43c7ba795cbcfc2c3e2f0b35eab42a4f906a545b9`); evidence/previous-1/checks/AC-03/exit-codes.json (SHA-256 `d4a173ac0d933c80f839dc1a25bce7ed45599835e69c3a31c594e045789d4447`); evidence/previous-1/checks/AC-03/observed.txt (SHA-256 `9c37bb2b82e97a1cb03d5f4ea2e81c5c78d9f542a734ad46a00094c566e1629a`); evidence/previous-1/checks/AC-03/release.log (SHA-256 `22c57012c0e8705a918cdc9a93826e5dcd146d54ccfb579d234f98a7ef35f0ab`); evidence/previous-1/checks/AC-03/run.log (SHA-256 `5a08dc971d4aa321cbd917db5d9b33a934b447d84d9472c46f0db64807af332a`); evidence/previous-1/checks/AC-03/sim.log (SHA-256 `d140ab3d5caefbb6a423aa195e467e1d34bbe56558b1ef1868947eead56d0ea8`).
- AC-04 (scenario): pass. Evidence: evidence/previous-1/checks/AC-04/driver.sh (SHA-256 `65138a135d81f55e7054de6ce918f519bda688c6b5c52efcab4f63b9266e7643`); evidence/previous-1/checks/AC-04/exit-codes.json (SHA-256 `8b5bba2c16aa2769da1ee8fbb7185499d53ca6b9145faaccb30bb28dd7583fa6`); evidence/previous-1/checks/AC-04/observed.txt (SHA-256 `c8c748820e9d518ef6f1ff94c2f29ce8b9e6bbda4191c76790a0c9f05444a522`); evidence/previous-1/checks/AC-04/run.log (SHA-256 `ee47459caf7739151661c67006b273cb4b0bd8db635ead1c098e7a593744a2dc`); evidence/previous-1/checks/AC-04/sim.log (SHA-256 `ba914dd07d8771e368d9edb40b524b440068a5fd6e1692695296d87556aba5d2`).
- AC-05 (scenario): pass. Evidence: evidence/previous-1/checks/AC-05/driver.sh (SHA-256 `48807eab4502f8168bc755438e93edbe848982be84ddf9c5436985f7a2e64317`); evidence/previous-1/checks/AC-05/exit-codes.json (SHA-256 `22f2379dc25eb8641f780a10192e0e325463068e73e157fab7b8e949b88eefaa`); evidence/previous-1/checks/AC-05/observed.txt (SHA-256 `8487123bac8e5b8ea3de54f76c07e3435c33629ecb564397be0694527fa73d6a`); evidence/previous-1/checks/AC-05/run.log (SHA-256 `b5655d0a8cea9e7095200ef5f829d2d0e27ee4c5e15fa6df5c33b76e04188d9f`); evidence/previous-1/checks/AC-05/sim.log (SHA-256 `597db41a59ad8995e095cee3e63e4e3d54c25b032b6f738db43474fa971a13e7`).
- AC-06 (scenario): pass. Evidence: evidence/previous-1/checks/AC-06/driver.sh (SHA-256 `8b5a1c4faa6fbf026759019785d338e4329862c5b9f22c6df16e81ae1ae8db87`); evidence/previous-1/checks/AC-06/exit-codes.json (SHA-256 `56498068e2bb4ceace9da36bac7cc43be88a8b2d8d0560994cdf5645f776d96b`); evidence/previous-1/checks/AC-06/observed.txt (SHA-256 `2d65b101bdaa0bc31a530cce9f6c35c9f44a2329504b9d8166d15f5df810201d`); evidence/previous-1/checks/AC-06/run.log (SHA-256 `dac564be0d3eeab720ec36c8465b05fce3c10ee4c2a98a2b4c805d3df0aa8388`); evidence/previous-1/checks/AC-06/sim.log (SHA-256 `80e9bd7fd2d4b148e336171958601df97781cfdb7a5ac9ae9bd70cbfd0fa9368`).
- AC-07 (scenario): pass. Evidence: evidence/previous-1/checks/AC-07/driver.sh (SHA-256 `8dc8e4f73e56005c6b1b3757470d749a734fcbfef7223e57fcd887f1f9294159`); evidence/previous-1/checks/AC-07/exit-codes.json (SHA-256 `4fcc3cb1ea7536b2ae1d0eea2b51344144a423d089f9c2d860bee48db567b74e`); evidence/previous-1/checks/AC-07/observed.txt (SHA-256 `b7d9bb908b9e98243df72542cffe8f112f98cb67c77b453f1c20dec902f276e3`); evidence/previous-1/checks/AC-07/run.log (SHA-256 `c2a8648a02e74c8c4a361bfcac03ced08583e3a3ccaef6977769742b37a08bde`); evidence/previous-1/checks/AC-07/sim.log (SHA-256 `e8b3db184772e4293e0b765f48223e0813958a6fe89719108263cf16254f4ee4`).
- AC-08 (scenario): pass. Evidence: evidence/previous-1/checks/AC-08/driver.sh (SHA-256 `dbeab26e5e6a09dc12ea648e9182ea0dd41ec0a704692337da52f9684a6b9213`); evidence/previous-1/checks/AC-08/exit-codes.json (SHA-256 `7c8337c08efccfe7e7bda9a018e43fab57f472af73af1012b4f775a8b183dc95`); evidence/previous-1/checks/AC-08/observed.txt (SHA-256 `57cc0588f92211fba1f009c1ab13a7b183536f88b327349d1eb282b6c999ebb4`); evidence/previous-1/checks/AC-08/run.log (SHA-256 `3e6c7fd87d3645b4eacb1a42ea9149169288ab4a9e2a2e1d5aeccbf24cd0cd2b`); evidence/previous-1/checks/AC-08/sim.log (SHA-256 `8a37cad4540068134664571066c1006094b5e38c3f119e1ee7e2d77655e9333a`).
- AC-09 (scenario): pass. Evidence: evidence/previous-1/checks/AC-09/driver.sh (SHA-256 `fd9c854eef4e72cf7801762b1ae67aad92f54d1ad504cb3278f7371c8564c525`); evidence/previous-1/checks/AC-09/exit-codes.json (SHA-256 `9654e26bbb2f9f1fb21a52e8f7dfcb0b0a1aadcf584c5f82ba76eb400e4a2dc7`); evidence/previous-1/checks/AC-09/observed.txt (SHA-256 `8f16bbccaff631372ed80c02489232b8d5e164a5345e5d87aeb20a6c2afc388d`); evidence/previous-1/checks/AC-09/run.log (SHA-256 `2e7d58a549d02fe5b172c27e994ca64c1b41d6224ee82fcf17286535cfac5b1c`); evidence/previous-1/checks/AC-09/sim.log (SHA-256 `f1cb6b6eafa9c5956f253b42a6022383510cfa41f9b706b0c5a1b67ff599bac5`).
- AC-10 (scenario): pass. Evidence: evidence/previous-1/checks/AC-10/driver.sh (SHA-256 `bda1f683d4415278397e121fdd504d81ae4193dd8fb328d58d06d9ef24b2e5e2`); evidence/previous-1/checks/AC-10/earlier-slices.log (SHA-256 `99f99843cccedda3db19764ce1928549264dabf409fae74164a1aaba231f7f4d`); evidence/previous-1/checks/AC-10/earlier-tests-diff.log (SHA-256 `db19368e049f25c7bfed41cfdfdd822e2e9e8279d021a46814f105e9eb228a30`); evidence/previous-1/checks/AC-10/earlier-tests-names.log (SHA-256 `58e9a0d729fc1273dfda9a8f2b6ea8e34dac060fd441b83b092205a6ba092971`); evidence/previous-1/checks/AC-10/exit-codes.json (SHA-256 `68cb93b2abd514041dcd9b603f3efaa178c21141d2beb4f3ed26140b8386e2fd`); evidence/previous-1/checks/AC-10/observed.txt (SHA-256 `1cb6dbde5a1f9ac6111be9b247ec70c00cb8a2bcd7121e00deadb4018ab5f7c0`); evidence/previous-1/checks/AC-10/run.log (SHA-256 `7a0b3eff7cc6b6c17d718c64d6f4f99e040cf02bf2700ad7a11dbee9f77358c5`).
- R1 (matrix rule): pass. Evidence: evidence/previous-1/checks/R1/tests.log (SHA-256 `c216ab15aa3ac7f4e9737e840423490da06de7420da93b71a070c31872ff0433`).
- R2 (matrix rule): pass. Evidence: evidence/previous-1/checks/R2/tests.log (SHA-256 `ab55962d7e64b8775b24c1524fbf6963cbf13b2cb8c54593d8b3e961b64a4415`).
- R3 (matrix rule): pass. Evidence: evidence/previous-1/checks/R3/tests.log (SHA-256 `0cc1d2f219a5ecf1ac433ba974104d4a33269164fbbc253970b7d985cc839ae2`).
- R4 (matrix rule): pass. Evidence: evidence/previous-1/checks/R4/tests.log (SHA-256 `3988bbb5c956f1b0a65130cd4841278517bd81a1c9490426f169464d612ece52`).
- R5 (matrix rule): pass. Evidence: evidence/previous-1/checks/R5/tests.log (SHA-256 `6ed4bc3a64a6acb6755c7b82c2934ca6cf024fbf27df85d39c876c70f2af8b41`).
- R6 (matrix rule): pass. Evidence: evidence/previous-1/checks/R6/tests.log (SHA-256 `8e07b1ea831a53dae1e69d354304c9b40965a13f2784f0b4ab67f932ce7745f3`).
- R7 (matrix rule): pass. Evidence: evidence/previous-1/checks/R7/tests.log (SHA-256 `588913ba74902efa94c1a6adb79c8e109760b52b73b2c154a860e8f7076bdf4a`).

Other evidence files from this run:

- evidence/previous-1/contract-check.log (SHA-256 `e2a6ff9e9375d7d75109e10b9078d106d4103dd280559ff8dc0c3a85b18e8041`)
- evidence/previous-1/sim.py (SHA-256 `85a55f9170141f342753d0f9bb62171f4b54874401e4badadf61eabc8cedb3cb`)
- evidence/previous-1/test-suite.log (SHA-256 `0972c03b241a7f497e94e644364e186f6e00fd38b149575600e4cc2850775e9f`)
- evidence/previous-1/tests-run.log (SHA-256 `0972c03b241a7f497e94e644364e186f6e00fd38b149575600e4cc2850775e9f`)

### Run 2 of 2: PASS

Review loop 1, at commit `a4eb6653ed147c6bbc9825fd00a54440b72bc752`, recorded 2026-12-12T18:21:49+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/checks/AC-01/deploy-run.log (SHA-256 `b94cc8cca7e365126625dec5ad6e0c74e2678ff5246bf16c0b12c1b3cbb4fc36`); evidence/checks/AC-01/driver.sh (SHA-256 `1ca1702b8349f50da1f03d022cdf7707353f9c09ce3ba80a37f77b27338399a3`); evidence/checks/AC-01/exit-codes.json (SHA-256 `65eebc7d4b15a74b38193359aa291490988870c5126e5103ef1192e86922c0fe`); evidence/checks/AC-01/observed.txt (SHA-256 `2fcbe8968dde15886d227804a776c13adb3d66fdf025dc6762443dcecd0fb26a`); evidence/checks/AC-01/run.log (SHA-256 `0325f2c87525787c0637b1d6c20fe7480e061b72eb738e7fd38b8ff4cdf22396`); evidence/checks/AC-01/standin/bin/npx (SHA-256 `becdd9f0729d8ffa821f67428a7bf52d0f7c2adcb5464b7f0d36a42e97d891e1`); evidence/checks/AC-01/standin/out/.vercel/output/config.json (SHA-256 `02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84`); evidence/checks/AC-01/standin/out/.vercel/output/static/index.html (SHA-256 `b633a587c652d02386c4f16f8c6f6aab7352d97f16367c3c40576214372dd628`); evidence/checks/AC-01/standin/out/.vercel/output/static/manifest.webmanifest (SHA-256 `44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`); evidence/checks/AC-01/standin/site/index.html (SHA-256 `b633a587c652d02386c4f16f8c6f6aab7352d97f16367c3c40576214372dd628`); evidence/checks/AC-01/standin/site/manifest.webmanifest (SHA-256 `44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`).
- AC-02 (scenario): pass. Evidence: evidence/checks/AC-02/driver.sh (SHA-256 `0ae416d49662784fe48433d32338e063dc800e2726bcb3286815c9e8d86a2241`); evidence/checks/AC-02/exit-codes.json (SHA-256 `367c75c09eea19807928f106bad497a7ace8e4595c4d693595e3de2feb752a4c`); evidence/checks/AC-02/key-mentions.log (SHA-256 `c236835a6f3145090945ddfe2bb20eb560a81549c1c1e47e92ca2636c9f41b8b`); evidence/checks/AC-02/observed.txt (SHA-256 `d2382eb29cca0343cfd690e794bda213b0d66c3ef544e4b150aa4b86ad068160`); evidence/checks/AC-02/run.log (SHA-256 `46a2eaf5861517a811647a255061e65bf9f10455795c81a39251ae6935b7c474`).
- AC-03 (scenario): pass. Evidence: evidence/checks/AC-03/driver.sh (SHA-256 `ad72175d12f5f020d46facecd0dbff9909aeb37ea33f33fe47b01e2e9617c07a`); evidence/checks/AC-03/exit-codes.json (SHA-256 `1e9ea1284290948f9bb91f6feb03ef9a14c5dcd2b6da5c2ce86d6257e2bb4af3`); evidence/checks/AC-03/observed.txt (SHA-256 `f1fcd8b5465bb787f18a5a6ec89472978e87cfe903f8f71330bb81688cceeefd`); evidence/checks/AC-03/run.log (SHA-256 `af9350a53b95c2b06162b96c2f27e4564c3b8153d91425bb3c74c23a272e787d`); evidence/checks/AC-03/timeout-line.log (SHA-256 `940bf90c6fbd70bb3ff077049f1816138a9c87bf401ba49e2bef1567f6c46887`).
- AC-04 (scenario): pass. Evidence: evidence/checks/AC-04/deploy-no-key.log (SHA-256 `2ff613eeeac51e58f0ccba5a3bbc0ff16ea99eea86ba5791585e817b737df3c4`); evidence/checks/AC-04/driver.sh (SHA-256 `687cd4808416abf625c06d0770f5e008829296d1badb56578498f2ce7f0702a5`); evidence/checks/AC-04/exit-codes.json (SHA-256 `d62b25c8c567f7b6cd1333f4423c747a1c14ace4bb12254c65dbd9fba7917aa9`); evidence/checks/AC-04/observed.txt (SHA-256 `bff5b3922d8d5bf40744b615fab7d33178d2819aa1c3640df7b607b1250e8a43`); evidence/checks/AC-04/run.log (SHA-256 `8cf29031dd57b0c173db80e89466fc686de37aaaa4c13fb9a85cbbe84b3cad14`); evidence/checks/AC-04/standin/bin/npx (SHA-256 `37453d1b42381f34df1aff82f77419fc8a9f79b90bab3ddd9b50c16cedaf9e8c`).
- AC-05 (scenario): pass. Evidence: evidence/checks/AC-05/deploy-refused.log (SHA-256 `188974db483bef305c74a711a31cca96b89b4d18d7e3ef976ef0759a25fd4f83`); evidence/checks/AC-05/driver.sh (SHA-256 `6cddfd3e40dc8bac52a3aaab0599596df55318a3458c74ace5fe0c1aae8d3df5`); evidence/checks/AC-05/exit-codes.json (SHA-256 `ad308ad962930e8dbb2cacdee1193812d17b517f5db6209cf88ff5b7abb86d4d`); evidence/checks/AC-05/observed.txt (SHA-256 `56c46ad9f48828a80ef50a4a2d2a6fd3221f3b6b427cc7ed1ebd8c473679eb45`); evidence/checks/AC-05/run.log (SHA-256 `db811ad064d626c15e66afc39788f25e64a20d3585a752374d0e05fad786704c`); evidence/checks/AC-05/standin/bin/npx (SHA-256 `c3491224daa0076b366c6143df00205f40e271d88cac63ac03a165181d914a85`).
- AC-06 (scenario): pass. Evidence: evidence/checks/AC-06/deploy-stopped.log (SHA-256 `4ad1712b5f883e181ccccbb7cb30834f8eebdca3144fc2c144c2f46ea12071a5`); evidence/checks/AC-06/driver.sh (SHA-256 `6e32c15765ac057659bd6101621c5032ba0c3ba0870d22b21fe3fca51de16ddc`); evidence/checks/AC-06/exit-codes.json (SHA-256 `4b22a7b57acb34343766a7216b290cbd2d82ff2bb067597ed4bc241e33424bf0`); evidence/checks/AC-06/observed.txt (SHA-256 `36ae3af9a07ee611349e64c79397b46e86466850310b6ec350ed427dc9710275`); evidence/checks/AC-06/run.log (SHA-256 `579fa845c32a1f1dfa0531c93cc05c6d7fd311c34f9b5013f0365c5555387b0c`); evidence/checks/AC-06/standin/bin/npx (SHA-256 `a2ae738247bb70d866d0d37c03ac76f31c76babf3d0f9f6cf7b2b1fdd41e1755`).
- AC-07 (scenario): pass. Evidence: evidence/checks/AC-07/deploy-run.log (SHA-256 `14179b496e1bf9f2f17e52cc3f93cb89564333682f044069f91af68e74ad5350`); evidence/checks/AC-07/driver.sh (SHA-256 `14c4da0a03a97f264b6464b7ec588440827b3094ab3745184e4aa6c7ac92178f`); evidence/checks/AC-07/exit-codes.json (SHA-256 `035a60d40611d1010974fa5ec9bc019b469b26e1a5c5e50d7bed98412409e27b`); evidence/checks/AC-07/observed.txt (SHA-256 `332fd8d07d39f523fff33f4820223f08acc2ee92e8f6e524697813b9cb9ac8cf`); evidence/checks/AC-07/run.log (SHA-256 `a15f3ce6fd5cd7caf771b739833320054b60086f02d5b2e8dbf8f1e67dac09c5`); evidence/checks/AC-07/standin/bin/npx (SHA-256 `d19fd87a4a2a9f15d774c96f03261b3cfc80528c60034a4195d5b4cde6ee735d`); evidence/checks/AC-07/standin/out/.vercel/output/config.json (SHA-256 `02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84`); evidence/checks/AC-07/standin/out/.vercel/output/static/index.html (SHA-256 `b633a587c652d02386c4f16f8c6f6aab7352d97f16367c3c40576214372dd628`); evidence/checks/AC-07/standin/site/index.html (SHA-256 `b633a587c652d02386c4f16f8c6f6aab7352d97f16367c3c40576214372dd628`).
- AC-08 (scenario): pass. Evidence: evidence/checks/AC-08/driver.sh (SHA-256 `2ea173b97ca694864af6b1bbed459ec010615ec1935fd86559cf290119f0fd79`); evidence/checks/AC-08/exit-codes.json (SHA-256 `9018ccf3feb327c50a6eef668d967ee1866bbd293b6aa664482c160aab1673ac`); evidence/checks/AC-08/needs-lines.log (SHA-256 `192b4b55a4ee49877d810a75cc751d3990c041d7f8b804cb2b29f2ed77433f61`); evidence/checks/AC-08/observed.txt (SHA-256 `dfcfd49b70af13bc4c66b59690861bd3763de16f3facbfdec93b9b30c0b81224`); evidence/checks/AC-08/run.log (SHA-256 `d6c5406327bc2d5101e7cc6beeb7b6a07b6e981d37c2f73fc44f439b4cd27fd1`).
- AC-09 (scenario): pass. Evidence: evidence/checks/AC-09/driver.sh (SHA-256 `26a41bd9c7dd51511321dedcff85050313fcf6829ede7ccf2968a78994490fbb`); evidence/checks/AC-09/exit-codes.json (SHA-256 `2dd223be52534f1e53d21e3310ac7e37aee25cff4980cba6c27b3471e7b62773`); evidence/checks/AC-09/observed.txt (SHA-256 `08de45c9c077a2b2c0af7bf0603325fd66342e93dddb0bb7937409b7943512b7`); evidence/checks/AC-09/prepare-again.log (SHA-256 `6aeecc891f5c250b07f4670b375864ea97851f9055ecca27df7f34a7cc0bac11`); evidence/checks/AC-09/run.log (SHA-256 `c7efca6df1a981346d6b6afa57ebd7fa62170bec781a5e9e99284a7b03d04340`); evidence/checks/AC-09/standin/out/.vercel/output/config.json (SHA-256 `02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84`); evidence/checks/AC-09/standin/out/.vercel/output/static/data/feed.json (SHA-256 `eef46741adfc3a9f76294d3b78f37a45f113092ac9d44ee77c7a038a88ff09a1`); evidence/checks/AC-09/standin/out/.vercel/output/static/icons/icon-192.png (SHA-256 `b8fc6f9ab4621d16761cbc0335bbd804b0ebcc3d1d2aa8c757687501adc51aaa`); evidence/checks/AC-09/standin/out/.vercel/output/static/icons/icon-512.png (SHA-256 `6811c03a4f0a72e5d984d9feb5f2f8b30135f1085340e99c32364e6b20f9d608`); evidence/checks/AC-09/standin/out/.vercel/output/static/index.html (SHA-256 `980f61fc426073637a67e2ed6226928b36edd8e75e99feff8f1637734cc708ca`); evidence/checks/AC-09/standin/out/.vercel/output/static/manifest.webmanifest (SHA-256 `c1b8846ced7e5152d3bede37a4a2c234e7eb8b4e2fa83d63458d0405f68f644d`); evidence/checks/AC-09/standin/out/.vercel/output/static/sw.js (SHA-256 `c73f876efe0eb21b925368a486284d3fb1b7497fa10360d54dc8196b015f6e48`); evidence/checks/AC-09/standin/site/data/feed.json (SHA-256 `eef46741adfc3a9f76294d3b78f37a45f113092ac9d44ee77c7a038a88ff09a1`); evidence/checks/AC-09/standin/site/icons/icon-192.png (SHA-256 `b8fc6f9ab4621d16761cbc0335bbd804b0ebcc3d1d2aa8c757687501adc51aaa`); evidence/checks/AC-09/standin/site/icons/icon-512.png (SHA-256 `6811c03a4f0a72e5d984d9feb5f2f8b30135f1085340e99c32364e6b20f9d608`); evidence/checks/AC-09/standin/site/index.html (SHA-256 `980f61fc426073637a67e2ed6226928b36edd8e75e99feff8f1637734cc708ca`); evidence/checks/AC-09/standin/site/manifest.webmanifest (SHA-256 `c1b8846ced7e5152d3bede37a4a2c234e7eb8b4e2fa83d63458d0405f68f644d`); evidence/checks/AC-09/standin/site/sw.js (SHA-256 `c73f876efe0eb21b925368a486284d3fb1b7497fa10360d54dc8196b015f6e48`).
- AC-10 (scenario): pass. Evidence: evidence/checks/AC-10/driver.sh (SHA-256 `01fe6a0c80e5338cf912801e64417e53970c0b5868119f02574a3f2132f14073`); evidence/checks/AC-10/exit-codes.json (SHA-256 `abe38f1bcfceb0333ac6ead52f12b07134e842c2dfcb9cb58780774dbc9b3a41`); evidence/checks/AC-10/make-test.log (SHA-256 `b8193ca330adb5bc3dad8bfbbdb0dbdb1e76d0a211b8e6c6ea5befce610e8150`); evidence/checks/AC-10/observed.txt (SHA-256 `036e7a9a94aa3cacc8d1e652f354cc98983a4f94468d8a37b105952f5106ed6c`); evidence/checks/AC-10/run.log (SHA-256 `1315ceb893172e98f13c73fd245ffb0f17f29f322cea20350c9aefa3af202867`); evidence/checks/AC-10/tmp/after.txt (SHA-256 `bf9fc48ccec72a1aa20b2746e305a8f53174a361956eb28527bd0e7ff11a6304`); evidence/checks/AC-10/tmp/before.txt (SHA-256 `bf9fc48ccec72a1aa20b2746e305a8f53174a361956eb28527bd0e7ff11a6304`).
- R1 (matrix rule): pass. Evidence: evidence/checks/R1/tests.log (SHA-256 `20910932aac20cd1c3414e896b8d4bec953f74bf811608291c85fae070cfcdb2`).
- R2 (matrix rule): pass. Evidence: evidence/checks/R2/tests.log (SHA-256 `752aa056e07b8ed7e6b98c625b5d577a26a4c492e64002d863cee45cac25f115`).
- R3 (matrix rule): pass. Evidence: evidence/checks/R3/tests.log (SHA-256 `0a91538c383a8a07f8125bcf472531ff6f54d3219ca5be731b6025f7547576c2`).
- R4 (matrix rule): pass. Evidence: evidence/checks/R4/tests.log (SHA-256 `93bc181e08520fca20a946748572cf8a5658b0310cd04b683dc03b5372162617`).
- R5 (matrix rule): pass. Evidence: evidence/checks/R5/tests.log (SHA-256 `f50363de95880df691c4eefbb8b0f62fabee115a2a877f387be383f29220ebb8`).
- R6 (matrix rule): pass. Evidence: evidence/checks/R6/tests.log (SHA-256 `6675104cdfbf58b67a0b693c7e024a3536cfba2df675625730a8d7efaad99043`).
- R7 (matrix rule): pass. Evidence: evidence/checks/R7/tests.log (SHA-256 `f0ec3f2293c8c88f5b49a01ac96975cdd2728b94d24413b816ee79a8f00ef81e`).

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `cd4aa8a943ad104975184286c8ecc4a29df697045d14cb061612799b53a487ba`)
- evidence/test-suite.log (SHA-256 `08706f731b0a590b1e6ce54b098d1e232a83fa8e5403882e3514661f000e6348`)
- evidence/tests-run.log (SHA-256 `08706f731b0a590b1e6ce54b098d1e232a83fa8e5403882e3514661f000e6348`)

## Review

### Round 1: REJECTED

Risk tier High; 1 approvals, 3 needed; reviewed commit `7aa88ec33b99d17a6f9a06f3994d64744294cade`; decided 2026-12-12T15:27:07+00:00.

Votes:

- architecture: REJECT
- product: REJECT
- security: APPROVE

Findings:

- architecture, blocker: **Decision-matrix test reads its cases from outside the repository; the suite will fail on main and in CI** MATRIX_FILE = Path(__file__).resolve().parents[2].parent / "matrix-cases.json". parents[2] is the repository root, and .parent goes one level above it. In the cell that is .factory/worktrees/LOCAL-031/, where the cell's matrix-cases.json happens to sit, so the build and verify runs passed. In the project's own checkout (main) the path is the folder above the project. On a GitHub runner it is the folder above the checkout. Neither has a matrix-cases.json. Cleanup also deletes the cell. CASES = load_cases() runs at import time, so pytest fails while collecting this module and 'make test' goes r… (cut) Cites: ADR-0004. File: engine/tests/test_slice041_decision_matrix.py:36.
- architecture, blocker: **Test scaffolding copied instead of reused** CLAUDE.md ('Reuse before you copy') says to search for existing test scaffolding and call or move it instead of writing a second copy. Two copies break that rule. (1) run_at in engine/tests/test_slice041_scenarios.py (line 46) is the same function as run_at in engine/tests/test_slice032_scenarios.py (line 312): the same docstring, the same due_decision call, the same output-file naming, the same assert and the same simulate call. The only difference is that the new copy loads refresh.yml itself. The new file already imports helpers from test_slice004_scenarios, and test_slice041_earlier_check… (cut) Cites: CLAUDE.md: Reuse before you copy. File: engine/tests/test_slice041_scenarios.py:46.
- architecture, note, important: **The prebuilt Build Output layout decides how the SLICE-039 relay must ship** The site is deployed with 'vercel deploy --prebuilt' from a hand-made .vercel/output folder. Hosting rules are kept as Build Output v3 'routes' in .github/vercel/config.json. ADR-0013 expects a root vercel.json (it lists path:vercel.json in applies-to) and functions under api/. With --prebuilt, Vercel does not build anything in api/. So the relay slice (ADR-0012) must put .vercel/output/functions/api/relay.func and its .vc-config.json into this folder itself, or switch the job to 'vercel build'. It must also add its routes to this config.json and not to a vercel.json. This follows ADR-0013 an… (cut) File: .github/scripts/vercel-publish.sh:56.
- architecture, note, important, security, low impact: **Only the top-level Vercel CLI is pinned, and the token &lt;redacted> passed on the command line** 'npx --yes vercel@​66.6.0' pins the CLI release, as INV-04 asks. Its dependency tree, though, is resolved fresh from the registry on every run with no lockfile, and that code runs with VERCEL_TOKEN available. The rest of the workflow pins outside code to exact commits (SLICE-030). The token &lt;redacted> also passed as '--token &lt;redacted>', so it appears in the process arguments for the length of the step. The runner is ephemeral and the job reads only, so the impact is low. Two hardenings would close it: install the CLI from a committed lockfile (for example a tiny package with package-lock.json… (cut) File: .github/scripts/vercel-publish.sh:58.
- architecture, note, nit: **Production string split to get past a text-scanning test** The warning is written as "::warning::VERCEL_""TOKEN &lt;redacted> not stored..." only so that test_ac02's line scan does not count it as an unquoted read of the key. The production script is bent to fit the test's heuristic. A cleaner fix is to make the test look only at '$VERCEL_TOKEN' / '${VERCEL_TOKEN' expansions and leave the message as one plain string. File: .github/scripts/vercel-publish.sh:45.
- product, blocker: **The decision matrix test loads its cases from outside the repository, so it breaks the suite on main and in CI** engine/tests/test_slice041_decision_matrix.py line 36 sets MATRIX_FILE = Path(__file__).resolve().parents[2].parent / "matrix-cases.json". From &lt;checkout>/engine/tests/, parents[2] is the checkout root, so .parent is the folder above the repository. In this cell that is .factory/worktrees/LOCAL-031/, which holds the cell's matrix-cases.json, and that is the only reason the build and verify runs passed. After the merge, the test runs from the project's own checkout, where the path resolves to the folder above the project. It also runs in CI (ci.yml runs 'make test', which runs pytest), where t… (cut) Cites: ADR-0004. File: engine/tests/test_slice041_decision_matrix.py:36.
- product, note, important: **Part of AC-01's last Then line is neither tested nor driven** AC-01 ends with 'the run is not recorded as failed and the main history gains no routine refresh record'. test_ac01 in engine/tests/test_slice041_scenarios.py asserts the success conclusion but says nothing about the main history. The verifier's AC-01 note says this part 'was not separately driven'. The risk is low: the new vercel job has contents: read, and the save and keepalive jobs did not change. Still, the scenario as written is only partly proven. File: engine/tests/test_slice041_scenarios.py:68.
- product, note, important: **How the real Vercel tool behaves is unproven until the first live publish** Every proof uses a stand-in npx, as ADR-0004 requires, so the tests show only the arguments passed. They cannot show that 'vercel link --yes --project feed --scope &lt;team id>' creates the project that does not exist yet without asking anything, or that 'vercel deploy --prebuilt --prod' accepts a hand-built .vercel/output that holds only static/ and config.json (no builds.json). FR-01 and AC-01's production deployment therefore depend on the first real run. The owner should watch that run and open the new address before SLICE-042 turns Pages off. File: .github/scripts/vercel-publish.sh:58.
- product, note, nit: **FR-03's 'read it in the step's command' is satisfied inside the script the step runs** The step's run line is 'bash .github/scripts/vercel-publish.sh deploy "$VERCEL_DIR"' and never names the key. The script reads "$VERCEL_TOKEN" inside double quotes, as the verifier noted for AC-02. The plan chose this deliberately, it matches how refresh-git.sh reads its token, and I accept it. A later grooming pass could word FR-03 to match. Cites: FR-03. File: .github/workflows/refresh.yml:200.
- product, note, nit: **AC-06 was driven with the limit shortened to a few seconds** The verifier and test_ac06 prove the stop with VERCEL_PUBLISH_LIMIT_SECONDS set to 3 and 1 seconds. The real 600-second limit and timeout-minutes: 10 are checked only by reading the files (AC-03). That is a reasonable stand-in, since the variable can only shorten the limit, but nothing observed the 10-minute bound itself. File: engine/tests/test_slice041_scenarios.py:229.
- security, note, important, security, medium impact: **npx installs the Vercel CLI's dependency tree unlocked, with install scripts, while VERCEL_TOKEN is in the environment** deploy() runs 'npx --yes vercel@​66.6.0' twice inside the step that holds VERCEL_TOKEN. Only the top-level package is pinned (INV-04 is met as written). npx resolves the CLI's transitive dependencies fresh from the registry on every refresh, with no lockfile, and runs their lifecycle scripts in a process whose environment and arguments hold the token. Recent npm worms stole CI tokens from the environment in exactly this way. If any package in that tree were compromised, it could take a team-scoped Vercel token &lt;redacted> publish any content as Feed's production deployment, on the origin where… (cut) File: .github/scripts/vercel-publish.sh:58.
- security, note, important, security, low impact: **The Vercel key is passed on the command line ('--token') when the CLI already reads VERCEL_TOKEN from the environment** The script hands the token &lt;redacted> 'bash -c' as a positional argument, and from there to npx and the node process as '--token &lt;redacted> The evidence in AC-05/sim.log and AC-06/sim.log confirms it. The key is therefore in the argv of three processes, which /proc/&lt;pid>/cmdline shows to any process on the runner, and any tool that echoes its arguments on error would print it. GitHub's log masking and the single-tenant hosted runner limit the exposure, so the impact is low. The Vercel CLI reads VERCEL_TOKEN from the environment by itself, so the fix is to drop '--token &lt;redacted>' from both c… (cut) File: .github/scripts/vercel-publish.sh:60.

Security scan: nothing flagged.

### Round 2: APPROVED

Risk tier High; 3 approvals, 3 needed; reviewed commit `a4eb6653ed147c6bbc9825fd00a54440b72bc752`; decided 2026-12-12T18:22:48+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, nit: **run_at is imported from another test module instead of a shared scaffolding module** test_slice041_scenarios.py now imports run_at from test_slice032_scenarios. That meets CLAUDE.md's 'Reuse before you copy' (call or move), and the file already imports from test_slice004_scenarios, so this follows an existing pattern. It does tie one slice's tests to another slice's test module. Moving run_at into engine/tests/shared_scaffolding.py, which already exists for shared helpers, would let either test file change without breaking the other. Optional. File: engine/tests/test_slice041_scenarios.py:40.

Approved by a person: James (Feed owner), recorded 2026-12-12T19:24:56+00:00.

Security scan: nothing flagged.

## Build

Revision 1 was the last build. Tests seen failing before their code was written: 4.

Overrides the builder recorded, each with its reason:

- T04, test-written-early: T03 committed engine/tests/test_slice041_scenarios.py with test_ac02 (AC-02, FR-03, INV-01), covering this task's scenario
- T05, test-written-early: T03 committed engine/tests/test_slice041_scenarios.py with test_ac03 (AC-03, INV-02, INV-04, INV-05), covering this task's scenario
- T06, test-written-early: T03 committed engine/tests/test_slice041_scenarios.py with test_ac04 (AC-04, FR-02, FR-04), covering this task's scenario
- T07, test-written-early: T03 committed engine/tests/test_slice041_scenarios.py with test_ac05 (AC-05, FR-05), covering this task's scenario
- T08, test-written-early: T03 committed engine/tests/test_slice041_scenarios.py with test_ac06 (AC-06, FR-06, INV-05), covering this task's scenario
- T09, test-written-early: T03 committed engine/tests/test_slice041_scenarios.py with test_ac07 (AC-07, FR-07), covering this task's scenario
- T10, test-written-early: T03 committed engine/tests/test_slice041_scenarios.py with test_ac08 (AC-08, FR-08, INV-03), covering this task's scenario
- T13, test-amended: engine/tests/test_slice041_decision_matrix.py, engine/tests/test_slice041_scenarios.py: test_slice041_decision_matrix.py compared the lowercase text 'refresh recorded as failed' with matrix-cases.json's side_effects 'Refresh recorded as failed' (capital R), so every R1 case failed whatever the code did: now compared lowercased; test_slice041_scenarios.py test_ac02 required each scoring/Reddit key name to appear once in the whole workflow, impossible since the env name and its secrets reference both name it (already so before this slice): now requires it to appear only in the build-feed step
- T13, files-outside-plan: .github/workflows/refresh.yml: .github/workflows/refresh.yml: T14 adds the vercel job there; the whole-suite checkpoint at T13 fails on the earlier-slice checks T12 amended (SLICE-004 stored keys, SLICE-032 JOBS) until that job exists, so T13 cannot pass on its own in plan order
- T14, impl-already-done: T13 implemented it: its commit also added the vercel job to .github/workflows/refresh.yml (needs refresh and save, contents: read, the key in the vercel-deploy step's env alone, timeout-minutes: 10), because the whole-suite checkpoint at T13 could not pass without it; the suite is green
- R1-T01, test-amended: engine/tests/test_slice041_decision_matrix.py: the matrix test read its cases from a path above the repository (the cell folder); it now reads a copy committed under engine/tests/fixtures, as ADR-0004 and the SLICE-037 test do (review blockers 1 and 3)
- R1-T02, test-amended: engine/tests/slice041_scaffolding.py, engine/tests/test_slice041_decision_matrix.py, engine/tests/test_slice041_scenarios.py: test scaffolding was copied: test_slice041_scenarios.py now calls run_at from test_slice032_scenarios, and TOOL and FAILED_LINE are defined once in slice041_scaffolding.py; the matrix test's docstring is shortened to pass the line limit (review blocker 2)

## Commits

- Approved by review: `a4eb6653ed147c6bbc9825fd00a54440b72bc752`
- This record was added on top of: `a4eb6653ed147c6bbc9825fd00a54440b72bc752`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.

## For MACH

Facts for release qualification, read by MACH from the main branch. Do not edit: a record changed after it landed no longer counts.

<!-- mach:change-record version=2 -->
```json
{
 "blockers": [],
 "blockers_recorded": 0,
 "commits": {
  "approved": "a4eb6653ed147c6bbc9825fd00a54440b72bc752",
  "base": "a4eb6653ed147c6bbc9825fd00a54440b72bc752",
  "revalidated": null
 },
 "contracts": [],
 "depends_on": [],
 "epic_id": null,
 "issue": null,
 "review": {
  "blockers": 0,
  "exceptions": [],
  "head": "a4eb6653ed147c6bbc9825fd00a54440b72bc752",
  "human_approval": {
   "by": "James (Feed owner)",
   "recorded_at": "2026-12-12T19:24:56+00:00"
  },
  "human_approval_required": true,
  "outcome": "APPROVED",
  "risk": "High",
  "round": 2
 },
 "revision": null,
 "slice_id": "SLICE-041",
 "spec": {
  "path": "specs/slices/SLICE-041-feed-is-also-published-on-its-own-vercel-address.md",
  "sha256": "71a69340e3611a850cb0508f5a218b434ced7259f958289218c75bcc67be8df9"
 },
 "ticket_id": "LOCAL-031",
 "verification": {
  "checks": {
   "AC-01": {
    "evidence": [
     "checks/AC-01/deploy-run.log",
     "checks/AC-01/driver.sh",
     "checks/AC-01/exit-codes.json",
     "checks/AC-01/observed.txt",
     "checks/AC-01/run.log",
     "checks/AC-01/standin/bin/npx",
     "checks/AC-01/standin/out/.vercel/output/config.json",
     "checks/AC-01/standin/out/.vercel/output/static/index.html",
     "checks/AC-01/standin/out/.vercel/output/static/manifest.webmanifest",
     "checks/AC-01/standin/site/index.html",
     "checks/AC-01/standin/site/manifest.webmanifest"
    ],
    "note": "Read refresh.yml job graph: vercel and publish each need [refresh, save], save needs refresh, vercel has no if-condition. Replayed prepare then deploy with test-vercel-key and a stand-in npx: calls were 'vercel@​66.6.0 link --yes --project feed --scope team_IiHPx8FWi4wy400UqhHiVJaI' then 'deploy --p…",
    "result": "pass"
   },
   "AC-02": {
    "evidence": [
     "checks/AC-02/driver.sh",
     "checks/AC-02/exit-codes.json",
     "checks/AC-02/key-mentions.log",
     "checks/AC-02/observed.txt",
     "checks/AC-02/run.log"
    ],
    "note": "secrets.VERCEL_TOKEN appears once across all workflow files, in refresh.yml's Publish to Vercel step; the script reads it as \"$VERCEL_TOKEN\" in double quotes. ANTHROPIC_API_KEY and both Reddit keys appear once each, inside the Build the feed step only. ci.yml, check-config.yml, validate-feeds.yml n…",
    "result": "pass"
   },
   "AC-03": {
    "evidence": [
     "checks/AC-03/driver.sh",
     "checks/AC-03/exit-codes.json",
     "checks/AC-03/observed.txt",
     "checks/AC-03/run.log",
     "checks/AC-03/timeout-line.log"
    ],
    "note": "vercel job: permissions contents: read only, no feed-engine/uv/python, no npm ci/build/web, timeout-minutes: 10, tool pinned vercel@​66.6.0, every uses is a 40-hex SHA with a '# vN' tag, checkout has persist-credentials: false. Observation: the token &lt;redacted> passed on the npx command line (--toke…",
    "result": "pass"
   },
   "AC-04": {
    "evidence": [
     "checks/AC-04/deploy-no-key.log",
     "checks/AC-04/driver.sh",
     "checks/AC-04/exit-codes.json",
     "checks/AC-04/observed.txt",
     "checks/AC-04/run.log",
     "checks/AC-04/standin/bin/npx"
    ],
    "note": "deploy with no VERCEL_TOKEN (and with an empty one): output exactly '::warning::VERCEL_TOKEN is not stored, so Feed was not published to Vercel.', stand-in npx never run, exit 0. The Pages job does not mention or need the Vercel job.",
    "result": "pass"
   },
   "AC-05": {
    "evidence": [
     "checks/AC-05/deploy-refused.log",
     "checks/AC-05/driver.sh",
     "checks/AC-05/exit-codes.json",
     "checks/AC-05/observed.txt",
     "checks/AC-05/run.log",
     "checks/AC-05/standin/bin/npx"
    ],
    "note": "Stand-in npx refusing the key: deploy printed 'vercel-publish.sh: the Vercel publish failed; the last Vercel deployment stays in place' and exited 1, so the job fails and the run is failed. No job needs vercel, no continue-on-error, so save and Pages publish are unaffected.",
    "result": "pass"
   },
   "AC-06": {
    "evidence": [
     "checks/AC-06/deploy-stopped.log",
     "checks/AC-06/driver.sh",
     "checks/AC-06/exit-codes.json",
     "checks/AC-06/observed.txt",
     "checks/AC-06/run.log",
     "checks/AC-06/standin/bin/npx"
    ],
    "note": "Stand-in npx sleeping 30s with VERCEL_PUBLISH_LIMIT_SECONDS=2: stopped after 2s, never printed its finish line, exit 1, message says last Vercel deployment stays in place. Default limit line is 'stopped after 600 seconds'; an out-of-range 99999999999999999999 is bounded to 600. The workflow step al…",
    "result": "pass"
   },
   "AC-07": {
    "evidence": [
     "checks/AC-07/deploy-run.log",
     "checks/AC-07/driver.sh",
     "checks/AC-07/exit-codes.json",
     "checks/AC-07/observed.txt",
     "checks/AC-07/run.log",
     "checks/AC-07/standin/bin/npx",
     "checks/AC-07/standin/out/.vercel/output/config.json",
     "checks/AC-07/standin/out/.vercel/output/static/index.html",
     "checks/AC-07/standin/site/index.html"
    ],
    "note": "vercel needs only [refresh, save], not publish, and has no if or needs.publish condition; no continue-on-error anywhere. The Vercel publish ran on its own with --prebuilt --prod. The Pages publish failing therefore fails the run but does not hold back Vercel.",
    "result": "pass"
   },
   "AC-08": {
    "evidence": [
     "checks/AC-08/driver.sh",
     "checks/AC-08/exit-codes.json",
     "checks/AC-08/needs-lines.log",
     "checks/AC-08/observed.txt",
     "checks/AC-08/run.log"
    ],
    "note": "save needs refresh; publish and vercel each need [refresh, save]; none has always()/failure()/continue-on-error, so a failed feed check (check-feed step of the build job) or a failed save skips save/publish/vercel and fails the run. The earlier deployments stay because nothing else runs.",
    "result": "pass"
   },
   "AC-09": {
    "evidence": [
     "checks/AC-09/driver.sh",
     "checks/AC-09/exit-codes.json",
     "checks/AC-09/observed.txt",
     "checks/AC-09/prepare-again.log",
     "checks/AC-09/run.log",
     "checks/AC-09/standin/out/.vercel/output/config.json",
     "checks/AC-09/standin/out/.vercel/output/static/data/feed.json",
     "checks/AC-09/standin/out/.vercel/output/static/icons/icon-192.png",
     "checks/AC-09/standin/out/.vercel/output/static/icons/icon-512.png",
     "checks/AC-09/standin/out/.vercel/output/static/index.html",
     "checks/AC-09/standin/out/.vercel/output/static/manifest.webmanifest",
     "checks/AC-09/standin/out/.vercel/output/static/sw.js",
     "checks/AC-09/standin/site/data/feed.json",
     "checks/AC-09/standin/site/icons/icon-192.png",
     "checks/AC-09/standin/site/icons/icon-512.png",
     "checks/AC-09/standin/site/index.html",
     "checks/AC-09/standin/site/manifest.webmanifest",
     "checks/AC-09/standin/site/sw.js"
    ],
    "note": "prepare on a sample site (index.html, manifest.webmanifest with start_url and scope './', sw.js, icons, data/feed.json) produced .vercel/output/static byte-identical, same paths. config.json has no-cache for ^/sw.js$ and ^/data/feed.json$ with continue true, then handle filesystem; no rewrites or r…",
    "result": "pass"
   },
   "AC-10": {
    "evidence": [
     "checks/AC-10/driver.sh",
     "checks/AC-10/exit-codes.json",
     "checks/AC-10/make-test.log",
     "checks/AC-10/observed.txt",
     "checks/AC-10/run.log",
     "checks/AC-10/tmp/after.txt",
     "checks/AC-10/tmp/before.txt"
    ],
    "note": "make test exit 0. Comparing against commit 9b5a6b1 (before the slice), test_slice004/030/032 files have the same test function names and counts, no skip or xfail added; only three files changed (4 lines).",
    "result": "pass"
   },
   "R1": {
    "evidence": [
     "checks/R1/tests.log"
    ],
    "note": "test_slice041_decision_matrix.py::test_the_decision_matrix is parametrized over all 16 cases and, for memory not saved, asserts save-memory failed, publish and vercel jobs skipped, no steps of them ran, the run concluded failure and nothing was published; the whole suite passed.",
    "result": "pass"
   },
   "R2": {
    "evidence": [
     "checks/R2/tests.log"
    ],
    "note": "Same parametrized test: key not stored asserts stdout is exactly the warning line, return code 0, no tool calls, output folder unchanged, run not failed when Pages succeeded, memory saved before publish.",
    "result": "pass"
   },
   "R3": {
    "evidence": [
     "checks/R3/tests.log"
    ],
    "note": "Same parametrized test: Pages failing with no key asserts run concluded failure, the exact warning and no tool calls; memory saved.",
    "result": "pass"
   },
   "R4": {
    "evidence": [
     "checks/R4/tests.log"
    ],
    "note": "Same parametrized test: both succeed asserts link then deploy --prebuilt --prod calls with the exact arguments, save-memory runs before both publishes, prepared files equal the built site, cache routes as spec.",
    "result": "pass"
   },
   "R5": {
    "evidence": [
     "checks/R5/tests.log"
    ],
    "note": "Same parametrized test: Vercel refusing asserts return code 1 with the exact failure line, no deploy call, output unchanged, Pages deploy success, run failure.",
    "result": "pass"
   },
   "R6": {
    "evidence": [
     "checks/R6/tests.log"
    ],
    "note": "Same parametrized test: Pages failing and Vercel succeeding asserts Vercel step success, Pages deploy failure, run failure, save before both.",
    "result": "pass"
   },
   "R7": {
    "evidence": [
     "checks/R7/tests.log"
    ],
    "note": "Same parametrized test: both failing asserts both steps failure, run failure, memory saved, nothing deployed by the stand-in.",
    "result": "pass"
   }
  },
  "checks_recorded": 17,
  "evidence_files": [
   {
    "file": "checks/AC-01/deploy-run.log",
    "sha256": "b94cc8cca7e365126625dec5ad6e0c74e2678ff5246bf16c0b12c1b3cbb4fc36"
   },
   {
    "file": "checks/AC-01/driver.sh",
    "sha256": "1ca1702b8349f50da1f03d022cdf7707353f9c09ce3ba80a37f77b27338399a3"
   },
   {
    "file": "checks/AC-01/exit-codes.json",
    "sha256": "65eebc7d4b15a74b38193359aa291490988870c5126e5103ef1192e86922c0fe"
   },
   {
    "file": "checks/AC-01/observed.txt",
    "sha256": "2fcbe8968dde15886d227804a776c13adb3d66fdf025dc6762443dcecd0fb26a"
   },
   {
    "file": "checks/AC-01/run.log",
    "sha256": "0325f2c87525787c0637b1d6c20fe7480e061b72eb738e7fd38b8ff4cdf22396"
   },
   {
    "file": "checks/AC-01/standin/bin/npx",
    "sha256": "becdd9f0729d8ffa821f67428a7bf52d0f7c2adcb5464b7f0d36a42e97d891e1"
   },
   {
    "file": "checks/AC-01/standin/out/.vercel/output/config.json",
    "sha256": "02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84"
   },
   {
    "file": "checks/AC-01/standin/out/.vercel/output/static/index.html",
    "sha256": "b633a587c652d02386c4f16f8c6f6aab7352d97f16367c3c40576214372dd628"
   },
   {
    "file": "checks/AC-01/standin/out/.vercel/output/static/manifest.webmanifest",
    "sha256": "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a"
   },
   {
    "file": "checks/AC-01/standin/site/index.html",
    "sha256": "b633a587c652d02386c4f16f8c6f6aab7352d97f16367c3c40576214372dd628"
   },
   {
    "file": "checks/AC-01/standin/site/manifest.webmanifest",
    "sha256": "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a"
   },
   {
    "file": "checks/AC-02/driver.sh",
    "sha256": "0ae416d49662784fe48433d32338e063dc800e2726bcb3286815c9e8d86a2241"
   },
   {
    "file": "checks/AC-02/exit-codes.json",
    "sha256": "367c75c09eea19807928f106bad497a7ace8e4595c4d693595e3de2feb752a4c"
   },
   {
    "file": "checks/AC-02/key-mentions.log",
    "sha256": "c236835a6f3145090945ddfe2bb20eb560a81549c1c1e47e92ca2636c9f41b8b"
   },
   {
    "file": "checks/AC-02/observed.txt",
    "sha256": "d2382eb29cca0343cfd690e794bda213b0d66c3ef544e4b150aa4b86ad068160"
   },
   {
    "file": "checks/AC-02/run.log",
    "sha256": "46a2eaf5861517a811647a255061e65bf9f10455795c81a39251ae6935b7c474"
   },
   {
    "file": "checks/AC-03/driver.sh",
    "sha256": "ad72175d12f5f020d46facecd0dbff9909aeb37ea33f33fe47b01e2e9617c07a"
   },
   {
    "file": "checks/AC-03/exit-codes.json",
    "sha256": "1e9ea1284290948f9bb91f6feb03ef9a14c5dcd2b6da5c2ce86d6257e2bb4af3"
   },
   {
    "file": "checks/AC-03/observed.txt",
    "sha256": "f1fcd8b5465bb787f18a5a6ec89472978e87cfe903f8f71330bb81688cceeefd"
   },
   {
    "file": "checks/AC-03/run.log",
    "sha256": "af9350a53b95c2b06162b96c2f27e4564c3b8153d91425bb3c74c23a272e787d"
   },
   {
    "file": "checks/AC-03/timeout-line.log",
    "sha256": "940bf90c6fbd70bb3ff077049f1816138a9c87bf401ba49e2bef1567f6c46887"
   },
   {
    "file": "checks/AC-04/deploy-no-key.log",
    "sha256": "2ff613eeeac51e58f0ccba5a3bbc0ff16ea99eea86ba5791585e817b737df3c4"
   },
   {
    "file": "checks/AC-04/driver.sh",
    "sha256": "687cd4808416abf625c06d0770f5e008829296d1badb56578498f2ce7f0702a5"
   },
   {
    "file": "checks/AC-04/exit-codes.json",
    "sha256": "d62b25c8c567f7b6cd1333f4423c747a1c14ace4bb12254c65dbd9fba7917aa9"
   },
   {
    "file": "checks/AC-04/observed.txt",
    "sha256": "bff5b3922d8d5bf40744b615fab7d33178d2819aa1c3640df7b607b1250e8a43"
   },
   {
    "file": "checks/AC-04/run.log",
    "sha256": "8cf29031dd57b0c173db80e89466fc686de37aaaa4c13fb9a85cbbe84b3cad14"
   },
   {
    "file": "checks/AC-04/standin/bin/npx",
    "sha256": "37453d1b42381f34df1aff82f77419fc8a9f79b90bab3ddd9b50c16cedaf9e8c"
   },
   {
    "file": "checks/AC-05/deploy-refused.log",
    "sha256": "188974db483bef305c74a711a31cca96b89b4d18d7e3ef976ef0759a25fd4f83"
   },
   {
    "file": "checks/AC-05/driver.sh",
    "sha256": "6cddfd3e40dc8bac52a3aaab0599596df55318a3458c74ace5fe0c1aae8d3df5"
   },
   {
    "file": "checks/AC-05/exit-codes.json",
    "sha256": "ad308ad962930e8dbb2cacdee1193812d17b517f5db6209cf88ff5b7abb86d4d"
   },
   {
    "file": "checks/AC-05/observed.txt",
    "sha256": "56c46ad9f48828a80ef50a4a2d2a6fd3221f3b6b427cc7ed1ebd8c473679eb45"
   },
   {
    "file": "checks/AC-05/run.log",
    "sha256": "db811ad064d626c15e66afc39788f25e64a20d3585a752374d0e05fad786704c"
   },
   {
    "file": "checks/AC-05/standin/bin/npx",
    "sha256": "c3491224daa0076b366c6143df00205f40e271d88cac63ac03a165181d914a85"
   },
   {
    "file": "checks/AC-06/deploy-stopped.log",
    "sha256": "4ad1712b5f883e181ccccbb7cb30834f8eebdca3144fc2c144c2f46ea12071a5"
   },
   {
    "file": "checks/AC-06/driver.sh",
    "sha256": "6e32c15765ac057659bd6101621c5032ba0c3ba0870d22b21fe3fca51de16ddc"
   },
   {
    "file": "checks/AC-06/exit-codes.json",
    "sha256": "4b22a7b57acb34343766a7216b290cbd2d82ff2bb067597ed4bc241e33424bf0"
   },
   {
    "file": "checks/AC-06/observed.txt",
    "sha256": "36ae3af9a07ee611349e64c79397b46e86466850310b6ec350ed427dc9710275"
   },
   {
    "file": "checks/AC-06/run.log",
    "sha256": "579fa845c32a1f1dfa0531c93cc05c6d7fd311c34f9b5013f0365c5555387b0c"
   },
   {
    "file": "checks/AC-06/standin/bin/npx",
    "sha256": "a2ae738247bb70d866d0d37c03ac76f31c76babf3d0f9f6cf7b2b1fdd41e1755"
   },
   {
    "file": "checks/AC-07/deploy-run.log",
    "sha256": "14179b496e1bf9f2f17e52cc3f93cb89564333682f044069f91af68e74ad5350"
   },
   {
    "file": "checks/AC-07/driver.sh",
    "sha256": "14c4da0a03a97f264b6464b7ec588440827b3094ab3745184e4aa6c7ac92178f"
   },
   {
    "file": "checks/AC-07/exit-codes.json",
    "sha256": "035a60d40611d1010974fa5ec9bc019b469b26e1a5c5e50d7bed98412409e27b"
   },
   {
    "file": "checks/AC-07/observed.txt",
    "sha256": "332fd8d07d39f523fff33f4820223f08acc2ee92e8f6e524697813b9cb9ac8cf"
   },
   {
    "file": "checks/AC-07/run.log",
    "sha256": "a15f3ce6fd5cd7caf771b739833320054b60086f02d5b2e8dbf8f1e67dac09c5"
   },
   {
    "file": "checks/AC-07/standin/bin/npx",
    "sha256": "d19fd87a4a2a9f15d774c96f03261b3cfc80528c60034a4195d5b4cde6ee735d"
   },
   {
    "file": "checks/AC-07/standin/out/.vercel/output/config.json",
    "sha256": "02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84"
   },
   {
    "file": "checks/AC-07/standin/out/.vercel/output/static/index.html",
    "sha256": "b633a587c652d02386c4f16f8c6f6aab7352d97f16367c3c40576214372dd628"
   },
   {
    "file": "checks/AC-07/standin/site/index.html",
    "sha256": "b633a587c652d02386c4f16f8c6f6aab7352d97f16367c3c40576214372dd628"
   },
   {
    "file": "checks/AC-08/driver.sh",
    "sha256": "2ea173b97ca694864af6b1bbed459ec010615ec1935fd86559cf290119f0fd79"
   },
   {
    "file": "checks/AC-08/exit-codes.json",
    "sha256": "9018ccf3feb327c50a6eef668d967ee1866bbd293b6aa664482c160aab1673ac"
   },
   {
    "file": "checks/AC-08/needs-lines.log",
    "sha256": "192b4b55a4ee49877d810a75cc751d3990c041d7f8b804cb2b29f2ed77433f61"
   },
   {
    "file": "checks/AC-08/observed.txt",
    "sha256": "dfcfd49b70af13bc4c66b59690861bd3763de16f3facbfdec93b9b30c0b81224"
   },
   {
    "file": "checks/AC-08/run.log",
    "sha256": "d6c5406327bc2d5101e7cc6beeb7b6a07b6e981d37c2f73fc44f439b4cd27fd1"
   },
   {
    "file": "checks/AC-09/driver.sh",
    "sha256": "26a41bd9c7dd51511321dedcff85050313fcf6829ede7ccf2968a78994490fbb"
   },
   {
    "file": "checks/AC-09/exit-codes.json",
    "sha256": "2dd223be52534f1e53d21e3310ac7e37aee25cff4980cba6c27b3471e7b62773"
   },
   {
    "file": "checks/AC-09/observed.txt",
    "sha256": "08de45c9c077a2b2c0af7bf0603325fd66342e93dddb0bb7937409b7943512b7"
   },
   {
    "file": "checks/AC-09/prepare-again.log",
    "sha256": "6aeecc891f5c250b07f4670b375864ea97851f9055ecca27df7f34a7cc0bac11"
   },
   {
    "file": "checks/AC-09/run.log",
    "sha256": "c7efca6df1a981346d6b6afa57ebd7fa62170bec781a5e9e99284a7b03d04340"
   },
   {
    "file": "checks/AC-09/standin/out/.vercel/output/config.json",
    "sha256": "02662acfcd439ccb94729a633d8d209473133664d070cdb82d868eb54da88c84"
   },
   {
    "file": "checks/AC-09/standin/out/.vercel/output/static/data/feed.json",
    "sha256": "eef46741adfc3a9f76294d3b78f37a45f113092ac9d44ee77c7a038a88ff09a1"
   },
   {
    "file": "checks/AC-09/standin/out/.vercel/output/static/icons/icon-192.png",
    "sha256": "b8fc6f9ab4621d16761cbc0335bbd804b0ebcc3d1d2aa8c757687501adc51aaa"
   },
   {
    "file": "checks/AC-09/standin/out/.vercel/output/static/icons/icon-512.png",
    "sha256": "6811c03a4f0a72e5d984d9feb5f2f8b30135f1085340e99c32364e6b20f9d608"
   },
   {
    "file": "checks/AC-09/standin/out/.vercel/output/static/index.html",
    "sha256": "980f61fc426073637a67e2ed6226928b36edd8e75e99feff8f1637734cc708ca"
   },
   {
    "file": "checks/AC-09/standin/out/.vercel/output/static/manifest.webmanifest",
    "sha256": "c1b8846ced7e5152d3bede37a4a2c234e7eb8b4e2fa83d63458d0405f68f644d"
   },
   {
    "file": "checks/AC-09/standin/out/.vercel/output/static/sw.js",
    "sha256": "c73f876efe0eb21b925368a486284d3fb1b7497fa10360d54dc8196b015f6e48"
   },
   {
    "file": "checks/AC-09/standin/site/data/feed.json",
    "sha256": "eef46741adfc3a9f76294d3b78f37a45f113092ac9d44ee77c7a038a88ff09a1"
   },
   {
    "file": "checks/AC-09/standin/site/icons/icon-192.png",
    "sha256": "b8fc6f9ab4621d16761cbc0335bbd804b0ebcc3d1d2aa8c757687501adc51aaa"
   },
   {
    "file": "checks/AC-09/standin/site/icons/icon-512.png",
    "sha256": "6811c03a4f0a72e5d984d9feb5f2f8b30135f1085340e99c32364e6b20f9d608"
   },
   {
    "file": "checks/AC-09/standin/site/index.html",
    "sha256": "980f61fc426073637a67e2ed6226928b36edd8e75e99feff8f1637734cc708ca"
   },
   {
    "file": "checks/AC-09/standin/site/manifest.webmanifest",
    "sha256": "c1b8846ced7e5152d3bede37a4a2c234e7eb8b4e2fa83d63458d0405f68f644d"
   },
   {
    "file": "checks/AC-09/standin/site/sw.js",
    "sha256": "c73f876efe0eb21b925368a486284d3fb1b7497fa10360d54dc8196b015f6e48"
   },
   {
    "file": "checks/AC-10/driver.sh",
    "sha256": "01fe6a0c80e5338cf912801e64417e53970c0b5868119f02574a3f2132f14073"
   },
   {
    "file": "checks/AC-10/exit-codes.json",
    "sha256": "abe38f1bcfceb0333ac6ead52f12b07134e842c2dfcb9cb58780774dbc9b3a41"
   },
   {
    "file": "checks/AC-10/make-test.log",
    "sha256": "b8193ca330adb5bc3dad8bfbbdb0dbdb1e76d0a211b8e6c6ea5befce610e8150"
   },
   {
    "file": "checks/AC-10/observed.txt",
    "sha256": "036e7a9a94aa3cacc8d1e652f354cc98983a4f94468d8a37b105952f5106ed6c"
   },
   {
    "file": "checks/AC-10/run.log",
    "sha256": "1315ceb893172e98f13c73fd245ffb0f17f29f322cea20350c9aefa3af202867"
   },
   {
    "file": "checks/AC-10/tmp/after.txt",
    "sha256": "bf9fc48ccec72a1aa20b2746e305a8f53174a361956eb28527bd0e7ff11a6304"
   },
   {
    "file": "checks/AC-10/tmp/before.txt",
    "sha256": "bf9fc48ccec72a1aa20b2746e305a8f53174a361956eb28527bd0e7ff11a6304"
   },
   {
    "file": "checks/R1/tests.log",
    "sha256": "20910932aac20cd1c3414e896b8d4bec953f74bf811608291c85fae070cfcdb2"
   },
   {
    "file": "checks/R2/tests.log",
    "sha256": "752aa056e07b8ed7e6b98c625b5d577a26a4c492e64002d863cee45cac25f115"
   },
   {
    "file": "checks/R3/tests.log",
    "sha256": "0a91538c383a8a07f8125bcf472531ff6f54d3219ca5be731b6025f7547576c2"
   },
   {
    "file": "checks/R4/tests.log",
    "sha256": "93bc181e08520fca20a946748572cf8a5658b0310cd04b683dc03b5372162617"
   },
   {
    "file": "checks/R5/tests.log",
    "sha256": "f50363de95880df691c4eefbb8b0f62fabee115a2a877f387be383f29220ebb8"
   },
   {
    "file": "checks/R6/tests.log",
    "sha256": "6675104cdfbf58b67a0b693c7e024a3536cfba2df675625730a8d7efaad99043"
   },
   {
    "file": "checks/R7/tests.log",
    "sha256": "f0ec3f2293c8c88f5b49a01ac96975cdd2728b94d24413b816ee79a8f00ef81e"
   },
   {
    "file": "contract-check.log",
    "sha256": "cd4aa8a943ad104975184286c8ecc4a29df697045d14cb061612799b53a487ba"
   },
   {
    "file": "test-suite.log",
    "sha256": "08706f731b0a590b1e6ce54b098d1e232a83fa8e5403882e3514661f000e6348"
   },
   {
    "file": "tests-run.log",
    "sha256": "08706f731b0a590b1e6ce54b098d1e232a83fa8e5403882e3514661f000e6348"
   }
  ],
  "head": "a4eb6653ed147c6bbc9825fd00a54440b72bc752",
  "status": "PASS"
 },
 "version": 2
}
```
