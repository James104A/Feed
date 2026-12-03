# Change record: LOCAL-022

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-022
- Title: The refresh is safe to run in public
- Slice: SLICE-030
- Spec: specs/slices/SLICE-030-the-refresh-is-safe-to-run-in-public.md
- Risk tier: High
- App type: library

## Why

> # Intent: The refresh is safe to run in public
>
> - **Ticket:** LOCAL-022 (local)
> - **Slice:** SLICE-030 at specs/slices/SLICE-030-the-refresh-is-safe-to-run-in-public.md
> - **Mode:** Headless
> - **Status:** Ready for contracts
>
> ## Why
>
> - **Problem:** LOCAL-004's security review found three weaknesses in the refresh before the project goes public with its scoring key: the workflows run outside actions by movable release tags (including one in the job that holds the key and can write to the project), two shell commands have workflow values written straight into them, the refresh publishes the site before it saves its working memory, so a failed save leaves a published feed whose items would be scored again, and paid for again, on the next run; and the refresh does not yet hand the reader's stored Reddit sign-in keys to the engine (ticket item 5, from LOCAL-012's plan).
> - **Who it is for:** Reader
> - **Success looks like:** Every workflow names its outside actions by exact commit (INV-01), no shell command holds a workflow value (INV-02), and the site is never published before the working memory is saved (INV-03), the Reddit keys reach only the feed-building step and their absence never fails a refresh (INV-05, FR-09), each proved by an offline workflow check, with every other SLICE-004 check still passing (INV-04).
>
> ## Goal ancestry
>
> - **Goal:** Take the project public with its secrets safe (the owner's standing direction to fix review findings that matter before the repo goes public).
> - **Epic:** A live feed on my phone (EPIC-001), through SLICE-004, whose workflows this slice hardens.
> - **Ticket:** LOCAL-022: Harden the refresh workflow before go-live: pinned actions, safe shell inputs, save memory before deploy
> - **Slice:** SLICE-030: Every workflow runs only outside actions fixed to an exact commit, no workflow value is pasted into a shell command, a published feed never has unsaved working memory, and the feed-building step alone receives the reader's stored Reddit sign-in keys.
>
> ## Constraints
>
> - No behaviour change beyond the three fixes: every other SLICE-004 workflow check still holds (INV-04).
> - Least-privilege workflows and no secrets on changes, as docs/adr/0005-github-actions-schedule-and-github-pages.md decides; the checks workflow still names no stored key, and stored keys reach only the feed-building step (INV-05).
> - Tests never use the network (docs/adr/0004-tests-use-fixtures-never-the-network.md), so the commit identifiers are checked against the list in the spec, not looked up.
>
> ## Risk
>
> - **Tier:** High
> - **Reason:** It changes which outside code runs in the job that holds the scoring key and can write to the project and publish the site, and it guards the scoring cost caps, so a mistake would expose the key, the repository or money.
>
> ## Deferred work
>
> - Automatic proposals to move fixed actions to newer releases (SLICE-031)

## Effects on shipped behaviour

Shipped rules read at commit `5770bc5a262073e1e3396b0cd70eb36062ee9afa`.

- SLICE-004/FR-01: kept, proven again by AC-02. Note: "The schedule and the guard's decision are unchanged; only how the guard reads the event changes."
- SLICE-004/FR-02: kept, proven again by AC-02. Note: "A hand-started refresh is still let through at any time."
- SLICE-004/FR-03: kept, proven again by AC-03. Note: "The feed and the page are still built and published."
- SLICE-004/FR-04: kept, proven again by AC-03. Note: "Memory is still saved separately; it is now saved before publishing."
- SLICE-004/FR-05: kept, proven again by AC-02. Note: "The keepalive still pushes to the default branch after 45 quiet days."
- SLICE-004/FR-06: kept, proven again by AC-01. Note: "The checks workflow still runs on every change."
- SLICE-004/FR-07: kept, proven again by AC-09. Note: "A failed build still leaves the last feed and fails the run."
- SLICE-004/FR-08: kept, proven again by AC-08. Note: "The single refresh queue is unchanged."
- SLICE-004/INV-01: kept, proven again by AC-02. Note: "Scheduled refreshes are still held back overnight."
- SLICE-004/INV-02: kept, proven again by AC-08. Note: "The single refresh queue is unchanged."
- SLICE-004/INV-03: kept, proven again by AC-03. Note: "Memory still goes to the separate data history, never the main one."
- SLICE-004/INV-04: kept, proven again by AC-10. Note: "The checks workflow still names no stored key; the Reddit keys go to the refresh job only."
- SLICE-004/R1: kept, proven again by AC-02. Note: "Overnight scheduled starts still run nothing."
- SLICE-004/R2: kept, proven again by AC-03. Note: "A daytime scheduled refresh still publishes and saves memory."
- SLICE-004/R3: kept, proven again by AC-03. Note: "A hand-started refresh still publishes and saves memory."
- SLICE-004/R4: kept, proven again by AC-09. Note: "A failed scheduled build still keeps the last feed."
- SLICE-004/R5: kept, proven again by AC-09. Note: "A failed hand-started build still keeps the last feed."

## Plan

Tasks, in the plan's order:

- T01 [test] The workflow check catches an outside action that is not fixed to a commit: on a copy of the real 'refresh.yml' text in which every 'astral-sh/setup-uv@...' reference (with any trailing tag comment) is replaced by 'astral-sh/setup-uv@​v5', 'check_workflow("refresh.yml", text)' returns a list contain… (cut) (done)
- T02 [test] The workflow check catches a workflow value inside a shell command: on a copy of the real 'refresh.yml' text in which the keepalive step's current one-line 'run' value (read from the parsed file, so the test works before and after T07) is replaced by 'bash .github/scripts/refresh-git.sh keepalive "… (cut) (done)
- T03 [impl] Add to the existing helper 'check_workflow(file_name: str, text: str) -> list[str]' and 'workflow_files() -> list[Path]' (every '.yml' and '.yaml' file in '.github/workflows/', sorted). 'check_workflow' parses the text with 'yaml.safe_load'; for each step of each job, named by the existing 'step_ke… (cut) (done)
- T04 [test] Every outside action in the published workflows is fixed to the commit listed for its tag: a 'PINNED' table in the test holds the seven entries listed under Assumptions in the spec ('actions/checkout' v4 '&lt;redacted>', 'astral-sh/setup-uv' v5 '&lt;redacted>', 'actions/setup-python' v5 '&lt;redacted>', 'ac… (cut) (done)
- T05 [impl] Replace every 'uses: &lt;action>@&lt;tag>' in both workflow files with 'uses: &lt;action>@&lt;sha> # &lt;tag>' from the table, changing nothing else — '.github/workflows/refresh.yml', '.github/workflows/ci.yml' (FR-01, AC-01) (done)
- T06 [test] Workflow values reach shell commands only through named step settings: for every file from 'workflow_files()', 'check_workflow' reports no shell-value message; the guard step 'due' has 'env: {EVENT_NAME: "${{ github.event_name }}"}' and its run reads '--event "$EVENT_NAME"'; the keepalive step has… (cut) (done)
- T07 [impl] Give the guard step 'due' the setting 'EVENT_NAME' and the keepalive step the setting 'DEFAULT_BRANCH', and read each in its command inside double quotes; the keepalive checkout's 'with: ref:' keeps its value — '.github/workflows/refresh.yml' (FR-02, AC-02) (done)
- T08 [test] Only the feed-building step receives the Reddit sign-in keys: in 'refresh.yml' the 'build-feed' step's 'env' maps 'REDDIT_CLIENT_ID' to '${{ secrets.REDDIT_CLIENT_ID }}' and 'REDDIT_CLIENT_SECRET' to '${{ secrets.REDDIT_CLIENT_SECRET }}' next to 'ANTHROPIC_API_KEY'; across every file from 'workflow… (cut) (done)
- T09 [test] A refresh with no Reddit keys stored still builds the feed: the 'build-feed' step's 'env' carries both Reddit keys (so the test is red until T10), and no 'if' of any step or job in 'refresh.yml' mentions 'REDDIT' or 'secrets'; then with 'monkeypatch.setenv' setting both keys to empty text, 'main(["… (cut) (done)
- T10 [impl] Add 'REDDIT_CLIENT_ID: ${{ secrets.REDDIT_CLIENT_ID }}' and 'REDDIT_CLIENT_SECRET: &lt;redacted> secrets.REDDIT_CLIENT_SECRET }}' to the 'build-feed' step's 'env', under 'ANTHROPIC_API_KEY', and nowhere else — '.github/workflows/refresh.yml' (FR-08, FR-09, AC-10, AC-11) (done)
- T11 [test] One table-driven test runs all 64 cases of 'decision_matrix.cases' (R1: 16, R2: 8, R3: 4, R4: 4, R5: 16, R6: 8, R7: 8), copied into the test as rows of case ID, the six conditions, the expected outcome and the side effects. Refresh rows (R1 to R4) replay the real 'refresh.yml' with 'simulate(..., e… (cut) (done)
- T12 [test] A daytime refresh saves its memory before it publishes: at 09:00 EST on a Tuesday 'due_decision' says due; the simulated run succeeds with 'build-feed', 'build-page', 'save-memory', 'upload' and 'deploy' all succeeding, and in the job's step order 'build-page' < 'save-memory' < 'upload' < 'deploy';… (cut) (done)
- T13 [test] A failed save publishes nothing: in a 'make_sandbox' checkout with no 'state/items.json', 'run_script("save-state")' exits non-zero (the real step fails); a simulated 09:30 run with 'failing_steps=["save-memory"]' skips 'upload' and 'deploy', concludes 'failure', and the earlier 09:00 run is the on… (cut) (done)
- T14 [test] A failed publish keeps the saved memory: simulated 09:30 runs with 'failing_steps=["deploy"]' and, separately, '["upload"]' each have 'save-memory' succeeded, 'deploy' not succeeded, and conclusion 'failure'; no step after 'save-memory' in the job runs with 'always()' or 'failure()' or touches the… (cut) (done)
- T15 [test] A failed build saves nothing and publishes nothing: simulated 09:30 runs with 'failing_steps=["build-feed"]' and, separately, '["build-page"]' skip 'save-memory', 'upload' and 'deploy' and conclude 'failure', and 'save-memory' comes after both build steps. This guards kept behaviour (SLICE-004/FR-0… (cut) (done)
- T16 [impl] Move the 'save-memory' step (unchanged) from after 'deploy' to between 'build-page' and 'upload' in the refresh job; nothing else changes — '.github/workflows/refresh.yml' (FR-03, FR-04, FR-05, AC-03, AC-04, AC-05) (done)
- T17 [test] Every other SLICE-004 workflow check still holds: the test functions defined in 'test_slice004_check_feed.py', 'test_slice004_cron.py', 'test_slice004_decision_matrix.py', 'test_slice004_due.py', 'test_slice004_keepalive.py', 'test_slice004_scenarios.py' and 'test_slice004_state_branch.py' (read wi… (cut) (done)
- R1-T01 [test] Reproduce the blocker: an action used more than once in a file, with one copy missing its tag comment, is reported by check_workflow, including the real refresh.yml with the keepalive checkout's tag comment removed (FR-06, INV-01) — 'engine/tests/test_slice030_workflow_rules.py' (done)
- R1-T02 [impl] Check each step's own uses line for its tag comment in check_workflow, and expose uses_lines(text) in the helper module (FR-06, INV-01) — 'engine/tests/refresh_workflow.py' (done)
- R1-T03 [test] test_ac01 checks each step's own uses line for its tag comment, using uses_lines (AC-01, FR-01, INV-01) — 'engine/tests/test_slice030_scenarios.py' (done)
- R1-T04 [refactor] Move SHELL_VALUE, UV_REFERENCE and keepalive_run into refresh_workflow.py and import them from there (FR-06, FR-07) — 'engine/tests/refresh_workflow.py', 'engine/tests/test_slice030_workflow_rules.py', 'engine/tests/test_slice030_decision_matrix.py' (done)
- R1-T05 [test] The refresh job's checkout sets persist-credentials false, only the save-memory step is given the job token, and refresh-git.sh sends that token &lt;redacted> its push (INV-02, ADR-0005) — 'engine/tests/test_slice030_credentials.py' (done)
- R1-T06 [impl] Set persist-credentials false on the refresh checkout, pass the job token &lt;redacted> save-memory, and let refresh-git.sh push with it (INV-02, ADR-0005) — '.github/workflows/refresh.yml', '.github/scripts/refresh-git.sh' (done)
- R2-T01 [refactor] Remove the credential change that no spec requirement asks for (it moves to LOCAL-024): delete the credentials tests (INV-02, FR-02) — 'engine/tests/test_slice030_credentials.py' (done)
- R2-T02 [refactor] Remove the credential change from the workflows and the script: no persist-credentials on the refresh checkout, no GIT_PUSH_TOKEN on save-memory, no push_to_origin or token &lt;redacted> in refresh-git.sh, back to the plain git push (FR-02, INV-02) — '.github/workflows/refresh.yml', '.github/scripts/r… (cut) (done)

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

Review loop 0, at commit `fa51b9011a95417a1cce28d4c8f843eb3e9ed4fe`, recorded 2026-12-02T01:58:57+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `92e01ba0e41e9892e14be68d89fdf6f72fabda4e4725b331e0dc1088d5d222d7`); evidence/previous-1/pins-ls-remote.log (SHA-256 `95191da95c416e453c74b988fb95a56c2d7c71f2496902c91bd796b0311a6e81`).
- AC-02 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `92e01ba0e41e9892e14be68d89fdf6f72fabda4e4725b331e0dc1088d5d222d7`).
- AC-03 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `92e01ba0e41e9892e14be68d89fdf6f72fabda4e4725b331e0dc1088d5d222d7`).
- AC-04 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `92e01ba0e41e9892e14be68d89fdf6f72fabda4e4725b331e0dc1088d5d222d7`).
- AC-05 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `92e01ba0e41e9892e14be68d89fdf6f72fabda4e4725b331e0dc1088d5d222d7`).
- AC-06 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `92e01ba0e41e9892e14be68d89fdf6f72fabda4e4725b331e0dc1088d5d222d7`).
- AC-07 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `92e01ba0e41e9892e14be68d89fdf6f72fabda4e4725b331e0dc1088d5d222d7`).
- AC-08 (scenario): pass. Evidence: evidence/previous-1/ac08-slice004-checks.log (SHA-256 `eda09380f4dd861020b7ecc9bc68d50ea7c726963014dc2a546c8e2f7a37acad`); evidence/previous-1/ac08-slice004-diff.log (SHA-256 `ab36dd22e5dd1069a3cdd4c2801924312f364ba641b74b17e7d67cae20f901f9`).
- AC-09 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `92e01ba0e41e9892e14be68d89fdf6f72fabda4e4725b331e0dc1088d5d222d7`).
- AC-10 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `92e01ba0e41e9892e14be68d89fdf6f72fabda4e4725b331e0dc1088d5d222d7`).
- AC-11 (scenario): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `92e01ba0e41e9892e14be68d89fdf6f72fabda4e4725b331e0dc1088d5d222d7`).
- R1 (matrix rule): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `92e01ba0e41e9892e14be68d89fdf6f72fabda4e4725b331e0dc1088d5d222d7`).
- R2 (matrix rule): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `92e01ba0e41e9892e14be68d89fdf6f72fabda4e4725b331e0dc1088d5d222d7`).
- R3 (matrix rule): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `92e01ba0e41e9892e14be68d89fdf6f72fabda4e4725b331e0dc1088d5d222d7`).
- R4 (matrix rule): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `92e01ba0e41e9892e14be68d89fdf6f72fabda4e4725b331e0dc1088d5d222d7`).
- R5 (matrix rule): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `92e01ba0e41e9892e14be68d89fdf6f72fabda4e4725b331e0dc1088d5d222d7`).
- R6 (matrix rule): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `92e01ba0e41e9892e14be68d89fdf6f72fabda4e4725b331e0dc1088d5d222d7`).
- R7 (matrix rule): pass. Evidence: evidence/previous-1/consumer-run.log (SHA-256 `92e01ba0e41e9892e14be68d89fdf6f72fabda4e4725b331e0dc1088d5d222d7`).

Other evidence files from this run:

- evidence/previous-1/ac08-history.log (SHA-256 `ff87987361c03648f3b7ec9dcb4e9313e8ab4268eaa375d7928fcc15b9ea69e5`)
- evidence/previous-1/ac08.py (SHA-256 `bd056d42442a7c19ecee4d34ca5b30a731cae02bdf5e760039d4f73b304026c7`)
- evidence/previous-1/ac08b.py (SHA-256 `e13246d31ba01c097b0a2ebbde62053751e4aeb79c62dc6c44439fd3ac9f1471`)
- evidence/previous-1/ac08c.py (SHA-256 `ef6c53c6d95caa09cdb7d9c42b571cd314f454b6436684cdc4e11ddf03d182ea`)
- evidence/previous-1/contract-check.log (SHA-256 `4fa8995915c604a5942587b7ed4808197ace1707d05886bd0978f0a44f9d293e`)
- evidence/previous-1/driver.py (SHA-256 `d2fcb91db74a66e9e2910b927f7e9f2c68a373d480a0ea2c9500528299e1c1a4`)
- evidence/previous-1/pins.py (SHA-256 `d9fb25aef50da88019230f59280a9317eb80594e727070972b7ba326395f8803`)
- evidence/previous-1/test-suite.log (SHA-256 `937bfe3fe4cfde24682a422cc83d24f2a1a75d182fae10a51c158972f0cf13d3`)

### Run 2 of 3: PASS

Review loop 1, at commit `784d3c5e577566e1421e4da087627b120d4e881f`, recorded 2026-12-02T17:03:37+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-2/sha-confirm.log (SHA-256 `98617ac81063b696b64f9dd2c1ec77499768157ba8e9fdf2d0cd123d1d66f3ed`); evidence/previous-2/workflow-checks.log (SHA-256 `295a7eef3f23eff282560e1b8d7df0f9df60f7a5bcaaffe33f4804b9c1b21cf5`).
- AC-02 (scenario): pass. Evidence: evidence/previous-2/engine-run.log (SHA-256 `6da22592bfccfb64a13fa966b2e134457b4d3afefa9d9adbbd305a181ff6a29b`); evidence/previous-2/git-script-run.log (SHA-256 `86aa08a8814d278b8549137e82f8d8a34e919c70c430840fc00084e0e3e48359`); evidence/previous-2/workflow-checks.log (SHA-256 `295a7eef3f23eff282560e1b8d7df0f9df60f7a5bcaaffe33f4804b9c1b21cf5`).
- AC-03 (scenario): pass. Evidence: evidence/previous-2/git-script-run.log (SHA-256 `86aa08a8814d278b8549137e82f8d8a34e919c70c430840fc00084e0e3e48359`); evidence/previous-2/workflow-checks.log (SHA-256 `295a7eef3f23eff282560e1b8d7df0f9df60f7a5bcaaffe33f4804b9c1b21cf5`).
- AC-04 (scenario): pass. Evidence: evidence/previous-2/git-script-run.log (SHA-256 `86aa08a8814d278b8549137e82f8d8a34e919c70c430840fc00084e0e3e48359`); evidence/previous-2/workflow-checks.log (SHA-256 `295a7eef3f23eff282560e1b8d7df0f9df60f7a5bcaaffe33f4804b9c1b21cf5`).
- AC-05 (scenario): pass. Evidence: evidence/previous-2/workflow-checks.log (SHA-256 `295a7eef3f23eff282560e1b8d7df0f9df60f7a5bcaaffe33f4804b9c1b21cf5`).
- AC-06 (scenario): pass. Evidence: evidence/previous-2/workflow-checks.log (SHA-256 `295a7eef3f23eff282560e1b8d7df0f9df60f7a5bcaaffe33f4804b9c1b21cf5`).
- AC-07 (scenario): pass. Evidence: evidence/previous-2/workflow-checks.log (SHA-256 `295a7eef3f23eff282560e1b8d7df0f9df60f7a5bcaaffe33f4804b9c1b21cf5`).
- AC-08 (scenario): pass. Evidence: evidence/previous-2/slice004-history.log (SHA-256 `251c18478d29170fa8959046f01fa305dce75d0f4ed0f037b94628bdfe9ebae3`).
- AC-09 (scenario): pass. Evidence: evidence/previous-2/workflow-checks.log (SHA-256 `295a7eef3f23eff282560e1b8d7df0f9df60f7a5bcaaffe33f4804b9c1b21cf5`).
- AC-10 (scenario): pass. Evidence: evidence/previous-2/workflow-checks.log (SHA-256 `295a7eef3f23eff282560e1b8d7df0f9df60f7a5bcaaffe33f4804b9c1b21cf5`).
- AC-11 (scenario): pass. Evidence: evidence/previous-2/engine-run.log (SHA-256 `6da22592bfccfb64a13fa966b2e134457b4d3afefa9d9adbbd305a181ff6a29b`).
- R1 (matrix rule): pass. Evidence: evidence/previous-2/workflow-checks.log (SHA-256 `295a7eef3f23eff282560e1b8d7df0f9df60f7a5bcaaffe33f4804b9c1b21cf5`).
- R2 (matrix rule): pass. Evidence: evidence/previous-2/workflow-checks.log (SHA-256 `295a7eef3f23eff282560e1b8d7df0f9df60f7a5bcaaffe33f4804b9c1b21cf5`).
- R3 (matrix rule): pass. Evidence: evidence/previous-2/workflow-checks.log (SHA-256 `295a7eef3f23eff282560e1b8d7df0f9df60f7a5bcaaffe33f4804b9c1b21cf5`).
- R4 (matrix rule): pass. Evidence: evidence/previous-2/git-script-run.log (SHA-256 `86aa08a8814d278b8549137e82f8d8a34e919c70c430840fc00084e0e3e48359`); evidence/previous-2/workflow-checks.log (SHA-256 `295a7eef3f23eff282560e1b8d7df0f9df60f7a5bcaaffe33f4804b9c1b21cf5`).
- R5 (matrix rule): pass. Evidence: evidence/previous-2/workflow-checks.log (SHA-256 `295a7eef3f23eff282560e1b8d7df0f9df60f7a5bcaaffe33f4804b9c1b21cf5`).
- R6 (matrix rule): pass. Evidence: evidence/previous-2/workflow-checks.log (SHA-256 `295a7eef3f23eff282560e1b8d7df0f9df60f7a5bcaaffe33f4804b9c1b21cf5`).
- R7 (matrix rule): pass. Evidence: evidence/previous-2/workflow-checks.log (SHA-256 `295a7eef3f23eff282560e1b8d7df0f9df60f7a5bcaaffe33f4804b9c1b21cf5`).

Other evidence files from this run:

- evidence/previous-2/contract-check.log (SHA-256 `63feb95daff46a51d83415f54a34d753dfac69b3897e7e3c39b6058da23221d6`)
- evidence/previous-2/driver_checks.py (SHA-256 `1b589942acf19244a4d559acac2ec8724c4114a4a5de3498507e683fcfe5affe`)
- evidence/previous-2/driver_diff.py (SHA-256 `390133a3882ec585aa72ec9ef4da981cac821d1858e3fc2e3caeeea185de3955`)
- evidence/previous-2/driver_diff2.py (SHA-256 `01313eadf797284040cb2548b6c4bb0bae3315dee0dc0cba9dd649566e09098c`)
- evidence/previous-2/driver_engine.py (SHA-256 `9e4885e44f520bac0fee241792aee73c1079f33ec0bebec01b550ca5438b5e47`)
- evidence/previous-2/driver_git.py (SHA-256 `f3f8236bacb57987a89845ae0ad0078eeff6c69163188d5e6a045867af2631f4`)
- evidence/previous-2/driver_sha.py (SHA-256 `eb66c801ed634c9980c005cde3ae35f5ec01fba18e5c56c435707c94709047b6`)
- evidence/previous-2/slice004-diff.log (SHA-256 `77a65f992e4c4cc48195a8a8e9a5c97b41548f827136a2c72f13582e0d1322ac`)
- evidence/previous-2/test-suite.log (SHA-256 `87e0070b19a99e492782f8012ab31864f81923a384710c1c8cc9e60f10cc446e`)

### Run 3 of 3: PASS

Review loop 2, at commit `96c5195e4fe46d07a5bb808ba1f9adf008c252c6`, recorded 2026-12-02T17:12:19+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/rules-run.log (SHA-256 `220db4e23b2f9af3bcdf12ec96fdf1eeb0a740e8362e3fa47ede98108b2acba3`).
- AC-02 (scenario): pass. Evidence: evidence/behaviour-run.log (SHA-256 `47167e4ddd5f7f3bbb992b4be420236178cb35a2480c447669a53dbb5d97e90b`); evidence/rules-run.log (SHA-256 `220db4e23b2f9af3bcdf12ec96fdf1eeb0a740e8362e3fa47ede98108b2acba3`).
- AC-03 (scenario): pass. Evidence: evidence/behaviour-run.log (SHA-256 `47167e4ddd5f7f3bbb992b4be420236178cb35a2480c447669a53dbb5d97e90b`).
- AC-04 (scenario): pass. Evidence: evidence/behaviour-run.log (SHA-256 `47167e4ddd5f7f3bbb992b4be420236178cb35a2480c447669a53dbb5d97e90b`).
- AC-05 (scenario): pass. Evidence: evidence/behaviour-run.log (SHA-256 `47167e4ddd5f7f3bbb992b4be420236178cb35a2480c447669a53dbb5d97e90b`).
- AC-06 (scenario): pass. Evidence: evidence/rules-run.log (SHA-256 `220db4e23b2f9af3bcdf12ec96fdf1eeb0a740e8362e3fa47ede98108b2acba3`).
- AC-07 (scenario): pass. Evidence: evidence/rules-run.log (SHA-256 `220db4e23b2f9af3bcdf12ec96fdf1eeb0a740e8362e3fa47ede98108b2acba3`).
- AC-08 (scenario): pass. Evidence: evidence/nokeys-and-regression-run.log (SHA-256 `631f092683a4de0c0ae1aa2bdac4b6a11e7ba6a11267047bbfeba09eca8e75fa`).
- AC-09 (scenario): pass. Evidence: evidence/behaviour-run.log (SHA-256 `47167e4ddd5f7f3bbb992b4be420236178cb35a2480c447669a53dbb5d97e90b`).
- AC-10 (scenario): pass. Evidence: evidence/rules-run.log (SHA-256 `220db4e23b2f9af3bcdf12ec96fdf1eeb0a740e8362e3fa47ede98108b2acba3`).
- AC-11 (scenario): pass. Evidence: evidence/nokeys-and-regression-run.log (SHA-256 `631f092683a4de0c0ae1aa2bdac4b6a11e7ba6a11267047bbfeba09eca8e75fa`).
- R1 (matrix rule): pass. Evidence: evidence/behaviour-run.log (SHA-256 `47167e4ddd5f7f3bbb992b4be420236178cb35a2480c447669a53dbb5d97e90b`).
- R2 (matrix rule): pass. Evidence: evidence/behaviour-run.log (SHA-256 `47167e4ddd5f7f3bbb992b4be420236178cb35a2480c447669a53dbb5d97e90b`).
- R3 (matrix rule): pass. Evidence: evidence/behaviour-run.log (SHA-256 `47167e4ddd5f7f3bbb992b4be420236178cb35a2480c447669a53dbb5d97e90b`).
- R4 (matrix rule): pass. Evidence: evidence/behaviour-run.log (SHA-256 `47167e4ddd5f7f3bbb992b4be420236178cb35a2480c447669a53dbb5d97e90b`).
- R5 (matrix rule): pass. Evidence: evidence/rules-run.log (SHA-256 `220db4e23b2f9af3bcdf12ec96fdf1eeb0a740e8362e3fa47ede98108b2acba3`).
- R6 (matrix rule): pass. Evidence: evidence/rules-run.log (SHA-256 `220db4e23b2f9af3bcdf12ec96fdf1eeb0a740e8362e3fa47ede98108b2acba3`).
- R7 (matrix rule): pass. Evidence: evidence/rules-run.log (SHA-256 `220db4e23b2f9af3bcdf12ec96fdf1eeb0a740e8362e3fa47ede98108b2acba3`).

Other evidence files from this run:

- evidence/behaviour_driver.py (SHA-256 `88f53421541cf815ef9f2dc9f35a54b9ccdb12dee5b1e323a76fcded6be21091`)
- evidence/contract-check.log (SHA-256 `cdadc6952069744900abc8bee5d2bee02b26c35e0507bb49aef61b8ce4c529c2`)
- evidence/keep44-f2fexm1p/origin.git/HEAD (SHA-256 `28c6b573e938a3e12b82a9971bfdca440a4c04bdfb3b831e8df9fabababc4c5e`)
- evidence/keep44-f2fexm1p/origin.git/config (SHA-256 `dd548269913b6adbdfa7049170ea86850050cb762ea3b9c510a0b2986d2113e3`)
- evidence/keep44-f2fexm1p/origin.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/keep44-f2fexm1p/origin.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/keep44-f2fexm1p/origin.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/keep44-f2fexm1p/origin.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/keep44-f2fexm1p/origin.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/keep44-f2fexm1p/origin.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/keep44-f2fexm1p/origin.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/keep44-f2fexm1p/origin.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/keep44-f2fexm1p/origin.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/keep44-f2fexm1p/origin.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/keep44-f2fexm1p/origin.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/keep44-f2fexm1p/origin.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/keep44-f2fexm1p/origin.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/keep44-f2fexm1p/origin.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/keep44-f2fexm1p/origin.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/keep44-f2fexm1p/origin.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/keep44-f2fexm1p/origin.git/objects/2b/&lt;redacted> (SHA-256 `5496726060c4dd1f83e49d977c47ab89d9aea31bbed4f1c29c2e65805107fe4a`)
- evidence/keep44-f2fexm1p/origin.git/objects/3c/&lt;redacted> (SHA-256 `60f34f6db3989e75c3be07b08ccfd3671adf5ef434042c2dd5f230b379998f0e`)
- evidence/keep44-f2fexm1p/origin.git/objects/89/&lt;redacted> (SHA-256 `390f826014819f6948f928a8f4c46c3b14332e31d9b66d52fb238ace0c605b37`)
- evidence/keep44-f2fexm1p/origin.git/objects/8b/&lt;redacted> (SHA-256 `2528b2b6a060a52486e248eb0d721e038804836393528e6bb26cb4d615722fba`)
- evidence/keep44-f2fexm1p/origin.git/objects/ab/&lt;redacted> (SHA-256 `ce55d40072ca1a2ef1d67add931ac8c6e5e67d8292c5b1bd7d29b97ccda31e62`)
- evidence/keep44-f2fexm1p/origin.git/objects/e9/&lt;redacted> (SHA-256 `f4ca44d937e754bff6738280427f1b7b2401ee78bae4e3f2f9214e47f08f5060`)
- evidence/keep44-f2fexm1p/origin.git/refs/heads/trunk (SHA-256 `4a748e2500f5928cd690839578167332451ff53e172984c72726a11ac940539c`)
- evidence/keep44-f2fexm1p/work/.git/COMMIT_EDITMSG (SHA-256 `4a6689419b00b11700c9b6246bcfa8936c8f5e1e824db3a7e57030e2d1c1a684`)
- evidence/keep44-f2fexm1p/work/.git/HEAD (SHA-256 `28c6b573e938a3e12b82a9971bfdca440a4c04bdfb3b831e8df9fabababc4c5e`)
- evidence/keep44-f2fexm1p/work/.git/config (SHA-256 `0d95f63687e4b4197dbdf65f529c7bf6672be3cd4345e91fdb159d0bffde0017`)
- evidence/keep44-f2fexm1p/work/.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/keep44-f2fexm1p/work/.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/keep44-f2fexm1p/work/.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/keep44-f2fexm1p/work/.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/keep44-f2fexm1p/work/.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/keep44-f2fexm1p/work/.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/keep44-f2fexm1p/work/.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/keep44-f2fexm1p/work/.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/keep44-f2fexm1p/work/.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/keep44-f2fexm1p/work/.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/keep44-f2fexm1p/work/.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/keep44-f2fexm1p/work/.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/keep44-f2fexm1p/work/.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/keep44-f2fexm1p/work/.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/keep44-f2fexm1p/work/.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/keep44-f2fexm1p/work/.git/index (SHA-256 `641db53ba61bb4faadf9de97f5d0576a069ce6ccdb185286698a7684f402fc2c`)
- evidence/keep44-f2fexm1p/work/.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/keep44-f2fexm1p/work/.git/logs/HEAD (SHA-256 `f90d8f8bc7956338bc4e1bd86feef5c6994a7edc10a09358a91e324e2aceabbf`)
- evidence/keep44-f2fexm1p/work/.git/logs/refs/heads/trunk (SHA-256 `f90d8f8bc7956338bc4e1bd86feef5c6994a7edc10a09358a91e324e2aceabbf`)
- evidence/keep44-f2fexm1p/work/.git/logs/refs/remotes/origin/trunk (SHA-256 `61c85a03ffc131eb6ab116402647350271b6c8ec552f9b22cfbfbe9f7167291c`)
- evidence/keep44-f2fexm1p/work/.git/objects/2b/&lt;redacted> (SHA-256 `5496726060c4dd1f83e49d977c47ab89d9aea31bbed4f1c29c2e65805107fe4a`)
- evidence/keep44-f2fexm1p/work/.git/objects/3c/&lt;redacted> (SHA-256 `60f34f6db3989e75c3be07b08ccfd3671adf5ef434042c2dd5f230b379998f0e`)
- evidence/keep44-f2fexm1p/work/.git/objects/89/&lt;redacted> (SHA-256 `390f826014819f6948f928a8f4c46c3b14332e31d9b66d52fb238ace0c605b37`)
- evidence/keep44-f2fexm1p/work/.git/objects/8b/&lt;redacted> (SHA-256 `2528b2b6a060a52486e248eb0d721e038804836393528e6bb26cb4d615722fba`)
- evidence/keep44-f2fexm1p/work/.git/objects/ab/&lt;redacted> (SHA-256 `ce55d40072ca1a2ef1d67add931ac8c6e5e67d8292c5b1bd7d29b97ccda31e62`)
- evidence/keep44-f2fexm1p/work/.git/objects/e9/&lt;redacted> (SHA-256 `f4ca44d937e754bff6738280427f1b7b2401ee78bae4e3f2f9214e47f08f5060`)
- evidence/keep44-f2fexm1p/work/.git/refs/heads/trunk (SHA-256 `4a748e2500f5928cd690839578167332451ff53e172984c72726a11ac940539c`)
- evidence/keep44-f2fexm1p/work/.git/refs/remotes/origin/trunk (SHA-256 `4a748e2500f5928cd690839578167332451ff53e172984c72726a11ac940539c`)
- evidence/keep44-f2fexm1p/work/.github/scripts/refresh-git.sh (SHA-256 `040fadeb1ef0595fb427dd66263da5c02018b4a35c5b7499bc408aa2f32f14d0`)
- evidence/keep44-f2fexm1p/work/README (SHA-256 `18c4f85a180cf29ddc1f8e3a3143ff54d643d1c306dbe610f4f70482632071d4`)
- evidence/keep44-l8zia9to/origin.git/HEAD (SHA-256 `28c6b573e938a3e12b82a9971bfdca440a4c04bdfb3b831e8df9fabababc4c5e`)
- evidence/keep44-l8zia9to/origin.git/config (SHA-256 `dd548269913b6adbdfa7049170ea86850050cb762ea3b9c510a0b2986d2113e3`)
- evidence/keep44-l8zia9to/origin.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/keep44-l8zia9to/origin.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/keep44-l8zia9to/origin.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/keep44-l8zia9to/origin.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/keep44-l8zia9to/origin.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/keep44-l8zia9to/origin.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/keep44-l8zia9to/origin.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/keep44-l8zia9to/origin.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/keep44-l8zia9to/origin.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/keep44-l8zia9to/origin.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/keep44-l8zia9to/origin.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/keep44-l8zia9to/origin.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/keep44-l8zia9to/origin.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/keep44-l8zia9to/origin.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/keep44-l8zia9to/origin.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/keep44-l8zia9to/origin.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/keep44-l8zia9to/origin.git/objects/2b/&lt;redacted> (SHA-256 `5496726060c4dd1f83e49d977c47ab89d9aea31bbed4f1c29c2e65805107fe4a`)
- evidence/keep44-l8zia9to/origin.git/objects/3c/&lt;redacted> (SHA-256 `60f34f6db3989e75c3be07b08ccfd3671adf5ef434042c2dd5f230b379998f0e`)
- evidence/keep44-l8zia9to/origin.git/objects/89/&lt;redacted> (SHA-256 `390f826014819f6948f928a8f4c46c3b14332e31d9b66d52fb238ace0c605b37`)
- evidence/keep44-l8zia9to/origin.git/objects/8b/&lt;redacted> (SHA-256 `2528b2b6a060a52486e248eb0d721e038804836393528e6bb26cb4d615722fba`)
- evidence/keep44-l8zia9to/origin.git/objects/ab/&lt;redacted> (SHA-256 `ce55d40072ca1a2ef1d67add931ac8c6e5e67d8292c5b1bd7d29b97ccda31e62`)
- evidence/keep44-l8zia9to/origin.git/objects/e9/&lt;redacted> (SHA-256 `f4ca44d937e754bff6738280427f1b7b2401ee78bae4e3f2f9214e47f08f5060`)
- evidence/keep44-l8zia9to/origin.git/refs/heads/trunk (SHA-256 `4a748e2500f5928cd690839578167332451ff53e172984c72726a11ac940539c`)
- evidence/keep44-l8zia9to/work/.git/COMMIT_EDITMSG (SHA-256 `4a6689419b00b11700c9b6246bcfa8936c8f5e1e824db3a7e57030e2d1c1a684`)
- evidence/keep44-l8zia9to/work/.git/HEAD (SHA-256 `28c6b573e938a3e12b82a9971bfdca440a4c04bdfb3b831e8df9fabababc4c5e`)
- evidence/keep44-l8zia9to/work/.git/config (SHA-256 `4de42b75fb7ce69c9012801f7a11aab4b6d18ceec223d75a77bd9d66e9131a60`)
- evidence/keep44-l8zia9to/work/.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/keep44-l8zia9to/work/.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/keep44-l8zia9to/work/.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/keep44-l8zia9to/work/.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/keep44-l8zia9to/work/.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/keep44-l8zia9to/work/.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/keep44-l8zia9to/work/.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/keep44-l8zia9to/work/.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/keep44-l8zia9to/work/.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/keep44-l8zia9to/work/.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/keep44-l8zia9to/work/.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/keep44-l8zia9to/work/.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/keep44-l8zia9to/work/.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/keep44-l8zia9to/work/.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/keep44-l8zia9to/work/.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/keep44-l8zia9to/work/.git/index (SHA-256 `b99b7fb9b6bd3ec79d9585861b3141aaa3f8cc70928567a42810f83688d7123c`)
- evidence/keep44-l8zia9to/work/.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/keep44-l8zia9to/work/.git/logs/HEAD (SHA-256 `f90d8f8bc7956338bc4e1bd86feef5c6994a7edc10a09358a91e324e2aceabbf`)
- evidence/keep44-l8zia9to/work/.git/logs/refs/heads/trunk (SHA-256 `f90d8f8bc7956338bc4e1bd86feef5c6994a7edc10a09358a91e324e2aceabbf`)
- evidence/keep44-l8zia9to/work/.git/logs/refs/remotes/origin/trunk (SHA-256 `6975185b2a24cc56032768a7d9bb58f034cf6ed500d77cf685124179a84af098`)
- evidence/keep44-l8zia9to/work/.git/objects/2b/&lt;redacted> (SHA-256 `5496726060c4dd1f83e49d977c47ab89d9aea31bbed4f1c29c2e65805107fe4a`)
- evidence/keep44-l8zia9to/work/.git/objects/3c/&lt;redacted> (SHA-256 `60f34f6db3989e75c3be07b08ccfd3671adf5ef434042c2dd5f230b379998f0e`)
- evidence/keep44-l8zia9to/work/.git/objects/89/&lt;redacted> (SHA-256 `390f826014819f6948f928a8f4c46c3b14332e31d9b66d52fb238ace0c605b37`)
- evidence/keep44-l8zia9to/work/.git/objects/8b/&lt;redacted> (SHA-256 `2528b2b6a060a52486e248eb0d721e038804836393528e6bb26cb4d615722fba`)
- evidence/keep44-l8zia9to/work/.git/objects/ab/&lt;redacted> (SHA-256 `ce55d40072ca1a2ef1d67add931ac8c6e5e67d8292c5b1bd7d29b97ccda31e62`)
- evidence/keep44-l8zia9to/work/.git/objects/e9/&lt;redacted> (SHA-256 `f4ca44d937e754bff6738280427f1b7b2401ee78bae4e3f2f9214e47f08f5060`)
- evidence/keep44-l8zia9to/work/.git/refs/heads/trunk (SHA-256 `4a748e2500f5928cd690839578167332451ff53e172984c72726a11ac940539c`)
- evidence/keep44-l8zia9to/work/.git/refs/remotes/origin/trunk (SHA-256 `4a748e2500f5928cd690839578167332451ff53e172984c72726a11ac940539c`)
- evidence/keep44-l8zia9to/work/.github/scripts/refresh-git.sh (SHA-256 `040fadeb1ef0595fb427dd66263da5c02018b4a35c5b7499bc408aa2f32f14d0`)
- evidence/keep44-l8zia9to/work/README (SHA-256 `18c4f85a180cf29ddc1f8e3a3143ff54d643d1c306dbe610f4f70482632071d4`)
- evidence/keep46-3l63p1ps/origin.git/HEAD (SHA-256 `28c6b573e938a3e12b82a9971bfdca440a4c04bdfb3b831e8df9fabababc4c5e`)
- evidence/keep46-3l63p1ps/origin.git/config (SHA-256 `dd548269913b6adbdfa7049170ea86850050cb762ea3b9c510a0b2986d2113e3`)
- evidence/keep46-3l63p1ps/origin.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/keep46-3l63p1ps/origin.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/keep46-3l63p1ps/origin.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/keep46-3l63p1ps/origin.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/keep46-3l63p1ps/origin.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/keep46-3l63p1ps/origin.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/keep46-3l63p1ps/origin.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/keep46-3l63p1ps/origin.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/keep46-3l63p1ps/origin.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/keep46-3l63p1ps/origin.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/keep46-3l63p1ps/origin.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/keep46-3l63p1ps/origin.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/keep46-3l63p1ps/origin.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/keep46-3l63p1ps/origin.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/keep46-3l63p1ps/origin.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/keep46-3l63p1ps/origin.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/keep46-3l63p1ps/origin.git/objects/2b/&lt;redacted> (SHA-256 `5496726060c4dd1f83e49d977c47ab89d9aea31bbed4f1c29c2e65805107fe4a`)
- evidence/keep46-3l63p1ps/origin.git/objects/3c/&lt;redacted> (SHA-256 `60f34f6db3989e75c3be07b08ccfd3671adf5ef434042c2dd5f230b379998f0e`)
- evidence/keep46-3l63p1ps/origin.git/objects/4a/&lt;redacted> (SHA-256 `7b3d8af58a56cc80f019bfa5ab50fbf6a827e67536307e2a0921be7e6bd3ea79`)
- evidence/keep46-3l63p1ps/origin.git/objects/66/&lt;redacted> (SHA-256 `d53b63198ca4a8c0c95cfa78f6f538a2982d937bef3619f16ff879a25bd4738a`)
- evidence/keep46-3l63p1ps/origin.git/objects/72/&lt;redacted> (SHA-256 `5eed2293ff329b002f9eae6ee3a730afa7ffee2da7bd9a546e62bf202455406b`)
- evidence/keep46-3l63p1ps/origin.git/objects/79/&lt;redacted> (SHA-256 `5956827464b43984b20a4330038260c7c1a8e17c3245de3372e87d3b33370314`)
- evidence/keep46-3l63p1ps/origin.git/objects/89/&lt;redacted> (SHA-256 `7b2c6374f2e9d7b5fc10353aa7d51968423923403baee39ef949f92471dc029b`)
- evidence/keep46-3l63p1ps/origin.git/objects/89/&lt;redacted> (SHA-256 `390f826014819f6948f928a8f4c46c3b14332e31d9b66d52fb238ace0c605b37`)
- evidence/keep46-3l63p1ps/origin.git/objects/8b/&lt;redacted> (SHA-256 `2528b2b6a060a52486e248eb0d721e038804836393528e6bb26cb4d615722fba`)
- evidence/keep46-3l63p1ps/origin.git/objects/e9/&lt;redacted> (SHA-256 `f4ca44d937e754bff6738280427f1b7b2401ee78bae4e3f2f9214e47f08f5060`)
- evidence/keep46-3l63p1ps/origin.git/refs/heads/trunk (SHA-256 `16a193108e2c097b02c39ef29600d708794dff0be5e21f2a282c8720574a0dfe`)
- evidence/keep46-3l63p1ps/work/.git/COMMIT_EDITMSG (SHA-256 `006f086dd09ea507ff3cc7a08c34b8f77c1ae9d55a8900eaf019ac84898640fe`)
- evidence/keep46-3l63p1ps/work/.git/HEAD (SHA-256 `28c6b573e938a3e12b82a9971bfdca440a4c04bdfb3b831e8df9fabababc4c5e`)
- evidence/keep46-3l63p1ps/work/.git/config (SHA-256 `0bd456eb3b068e13d1c66b578f2a143471a5329386b563c9531f9d32dadb579c`)
- evidence/keep46-3l63p1ps/work/.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/keep46-3l63p1ps/work/.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/keep46-3l63p1ps/work/.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/keep46-3l63p1ps/work/.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/keep46-3l63p1ps/work/.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/keep46-3l63p1ps/work/.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/keep46-3l63p1ps/work/.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/keep46-3l63p1ps/work/.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/keep46-3l63p1ps/work/.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/keep46-3l63p1ps/work/.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/keep46-3l63p1ps/work/.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/keep46-3l63p1ps/work/.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/keep46-3l63p1ps/work/.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/keep46-3l63p1ps/work/.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/keep46-3l63p1ps/work/.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/keep46-3l63p1ps/work/.git/index (SHA-256 `61d5057f41f775d86d8764cc7530c091c49ce27ec7c5bade26ef9ad833c4c4e9`)
- evidence/keep46-3l63p1ps/work/.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/keep46-3l63p1ps/work/.git/logs/HEAD (SHA-256 `d9c5a70c567af4d3dc32f00cf4da33f96ad81d13e593cfb2b4e4fa66a4de0ad8`)
- evidence/keep46-3l63p1ps/work/.git/logs/refs/heads/trunk (SHA-256 `d9c5a70c567af4d3dc32f00cf4da33f96ad81d13e593cfb2b4e4fa66a4de0ad8`)
- evidence/keep46-3l63p1ps/work/.git/logs/refs/remotes/origin/trunk (SHA-256 `fcbc5d5b0ca59a3eba8ebc6caed5313ec2b031aefd27726eee51fb5c97afbcb3`)
- evidence/keep46-3l63p1ps/work/.git/objects/2b/&lt;redacted> (SHA-256 `5496726060c4dd1f83e49d977c47ab89d9aea31bbed4f1c29c2e65805107fe4a`)
- evidence/keep46-3l63p1ps/work/.git/objects/3c/&lt;redacted> (SHA-256 `60f34f6db3989e75c3be07b08ccfd3671adf5ef434042c2dd5f230b379998f0e`)
- evidence/keep46-3l63p1ps/work/.git/objects/4a/&lt;redacted> (SHA-256 `7b3d8af58a56cc80f019bfa5ab50fbf6a827e67536307e2a0921be7e6bd3ea79`)
- evidence/keep46-3l63p1ps/work/.git/objects/66/&lt;redacted> (SHA-256 `d53b63198ca4a8c0c95cfa78f6f538a2982d937bef3619f16ff879a25bd4738a`)
- evidence/keep46-3l63p1ps/work/.git/objects/72/&lt;redacted> (SHA-256 `5eed2293ff329b002f9eae6ee3a730afa7ffee2da7bd9a546e62bf202455406b`)
- evidence/keep46-3l63p1ps/work/.git/objects/79/&lt;redacted> (SHA-256 `5956827464b43984b20a4330038260c7c1a8e17c3245de3372e87d3b33370314`)
- evidence/keep46-3l63p1ps/work/.git/objects/89/&lt;redacted> (SHA-256 `7b2c6374f2e9d7b5fc10353aa7d51968423923403baee39ef949f92471dc029b`)
- evidence/keep46-3l63p1ps/work/.git/objects/89/&lt;redacted> (SHA-256 `390f826014819f6948f928a8f4c46c3b14332e31d9b66d52fb238ace0c605b37`)
- evidence/keep46-3l63p1ps/work/.git/objects/8b/&lt;redacted> (SHA-256 `2528b2b6a060a52486e248eb0d721e038804836393528e6bb26cb4d615722fba`)
- evidence/keep46-3l63p1ps/work/.git/objects/e9/&lt;redacted> (SHA-256 `f4ca44d937e754bff6738280427f1b7b2401ee78bae4e3f2f9214e47f08f5060`)
- evidence/keep46-3l63p1ps/work/.git/refs/heads/trunk (SHA-256 `16a193108e2c097b02c39ef29600d708794dff0be5e21f2a282c8720574a0dfe`)
- evidence/keep46-3l63p1ps/work/.git/refs/remotes/origin/trunk (SHA-256 `16a193108e2c097b02c39ef29600d708794dff0be5e21f2a282c8720574a0dfe`)
- evidence/keep46-3l63p1ps/work/.github/heartbeat (SHA-256 `c93f784de535540a52281673e7858968ca2cec2c64d86eabeb2e654733a62985`)
- evidence/keep46-3l63p1ps/work/.github/scripts/refresh-git.sh (SHA-256 `040fadeb1ef0595fb427dd66263da5c02018b4a35c5b7499bc408aa2f32f14d0`)
- evidence/keep46-3l63p1ps/work/README (SHA-256 `18c4f85a180cf29ddc1f8e3a3143ff54d643d1c306dbe610f4f70482632071d4`)
- evidence/keep46-8epdvn8e/origin.git/HEAD (SHA-256 `28c6b573e938a3e12b82a9971bfdca440a4c04bdfb3b831e8df9fabababc4c5e`)
- evidence/keep46-8epdvn8e/origin.git/config (SHA-256 `dd548269913b6adbdfa7049170ea86850050cb762ea3b9c510a0b2986d2113e3`)
- evidence/keep46-8epdvn8e/origin.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/keep46-8epdvn8e/origin.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/keep46-8epdvn8e/origin.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/keep46-8epdvn8e/origin.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/keep46-8epdvn8e/origin.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/keep46-8epdvn8e/origin.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/keep46-8epdvn8e/origin.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/keep46-8epdvn8e/origin.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/keep46-8epdvn8e/origin.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/keep46-8epdvn8e/origin.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/keep46-8epdvn8e/origin.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/keep46-8epdvn8e/origin.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/keep46-8epdvn8e/origin.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/keep46-8epdvn8e/origin.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/keep46-8epdvn8e/origin.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/keep46-8epdvn8e/origin.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/keep46-8epdvn8e/origin.git/objects/2b/&lt;redacted> (SHA-256 `5496726060c4dd1f83e49d977c47ab89d9aea31bbed4f1c29c2e65805107fe4a`)
- evidence/keep46-8epdvn8e/origin.git/objects/3c/&lt;redacted> (SHA-256 `60f34f6db3989e75c3be07b08ccfd3671adf5ef434042c2dd5f230b379998f0e`)
- evidence/keep46-8epdvn8e/origin.git/objects/4a/&lt;redacted> (SHA-256 `7b3d8af58a56cc80f019bfa5ab50fbf6a827e67536307e2a0921be7e6bd3ea79`)
- evidence/keep46-8epdvn8e/origin.git/objects/4c/&lt;redacted> (SHA-256 `cb137fbf99b1466a8864fa625d09d709937d0d7bd29b3e3bfa2477a85854e13b`)
- evidence/keep46-8epdvn8e/origin.git/objects/66/&lt;redacted> (SHA-256 `d53b63198ca4a8c0c95cfa78f6f538a2982d937bef3619f16ff879a25bd4738a`)
- evidence/keep46-8epdvn8e/origin.git/objects/79/&lt;redacted> (SHA-256 `5956827464b43984b20a4330038260c7c1a8e17c3245de3372e87d3b33370314`)
- evidence/keep46-8epdvn8e/origin.git/objects/89/&lt;redacted> (SHA-256 `7b2c6374f2e9d7b5fc10353aa7d51968423923403baee39ef949f92471dc029b`)
- evidence/keep46-8epdvn8e/origin.git/objects/89/&lt;redacted> (SHA-256 `390f826014819f6948f928a8f4c46c3b14332e31d9b66d52fb238ace0c605b37`)
- evidence/keep46-8epdvn8e/origin.git/objects/8b/&lt;redacted> (SHA-256 `2528b2b6a060a52486e248eb0d721e038804836393528e6bb26cb4d615722fba`)
- evidence/keep46-8epdvn8e/origin.git/objects/e9/&lt;redacted> (SHA-256 `f4ca44d937e754bff6738280427f1b7b2401ee78bae4e3f2f9214e47f08f5060`)
- evidence/keep46-8epdvn8e/origin.git/refs/heads/trunk (SHA-256 `8077ae5030726111eb532f8c7b7c210c7c27829fb2f8a9f1b6a6ae00767d4bc6`)
- evidence/keep46-8epdvn8e/work/.git/COMMIT_EDITMSG (SHA-256 `006f086dd09ea507ff3cc7a08c34b8f77c1ae9d55a8900eaf019ac84898640fe`)
- evidence/keep46-8epdvn8e/work/.git/HEAD (SHA-256 `28c6b573e938a3e12b82a9971bfdca440a4c04bdfb3b831e8df9fabababc4c5e`)
- evidence/keep46-8epdvn8e/work/.git/config (SHA-256 `99c2e061798bb52d68793f598a5ba99eef8591d7589b49197844a26cb7ffa808`)
- evidence/keep46-8epdvn8e/work/.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/keep46-8epdvn8e/work/.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/keep46-8epdvn8e/work/.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/keep46-8epdvn8e/work/.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/keep46-8epdvn8e/work/.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/keep46-8epdvn8e/work/.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/keep46-8epdvn8e/work/.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/keep46-8epdvn8e/work/.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/keep46-8epdvn8e/work/.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/keep46-8epdvn8e/work/.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/keep46-8epdvn8e/work/.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/keep46-8epdvn8e/work/.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/keep46-8epdvn8e/work/.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/keep46-8epdvn8e/work/.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/keep46-8epdvn8e/work/.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/keep46-8epdvn8e/work/.git/index (SHA-256 `52533c96a989bc77955ba00204cbc8b101e56f69b16fa274dbe8dff1d8887b69`)
- evidence/keep46-8epdvn8e/work/.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/keep46-8epdvn8e/work/.git/logs/HEAD (SHA-256 `9b769d0d5c245a4647014b7defefed3f70456183e4954f1e1d9469fbe1f4a134`)
- evidence/keep46-8epdvn8e/work/.git/logs/refs/heads/trunk (SHA-256 `9b769d0d5c245a4647014b7defefed3f70456183e4954f1e1d9469fbe1f4a134`)
- evidence/keep46-8epdvn8e/work/.git/logs/refs/remotes/origin/trunk (SHA-256 `2f066177f88bfb0609bbe8bab6439a4172fcf513450244f43d88f2d0aeb3c9e5`)
- evidence/keep46-8epdvn8e/work/.git/objects/2b/&lt;redacted> (SHA-256 `5496726060c4dd1f83e49d977c47ab89d9aea31bbed4f1c29c2e65805107fe4a`)
- evidence/keep46-8epdvn8e/work/.git/objects/3c/&lt;redacted> (SHA-256 `60f34f6db3989e75c3be07b08ccfd3671adf5ef434042c2dd5f230b379998f0e`)
- evidence/keep46-8epdvn8e/work/.git/objects/4a/&lt;redacted> (SHA-256 `7b3d8af58a56cc80f019bfa5ab50fbf6a827e67536307e2a0921be7e6bd3ea79`)
- evidence/keep46-8epdvn8e/work/.git/objects/4c/&lt;redacted> (SHA-256 `cb137fbf99b1466a8864fa625d09d709937d0d7bd29b3e3bfa2477a85854e13b`)
- evidence/keep46-8epdvn8e/work/.git/objects/66/&lt;redacted> (SHA-256 `d53b63198ca4a8c0c95cfa78f6f538a2982d937bef3619f16ff879a25bd4738a`)
- evidence/keep46-8epdvn8e/work/.git/objects/79/&lt;redacted> (SHA-256 `5956827464b43984b20a4330038260c7c1a8e17c3245de3372e87d3b33370314`)
- evidence/keep46-8epdvn8e/work/.git/objects/89/&lt;redacted> (SHA-256 `7b2c6374f2e9d7b5fc10353aa7d51968423923403baee39ef949f92471dc029b`)
- evidence/keep46-8epdvn8e/work/.git/objects/89/&lt;redacted> (SHA-256 `390f826014819f6948f928a8f4c46c3b14332e31d9b66d52fb238ace0c605b37`)
- evidence/keep46-8epdvn8e/work/.git/objects/8b/&lt;redacted> (SHA-256 `2528b2b6a060a52486e248eb0d721e038804836393528e6bb26cb4d615722fba`)
- evidence/keep46-8epdvn8e/work/.git/objects/e9/&lt;redacted> (SHA-256 `f4ca44d937e754bff6738280427f1b7b2401ee78bae4e3f2f9214e47f08f5060`)
- evidence/keep46-8epdvn8e/work/.git/refs/heads/trunk (SHA-256 `8077ae5030726111eb532f8c7b7c210c7c27829fb2f8a9f1b6a6ae00767d4bc6`)
- evidence/keep46-8epdvn8e/work/.git/refs/remotes/origin/trunk (SHA-256 `8077ae5030726111eb532f8c7b7c210c7c27829fb2f8a9f1b6a6ae00767d4bc6`)
- evidence/keep46-8epdvn8e/work/.github/heartbeat (SHA-256 `c93f784de535540a52281673e7858968ca2cec2c64d86eabeb2e654733a62985`)
- evidence/keep46-8epdvn8e/work/.github/scripts/refresh-git.sh (SHA-256 `040fadeb1ef0595fb427dd66263da5c02018b4a35c5b7499bc408aa2f32f14d0`)
- evidence/keep46-8epdvn8e/work/README (SHA-256 `18c4f85a180cf29ddc1f8e3a3143ff54d643d1c306dbe610f4f70482632071d4`)
- evidence/memory-fiy8yr_w/origin.git/HEAD (SHA-256 `28c6b573e938a3e12b82a9971bfdca440a4c04bdfb3b831e8df9fabababc4c5e`)
- evidence/memory-fiy8yr_w/origin.git/config (SHA-256 `dd548269913b6adbdfa7049170ea86850050cb762ea3b9c510a0b2986d2113e3`)
- evidence/memory-fiy8yr_w/origin.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/memory-fiy8yr_w/origin.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/memory-fiy8yr_w/origin.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/memory-fiy8yr_w/origin.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/memory-fiy8yr_w/origin.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/memory-fiy8yr_w/origin.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/memory-fiy8yr_w/origin.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/memory-fiy8yr_w/origin.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/memory-fiy8yr_w/origin.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/memory-fiy8yr_w/origin.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/memory-fiy8yr_w/origin.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/memory-fiy8yr_w/origin.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/memory-fiy8yr_w/origin.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/memory-fiy8yr_w/origin.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/memory-fiy8yr_w/origin.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/memory-fiy8yr_w/origin.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/memory-fiy8yr_w/origin.git/objects/16/&lt;redacted> (SHA-256 `fb43da71686304ccc5be0e97b8fcf857c0a60a1bc5a346b205789cf3d0c93025`)
- evidence/memory-fiy8yr_w/origin.git/objects/17/&lt;redacted> (SHA-256 `ad2882f80c5e4480017f40f2e2b0db28050e5fa04bca8aa88582a9ab2dabe3ad`)
- evidence/memory-fiy8yr_w/origin.git/objects/2b/&lt;redacted> (SHA-256 `5496726060c4dd1f83e49d977c47ab89d9aea31bbed4f1c29c2e65805107fe4a`)
- evidence/memory-fiy8yr_w/origin.git/objects/3c/&lt;redacted> (SHA-256 `60f34f6db3989e75c3be07b08ccfd3671adf5ef434042c2dd5f230b379998f0e`)
- evidence/memory-fiy8yr_w/origin.git/objects/41/&lt;redacted> (SHA-256 `39466159dbca2e971191f69816a53233da835ae9c2a3ca98939c5107b9822fc2`)
- evidence/memory-fiy8yr_w/origin.git/objects/6b/&lt;redacted> (SHA-256 `d98faed47dbb97ee1c421e130e6d21eb876eedccc8a735836653b1e0c2d3392e`)
- evidence/memory-fiy8yr_w/origin.git/objects/70/&lt;redacted> (SHA-256 `b1c8db03f95977497d74480291ec5afc816fd727f1c643c3f1bb57c2a366e4b7`)
- evidence/memory-fiy8yr_w/origin.git/objects/89/&lt;redacted> (SHA-256 `390f826014819f6948f928a8f4c46c3b14332e31d9b66d52fb238ace0c605b37`)
- evidence/memory-fiy8yr_w/origin.git/objects/8b/&lt;redacted> (SHA-256 `2528b2b6a060a52486e248eb0d721e038804836393528e6bb26cb4d615722fba`)
- evidence/memory-fiy8yr_w/origin.git/objects/8e/&lt;redacted> (SHA-256 `97dc7e18e62a3a47da2428e1018bf07b9ec09de2a9e92739f3cb350e819ed9f8`)
- evidence/memory-fiy8yr_w/origin.git/objects/ba/&lt;redacted> (SHA-256 `d50eabb0765a0ce967807e79922773d44a7771cbef99f0bcdfb7f741435558bf`)
- evidence/memory-fiy8yr_w/origin.git/objects/e9/&lt;redacted> (SHA-256 `f4ca44d937e754bff6738280427f1b7b2401ee78bae4e3f2f9214e47f08f5060`)
- evidence/memory-fiy8yr_w/origin.git/objects/ff/&lt;redacted> (SHA-256 `4a7b34cff473d02458cdbaa4a80f8f757e5f8a19534826f62be36f8d19417c8c`)
- evidence/memory-fiy8yr_w/origin.git/refs/heads/data (SHA-256 `2a8ba33ce7de7ae7410574fa95338fc9030c35f79ca92915995859ebcdc56a28`)
- evidence/memory-fiy8yr_w/origin.git/refs/heads/trunk (SHA-256 `bb6632ee6b1e471ddaca26bceeccdfffab23f03208ef063c4155692b629b611e`)
- evidence/memory-fiy8yr_w/work/.git/COMMIT_EDITMSG (SHA-256 `4a6689419b00b11700c9b6246bcfa8936c8f5e1e824db3a7e57030e2d1c1a684`)
- evidence/memory-fiy8yr_w/work/.git/FETCH_HEAD (SHA-256 `66cc25eb183d64f4f07f8b3e514b6ce5df38e6fe012c8f207318f7cc911980e8`)
- evidence/memory-fiy8yr_w/work/.git/HEAD (SHA-256 `28c6b573e938a3e12b82a9971bfdca440a4c04bdfb3b831e8df9fabababc4c5e`)
- evidence/memory-fiy8yr_w/work/.git/config (SHA-256 `32747d6827adff59d6b973fde35e8a9039cb470b67bd52e463f7bae4d61439c4`)
- evidence/memory-fiy8yr_w/work/.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/memory-fiy8yr_w/work/.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/memory-fiy8yr_w/work/.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/memory-fiy8yr_w/work/.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/memory-fiy8yr_w/work/.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/memory-fiy8yr_w/work/.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/memory-fiy8yr_w/work/.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/memory-fiy8yr_w/work/.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/memory-fiy8yr_w/work/.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/memory-fiy8yr_w/work/.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/memory-fiy8yr_w/work/.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- 349 more files not listed here; every one is in the archive.

## Review

### Round 1: REJECTED

Risk tier High; 1 approvals, 3 needed; reviewed commit `fa51b9011a95417a1cce28d4c8f843eb3e9ed4fe`; decided 2026-12-02T02:01:29+00:00.

Votes:

- architecture: REJECT
- product: REJECT
- security: APPROVE

Findings:

- architecture, blocker: **Tag-comment check matches any line in the file, not the step's own uses line** _is_fixed(action, text) runs one re.search over the whole file text for any 'uses: &lt;action> # &lt;tag>' line. A pinned reference that appears in several steps passes for every one of those steps as long as one occurrence has a comment. refresh.yml has actions/checkout@​11d5960... three times (guard, refresh, keepalive), and setup-uv and setup-python twice each. Delete '# v4' from the keepalive checkout line and check_workflow('refresh.yml', ...) still returns no message, so FR-06 ('If a workflow file names an outside action without a full commit identifier and a tag comment, then the workflow che… (cut) Cites: FR-06. File: engine/tests/refresh_workflow.py:78.
- architecture, note, important: **Test helpers shared by importing from a test module** test_slice030_decision_matrix.py imports SHELL_VALUE, UV_REFERENCE and keepalive_run from test_slice030_workflow_rules.py. CLAUDE.md ('Reuse before you copy') says a shared test helper goes in conftest.py, or here naturally in the existing helper module refresh_workflow.py. The plan allowed importing from test_slice004_scenarios as precedent, but it did not plan this new cross-test-module import, which ties one test file's collection to another. Move the three into refresh_workflow.py or conftest.py. File: engine/tests/test_slice030_decision_matrix.py:15.
- architecture, note, nit: **Step naming logic copied instead of extending step_key** The T05 deviation is sound: ci.yml has steps with neither id nor name, so step_key raised. But check_workflow inlines 'step.get('id') or step.get('name') or step.get('uses') or step.get('run')', a second copy of step_key's rule with a fallback added. A small 'step_label' beside step_key, or an optional fallback on step_key, would keep one definition of how a step is named. File: engine/tests/refresh_workflow.py:90.
- architecture, note, nit: **Sample-feed setup duplicated across two scenario tests** test_ac11 and test_ac03 in test_slice030_scenarios.py each build the same 'Blog one' entry and example-blog.xml sample. A small local helper would remove the copy. File: engine/tests/test_slice030_scenarios.py:147.
- product, blocker: **Missing tag comment goes unnoticed when an action is used more than once in a file** _is_fixed(action, text) runs re.search over the whole file text for any line 'uses: &lt;action>@&lt;sha> # &lt;tag>'. It does not look at the step's own line. refresh.yml uses actions/checkout@​11d5960a... three times (lines 25, 49, 98), astral-sh/setup-uv and actions/setup-python twice, and ci.yml shares these pins too. Suppose ' # v4' is deleted from line 49, the checkout in the refresh job that holds the scoring and Reddit keys. check_workflow still finds the commented copies on lines 25 and 98 and reports nothing. test_ac01 in test_slice030_scenarios.py has the same hole: 'next(line for line in lin… (cut) Cites: FR-06. File: engine/tests/refresh_workflow.py:78.
- product, note, important: **AC-11 would pass against any engine today** test_ac11 sets both Reddit keys to empty text and runs refresh and check-feed. The engine does not read REDDIT_CLIENT_ID or REDDIT_CLIENT_SECRET yet (spec Assumptions), so the run would pass whatever the keys held. The part of the test that carries weight is the check that no 'if' mentions the keys or secrets. The spec chose this proof deliberately, so it does not block. When SLICE-012 starts reading the keys, FR-09 needs a test that would fail if a missing key failed the refresh. File: engine/tests/test_slice030_scenarios.py:125.
- product, note, nit: **The INV-04 guard (T17) cannot see an existing SLICE-004 assertion being weakened** test_inv04 checks that the test names are unchanged, that nothing is skipped, and that the replacement assertions are present. It would not notice an existing assertion inside a kept SLICE-004 test being edited or deleted, which INV-04 ('still made unchanged') forbids. For this build, evidence/ac08-slice004-diff.log shows only the four allowed changes, so INV-04 holds. The guard is weaker than its docstring suggests, though. This also answers the test-passed-first-run deviation on T17: it would catch a renamed or skipped test, not a weakened one. File: engine/tests/test_slice030_scenarios.py:361.
- product, note, nit: **Tag comment check accepts any comment, not a tag** _is_fixed accepts '# \S', so '@&lt;sha> # TODO' passes check_workflow. INV-01 asks for a comment naming the release tag. The AC-01 test catches this for the seven actions listed in PINNED. A new action added later would only get the weaker check from check_workflow. File: engine/tests/refresh_workflow.py:78.
- product, note, nit: **Fallback names for steps with no id or name are awkward in messages** I accept the T05 deviation (ci.yml has steps with no id or name). The fallback names a step by its whole 'uses' value, which gives messages like 'ci.yml: step actions/setup-node@​v4 uses actions/setup-node@​v4 ...'. For a 'run' step it uses the whole command, which can span several lines. Both still follow the spec's message template. File: engine/tests/refresh_workflow.py:90.
- security, note, important, security, low impact: **The INV-01 check can miss an unfixed or untagged outside action in two ways** check_workflow only walks jobs.&lt;id>.steps[].uses, so a job-level reusable-workflow call (jobs.&lt;id>.uses: owner/repo/.github/workflows/x.yml@​main) would never be checked; the spec's precondition defines an outside action as a step's uses entry, so this is not a spec breach today, but a later workflow could reintroduce a floating reference that the checks pass. Separately, _is_fixed (engine/tests/refresh_workflow.py) searches the whole file text for any 'uses: &lt;action>' line with a '# &lt;tag>' comment, so when the same pinned action appears on several lines (actions/checkout appears three times i… (cut) Cites: INV-01. File: engine/tests/refresh_workflow.py:159.
- security, note, important, security, medium impact: **Pre-existing: the refresh job's write token &lt;redacted> readable by the steps that run third-party code** The refresh job holds contents: write, and actions/checkout keeps the job token &lt;redacted> .git/config by default (no persist-credentials: false). Build the feed (parses untrusted feed text and now holds all three stored keys) and Build the page (npm ci, which runs dependency install scripts) can therefore read a token &lt;redacted> can push to any branch of the public repository; a compromised npm dependency could push to main or rewrite the data branch. This predates the ticket and the change does not make it worse (save-memory still runs after both build steps, as before), so it is not a bloc… (cut) Cites: ADR-0005. File: .github/workflows/refresh.yml:49.

Security scan: nothing flagged.

### Round 2: REJECTED

Risk tier High; 2 approvals, 3 needed; reviewed commit `784d3c5e577566e1421e4da087627b120d4e881f`; decided 2026-12-02T17:05:59+00:00.

Votes:

- architecture: APPROVE
- product: REJECT
- security: APPROVE

Findings:

- architecture, note, important: **Credentials hardening is outside the spec and its tests cite an unrelated invariant** R1-T05 and R1-T06 make three changes: the refresh checkout sets persist-credentials: false, save-memory gets GIT_PUSH_TOKEN, and refresh-git.sh pushes with a basic-auth extraheader passed through GIT_CONFIG_* environment settings. The tests cite 'INV-02, ADR-0005'. In spec.json, INV-02 is 'A shell command in any workflow file MUST NOT contain a workflow value'. It says nothing about credentials, and no in_scope item, FR or AC covers the job token. CLAUDE.md rule 3 asks every test to trace to a spec requirement, and rule 2 makes spec.json the source of truth for behaviour. As shipped, this beh… (cut) Cites: CLAUDE.md rule 3 (every test traces to a requirement ID in the spec). File: engine/tests/test_slice030_credentials.py:28.
- architecture, note, nit: **Token &lt;redacted> in keepalive is unused and would clash with a persisted checkout** push_to_origin is also used by keepalive, and &lt;redacted> covers keepalive with the token &lt;redacted> No workflow does this: the keepalive job's checkout still persists credentials and its step gets no GIT_PUSH_TOKEN. If someone later sets GIT_PUSH_TOKEN on that step while the checkout keeps its own http.https://github.com/.extraheader, git sends two Authorization &lt;redacted> and GitHub refuses the push. Either use the token &lt;redacted> only in save-state, or say in the script header that GIT_PUSH_TOKEN is only for a checkout with persist-credentials: false. Cites: Dead and duplicate code. File: .github/scripts/refresh-git.sh:109.
- architecture, note, nit: **check_workflow parses the same text twice** check_workflow calls uses_lines(text), which runs yaml.safe_load, and then runs yaml.safe_load(text) again for the shell-value list. Parsing once and passing the parsed workflow to uses_lines, or having uses_lines return the parsed steps, would keep one parse per check. Cites: Size and shape. File: engine/tests/refresh_workflow.py:125.
- architecture, note, nit: **uses_lines raises on a quoted uses value** _USES_LINE captures the raw token &lt;redacted> 'uses:', so a valid line such as uses: "actions/checkout@&lt;sha>" # v4 keeps its quotes. It then never equals the parsed step['uses'], and uses_lines raises ValueError instead of judging the step. That fails loudly, as the docstring intends, so nothing slips through. A later workflow written in quoted style would get a confusing error instead of an FR-06 message, though. Stripping one pair of matching quotes from the captured reference would avoid this. Cites: FR-06. File: engine/tests/refresh_workflow.py:40.
- product, blocker: **Revision adds a credentials change that no spec requirement asks for, and traces its tests to the wrong IDs** R1-T05/R1-T06 set 'persist-credentials: false' on the refresh job's checkout (.github/workflows/refresh.yml:53), give save-memory 'GIT_PUSH_TOKEN: &lt;redacted> github.token &lt;redacted> (refresh.yml:85), and add push_to_origin to .github/scripts/refresh-git.sh (lines 37-48), which now sends the token &lt;redacted> an extra http header for both save-state and keepalive. No in_scope item, FR or INV in spec.json describes this. The intent's Constraints say 'No behaviour change beyond the three fixes'. REVIEW.md (Product) says 'Nothing was built that the spec does not ask for', and CLAUDE.md rule 2 says… (cut) Cites: REVIEW.md Product: Nothing was built that the spec does not ask for. File: .github/workflows/refresh.yml:53.
- product, note, nit: **uses_lines raises instead of giving the FR-06 message when a file's 'uses:' lines and steps do not line up** engine/tests/refresh_workflow.py uses_lines raises ValueError in two cases. One is a job-level reusable-workflow 'uses:'. The other is a line inside a 'run: |' block whose text starts with 'uses:'. The checks then fail loudly but without the spec's '&lt;file>: step &lt;step> uses &lt;action> ...' message. The spec defines an outside action as a step's 'uses', so this is acceptable today, and failing beats silently passing. The ValueError text is clear enough for a maintainer to act on. File: engine/tests/refresh_workflow.py:83.
- security, note, important, security, medium impact: **Build steps can still reach the push token &lt;redacted> the shared workspace** The comment at refresh.yml:48 says the feed and page builds cannot read the job token. They cannot read it directly any more, but they can still capture it. Build the feed parses untrusted feed text, and Build the page runs 'npm ci', which runs dependency install scripts. Both run in the same workspace before save-memory. Code running there can write '.git/hooks/pre-push', add 'core.hooksPath', 'include.path', 'credential.helper' or 'url.&lt;x>.insteadOf' to '.git/config', or edit '.github/scripts/refresh-git.sh'. save-memory then runs that workspace script and git with GIT_PUSH_TOKEN and the GI… (cut) File: .github/workflows/refresh.yml:48.

Security scan: nothing flagged.

### Round 3: APPROVED

Risk tier High; 3 approvals, 3 needed; reviewed commit `96c5195e4fe46d07a5bb808ba1f9adf008c252c6`; decided 2026-12-02T17:13:35+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- product, note, nit: **Build report still lists the deleted credentials test file** build-report.json test_files still names engine/tests/test_slice030_credentials.py, which R2-T01 deleted and which is not in the head commit. Nothing in the slice depends on it, but a later reader or the observe station could count a test that no longer exists. The build station should drop deleted files from test_files when a task removes them. File: no file.
- security, note, important, security, medium impact: **Withdrawing the hardening puts the write token &lt;redacted> in .git/config, where the feed and page builds can read it (as on baseline)** With persist-credentials: false removed, the refresh job's checkout (refresh.yml:48-49) again leaves the job token, with contents: write, pages: write and id-token: &lt;redacted> in the workspace's .git/config. Build the feed (parses untrusted feed text) and Build the page (npm ci runs dependency install scripts) can read it there, so a compromised npm dependency or an engine parser exploit could push to main or the data branch of the public repository. This is the posture the project had before LOCAL-022, so the ticket does not make it worse and it is not a blocker here. Note also that round 2'… (cut) File: .github/workflows/refresh.yml:49.

Approved by a person: James (Feed owner), recorded 2026-12-03T01:28:36+00:00. Their note: "Approved in chat on 2026-12-03 after the 3/3 panel; going public waits for LOCAL-024."

Security scan: nothing flagged.

## Build

Revision 2 was the last build. Tests seen failing before their code was written: 13.

Overrides the builder recorded, each with its reason:

- T05, files-outside-plan: engine/tests/refresh_workflow.py: T03's check_workflow named steps with step_key as the plan says, but ci.yml has steps with neither id nor name, so check_workflow('ci.yml') raised ValueError and T04's test (which checks every file from workflow_files()) could not pass; the one-line fix names such a step by its uses or run instead. Needed again by T11 (R7 expects no message for ci.yml).
- T17, test-passed-first-run: T17 guards INV-04 after the four planned replacements in T06, T08 and T12
- R1-T03, test-passed-first-run: R1-T02 added uses_lines and every real workflow line already carries its tag, so the corrected test passes on the real files; the failing case is proved by the R1-T01 tests that remove one copy's tag comment.
- R1-T04, test-amended: engine/tests/test_slice030_decision_matrix.py, engine/tests/test_slice030_workflow_rules.py: Review note: the shared helpers SHELL_VALUE, UV_REFERENCE and keepalive_run move from test_slice030_workflow_rules.py into refresh_workflow.py; the two test files only change their imports, no assertion changes.
- R2-T01, test-amended: engine/tests/test_slice030_credentials.py: Round 2 product blocker: the credentials tests prove a change that no SLICE-030 requirement asks for (INV-02 and FR-02 do not cover where the job token &lt;redacted> the coordinator withdrew that change and it moves to LOCAL-024, so its tests are deleted with it

## Commits

- Approved by review: `96c5195e4fe46d07a5bb808ba1f9adf008c252c6`
- Brought up to date with the main branch (at `3e6bc73457a9b8fc17411b95a80c277fa3351a86`) and tested again: `eff80bac1572afddb9d8906b188f93f7bbdb306c`
- This record was added on top of: `eff80bac1572afddb9d8906b188f93f7bbdb306c`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
