# Change record: LOCAL-004

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-004
- Title: SLICE-004: The feed refreshes and publishes itself
- Slice: SLICE-004, revision 2
- Epic: EPIC-001
- Spec: specs/slices/SLICE-004-the-feed-refreshes-and-publishes-itself.md
- Risk tier: Medium
- App type: cli

## Why

> # Intent: The feed refreshes and publishes itself
>
> - **Ticket:** LOCAL-004 (local)
> - **Slice:** SLICE-004 at specs/slices/SLICE-004-feed-refreshes-and-publishes-itself.md
> - **Mode:** Interactive (Product Studio, approved by a product manager)
> - **PRD:** PRD-01 (sha256 &lt;redacted>), lines 40-48
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** A feed that only updates when someone runs it by hand goes stale, and the reader has no server to run it on.
> - **Who it is for:** Reader
> - **Success looks like:** During the reader's day the published feed is normally less than an hour old, at no hosting cost, with nothing for the reader to do.
>
> ## Goal ancestry
>
> - **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
> - **Epic:** EPIC-001: A live feed on my phone
> - **Ticket:** LOCAL-004: The feed refreshes and publishes itself
> - **Slice:** SLICE-004: The feed is rebuilt about every 30 minutes during the reader's day and published for free.
>
> ## Constraints
>
> - Hosting must cost nothing, using the project's free code-hosting scheduler and website.
> - Secret &lt;redacted> must never reach the automatic checks of project changes (INV-04).
> - Routine refreshes must not clutter the project's main history (INV-03).
>
> ## Risk
>
> - **Tier:** Medium
> - **Reason:** It publishes to a public website and handles secret &lt;redacted> in the refresh, but changes no money, personal data or permissions.
>
> ## Deferred work
>
> - Quality judging during the refresh (SLICE-006)
> - Reddit fetching during the refresh (SLICE-012)
> - Config checks and weekly feed link checks (SLICE-014)

## Effects on shipped behaviour

Shipped rules read at commit `dde49526aa14424a44996b846dc7af6deaf57a38`.

- None: this slice changes no shipped behaviour.

## Plan

Tasks, in the plan's order:

- T01 [test] 'feed_engine.schedule.is_due(event, now)' over a table of UTC instants: for 'schedule', 2026-07-15 09:59Z (05:59 EDT) False, 10:00Z (06:00 EDT) True, 2026-07-16 03:59Z (23:59 EDT) True, 04:00Z (00:00 EDT) False; 2026-01-15 10:59Z (05:59 EST) False, 11:00Z (06:00 EST) True, 2026-01-16 04:59Z (23:59… (cut) (done)
- T02 [impl] 'is_due' and 'eastern' in a new 'schedule.py' (stdlib 'zoneinfo', 'America/New_York', window 06:00 inclusive to 24:00 exclusive local time; 'workflow_dispatch' always due), and a 'due' subcommand in 'cli.py' reusing '_parse_now' and '_refuse', with a small '--github-output' append helper — 'engine/… (cut) (done)
- T03 [test] 'main(["check-feed", "--feed", &lt;file>, "--schema", &lt;repo>/contracts/feed.schema.json])': a feed written by 'main(["refresh", ...])' from saved sample feeds returns 0 and prints a summary valid against 'contracts/cli/feed-engine-check-feed.schema.json' with the feed's 'item_count'; the same feed wit… (cut) (done)
- T04 [impl] 'feed_problems(feed, schema) -> list[str]' in a new 'check_feed.py' (jsonschema 'Draft202012Validator' with 'FormatChecker', already an engine dependency) and a 'check-feed' subcommand in 'cli.py'; add 'jsonschema' to the existing '[[tool.mypy.overrides]]' 'ignore_missing_imports' module list so 'm… (cut) (done)
- T05 [test] Adds the test helper 'git_sandbox.py': makes, under 'tmp_path', a bare 'origin' repository and a clone 'work' on branch 'main' with one commit (dated through 'GIT_COMMITTER_DATE' when asked), with 'HOME', 'GIT_CONFIG_GLOBAL'/'GIT_CONFIG_NOSYSTEM' and author and committer names set so no user config… (cut) (done)
- T06 [impl] '.github/scripts/refresh-git.sh' (bash, 'set -euo pipefail') with 'load-state' (when 'git ls-remote --exit-code --heads origin data' finds the branch, fetch it at depth 1 and write 'FETCH_HEAD:state/items.json' to 'state/items.json' when that path exists; otherwise do nothing and exit 0) and 'save-… (cut) (done)
- T07 [test] 'refresh-git.sh keepalive main' in the git sandbox, with 'REFRESH_NOW' (Unix seconds) set to 2026-11-24T12:00Z: when 'main''s newest commit is 46 days older, it returns 0 and origin's 'main' gains exactly one commit, whose parent is the previous tip and whose diff against it touches only '.github/h… (cut) (done)
- T08 [impl] A 'keepalive &lt;default-branch>' subcommand in 'refresh-git.sh': quiet days are '(REFRESH_NOW, else date +%s, minus the committer time of HEAD) / 86400', floored; at 45 or more it writes one line (the UTC time of the keepalive) to '.github/heartbeat', stages only that path, commits it as 'github-acti… (cut) (done)
- T09 [test] Decision matrix R1 to R5, one table-driven test over all 8 cases of 'decision_matrix.cases' (R1-1, R1-2, R2-1, R3-1, R3-2, R4-1, R5-1, R5-2). Adds the test helper 'refresh_workflow.py': 'load_workflow(name)' reads '.github/workflows/&lt;name>' from the repository root with 'yaml.safe_load' (reading th… (cut) (done)
- T10 [test] The timetable: 'refresh.yml' has exactly one 'schedule' cron entry; a small matcher in the test for the cron forms '*', '*/n', 'a-b', 'n' and comma lists checks every 30-minute UTC slot of 2026-07-15, 2026-01-15, 2026-03-08 and 2026-11-01: every slot whose America/New_York time is from 06:00 to 23:… (cut) (done)
- T11 [test] AC-01: at 2026-11-24 14:00Z (09:00 EST, a Tuesday) the cron matches, the guard says due, and the simulated run deploys and runs 'save-memory'; 'load-memory' runs 'refresh-git.sh load-state' before 'build-feed', 'save-memory' runs 'refresh-git.sh save-state' after 'deploy', and 'build-feed' runs 'fe… (cut) (done)
- T12 [test] AC-02: at 2026-07-15 06:00Z (02:00 EDT) and 2026-01-15 07:00Z (02:00 EST) a 'schedule' run's guard says not due and the simulated run skips the 'refresh' and 'keepalive' jobs, deploys nothing and concludes success, both times — 'engine/tests/test_slice004_scenarios.py' (AC-02, INV-01) (done)
- T13 [test] AC-03: 'refresh.yml' is triggered by 'workflow_dispatch'; at 2026-11-24 06:00Z (01:00 EST) a 'workflow_dispatch' run's guard says due and the simulated run deploys — 'engine/tests/test_slice004_scenarios.py' (AC-03, FR-02) (done)
- T14 [test] AC-04: in 'refresh.yml' the 'keepalive' job needs only 'guard', runs only when the guard says due, checks out the default branch ('ref' is 'github.event.repository.default_branch'), has 'permissions: contents: write', and its step 'keepalive' runs 'refresh-git.sh keepalive' with the default branch;… (cut) (done)
- T15 [test] AC-05: 'refresh.yml' sets a workflow-level 'concurrency' whose 'group' is the constant 'refresh' (no '${{ }}' expression), with 'cancel-in-progress' false or absent, so every refresh, scheduled or by hand, joins one queue in which the running refresh finishes and the next waits; no job sets its own… (cut) (done)
- T16 [test] AC-06: a 09:00 EST 'schedule' run with no failure deploys; the 09:30 EST run, whose feed fails 'check-feed' (a feed with 'generated_at' removed makes 'main(["check-feed", ...])' return 1, so 'build-feed' is failed in the simulation), skips 'upload', 'deploy' and 'save-memory' and concludes failure,… (cut) (done)
- T17 [test] AC-07: 'ci.yml' is triggered by 'push' and 'pull_request' with no branch or path filters (every change and every proposed change), runs 'make lint', 'make test' and 'make build', installs the Playwright browser in a step before the 'make test' step, and has 'permissions: contents: read'; no workflo… (cut) (done)
- T18 [impl] The 'refresh' workflow, per ADR-0005: triggers 'schedule' ('*/30 10-23,0-4 * * *', UTC, covering 06:00 to 24:00 Eastern in winter and summer) and 'workflow_dispatch'; workflow-level 'concurrency: {group: refresh, cancel-in-progress: false}' and 'permissions: contents: read'. Job 'guard' (checkout,… (cut) (done)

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

Review loop 0, at commit `4b966056f03d7299eddcb56078de3787b09e0741`, recorded 2026-12-02T01:31:36+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/cli-session.log (SHA-256 `560903255f4412f40997a9cfe11d74e42447e0608a248771bf83869e6cca588b`); evidence/exit-codes.json (SHA-256 `7b3347408450e32f3e3e94e21e9b91e4acad167baadb379807a941978d3d8175`).
- AC-02 (scenario): pass. Evidence: evidence/cli-session.log (SHA-256 `560903255f4412f40997a9cfe11d74e42447e0608a248771bf83869e6cca588b`).
- AC-03 (scenario): pass. Evidence: evidence/cli-session.log (SHA-256 `560903255f4412f40997a9cfe11d74e42447e0608a248771bf83869e6cca588b`).
- AC-04 (scenario): pass. Evidence: evidence/cli-session.log (SHA-256 `560903255f4412f40997a9cfe11d74e42447e0608a248771bf83869e6cca588b`).
- AC-05 (scenario): pass. Evidence: evidence/cli-session.log (SHA-256 `560903255f4412f40997a9cfe11d74e42447e0608a248771bf83869e6cca588b`); evidence/exit-codes.json (SHA-256 `7b3347408450e32f3e3e94e21e9b91e4acad167baadb379807a941978d3d8175`).
- AC-06 (scenario): pass. Evidence: evidence/cli-session.log (SHA-256 `560903255f4412f40997a9cfe11d74e42447e0608a248771bf83869e6cca588b`).
- AC-07 (scenario): pass. Evidence: evidence/cli-session.log (SHA-256 `560903255f4412f40997a9cfe11d74e42447e0608a248771bf83869e6cca588b`).
- NEIGHBOUR-1 (neighbour): pass. Evidence: evidence/n1-phone-390.png (SHA-256 `8147146de61f5c0c520c118d70d44a686ff5a655d13fbb687648db90e46b5605`); evidence/n1-session.log (SHA-256 `7c1886e402dd42891b92dcf36e8fa3ae9524b5cdad569f6b38c3d796221e2b01`).
- NEIGHBOUR-2 (neighbour): pass. Evidence: evidence/cli-session.log (SHA-256 `560903255f4412f40997a9cfe11d74e42447e0608a248771bf83869e6cca588b`).
- R1 (matrix rule): pass. Evidence: evidence/cli-session.log (SHA-256 `560903255f4412f40997a9cfe11d74e42447e0608a248771bf83869e6cca588b`).
- R2 (matrix rule): pass. Evidence: evidence/cli-session.log (SHA-256 `560903255f4412f40997a9cfe11d74e42447e0608a248771bf83869e6cca588b`).
- R3 (matrix rule): pass. Evidence: evidence/cli-session.log (SHA-256 `560903255f4412f40997a9cfe11d74e42447e0608a248771bf83869e6cca588b`).
- R4 (matrix rule): pass. Evidence: evidence/cli-session.log (SHA-256 `560903255f4412f40997a9cfe11d74e42447e0608a248771bf83869e6cca588b`).
- R5 (matrix rule): pass. Evidence: evidence/cli-session.log (SHA-256 `560903255f4412f40997a9cfe11d74e42447e0608a248771bf83869e6cca588b`).

Shipped scenarios of neighbouring slices proven again, read at commit `513b5d54da6ee954f9a8bc6828e15068a5ae4139`:

- NEIGHBOUR-1: SLICE-002 AC-01 "The reader sees readable cards on a phone" (this slice depends on it): pass.
- NEIGHBOUR-2: SLICE-001 AC-02 "A broken source does not stop the feed" (this slice depends on it): pass.

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `f5275b8076a4175a063da2e18650a2ba174f5f9624726669b6ce6a9c8f0310b2`)
- evidence/driver-n1.py (SHA-256 `af6cea77436d27763d7afa8690ff67c262fe8ce8d9319edf15d9336d720d9313`)
- evidence/driver.py (SHA-256 `41e7d94c0ae69cfeeac4cad580880e079607347d7ea4e0755b379664e0d6f323`)
- evidence/n1-feed.json (SHA-256 `e094faf3d77d19e1c976b817a09a405ca890ebf607e0650fa893bae85b61a044`)
- evidence/n1-phone.cjs (SHA-256 `8ae833371790734c416bec4ac1a75fa79f5fc04690435137cea0792c6259b293`)
- evidence/n1-samples/example-sports.xml (SHA-256 `8905f18e89b1190fe5e4bd3077abb6c0c186c7942098ec047889e78773390b04`)
- evidence/n1-site/assets/main-CCdlOd8G.js (SHA-256 `1b3253d33de4b03e1aefca23617c6800bc6b5fd59cca5d73b220b480d31bcf0e`)
- evidence/n1-site/assets/main-Eks951Oe.css (SHA-256 `c01f8e90b9c148a29b15e18e29787d4d9ce3a3f28271e73693efc9f97ad83d9b`)
- evidence/n1-site/icons/icon-192.png (SHA-256 `0bb7b44acf57951254de1bd06f1c94e30cbed007fbc14fd7403f3c13a273fe38`)
- evidence/n1-site/icons/icon-512.png (SHA-256 `3fa5de40e6342c6fabb9e4e2d0778990bc901b78293f0a50c7ffff0a2f861fed`)
- evidence/n1-site/index.html (SHA-256 `e6a40fcf3ae266d96a8b31f484d5151274295e7843e136811a3c05e3911baf72`)
- evidence/n1-site/manifest.webmanifest (SHA-256 `f46750676e701d9bc3287e4102cd1ca4ddd7bc10465a3881fbeef180becda810`)
- evidence/n1-site/sw.js (SHA-256 `4a67a9623b28d53f40972dcfa1eccc8f9c793f6e04d93e688b3bd548a826a21b`)
- evidence/n1-sources.yaml (SHA-256 `a582367784bbbd93d5ba549cbbd20d0a0e8f86e241d9d315de2f78fb168e0d10`)
- evidence/state/items.json (SHA-256 `ff2a2cf7ef3c97b099b3741fe258d9ced2d10a302b3eeaf3a3e4c7b0f0e4a3f5`)
- evidence/test-suite.log (SHA-256 `15d79185a5a843c7d9d132bdfff9380e0aa71a474fc9bfc21b48dc518f9b999c`)

## Review

### Round 1: APPROVED

Risk tier Medium; 3 approvals, 2 needed; reviewed commit `4b966056f03d7299eddcb56078de3787b09e0741`; decided 2026-12-02T01:33:20+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, important: **check-feed can fail with a traceback and exit 1 when the contract file is JSON but not a usable schema** cli.py _check_feed turns an unreadable or non-JSON feed or schema into exit 2 with one line, as the contract's x-exit-codes say. A schema file that parses as JSON but is not a valid schema (a JSON list, or a broken $ref) is passed to Draft202012Validator in check_feed.py feed_problems, which can raise jsonschema exceptions that nothing catches. The command would then exit 1 with a traceback, which the contract and the workflow read as 'the feed does not match, nothing published', not 'nothing was checked'. The workflow still fails safe, so this is not a blocker, and the schema is the project'… (cut) File: engine/src/feed_engine/check_feed.py:20.
- architecture, note, nit: **Plan says the keepalive push triggers ci, but a push made with GITHUB_TOKEN does not start other workflows** plan.md (Engineering decisions, Keepalive) says the heartbeat push 'triggers ci, which is intended'. Pushes made with the automatic GITHUB_TOKEN do not trigger workflow runs, so the heartbeat commit will not run ci. This is harmless because the commit only touches .github/heartbeat, and the code is correct for FR-05. The plan sentence is simply wrong and could mislead a later reader. File: no file.
- architecture, note, nit: **Workflow tests assert YAML structure through a 220-line custom simulator** engine/tests/refresh_workflow.py replays GitHub's job and step rules and accepts only a small if-grammar, and test_slice004_scenarios.py (328 lines) asserts many literal step names and ids. This is a deliberate plan decision that follows ADR-0004 (no GitHub, no network), and the simulator raises on anything it does not understand instead of guessing. The cost is that harmless refactors of refresh.yml, such as renaming a step id or adding an if form, will break tests. Keep the simulator's grammar documented and small so it does not grow into a second implementation of GitHub Actions. File: no file.
- product, note, important: **The page build and publish steps of a refresh are never run, only read** AC-01, AC-03 and R2/R3 say a new feed AND page are published. The evidence runs the guard, the engine refresh, check-feed and the git save/load for real, and NEIGHBOUR-1 builds the page separately. The workflow's own build-page step (npm ci, npm run build, cp -R web/dist/. site/) and the layout it publishes (page at the site root, feed at site/data/feed.json, which the page fetches as data/feed.json) are only checked by tests and evidence that read the YAML step order. The verifier states that the actual publish could not run (GitHub not reachable). I found no mismatch on reading (vite base i… (cut) Cites: AC-01. File: .github/workflows/refresh.yml:68.
- product, note, nit: **A queued by-hand refresh can be replaced by a not-due scheduled run** The single workflow-level concurrency group also holds the guard-only runs. GitHub keeps one pending run per group, so a hand-started run waiting behind a running refresh could be replaced by a scheduled run that lands in the 00:00 to 06:00 Eastern gap, which then ends as not due. The plan notes the one-pending limit but not this case. It needs a refresh running past 30 minutes plus a hand start in the gap, so it is narrow and FR-08 still holds. Cites: FR-02. File: .github/workflows/refresh.yml:12.
- product, note, nit: **Plan says the keepalive push triggers ci, which GitHub does not do** plan.md says the heartbeat push 'triggers ci, which is intended'. Pushes made with the workflow's automatic token &lt;redacted> not start other workflow runs, so no ci run will follow a keepalive commit. Harmless for FR-05, but the plan's statement is wrong. Cites: FR-05. File: .github/scripts/refresh-git.sh:92.
- security, note, important, security, low impact: **Workflow supply-chain and expression-injection hardening** In .github/workflows/refresh.yml every action is pinned to a mutable major tag (actions/checkout@​v4, astral-sh/setup-uv@​v5, actions/setup-python@​v5, actions/setup-node@​v4, actions/upload-pages-artifact@​v3, actions/deploy-pages@​v4). The refresh job holds contents: write, pages: write and id-token: &lt;redacted> and the third-party setup-uv runs in it before the step that receives ANTHROPIC_API_KEY, so a retagged release of that action could read the persisted checkout token &lt;redacted> alter the environment of later steps. Also, the keepalive step interpolates ${{ github.event.repository.default_b… (cut) File: .github/workflows/refresh.yml:99.
- security, note, important, security, low impact: **Working memory is saved after the site is deployed, so a failed save leaves the two out of step** In refresh.yml the save-memory step runs after deploy. If the push to the data branch fails (a network error or a rejected push), the new feed is already live but the working memory is not saved, and the next run starts from older memory. Today this only repeats work, but once SLICE-006 scores each item once under cost caps (ADR-0007), a lost save would score the same items again and spend again. The spec orders the steps this way and FR-07 only covers build failures, so this is not a blocker. Consider retrying the push, or raising the point in the SLICE-006 plan. File: .github/workflows/refresh.yml:82.

Security scan: nothing flagged.

## Build

Revision 0 was the last build. Tests seen failing before their code was written: 13.

Overrides the builder recorded, each with its reason:

- None.

## Commits

- Approved by review: `4b966056f03d7299eddcb56078de3787b09e0741`
- Brought up to date with the main branch (at `befb9b8a645828957c2f1ef333bc4b940dcfb35e`) and tested again: `34c1331c4ffa660cb27466413434181f50ede704`
- This record was added on top of: `34c1331c4ffa660cb27466413434181f50ede704`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
