# Change record: LOCAL-024

Written by the MACH merge station when this change landed: how it was specified, planned, built, verified and reviewed. It is text taken from the ticket's working files, with likely secrets masked, mentions and issue references broken, and long text cut. The evidence files themselves are kept in the project's local archive (`.factory/archive/`); each one is named here with its SHA-256, so the archive can be checked against this record.

## Ticket

- Ticket: LOCAL-024
- Title: The write token &lt;redacted> meets untrusted code
- Slice: SLICE-032
- Spec: specs/slices/SLICE-032-the-write-token-never-meets-untrusted-code.md
- Risk tier: High
- App type: cli

## Why

> # Intent: The write token &lt;redacted> meets untrusted code
>
> - **Ticket:** LOCAL-024 (local)
> - **Slice:** SLICE-032 at specs/slices/SLICE-032-the-write-token-never-meets-untrusted-code.md
> - **Mode:** Headless
> - **Status:** Open questions remain
>
> ## Why
>
> - **Problem:** Today one refresh job reads outside feed text and runs the page's package install scripts in the same workspace, and with the same write access, as the step that saves the working memory. Code planted by a hostile feed or package could change the checkout's git settings, hooks or scripts and capture the write token &lt;redacted> the save runs, then change the reader's repository.
> - **Who it is for:** Reader
> - **Success looks like:** The jobs that run untrusted code can only read the repository and never hold a write token; the working memory is still checked, saved before the site is uploaded, and a failed save or a failed check still publishes nothing (INV-01, INV-02, INV-05, FR-13).
>
> ## Goal ancestry
>
> - **Goal:** Not stated.
> - **Epic:** Not stated.
> - **Ticket:** LOCAL-024: Isolate the write token: &lt;redacted> memory in its own job
> - **Slice:** SLICE-032: the steps that read outside feed text or install the page's packages run with read-only access and no write token, while the memory is still checked and saved before anything is published.
>
> ## Constraints
>
> - The project stays public with no secret &lt;redacted> and least-privilege workflows (docs/adr/0005-github-actions-schedule-and-github-pages.md; INV-01, INV-02, INV-03).
> - Tests stay offline (docs/adr/0004-tests-use-fixtures-never-the-network.md): the push to the real code host is proved only on the first live run.
> - Every SLICE-004 and SLICE-030 rule is kept, as listed under Effects on shipped behaviour; the one shipped rule this slice must change, SLICE-030/INV-04, becomes INV-06 by the product owner's answer of 2026-12-03: the checks that named the refresh job as the place of the save, upload or publish name the save job or the publish job instead.
>
> ## Risk
>
> - **Tier:** High
> - **Reason:** It changes who holds write access to the repository and how every git sign-in in the refresh is made, so a mistake could hand an attacker the write token &lt;redacted> lock the refresh out of saving and publishing.
>
> ## Deferred work
>
> - None.

## Effects on shipped behaviour

Shipped rules read at commit `eee15677675ef4225bcc9767708025b46f341ef3`.

- SLICE-004/FR-01: kept, proven again by AC-16. Note: "The schedule and the guard are unchanged."
- SLICE-004/FR-02: kept, proven again by AC-16. Note: "A hand-started refresh still runs at once and publishes."
- SLICE-004/FR-03: kept, proven again by AC-04. Note: "The feed and the page are still built and published; publishing moves to its own job."
- SLICE-004/FR-04: kept, proven again by AC-04. Note: "Memory is still saved separately, now from its own job."
- SLICE-004/FR-05: kept, proven again by AC-16. Note: "The keepalive still adds one change after 45 quiet days; only how it signs in changes."
- SLICE-004/FR-06: kept, proven again by AC-17. Note: "The checks workflow still runs on every change."
- SLICE-004/FR-07: kept, proven again by AC-14. Note: "A failed build still leaves the last feed and fails the run."
- SLICE-004/FR-08: kept, proven again by AC-16. Note: "Every job stays in the one refresh queue."
- SLICE-004/INV-01: kept, proven again by AC-16. Note: "Scheduled refreshes are still held back overnight."
- SLICE-004/INV-02: kept, proven again by AC-16. Note: "The single refresh queue is unchanged."
- SLICE-004/INV-03: kept, proven again by AC-04. Note: "Memory still goes to the data history, never the main one."
- SLICE-004/INV-04: kept, proven again by AC-15. Note: "The checks workflow still uses no stored key."
- SLICE-004/R1: kept, proven again by AC-16. Note: "Overnight scheduled starts still run nothing."
- SLICE-004/R2: kept, proven again by AC-04. Note: "A daytime scheduled refresh still publishes and saves memory."
- SLICE-004/R3: kept, proven again by AC-16. Note: "A hand-started refresh still publishes and saves memory."
- SLICE-004/R4: kept, proven again by AC-14. Note: "A failed scheduled build still keeps the last feed."
- SLICE-004/R5: kept, proven again by AC-14. Note: "A failed hand-started build still keeps the last feed."
- SLICE-030/FR-01: kept, proven again by AC-17. Note: "The actions fixed before stay on the same commits."
- SLICE-030/FR-02: kept, proven again by AC-16. Note: "Workflow values still reach shell commands only through named step settings."
- SLICE-030/FR-03: kept, proven again by AC-04. Note: "The save still comes after both builds and before the site is uploaded."
- SLICE-030/FR-04: kept, proven again by AC-12. Note: "A failed save still publishes nothing and fails the run."
- SLICE-030/FR-05: kept, proven again by AC-13. Note: "A failed upload or publish still keeps the saved memory."
- SLICE-030/FR-06: kept, proven again by AC-17. Note: "The checks still catch an action not fixed to a commit, in the new jobs too."
- SLICE-030/FR-07: kept, proven again by AC-16. Note: "The checks still catch a workflow value in a shell command."
- SLICE-030/FR-08: kept, proven again by AC-15. Note: "The Reddit keys still reach the feed-building step with the scoring key."
- SLICE-030/FR-09: kept, proven again by AC-15. Note: "A refresh with no Reddit keys still builds the feed."
- SLICE-030/INV-01: kept, proven again by AC-17. Note: "Every action, the two new ones included, is fixed to a commit with its tag."
- SLICE-030/INV-02: kept, proven again by AC-16. Note: "No shell command contains a workflow value."
- SLICE-030/INV-03: kept, proven again by AC-12. Note: "The site is still uploaded only after the memory was saved in the same run."
- SLICE-030/INV-04: changed, by INV-06 in this slice. Note: "The product owner's answer of 2026-12-03. The SLICE-004 and SLICE-030 checks that name the refresh job as the place of the save, upload or publish step name the save job or the publish job instead: in SLICE-004, AC-01 (the deploy and save-memory results, and the order build-page, save-memory, uploa… (cut)"
- SLICE-030/INV-05: kept, proven again by AC-15. Note: "The stored keys still reach only the refresh job's feed-building step."
- SLICE-030/R1: kept, proven again by AC-14. Note: "A failed build still saves nothing."
- SLICE-030/R2: kept, proven again by AC-12. Note: "A failed save still publishes nothing."
- SLICE-030/R3: kept, proven again by AC-13. Note: "A failed publish still keeps the saved memory."
- SLICE-030/R4: kept, proven again by AC-04. Note: "A good run still saves before it publishes."
- SLICE-030/R5: kept, proven again by AC-17. Note: "An unfixed action still fails the checks."
- SLICE-030/R6: kept, proven again by AC-16. Note: "A workflow value in a shell command still fails the checks."
- SLICE-030/R7: kept, proven again by AC-17. Note: "Clean workflow files still pass the checks."

## Plan

Tasks, in the plan's order:

- T01 [test] 'feed-engine check-state' follows its contract, called through 'feed_engine.cli.main' with 'capsys'. Add to 'conftest.py' a fixture 'engine_state' that returns the bytes of a valid working memory written by 'feed_engine.state.save_state' (a 'State' with one judged item, a budget and a 'last_refresh… (cut) (done)
- T02 [impl] Add the module 'check_state' with 'MAX_STATE_BYTES = 5_000_000' and a function that returns the one refusal message for a folder, or the checked bytes. It lists the folder with 'os.scandir' and stops at the second entry. The one entry must be named 'items.json' and be a regular file judged by 'lsta… (cut) (done)
- T03 [test] Each fetch and push sends exactly one sign-in, made with the step's own token. Add the test helper 'GitHostStandIn' in a new module. It is a 'http.server.ThreadingHTTPServer' on '127.0.0.1', on a free port, in a background thread. It serves the sandbox's bare 'origin.git' through 'git http-backend'… (cut) (done)
- T04 [test] A checkout that already holds a sign-in is refused instead of sending two. In a 'git_host' sandbox (no sign-in required), set 'http.http://127.0.0.1:&lt;port>/.extraheader' to 'AUTHORIZATION: &lt;redacted> in 'work''s own git configuration, the way the checkout action stores its sign-in. Then 'save-state… (cut) (done)
- T05 [test] With no token &lt;redacted> scripts send no sign-in of their own. With a 'git_host' stand-in that accepts requests without a sign-in, and no 'REFRESH_GIT_TOKEN' in the environment, 'save-state' and then 'load-state' (into a fresh 'Sandbox.clone', pointed at the stand-in) both exit 0, the loaded file e… (cut) (done)
- T06 [test] A hook planted in the checkout never runs. In a 'make_sandbox' committed 46 days ago, write 'pre-push' and 'pre-commit' hooks, each a shell script that creates its own marker file under 'tmp_path' and exits 0, executable, into 'work/.git/hooks/'. Then 'save-state' (with a valid 'state/items.json' f… (cut) (done)
- T07 [impl] In 'refresh-git.sh', before any other work and for every subcommand, add these settings through 'GIT_CONFIG_COUNT', 'GIT_CONFIG_KEY_&lt;n>' and 'GIT_CONFIG_VALUE_&lt;n>', appended after any count already set: always 'core.hooksPath=/dev/null', so no hook in the checkout runs. When 'REFRESH_GIT_TOKEN' is… (cut) (done)
- T08 [test] Re-point the two SLICE-030 checks the owner's second answer allows. First, in 'PINNED', add '"actions/upload-artifact": ("v4", "&lt;redacted>")' and '"actions/download-artifact": ("v4", "&lt;redacted>")'; the seven existing rows and every assertion of '&lt;redacted>' stay. Second, in '&lt;redacted>', the asser… (cut) (done)
- T09 [test] Re-point the SLICE-004 scenario checks that name the refresh job as the place of the save, upload or publish. First, add to 'RunResult' in 'refresh_workflow.py' the method 'step_status(job, key)': the step's status, or '"skipped"' when the job was skipped. Then, in '&lt;redacted>': 'result.jobs["refre… (cut) (done)
- T10 [test] Re-point the SLICE-004 decision matrix checks (R2 to R5) in 'test_the_refresh_run_follows_the_decision_matrix'. For "New feed and page published", 'refresh.status == "success"' stays, 'refresh.steps["deploy"]' becomes 'result.jobs["publish"].steps["deploy"]', and 'refresh.steps["save-memory"]' beco… (cut) (done)
- T11 [test] Re-point the SLICE-030 scenario checks. In '&lt;redacted>', each step is read from its own job ('build-feed' and 'build-page' in 'refresh', 'save-memory' in 'save', 'upload' and 'deploy' in 'publish'). The order check becomes the same chain on 'result.ran_steps()' with '("refresh", "build-page")', '("… (cut) (done)
- T12 [test] Re-point the SLICE-030 decision matrix's 'check_refresh_row'. Each step read takes its job ('save-memory' from 'save'; 'upload' and 'deploy' from 'publish') through 'run.step_status', and "before publishing" compares '("save", "save-memory")' with '("publish", "upload")' in the 'ran_steps()' of the… (cut) (done)
- T13 [test] The build runs in a job that can only read. In 'refresh.yml', the steps 'build-feed' and 'build-page' are in the job 'refresh', and that job's 'permissions' are exactly '{"contents": "read"}'. Its checkout has 'persist-credentials: false'. In the whole job, the only step whose 'env' or 'with' names… (cut) (done)
- T14 [test] Only the save job and the keepalive job can write, and only one step in each holds the token. Across every job of 'refresh.yml' (the workflow-level permissions stay 'contents: read'), the jobs whose permissions include 'contents: write' are exactly 'save' and 'keepalive'. Neither has a step whose '… (cut) (done)
- T15 [test] No checkout keeps a sign-in. Every step of every job in 'refresh.yml' that uses 'actions/checkout' has 'with.persist-credentials' set to the boolean 'False', and the guard, refresh, save and keepalive jobs each have exactly one such step — 'engine/tests/test_slice032_scenarios.py' (INV-03, AC-03) (done)
- T16 [test] A daytime refresh saves the checked memory in its own job and then publishes. At 09:00 EST on a Tuesday, 'due_decision' says due and the simulated run succeeds with every job of 'guard', 'refresh', 'save', 'publish' and 'keepalive' succeeding. In the file, the refresh job's only 'actions/upload-art… (cut) (done)
- T17 [test] Extra files passed on as working memory are refused. An artifact folder holding 'items.json' (from 'engine_state') and 'hooks/pre-push' makes 'check-state' exit 1 with the FR-05 message and no '--out' file. Then 'save-state' is never run, and a sandbox's 'origin_refs()' is unchanged. The simulated… (cut) (done)
- T18 [test] An oversized working memory is refused and the run still ends. A 5,000,001-byte 'items.json' makes 'check-state' exit 1 with the FR-06 message. The command returns, so the run ends. The simulated run failing 'check-memory' publishes nothing and concludes 'failure'. A 5,000,000-byte 'items.json' tha… (cut) (done)
- T19 [test] A working memory that breaks its contract is refused. 'engine_state' with 'budget' removed makes 'check-state' exit 1 with the FR-07 message and no '--out' file. The simulated run failing 'check-memory' publishes nothing and concludes 'failure' — 'engine/tests/test_slice032_scenarios.py' (FR-07, AC… (cut) (done)
- T20 [test] A failed save publishes nothing. At 09:00, a simulated run deploys through 'publish'. At 09:30, a simulated run with 'failing_steps=["save-memory"]' has the publish job skipped, so nothing is uploaded or published, and concludes 'failure'. The 09:00 run is the only one whose '("publish", "deploy")'… (cut) (done)
- T21 [test] A failed publish keeps the saved memory. Simulated 09:30 runs with 'failing_steps=["upload"]' and, separately, '["deploy"]' each have '("save", "save-memory")' succeeded, 'deploy' not succeeded, and conclusion 'failure'. No step of the publish job has an 'if' with 'always()' or 'failure()', 'contin… (cut) (done)
- T22 [test] A failed build saves nothing and publishes nothing. At 09:30, simulated runs with 'failing_steps=["build-feed"]' and, separately, '["build-page"]' have the save and publish jobs skipped, 'pass-memory' skipped and conclusion 'failure', and the 09:00 run is the only one deployed — 'engine/tests/test_… (cut) (done)
- T23 [test] The stored keys still reach only the feed-building step. Across every file from 'workflow_files()', the only step whose 'env' names any of 'SIGN_IN_KEYS' is 'refresh.yml' / 'refresh' / 'build-feed'. No step, job or workflow 'env' of the 'save', 'publish' or 'keepalive' jobs names 'secrets.' at all,… (cut) (done)
- T24 [test] The schedule, the guard, the queue and the keepalive still behave as before. A refresh started by hand at 01:00 EST ('due_decision' says true) runs and its '("publish", "deploy")' succeeds. A scheduled one at 02:00 EST runs no step outside 'guard'. The keepalive job needs only 'guard'; its checkout… (cut) (done)
- T25 [test] Every action, the new ones included, is fixed to an exact commit. 'PINNED' (imported from 'test_slice030_scenarios') lists 'actions/upload-artifact' v4 '&lt;redacted>' and 'actions/download-artifact' v4 '&lt;redacted>'. Every 'uses' line of 'refresh.yml' naming either is '&lt;action>@&lt;that commit> # v4', an… (cut) (done)
- T26 [test] One table-driven test runs all 512 cases of 'decision_matrix.cases'. They are made in the test by expanding the spec's ten rule rows, each "-" over Yes and No. The test asserts the totals R1: 128, R2: 64, R3: 32, R4: 16, R5: 8, R6: 4, R7: 4, R8: 128, R9: 64, R10: 64, and 512 cases with no condition… (cut) (done)
- T27 [impl] Lay out 'refresh.yml' as five jobs, keeping the triggers, the workflow 'concurrency', the workflow 'permissions: contents: read' and the 'guard' job unchanged: (done)
- T28 [test] Every other SLICE-004 and SLICE-030 workflow check still holds. Read with 'ast', the test functions of the seven SLICE-004 files are exactly 'SLICE004_TESTS' (imported from 'test_slice030_scenarios'). The test functions of 'test_slice030_scenarios.py', 'test_slice030_decision_matrix.py' and 'test_s… (cut) (done)
- R1-T01 [test] Refuse an unscoped http.extraheader (any letter case) before any request, with the spec's message (R9, FR-11, INV-04, AC-10) — 'engine/tests/test_slice032_sign_in_unscoped.py' (done)
- R1-T02 [impl] Make refresh-git.sh refuse the unscoped http.extraheader key, matched without regard to letter case (R9, FR-11, INV-04, AC-10) — '.github/scripts/refresh-git.sh' (done)
- R2-T01 [refactor] Move the copied slice-032 test scaffolding into one shared place and reuse it: import write_state and the state constants from test_slice004_state_branch, one check-state runner, one items.json plus hooks/pre-push builder, one expected Basic header helper, and one stand-in host starter shared by th… (cut) (done)
- R2-T02 [test] A workflow check that every job holding contents: write restores no cache: setup-uv must set enable-cache: false explicitly, and no actions/cache step or setup-python or setup-node cache setting appears; real refresh.yml passes, a copy without the setting is reported (INV-02) — 'engine/tests/test_s… (cut) (done)
- R2-T03 [impl] Add the cache-restore check to refresh_workflow.py and set enable-cache: false on setup-uv in the save job of refresh.yml (INV-02) — 'engine/tests/refresh_workflow.py', '.github/workflows/refresh.yml' (done)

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

### Run 1 of 3: FAIL_WITH_EVIDENCE

Review loop 0, at commit `8c6e01330c108759d53b34d22253c0f0c6465587`, recorded 2026-12-03T02:46:06+00:00. Test suite rerun by the verifier: failed.

- AC-01 (scenario): pass. Evidence: evidence/previous-1/workflow-run.log (SHA-256 `663a1bc86ab706dbdf5bfaea2eb159e81f5d04c3f322de99fec358e67c7a7cfb`).
- AC-02 (scenario): pass. Evidence: evidence/previous-1/workflow-run.log (SHA-256 `663a1bc86ab706dbdf5bfaea2eb159e81f5d04c3f322de99fec358e67c7a7cfb`).
- AC-03 (scenario): pass. Evidence: evidence/previous-1/workflow-run.log (SHA-256 `663a1bc86ab706dbdf5bfaea2eb159e81f5d04c3f322de99fec358e67c7a7cfb`).
- AC-04 (scenario): pass. Evidence: evidence/previous-1/check-state-run.log (SHA-256 `aa45a9e22eec9c0b742624eb1e578c5c404ea97bbf839abdaa711e7d868871c4`); evidence/previous-1/git-script-run.log (SHA-256 `4e3d16169af2518e60c5f4537ed744ce55c6100dfc0153d4c12998187faa8292`); evidence/previous-1/workflow-run.log (SHA-256 `663a1bc86ab706dbdf5bfaea2eb159e81f5d04c3f322de99fec358e67c7a7cfb`).
- AC-05 (scenario): pass. Evidence: evidence/previous-1/check-state-run.log (SHA-256 `aa45a9e22eec9c0b742624eb1e578c5c404ea97bbf839abdaa711e7d868871c4`); evidence/previous-1/workflow-run.log (SHA-256 `663a1bc86ab706dbdf5bfaea2eb159e81f5d04c3f322de99fec358e67c7a7cfb`).
- AC-06 (scenario): pass. Evidence: evidence/previous-1/check-state-run.log (SHA-256 `aa45a9e22eec9c0b742624eb1e578c5c404ea97bbf839abdaa711e7d868871c4`).
- AC-07 (scenario): pass. Evidence: evidence/previous-1/check-state-run.log (SHA-256 `aa45a9e22eec9c0b742624eb1e578c5c404ea97bbf839abdaa711e7d868871c4`).
- AC-08 (scenario): pass. Evidence: evidence/previous-1/git-script-run.log (SHA-256 `4e3d16169af2518e60c5f4537ed744ce55c6100dfc0153d4c12998187faa8292`).
- AC-09 (scenario): pass. Evidence: evidence/previous-1/git-script-run.log (SHA-256 `4e3d16169af2518e60c5f4537ed744ce55c6100dfc0153d4c12998187faa8292`).
- AC-10 (scenario): pass. Evidence: evidence/previous-1/git-script-run.log (SHA-256 `4e3d16169af2518e60c5f4537ed744ce55c6100dfc0153d4c12998187faa8292`).
- AC-11 (scenario): pass. Evidence: evidence/previous-1/git-script-run.log (SHA-256 `4e3d16169af2518e60c5f4537ed744ce55c6100dfc0153d4c12998187faa8292`).
- AC-12 (scenario): pass. Evidence: evidence/previous-1/workflow-run.log (SHA-256 `663a1bc86ab706dbdf5bfaea2eb159e81f5d04c3f322de99fec358e67c7a7cfb`).
- AC-13 (scenario): pass. Evidence: evidence/previous-1/workflow-run.log (SHA-256 `663a1bc86ab706dbdf5bfaea2eb159e81f5d04c3f322de99fec358e67c7a7cfb`).
- AC-14 (scenario): pass. Evidence: evidence/previous-1/workflow-run.log (SHA-256 `663a1bc86ab706dbdf5bfaea2eb159e81f5d04c3f322de99fec358e67c7a7cfb`).
- AC-15 (scenario): pass. Evidence: evidence/previous-1/workflow-run.log (SHA-256 `663a1bc86ab706dbdf5bfaea2eb159e81f5d04c3f322de99fec358e67c7a7cfb`).
- AC-16 (scenario): pass. Evidence: evidence/previous-1/git-script-run.log (SHA-256 `4e3d16169af2518e60c5f4537ed744ce55c6100dfc0153d4c12998187faa8292`); evidence/previous-1/workflow-run.log (SHA-256 `663a1bc86ab706dbdf5bfaea2eb159e81f5d04c3f322de99fec358e67c7a7cfb`).
- AC-17 (scenario): pass. Evidence: evidence/previous-1/workflow-run.log (SHA-256 `663a1bc86ab706dbdf5bfaea2eb159e81f5d04c3f322de99fec358e67c7a7cfb`).
- AC-18 (scenario): pass. Evidence: evidence/previous-1/ac18-run.log (SHA-256 `4fddd16d4d067e700570c90ab8aad643ead6e0ebb8d1fa6f426d234419354c96`).
- R1 (matrix rule): pass. Evidence: evidence/previous-1/workflow-run.log (SHA-256 `663a1bc86ab706dbdf5bfaea2eb159e81f5d04c3f322de99fec358e67c7a7cfb`).
- R2 (matrix rule): pass. Evidence: evidence/previous-1/check-state-run.log (SHA-256 `aa45a9e22eec9c0b742624eb1e578c5c404ea97bbf839abdaa711e7d868871c4`); evidence/previous-1/workflow-run.log (SHA-256 `663a1bc86ab706dbdf5bfaea2eb159e81f5d04c3f322de99fec358e67c7a7cfb`).
- R3 (matrix rule): pass. Evidence: evidence/previous-1/check-state-run.log (SHA-256 `aa45a9e22eec9c0b742624eb1e578c5c404ea97bbf839abdaa711e7d868871c4`).
- R4 (matrix rule): pass. Evidence: evidence/previous-1/check-state-run.log (SHA-256 `aa45a9e22eec9c0b742624eb1e578c5c404ea97bbf839abdaa711e7d868871c4`).
- R5 (matrix rule): pass. Evidence: evidence/previous-1/workflow-run.log (SHA-256 `663a1bc86ab706dbdf5bfaea2eb159e81f5d04c3f322de99fec358e67c7a7cfb`).
- R6 (matrix rule): pass. Evidence: evidence/previous-1/workflow-run.log (SHA-256 `663a1bc86ab706dbdf5bfaea2eb159e81f5d04c3f322de99fec358e67c7a7cfb`).
- R7 (matrix rule): pass. Evidence: evidence/previous-1/git-script-run.log (SHA-256 `4e3d16169af2518e60c5f4537ed744ce55c6100dfc0153d4c12998187faa8292`); evidence/previous-1/workflow-run.log (SHA-256 `663a1bc86ab706dbdf5bfaea2eb159e81f5d04c3f322de99fec358e67c7a7cfb`).
- R8 (matrix rule): pass. Evidence: evidence/previous-1/git-script-run.log (SHA-256 `4e3d16169af2518e60c5f4537ed744ce55c6100dfc0153d4c12998187faa8292`).
- R9 (matrix rule): fail. Spec expects refusal with 'refresh-git.sh: the checkout already holds a sign-in for origin; refusing to send a second one' whenever the checkout already holds a sign-in and a token &lt;redacted> given. Observed: with the unscoped setting git config http.extraheader 'Authorization: &lt;redacted> in the ch… (cut) Evidence: evidence/previous-1/git-script-run.log (SHA-256 `4e3d16169af2518e60c5f4537ed744ce55c6100dfc0153d4c12998187faa8292`).
- R10 (matrix rule): pass. Evidence: evidence/previous-1/git-script-run.log (SHA-256 `4e3d16169af2518e60c5f4537ed744ce55c6100dfc0153d4c12998187faa8292`).

Failures recorded by the verifier:

- R9 (matrix rule): Spec expects refusal with 'refresh-git.sh: the checkout already holds a sign-in for origin; refusing to send a second one' whenever the checkout already holds a sign-in and a token &lt;redacted> given. Observed: with the unscoped setting git config http.extraheader 'Authorization: &lt;r… (cut)
- The test suite fails when rerun in the cell (exit code 2); see evidence/test-suite.log.

Other evidence files from this run:

- evidence/previous-1/contract-check.log (SHA-256 `2113f9531954bcfe147cb19fce2c0219a71e6b2656c9679ba6719d1f3dddaab3`)
- evidence/previous-1/cs/art-big/items.json (SHA-256 `3ef3d0028d618888d8669e32983d2d1f605c03ffecfe14667fe55e901cc3f645`)
- evidence/previous-1/cs/art-big2/items.json (SHA-256 `3ef3d0028d618888d8669e32983d2d1f605c03ffecfe14667fe55e901cc3f645`)
- evidence/previous-1/cs/art-bigbad/items.json (SHA-256 `7ea494c190b765fa1655ffd70dc42c7d04a5906ba89fd27f84f0e7bd14b18c14`)
- evidence/previous-1/cs/art-bigextra/b.txt (SHA-256 `2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881`)
- evidence/previous-1/cs/art-bigextra/items.json (SHA-256 `3ef3d0028d618888d8669e32983d2d1f605c03ffecfe14667fe55e901cc3f645`)
- evidence/previous-1/cs/art-exact/items.json (SHA-256 `865f61e9dce09fdb6d09aba2d56b191e592d4264974ba57663212497d25eba52`)
- evidence/previous-1/cs/art-extra/hooks/pre-push (SHA-256 `c2955bee1e7f5a5734bf8066498dca2d1a0992fe252de86322d7f232b3ac62ef`)
- evidence/previous-1/cs/art-extra/items.json (SHA-256 `94f741da62a049c1d90e67f6fe154d3607083d3169280fda0bf1acfdbce455ab`)
- evidence/previous-1/cs/art-extra2/items.json (SHA-256 `94f741da62a049c1d90e67f6fe154d3607083d3169280fda0bf1acfdbce455ab`)
- evidence/previous-1/cs/art-extra2/notes.txt (SHA-256 `2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881`)
- evidence/previous-1/cs/art-link/items.json (SHA-256 `94f741da62a049c1d90e67f6fe154d3607083d3169280fda0bf1acfdbce455ab`)
- evidence/previous-1/cs/art-nobudget/items.json (SHA-256 `9eee2c23a66fb2e6e31a3794e74eb254d63a86dc0c79b0e95d2b2c28ff867e90`)
- evidence/previous-1/cs/art-v0/items.json (SHA-256 `5d2f9a2d1fed2742c527f2ebe668b6c98ab1fba3caf8d4148f81716493b1e72d`)
- evidence/previous-1/cs/art-v1/items.json (SHA-256 `a755e93b7c08e7e1c2bbb89c8dd5fd870a089c8c447a1121f34055acb8e7099f`)
- evidence/previous-1/cs/art-v2/items.json (SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`)
- evidence/previous-1/cs/art-v3/items.json (SHA-256 `a2e0856f2b81f15023f1029fffa3b11fff6940bd8dfb80c23b51af5797370109`)
- evidence/previous-1/cs/art-v4/items.json (SHA-256 `0c49e43cf6643cffa407a26b0a217d247175327dd82687f7c6c7ab44a57e008d`)
- evidence/previous-1/cs/art-v5/items.json (SHA-256 `9323a9142643f8aab09b427400e161d22b94292ae30359f5c3ce5507d4ce89ac`)
- evidence/previous-1/cs/art-v6/items.json (SHA-256 `1ce56ca104d591850b81cb8e6dac9714839a619d487ee268d5fbef10a5db0a54`)
- evidence/previous-1/cs/art-v7/items.json (SHA-256 `4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945`)
- evidence/previous-1/cs/art-v8/items.json (SHA-256 `8efe1dc5e6d067006340ccf92f8946ce47f925542c8685bfd926a2b7fadcc66b`)
- evidence/previous-1/cs/art-valid/items.json (SHA-256 `94f741da62a049c1d90e67f6fe154d3607083d3169280fda0bf1acfdbce455ab`)
- evidence/previous-1/cs/art-valid2/items.json (SHA-256 `94f741da62a049c1d90e67f6fe154d3607083d3169280fda0bf1acfdbce455ab`)
- evidence/previous-1/cs/art-wrongname/state.json (SHA-256 `94f741da62a049c1d90e67f6fe154d3607083d3169280fda0bf1acfdbce455ab`)
- evidence/previous-1/cs/out-AC-05 extra file.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-AC-06 5000001 bytes.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-AC-07 no budget record.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-R2 empty folder.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-R2 items.json is a folder.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-R2 items.json is a symlink.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-R2 missing folder.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-R2 second file notes.txt.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-R2 wrong name.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-R3 order: extra file beats oversize.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-R3 oversized and not JSON: size decided first.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-R4 array not object.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-R4 bad item id.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-R4 empty file.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-R4 extra top-level key.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-R4 invalid UTF-8.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-R4 no last_refresh.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-R4 not JSON.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-R4 score 101.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-R4 wrong version.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-1/cs/out-exact.json (SHA-256 `865f61e9dce09fdb6d09aba2d56b191e592d4264974ba57663212497d25eba52`)
- evidence/previous-1/cs/out-valid.json (SHA-256 `94f741da62a049c1d90e67f6fe154d3607083d3169280fda0bf1acfdbce455ab`)
- evidence/previous-1/cs/target.json (SHA-256 `94f741da62a049c1d90e67f6fe154d3607083d3169280fda0bf1acfdbce455ab`)
- evidence/previous-1/driver_ac18.py (SHA-256 `d970cfdecef0ab88cf5fc9b7d79625b377ab2ebadefe4ea57fa368c9f1ad0176`)
- evidence/previous-1/driver_check_state.py (SHA-256 `faad0c23bf11094e56c81632d8c43ddd23625fcd5540adf9fb8964236114a2dd`)
- evidence/previous-1/driver_git_script.py (SHA-256 `362a946fcce7819db705ffd7c54bb44a2e34531596b7138205c6f625c67355a6`)
- evidence/previous-1/driver_merge_exit_codes.py (SHA-256 `688b0250c07dd7683e169e9feab04c6b0ee1a5429b7cda661b6c675a520b21a3`)
- evidence/previous-1/driver_workflow.py (SHA-256 `d33517a65b68b59aed84ac10d55b9515debe46ab34433d35b646b51bbe729f83`)
- evidence/previous-1/exit-codes-check-state.json (SHA-256 `52c1995e6cbc8f43b95c2f1efaf7516212cf6d313fad87fb792b09d4e551732c`)
- evidence/previous-1/exit-codes-git.json (SHA-256 `ffddb8d780586d07b80ae394d393438a1ab7bab6f57d5d5cf330db8816387c67`)
- evidence/previous-1/exit-codes-merge.log (SHA-256 `1cc0e6378a31cb6c008eadad8b502bfcf0f95b4f74ecc5824b5bef6e375a38f7`)
- evidence/previous-1/exit-codes.json (SHA-256 `190cf9627dfa654083711251c196a1d19b3fb921d4fa1ae0350ab8ae82630ef8`)
- evidence/previous-1/findings.md (SHA-256 `1365f77a6a109ab0e262e0b401b1373ed9313b257ca2fe1273e3aad1150adb38`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/HEAD (SHA-256 `28d25bf82af4c0e2b72f50959b2beb859e3e60b9630a5e8c603dad4ddb2b6e80`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/config (SHA-256 `e93a85a16dda7874bbdd462f53467474d4b2e282751e769a29dabb1181312cd8`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/post-checkout (SHA-256 `8cdd5b688438d3b8ff38aefae6020775b8e2f05916a0ddc337feaecc66f077cb`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/post-commit (SHA-256 `e10484f8f2e6d6e5370ed2f3eefdbb266863e06b264b174fe1b39ea42be5ee6a`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/post-merge (SHA-256 `d37d0177feb8041c5bff934c9c5676f4b1ce845e9772acd6e2c80787e42f9e03`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/pre-commit (SHA-256 `f1602d8cb22b2baf2c5b913d163604ee5fa47ac24720b328072c2fef43337567`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/pre-push (SHA-256 `ccc2ac864a7b47a1c6f50ee154e6a4c11f4f0efa6b32f1d1b7d7afdb7530f1f7`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/reference-transaction (SHA-256 `3049cea65aa2e4e8a56f4f8a2eddebc9178a349579efc483f4652c316da60f5b`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/index (SHA-256 `72d16961f68e682d0f3ec92246dd33e43132acd9cc36c574c123ba31554e7967`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/logs/HEAD (SHA-256 `b5ccfdfbbf1b609b4f99bd049be68ce7ca9096b2bf248d7b2823541b343d6f12`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/logs/refs/heads/main (SHA-256 `b5ccfdfbbf1b609b4f99bd049be68ce7ca9096b2bf248d7b2823541b343d6f12`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/logs/refs/remotes/origin/HEAD (SHA-256 `b5ccfdfbbf1b609b4f99bd049be68ce7ca9096b2bf248d7b2823541b343d6f12`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/objects/1e/&lt;redacted> (SHA-256 `eea63587a34471c3d8269944202cc7d00db0e00daa649f09773124a31d212b06`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/objects/1f/&lt;redacted> (SHA-256 `a12b5d566433e1653a43dabcba20d297c060593c93ffa297ebae7738ee9fcf86`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/objects/46/&lt;redacted> (SHA-256 `6bbb311e8d43053a2e2e63abb1abf2e18f6ce0af011a317e63579e051d63eebb`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/objects/a0/&lt;redacted> (SHA-256 `83e863826328bb39b47485a0a31005ac2d28009c008f1d11f449c4925ea097a0`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/objects/a8/&lt;redacted> (SHA-256 `2477ac354c9f15018424c3f6dfcf9656a770109874a6aca6dfde4a7667a03a2e`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/objects/d1/&lt;redacted> (SHA-256 `766e0a68f730088c9d42ffbbaf22bb4fca7a39f0aff57a8cfa35ace20b4bcada`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/objects/e7/&lt;redacted> (SHA-256 `583d65c7c1b8877d94cc85d50abb0178bdb9412479d5943813072cffd27b31c8`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/packed-refs (SHA-256 `4a7b26c4c9e9fd167b6a5bb7589d7d942d14f08877f10dbcdd8dc19232c9e516`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/refs/heads/main (SHA-256 `83721036d284b6e395a323ad748b5d61d768610e6cae0c7e1d6ec74875ea02a7`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/.git/refs/remotes/origin/HEAD (SHA-256 `2bb6a24aa0fc6c484100f5d51a29bbad841cd2c755f5d93faa204e5dbb4eb2b4`)
- evidence/previous-1/gitwork/ac08-default/ac08-default-control/README.md (SHA-256 `0e02decaecf3c1dc396259babd3312688650a17b4ef9237b5edfd05242970afd`)
- evidence/previous-1/gitwork/ac08-default/origin.git/HEAD (SHA-256 `28d25bf82af4c0e2b72f50959b2beb859e3e60b9630a5e8c603dad4ddb2b6e80`)
- evidence/previous-1/gitwork/ac08-default/origin.git/config (SHA-256 `9f5b07f8475245a1313b76fa806166668a07798de51657e4b81f533b932a7e53`)
- evidence/previous-1/gitwork/ac08-default/origin.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/previous-1/gitwork/ac08-default/origin.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/previous-1/gitwork/ac08-default/origin.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/previous-1/gitwork/ac08-default/origin.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/previous-1/gitwork/ac08-default/origin.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/previous-1/gitwork/ac08-default/origin.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/previous-1/gitwork/ac08-default/origin.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/previous-1/gitwork/ac08-default/origin.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/previous-1/gitwork/ac08-default/origin.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/previous-1/gitwork/ac08-default/origin.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/previous-1/gitwork/ac08-default/origin.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/previous-1/gitwork/ac08-default/origin.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/previous-1/gitwork/ac08-default/origin.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/previous-1/gitwork/ac08-default/origin.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/previous-1/gitwork/ac08-default/origin.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/previous-1/gitwork/ac08-default/origin.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/previous-1/gitwork/ac08-default/origin.git/objects/07/&lt;redacted> (SHA-256 `079f1bdabc291e37d2dd4d739c68befb5836f0d0ffb306ee9fd9e81378670d18`)
- evidence/previous-1/gitwork/ac08-default/origin.git/objects/1e/&lt;redacted> (SHA-256 `eea63587a34471c3d8269944202cc7d00db0e00daa649f09773124a31d212b06`)
- evidence/previous-1/gitwork/ac08-default/origin.git/objects/1f/&lt;redacted> (SHA-256 `a12b5d566433e1653a43dabcba20d297c060593c93ffa297ebae7738ee9fcf86`)
- evidence/previous-1/gitwork/ac08-default/origin.git/objects/40/&lt;redacted> (SHA-256 `50c8122d989165dede030c8b4ae343bd5d75557aecd213c8f4619111abe6fcd9`)
- evidence/previous-1/gitwork/ac08-default/origin.git/objects/46/&lt;redacted> (SHA-256 `6bbb311e8d43053a2e2e63abb1abf2e18f6ce0af011a317e63579e051d63eebb`)
- evidence/previous-1/gitwork/ac08-default/origin.git/objects/69/&lt;redacted> (SHA-256 `5834a4346f92e5c8901e96792fb09b17694a233b81a93c52180c15d3f465162b`)
- evidence/previous-1/gitwork/ac08-default/origin.git/objects/71/&lt;redacted> (SHA-256 `509a0b861e63364be061a5953ec8521a8f20ffc9be3c2897cc9c6420bb27a50c`)
- evidence/previous-1/gitwork/ac08-default/origin.git/objects/94/&lt;redacted> (SHA-256 `e2c34afb54505fa75ecacd94d973a01b8af15e7c75505426df57762ffc3f1127`)
- evidence/previous-1/gitwork/ac08-default/origin.git/objects/a0/&lt;redacted> (SHA-256 `83e863826328bb39b47485a0a31005ac2d28009c008f1d11f449c4925ea097a0`)
- evidence/previous-1/gitwork/ac08-default/origin.git/objects/a8/&lt;redacted> (SHA-256 `2477ac354c9f15018424c3f6dfcf9656a770109874a6aca6dfde4a7667a03a2e`)
- evidence/previous-1/gitwork/ac08-default/origin.git/objects/ca/&lt;redacted> (SHA-256 `abba82cf44693ff291e11c0807ecf2af39935bb03459615459e99a429b2731fa`)
- evidence/previous-1/gitwork/ac08-default/origin.git/objects/d1/&lt;redacted> (SHA-256 `766e0a68f730088c9d42ffbbaf22bb4fca7a39f0aff57a8cfa35ace20b4bcada`)
- evidence/previous-1/gitwork/ac08-default/origin.git/objects/dd/&lt;redacted> (SHA-256 `4588d42ec35067e2cd62984aa62130b59496d11dfe2fafb201f2f44aa9e0e53f`)
- evidence/previous-1/gitwork/ac08-default/origin.git/objects/e7/&lt;redacted> (SHA-256 `583d65c7c1b8877d94cc85d50abb0178bdb9412479d5943813072cffd27b31c8`)
- evidence/previous-1/gitwork/ac08-default/origin.git/objects/f1/&lt;redacted> (SHA-256 `8b9913d8c6c8279095a4224a2f4303a17558146ea4924c43f9fb76a460387c39`)
- evidence/previous-1/gitwork/ac08-default/origin.git/refs/heads/data (SHA-256 `1ae13ae983a0bec89a737c7709b96bf6fc7dd137535677a4ad4b93bd3074c500`)
- evidence/previous-1/gitwork/ac08-default/origin.git/refs/heads/main (SHA-256 `99ebe41aa63d69b300297249b974ec63eb73e0bf659877582f34f8f75bb3bdee`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/COMMIT_EDITMSG (SHA-256 `7b947057885e8312449da11560aa3f84eadef84119b5c2b5983035ae802861d1`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/HEAD (SHA-256 `eb8a967779fc293177c3298e9b901518ba501926cc99fdc8bafa9fd120bea715`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/config (SHA-256 `e93a85a16dda7874bbdd462f53467474d4b2e282751e769a29dabb1181312cd8`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/index (SHA-256 `cb3c062376c2bd4776f9c0e601319742593af01a647ce1d28bf65ae44506fc6b`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/logs/HEAD (SHA-256 `b92d44fe7b7b901c7f0cfd829be3a320b773e1c7e4c0e1a813944324a26cae11`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/logs/refs/heads/data (SHA-256 `b4dcc3872429bf30c7a9030f9673bbee6ffbdfc3fec0efaa9a828f411286d989`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/logs/refs/heads/main (SHA-256 `b5ccfdfbbf1b609b4f99bd049be68ce7ca9096b2bf248d7b2823541b343d6f12`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/logs/refs/remotes/origin/HEAD (SHA-256 `b5ccfdfbbf1b609b4f99bd049be68ce7ca9096b2bf248d7b2823541b343d6f12`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/logs/refs/remotes/origin/data (SHA-256 `6bc50ea2e007eff49270b4558242590f79518244976b45ddadea2caff5ebf453`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/objects/1e/&lt;redacted> (SHA-256 `eea63587a34471c3d8269944202cc7d00db0e00daa649f09773124a31d212b06`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/objects/1f/&lt;redacted> (SHA-256 `a12b5d566433e1653a43dabcba20d297c060593c93ffa297ebae7738ee9fcf86`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/objects/46/&lt;redacted> (SHA-256 `6bbb311e8d43053a2e2e63abb1abf2e18f6ce0af011a317e63579e051d63eebb`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/objects/a0/&lt;redacted> (SHA-256 `83e863826328bb39b47485a0a31005ac2d28009c008f1d11f449c4925ea097a0`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/objects/a8/&lt;redacted> (SHA-256 `2477ac354c9f15018424c3f6dfcf9656a770109874a6aca6dfde4a7667a03a2e`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/objects/d1/&lt;redacted> (SHA-256 `766e0a68f730088c9d42ffbbaf22bb4fca7a39f0aff57a8cfa35ace20b4bcada`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/objects/e7/&lt;redacted> (SHA-256 `583d65c7c1b8877d94cc85d50abb0178bdb9412479d5943813072cffd27b31c8`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/packed-refs (SHA-256 `197a6bdd3b78ce3d3fadc330ce7051867c0dc246dfc2515ad5fed9bd01fd8e51`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/refs/heads/data (SHA-256 `237f33602b358cd5ec6b28976acdb6c2e07717c086f2fb5dd654f07e502041b4`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/refs/heads/main (SHA-256 `83721036d284b6e395a323ad748b5d61d768610e6cae0c7e1d6ec74875ea02a7`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/refs/remotes/origin/HEAD (SHA-256 `2bb6a24aa0fc6c484100f5d51a29bbad841cd2c755f5d93faa204e5dbb4eb2b4`)
- evidence/previous-1/gitwork/ac08-default/seeder/.git/refs/remotes/origin/data (SHA-256 `237f33602b358cd5ec6b28976acdb6c2e07717c086f2fb5dd654f07e502041b4`)
- evidence/previous-1/gitwork/ac08-default/seeder/state/items.json (SHA-256 `d9d20502a6eb0e7b4744da8c60a66b85c2c4b17f186865be46a2dc1b6a1e5df8`)
- evidence/previous-1/gitwork/ac08-default/work/.git/COMMIT_EDITMSG (SHA-256 `006f086dd09ea507ff3cc7a08c34b8f77c1ae9d55a8900eaf019ac84898640fe`)
- evidence/previous-1/gitwork/ac08-default/work/.git/FETCH_HEAD (SHA-256 `3545364ab7ebeea02994ab439135993bccc79031491c4f95abbb2b75fc60e982`)
- evidence/previous-1/gitwork/ac08-default/work/.git/HEAD (SHA-256 `28d25bf82af4c0e2b72f50959b2beb859e3e60b9630a5e8c603dad4ddb2b6e80`)
- evidence/previous-1/gitwork/ac08-default/work/.git/config (SHA-256 `d04508fb9b7348eca1e276b07cb511c504edec9b55c06d5c169643a827c3ef60`)
- evidence/previous-1/gitwork/ac08-default/work/.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/post-checkout (SHA-256 `8cdd5b688438d3b8ff38aefae6020775b8e2f05916a0ddc337feaecc66f077cb`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/post-commit (SHA-256 `e10484f8f2e6d6e5370ed2f3eefdbb266863e06b264b174fe1b39ea42be5ee6a`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/post-merge (SHA-256 `d37d0177feb8041c5bff934c9c5676f4b1ce845e9772acd6e2c80787e42f9e03`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/pre-commit (SHA-256 `f1602d8cb22b2baf2c5b913d163604ee5fa47ac24720b328072c2fef43337567`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/pre-push (SHA-256 `ccc2ac864a7b47a1c6f50ee154e6a4c11f4f0efa6b32f1d1b7d7afdb7530f1f7`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/reference-transaction (SHA-256 `3049cea65aa2e4e8a56f4f8a2eddebc9178a349579efc483f4652c316da60f5b`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/previous-1/gitwork/ac08-default/work/.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/previous-1/gitwork/ac08-default/work/.git/index (SHA-256 `39406154feb7d36f96db6574e5f9d5c07bde870f7c382f7b20329bf88ceabe80`)
- evidence/previous-1/gitwork/ac08-default/work/.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/previous-1/gitwork/ac08-default/work/.git/logs/HEAD (SHA-256 `a79d0fbc81b532e5db964c2b820bafb33e58b23e763c6f804095f11bc10eb726`)
- evidence/previous-1/gitwork/ac08-default/work/.git/logs/refs/heads/main (SHA-256 `a79d0fbc81b532e5db964c2b820bafb33e58b23e763c6f804095f11bc10eb726`)
- evidence/previous-1/gitwork/ac08-default/work/.git/logs/refs/remotes/origin/data (SHA-256 `73b34a9ae9b8b040b541e4478733f67712ebc02adea100f8e9cf969a9ab6d229`)
- evidence/previous-1/gitwork/ac08-default/work/.git/logs/refs/remotes/origin/main (SHA-256 `a72b165bf575176a535a84f9ab7be560491bae8451ec470808d2d3582207cd1c`)
- evidence/previous-1/gitwork/ac08-default/work/.git/objects/07/&lt;redacted> (SHA-256 `079f1bdabc291e37d2dd4d739c68befb5836f0d0ffb306ee9fd9e81378670d18`)
- evidence/previous-1/gitwork/ac08-default/work/.git/objects/1e/&lt;redacted> (SHA-256 `eea63587a34471c3d8269944202cc7d00db0e00daa649f09773124a31d212b06`)
- evidence/previous-1/gitwork/ac08-default/work/.git/objects/1f/&lt;redacted> (SHA-256 `a12b5d566433e1653a43dabcba20d297c060593c93ffa297ebae7738ee9fcf86`)
- evidence/previous-1/gitwork/ac08-default/work/.git/objects/40/&lt;redacted> (SHA-256 `50c8122d989165dede030c8b4ae343bd5d75557aecd213c8f4619111abe6fcd9`)
- evidence/previous-1/gitwork/ac08-default/work/.git/objects/46/&lt;redacted> (SHA-256 `6bbb311e8d43053a2e2e63abb1abf2e18f6ce0af011a317e63579e051d63eebb`)
- evidence/previous-1/gitwork/ac08-default/work/.git/objects/69/&lt;redacted> (SHA-256 `5834a4346f92e5c8901e96792fb09b17694a233b81a93c52180c15d3f465162b`)
- evidence/previous-1/gitwork/ac08-default/work/.git/objects/71/&lt;redacted> (SHA-256 `509a0b861e63364be061a5953ec8521a8f20ffc9be3c2897cc9c6420bb27a50c`)
- evidence/previous-1/gitwork/ac08-default/work/.git/objects/94/&lt;redacted> (SHA-256 `e2c34afb54505fa75ecacd94d973a01b8af15e7c75505426df57762ffc3f1127`)
- evidence/previous-1/gitwork/ac08-default/work/.git/objects/a0/&lt;redacted> (SHA-256 `83e863826328bb39b47485a0a31005ac2d28009c008f1d11f449c4925ea097a0`)
- evidence/previous-1/gitwork/ac08-default/work/.git/objects/a8/&lt;redacted> (SHA-256 `2477ac354c9f15018424c3f6dfcf9656a770109874a6aca6dfde4a7667a03a2e`)
- evidence/previous-1/gitwork/ac08-default/work/.git/objects/ca/&lt;redacted> (SHA-256 `abba82cf44693ff291e11c0807ecf2af39935bb03459615459e99a429b2731fa`)
- evidence/previous-1/gitwork/ac08-default/work/.git/objects/d1/&lt;redacted> (SHA-256 `766e0a68f730088c9d42ffbbaf22bb4fca7a39f0aff57a8cfa35ace20b4bcada`)
- evidence/previous-1/gitwork/ac08-default/work/.git/objects/dd/&lt;redacted> (SHA-256 `4588d42ec35067e2cd62984aa62130b59496d11dfe2fafb201f2f44aa9e0e53f`)
- evidence/previous-1/gitwork/ac08-default/work/.git/objects/e7/&lt;redacted> (SHA-256 `583d65c7c1b8877d94cc85d50abb0178bdb9412479d5943813072cffd27b31c8`)
- evidence/previous-1/gitwork/ac08-default/work/.git/objects/f1/&lt;redacted> (SHA-256 `8b9913d8c6c8279095a4224a2f4303a17558146ea4924c43f9fb76a460387c39`)
- evidence/previous-1/gitwork/ac08-default/work/.git/refs/heads/main (SHA-256 `99ebe41aa63d69b300297249b974ec63eb73e0bf659877582f34f8f75bb3bdee`)
- evidence/previous-1/gitwork/ac08-default/work/.git/refs/remotes/origin/data (SHA-256 `1ae13ae983a0bec89a737c7709b96bf6fc7dd137535677a4ad4b93bd3074c500`)
- evidence/previous-1/gitwork/ac08-default/work/.git/refs/remotes/origin/main (SHA-256 `99ebe41aa63d69b300297249b974ec63eb73e0bf659877582f34f8f75bb3bdee`)
- evidence/previous-1/gitwork/ac08-default/work/.git/shallow (SHA-256 `237f33602b358cd5ec6b28976acdb6c2e07717c086f2fb5dd654f07e502041b4`)
- evidence/previous-1/gitwork/ac08-default/work/.github/heartbeat (SHA-256 `ff4e100700584c6328e6fb010466365ba1007de17d7cfa03648cd196cb3ceb19`)
- evidence/previous-1/gitwork/ac08-default/work/README.md (SHA-256 `0e02decaecf3c1dc396259babd3312688650a17b4ef9237b5edfd05242970afd`)
- evidence/previous-1/gitwork/ac08-default/work/state/items.json (SHA-256 `504c4832f391481596d0de1677e04235c025e393da3482d56df4cf5fe7bf3c31`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/HEAD (SHA-256 `28d25bf82af4c0e2b72f50959b2beb859e3e60b9630a5e8c603dad4ddb2b6e80`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/config (SHA-256 `87b20719db7e9fed0d82c2467f4110e4f926d0cab8755dd6a3445937be98adcd`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/post-checkout (SHA-256 `3f9e661dd69cfbaeb339c723bacfc2acf5e7ea7e8ae967e123b36a3cefd43923`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/post-commit (SHA-256 `94c2abed62ee7ea3fb21a743574bfa3dc996d156c26bb29db207d708ce9778c0`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/post-merge (SHA-256 `42deac9a693639913f18019c331d519b2ba40acbf43692b82393c76ab31f0000`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/pre-commit (SHA-256 `315cb1c18ca7504afe283b79494034711698c04bad75e4334e1b62812b3c0167`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/pre-push (SHA-256 `c445397d24562a03f7d1fc4716de5cd919942fa003ccb6e171addfca86522caa`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/reference-transaction (SHA-256 `6e37048ab3555ee0a1e0cac1c12223e6a5a2e12b2ed1c5cf4b2b6ef2b0bdb604`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/index (SHA-256 `ad4f1d4d23092a642177ffea3af90923584fe9b6db28f34c20dcf6cd0dee80bd`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/logs/HEAD (SHA-256 `d31feef9ccdf495e1a9d140816bda19c39b31833418e54bf80db3b4280afc163`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/logs/refs/heads/main (SHA-256 `d31feef9ccdf495e1a9d140816bda19c39b31833418e54bf80db3b4280afc163`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/logs/refs/remotes/origin/HEAD (SHA-256 `d31feef9ccdf495e1a9d140816bda19c39b31833418e54bf80db3b4280afc163`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/objects/1e/&lt;redacted> (SHA-256 `eea63587a34471c3d8269944202cc7d00db0e00daa649f09773124a31d212b06`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/objects/1f/&lt;redacted> (SHA-256 `a12b5d566433e1653a43dabcba20d297c060593c93ffa297ebae7738ee9fcf86`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/objects/31/&lt;redacted> (SHA-256 `68b8b49a3b63333ef0e73033a1c5902dee203f9e895be488bf792f349095748a`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/objects/a0/&lt;redacted> (SHA-256 `83e863826328bb39b47485a0a31005ac2d28009c008f1d11f449c4925ea097a0`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/objects/a8/&lt;redacted> (SHA-256 `2477ac354c9f15018424c3f6dfcf9656a770109874a6aca6dfde4a7667a03a2e`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/objects/d1/&lt;redacted> (SHA-256 `766e0a68f730088c9d42ffbbaf22bb4fca7a39f0aff57a8cfa35ace20b4bcada`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/objects/e7/&lt;redacted> (SHA-256 `583d65c7c1b8877d94cc85d50abb0178bdb9412479d5943813072cffd27b31c8`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/packed-refs (SHA-256 `dd19f41add70e87650287e092d7629349f3a3f1da7a9a33a9dfa9b4a45473443`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/refs/heads/main (SHA-256 `83721036d284b6e395a323ad748b5d61d768610e6cae0c7e1d6ec74875ea02a7`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/.git/refs/remotes/origin/HEAD (SHA-256 `2bb6a24aa0fc6c484100f5d51a29bbad841cd2c755f5d93faa204e5dbb4eb2b4`)
- evidence/previous-1/gitwork/ac08-hookspath/ac08-hookspath-control/README.md (SHA-256 `0e02decaecf3c1dc396259babd3312688650a17b4ef9237b5edfd05242970afd`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/HEAD (SHA-256 `28d25bf82af4c0e2b72f50959b2beb859e3e60b9630a5e8c603dad4ddb2b6e80`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/config (SHA-256 `9f5b07f8475245a1313b76fa806166668a07798de51657e4b81f533b932a7e53`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/objects/07/&lt;redacted> (SHA-256 `079f1bdabc291e37d2dd4d739c68befb5836f0d0ffb306ee9fd9e81378670d18`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/objects/1e/&lt;redacted> (SHA-256 `eea63587a34471c3d8269944202cc7d00db0e00daa649f09773124a31d212b06`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/objects/1f/&lt;redacted> (SHA-256 `a12b5d566433e1653a43dabcba20d297c060593c93ffa297ebae7738ee9fcf86`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/objects/31/&lt;redacted> (SHA-256 `98889f977f926e4399d6669605833db12d6ff4d45d0208dd921688aab243cfb9`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/objects/31/&lt;redacted> (SHA-256 `68b8b49a3b63333ef0e73033a1c5902dee203f9e895be488bf792f349095748a`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/objects/69/&lt;redacted> (SHA-256 `5834a4346f92e5c8901e96792fb09b17694a233b81a93c52180c15d3f465162b`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/objects/71/&lt;redacted> (SHA-256 `509a0b861e63364be061a5953ec8521a8f20ffc9be3c2897cc9c6420bb27a50c`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/objects/76/&lt;redacted> (SHA-256 `5fbb3e8906b76e28eb52c2bfcec95ebd59837eadd9f3d75fddfb79ae14e3e65a`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/objects/94/&lt;redacted> (SHA-256 `e2c34afb54505fa75ecacd94d973a01b8af15e7c75505426df57762ffc3f1127`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/objects/a0/&lt;redacted> (SHA-256 `83e863826328bb39b47485a0a31005ac2d28009c008f1d11f449c4925ea097a0`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/objects/a8/&lt;redacted> (SHA-256 `2477ac354c9f15018424c3f6dfcf9656a770109874a6aca6dfde4a7667a03a2e`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/objects/ca/&lt;redacted> (SHA-256 `abba82cf44693ff291e11c0807ecf2af39935bb03459615459e99a429b2731fa`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/objects/d1/&lt;redacted> (SHA-256 `766e0a68f730088c9d42ffbbaf22bb4fca7a39f0aff57a8cfa35ace20b4bcada`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/objects/e7/&lt;redacted> (SHA-256 `583d65c7c1b8877d94cc85d50abb0178bdb9412479d5943813072cffd27b31c8`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/objects/f1/&lt;redacted> (SHA-256 `8b9913d8c6c8279095a4224a2f4303a17558146ea4924c43f9fb76a460387c39`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/refs/heads/data (SHA-256 `10c2ac8ce3c758a6fdc3b7cb9d5cc1ed20e03bc38fda5676a2fcf8da1fb93424`)
- evidence/previous-1/gitwork/ac08-hookspath/origin.git/refs/heads/main (SHA-256 `707f72ce282e81ba9ecd89cb55598cb0a870ccdc3ff14ddc6657b157d4be1e6a`)
- evidence/previous-1/gitwork/ac08-hookspath/seeder/.git/COMMIT_EDITMSG (SHA-256 `7b947057885e8312449da11560aa3f84eadef84119b5c2b5983035ae802861d1`)
- evidence/previous-1/gitwork/ac08-hookspath/seeder/.git/HEAD (SHA-256 `eb8a967779fc293177c3298e9b901518ba501926cc99fdc8bafa9fd120bea715`)
- evidence/previous-1/gitwork/ac08-hookspath/seeder/.git/config (SHA-256 `87b20719db7e9fed0d82c2467f4110e4f926d0cab8755dd6a3445937be98adcd`)
- 987 more files not listed here; every one is in the archive.

### Run 2 of 3: PASS

Review loop 1, at commit `59d03b235fc67835ead554c59ebf41bda098e665`, recorded 2026-12-03T02:58:13+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/previous-2/workflow-run.log (SHA-256 `621e9a0bc15fc4cc9e4c346109a75f7541a75d13228cf4e5d320da350146d8ad`).
- AC-02 (scenario): pass. Evidence: evidence/previous-2/workflow-run.log (SHA-256 `621e9a0bc15fc4cc9e4c346109a75f7541a75d13228cf4e5d320da350146d8ad`).
- AC-03 (scenario): pass. Evidence: evidence/previous-2/workflow-run.log (SHA-256 `621e9a0bc15fc4cc9e4c346109a75f7541a75d13228cf4e5d320da350146d8ad`).
- AC-04 (scenario): pass. Evidence: evidence/previous-2/check-state-run.log (SHA-256 `ad6e5ca9e03032165cddf608372fcf9789194c9b39608b4790d4a03f5d27333b`); evidence/previous-2/workflow-run.log (SHA-256 `621e9a0bc15fc4cc9e4c346109a75f7541a75d13228cf4e5d320da350146d8ad`).
- AC-05 (scenario): pass. Evidence: evidence/previous-2/check-state-run.log (SHA-256 `ad6e5ca9e03032165cddf608372fcf9789194c9b39608b4790d4a03f5d27333b`).
- AC-06 (scenario): pass. Evidence: evidence/previous-2/check-state-run.log (SHA-256 `ad6e5ca9e03032165cddf608372fcf9789194c9b39608b4790d4a03f5d27333b`).
- AC-07 (scenario): pass. Evidence: evidence/previous-2/check-state-run.log (SHA-256 `ad6e5ca9e03032165cddf608372fcf9789194c9b39608b4790d4a03f5d27333b`).
- AC-08 (scenario): pass. Evidence: evidence/previous-2/git-script-run.log (SHA-256 `1a7edfe8c8e705d28b138e0b9ec1bd8c8fe175634bc17305d79293a4913689b1`).
- AC-09 (scenario): pass. Evidence: evidence/previous-2/git-script-run.log (SHA-256 `1a7edfe8c8e705d28b138e0b9ec1bd8c8fe175634bc17305d79293a4913689b1`).
- AC-10 (scenario): pass. Evidence: evidence/previous-2/git-script-run.log (SHA-256 `1a7edfe8c8e705d28b138e0b9ec1bd8c8fe175634bc17305d79293a4913689b1`); evidence/previous-2/r9-run.log (SHA-256 `4e79bc25931ccb4fa5444c7e89541f3d5b0897598793531723df1c15ad633c21`).
- AC-11 (scenario): pass. Evidence: evidence/previous-2/git-script-run.log (SHA-256 `1a7edfe8c8e705d28b138e0b9ec1bd8c8fe175634bc17305d79293a4913689b1`).
- AC-12 (scenario): pass. Evidence: evidence/previous-2/workflow-run.log (SHA-256 `621e9a0bc15fc4cc9e4c346109a75f7541a75d13228cf4e5d320da350146d8ad`).
- AC-13 (scenario): pass. Evidence: evidence/previous-2/workflow-run.log (SHA-256 `621e9a0bc15fc4cc9e4c346109a75f7541a75d13228cf4e5d320da350146d8ad`).
- AC-14 (scenario): pass. Evidence: evidence/previous-2/workflow-run.log (SHA-256 `621e9a0bc15fc4cc9e4c346109a75f7541a75d13228cf4e5d320da350146d8ad`).
- AC-15 (scenario): pass. Evidence: evidence/previous-2/workflow-run.log (SHA-256 `621e9a0bc15fc4cc9e4c346109a75f7541a75d13228cf4e5d320da350146d8ad`).
- AC-16 (scenario): pass. Evidence: evidence/previous-2/workflow-run.log (SHA-256 `621e9a0bc15fc4cc9e4c346109a75f7541a75d13228cf4e5d320da350146d8ad`).
- AC-17 (scenario): pass. Evidence: evidence/previous-2/workflow-run.log (SHA-256 `621e9a0bc15fc4cc9e4c346109a75f7541a75d13228cf4e5d320da350146d8ad`).
- AC-18 (scenario): pass. Evidence: evidence/previous-2/ac18-run.log (SHA-256 `27447bf987bae5b6a0de7e7576c79771d806febdac999b4a1e48ae71710be456`).
- R1 (matrix rule): pass. Evidence: evidence/previous-2/workflow-run.log (SHA-256 `621e9a0bc15fc4cc9e4c346109a75f7541a75d13228cf4e5d320da350146d8ad`).
- R2 (matrix rule): pass. Evidence: evidence/previous-2/check-state-run.log (SHA-256 `ad6e5ca9e03032165cddf608372fcf9789194c9b39608b4790d4a03f5d27333b`).
- R3 (matrix rule): pass. Evidence: evidence/previous-2/check-state-run.log (SHA-256 `ad6e5ca9e03032165cddf608372fcf9789194c9b39608b4790d4a03f5d27333b`).
- R4 (matrix rule): pass. Evidence: evidence/previous-2/check-state-run.log (SHA-256 `ad6e5ca9e03032165cddf608372fcf9789194c9b39608b4790d4a03f5d27333b`).
- R5 (matrix rule): pass. Evidence: evidence/previous-2/workflow-run.log (SHA-256 `621e9a0bc15fc4cc9e4c346109a75f7541a75d13228cf4e5d320da350146d8ad`).
- R6 (matrix rule): pass. Evidence: evidence/previous-2/workflow-run.log (SHA-256 `621e9a0bc15fc4cc9e4c346109a75f7541a75d13228cf4e5d320da350146d8ad`).
- R7 (matrix rule): pass. Evidence: evidence/previous-2/workflow-run.log (SHA-256 `621e9a0bc15fc4cc9e4c346109a75f7541a75d13228cf4e5d320da350146d8ad`).
- R8 (matrix rule): pass. Evidence: evidence/previous-2/git-script-run.log (SHA-256 `1a7edfe8c8e705d28b138e0b9ec1bd8c8fe175634bc17305d79293a4913689b1`).
- R9 (matrix rule): pass. Evidence: evidence/previous-2/r9-run.log (SHA-256 `4e79bc25931ccb4fa5444c7e89541f3d5b0897598793531723df1c15ad633c21`).
- R10 (matrix rule): pass. Evidence: evidence/previous-2/git-script-run.log (SHA-256 `1a7edfe8c8e705d28b138e0b9ec1bd8c8fe175634bc17305d79293a4913689b1`).

Other evidence files from this run:

- evidence/previous-2/contract-check.log (SHA-256 `5aeba8d25dfd147b91a91ceacefd7d775c1e65a63bc9dc910d721f06dcce783a`)
- evidence/previous-2/cs/art-big/items.json (SHA-256 `3ef3d0028d618888d8669e32983d2d1f605c03ffecfe14667fe55e901cc3f645`)
- evidence/previous-2/cs/art-bigbad/items.json (SHA-256 `7ea494c190b765fa1655ffd70dc42c7d04a5906ba89fd27f84f0e7bd14b18c14`)
- evidence/previous-2/cs/art-bigextra/b.txt (SHA-256 `2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881`)
- evidence/previous-2/cs/art-bigextra/items.json (SHA-256 `3ef3d0028d618888d8669e32983d2d1f605c03ffecfe14667fe55e901cc3f645`)
- evidence/previous-2/cs/art-exact/items.json (SHA-256 `865f61e9dce09fdb6d09aba2d56b191e592d4264974ba57663212497d25eba52`)
- evidence/previous-2/cs/art-extra/hooks/pre-push (SHA-256 `c2955bee1e7f5a5734bf8066498dca2d1a0992fe252de86322d7f232b3ac62ef`)
- evidence/previous-2/cs/art-extra/items.json (SHA-256 `94f741da62a049c1d90e67f6fe154d3607083d3169280fda0bf1acfdbce455ab`)
- evidence/previous-2/cs/art-extra2/items.json (SHA-256 `94f741da62a049c1d90e67f6fe154d3607083d3169280fda0bf1acfdbce455ab`)
- evidence/previous-2/cs/art-extra2/notes.txt (SHA-256 `2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881`)
- evidence/previous-2/cs/art-link/items.json (SHA-256 `94f741da62a049c1d90e67f6fe154d3607083d3169280fda0bf1acfdbce455ab`)
- evidence/previous-2/cs/art-nobudget/items.json (SHA-256 `9eee2c23a66fb2e6e31a3794e74eb254d63a86dc0c79b0e95d2b2c28ff867e90`)
- evidence/previous-2/cs/art-v0/items.json (SHA-256 `5d2f9a2d1fed2742c527f2ebe668b6c98ab1fba3caf8d4148f81716493b1e72d`)
- evidence/previous-2/cs/art-v1/items.json (SHA-256 `a755e93b7c08e7e1c2bbb89c8dd5fd870a089c8c447a1121f34055acb8e7099f`)
- evidence/previous-2/cs/art-v2/items.json (SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`)
- evidence/previous-2/cs/art-v3/items.json (SHA-256 `a2e0856f2b81f15023f1029fffa3b11fff6940bd8dfb80c23b51af5797370109`)
- evidence/previous-2/cs/art-v4/items.json (SHA-256 `0c49e43cf6643cffa407a26b0a217d247175327dd82687f7c6c7ab44a57e008d`)
- evidence/previous-2/cs/art-v5/items.json (SHA-256 `9323a9142643f8aab09b427400e161d22b94292ae30359f5c3ce5507d4ce89ac`)
- evidence/previous-2/cs/art-v6/items.json (SHA-256 `1ce56ca104d591850b81cb8e6dac9714839a619d487ee268d5fbef10a5db0a54`)
- evidence/previous-2/cs/art-v7/items.json (SHA-256 `4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945`)
- evidence/previous-2/cs/art-v8/items.json (SHA-256 `8efe1dc5e6d067006340ccf92f8946ce47f925542c8685bfd926a2b7fadcc66b`)
- evidence/previous-2/cs/art-valid/items.json (SHA-256 `94f741da62a049c1d90e67f6fe154d3607083d3169280fda0bf1acfdbce455ab`)
- evidence/previous-2/cs/art-valid2/items.json (SHA-256 `94f741da62a049c1d90e67f6fe154d3607083d3169280fda0bf1acfdbce455ab`)
- evidence/previous-2/cs/art-wrongname/state.json (SHA-256 `94f741da62a049c1d90e67f6fe154d3607083d3169280fda0bf1acfdbce455ab`)
- evidence/previous-2/cs/out-AC-05 extra file.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-AC-06 5000001 bytes.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-AC-07 no budget record.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-R2 empty folder.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-R2 items.json is a folder.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-R2 items.json is a symlink.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-R2 missing folder.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-R2 second file notes.txt.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-R2 wrong name.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-R3 order: extra file beats oversize.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-R3 oversized and not JSON: size decided first.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-R4 array not object.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-R4 bad item id.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-R4 empty file.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-R4 extra top-level key.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-R4 invalid UTF-8.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-R4 no last_refresh.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-R4 not JSON.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-R4 score 101.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-R4 wrong version.json (SHA-256 `099d90cbee62f89e6478e153eb3240efcbe4ac2231bedc3e84549bbeaaba87e8`)
- evidence/previous-2/cs/out-exact.json (SHA-256 `865f61e9dce09fdb6d09aba2d56b191e592d4264974ba57663212497d25eba52`)
- evidence/previous-2/cs/out-valid.json (SHA-256 `94f741da62a049c1d90e67f6fe154d3607083d3169280fda0bf1acfdbce455ab`)
- evidence/previous-2/cs/target.json (SHA-256 `94f741da62a049c1d90e67f6fe154d3607083d3169280fda0bf1acfdbce455ab`)
- evidence/previous-2/driver_ac18.py (SHA-256 `d970cfdecef0ab88cf5fc9b7d79625b377ab2ebadefe4ea57fa368c9f1ad0176`)
- evidence/previous-2/driver_check_state.py (SHA-256 `a59b22c2b43b67239194d9af651ba39eca6368d9ac678cb013d82583069a2761`)
- evidence/previous-2/driver_exit_codes.py (SHA-256 `3d49fe84d4c77f9dced11b00f239c7ba6ddfd05596fd6ec956be96cc3fd4f2be`)
- evidence/previous-2/driver_git_script.py (SHA-256 `803077f9e86f4ceed59bcb9b21c576c4f48eeb9196ef210b6db44f8df80506df`)
- evidence/previous-2/driver_r9.py (SHA-256 `d7fe6e3cf826ab6a535e5eaeae9bef8b58489a2a64e27be68caec730f0841a2e`)
- evidence/previous-2/driver_workflow.py (SHA-256 `bc07623c4a8c65c70bef391c9c6bc03e3f8e24d85f6bace1e5aabad4077c567b`)
- evidence/previous-2/exit-codes-check-state.json (SHA-256 `52c1995e6cbc8f43b95c2f1efaf7516212cf6d313fad87fb792b09d4e551732c`)
- evidence/previous-2/exit-codes-git.json (SHA-256 `0bfae3e185931313b6787d0328f1b084d06875313d7770474736da824974f9ce`)
- evidence/previous-2/exit-codes-r9.json (SHA-256 `a8683557388e435a37f289d148ff6de32948381b1b7235b417b4659c6971f80f`)
- evidence/previous-2/exit-codes-run.log (SHA-256 `3a9cc258aadb7f65ca8110e7c9d6e9469e40db96825f67f3d178b346d976bfff`)
- evidence/previous-2/exit-codes.json (SHA-256 `c17e5cb6b22a84131df412c7930a66f43942d71dfdf1833a41e2de8336f67709`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/HEAD (SHA-256 `28d25bf82af4c0e2b72f50959b2beb859e3e60b9630a5e8c603dad4ddb2b6e80`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/config (SHA-256 `e93a85a16dda7874bbdd462f53467474d4b2e282751e769a29dabb1181312cd8`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/post-checkout (SHA-256 `8cdd5b688438d3b8ff38aefae6020775b8e2f05916a0ddc337feaecc66f077cb`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/post-commit (SHA-256 `e10484f8f2e6d6e5370ed2f3eefdbb266863e06b264b174fe1b39ea42be5ee6a`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/post-merge (SHA-256 `d37d0177feb8041c5bff934c9c5676f4b1ce845e9772acd6e2c80787e42f9e03`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/pre-commit (SHA-256 `f1602d8cb22b2baf2c5b913d163604ee5fa47ac24720b328072c2fef43337567`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/pre-push (SHA-256 `ccc2ac864a7b47a1c6f50ee154e6a4c11f4f0efa6b32f1d1b7d7afdb7530f1f7`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/reference-transaction (SHA-256 `3049cea65aa2e4e8a56f4f8a2eddebc9178a349579efc483f4652c316da60f5b`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/index (SHA-256 `6c1bb092213df7a8d7694eadf5cb3fcca3bb8a5bf40084090aa25c0f99325d88`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/logs/HEAD (SHA-256 `3e15a75d74d504ff40f8c31eb876daa3f4857e632e7d2e919bec6b1cc0b707e8`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/logs/refs/heads/main (SHA-256 `3e15a75d74d504ff40f8c31eb876daa3f4857e632e7d2e919bec6b1cc0b707e8`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/logs/refs/remotes/origin/HEAD (SHA-256 `3e15a75d74d504ff40f8c31eb876daa3f4857e632e7d2e919bec6b1cc0b707e8`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/objects/1e/&lt;redacted> (SHA-256 `eea63587a34471c3d8269944202cc7d00db0e00daa649f09773124a31d212b06`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/objects/1f/&lt;redacted> (SHA-256 `a12b5d566433e1653a43dabcba20d297c060593c93ffa297ebae7738ee9fcf86`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/objects/62/&lt;redacted> (SHA-256 `24c36497eb9e21e440b892cebbc8d5d62d21f637f748ff7d29689ec0e61225ec`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/objects/a0/&lt;redacted> (SHA-256 `83e863826328bb39b47485a0a31005ac2d28009c008f1d11f449c4925ea097a0`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/objects/a8/&lt;redacted> (SHA-256 `2477ac354c9f15018424c3f6dfcf9656a770109874a6aca6dfde4a7667a03a2e`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/objects/d1/&lt;redacted> (SHA-256 `766e0a68f730088c9d42ffbbaf22bb4fca7a39f0aff57a8cfa35ace20b4bcada`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/objects/e7/&lt;redacted> (SHA-256 `583d65c7c1b8877d94cc85d50abb0178bdb9412479d5943813072cffd27b31c8`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/packed-refs (SHA-256 `819893266e8c9cd9f73d92dfef4f98275914db67533eff33027948aa3c03eb53`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/refs/heads/main (SHA-256 `83721036d284b6e395a323ad748b5d61d768610e6cae0c7e1d6ec74875ea02a7`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/.git/refs/remotes/origin/HEAD (SHA-256 `2bb6a24aa0fc6c484100f5d51a29bbad841cd2c755f5d93faa204e5dbb4eb2b4`)
- evidence/previous-2/gitwork/ac08-default/ac08-default-control/README.md (SHA-256 `0e02decaecf3c1dc396259babd3312688650a17b4ef9237b5edfd05242970afd`)
- evidence/previous-2/gitwork/ac08-default/origin.git/HEAD (SHA-256 `28d25bf82af4c0e2b72f50959b2beb859e3e60b9630a5e8c603dad4ddb2b6e80`)
- evidence/previous-2/gitwork/ac08-default/origin.git/config (SHA-256 `9f5b07f8475245a1313b76fa806166668a07798de51657e4b81f533b932a7e53`)
- evidence/previous-2/gitwork/ac08-default/origin.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/previous-2/gitwork/ac08-default/origin.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/previous-2/gitwork/ac08-default/origin.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/previous-2/gitwork/ac08-default/origin.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/previous-2/gitwork/ac08-default/origin.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/previous-2/gitwork/ac08-default/origin.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/previous-2/gitwork/ac08-default/origin.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/previous-2/gitwork/ac08-default/origin.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/previous-2/gitwork/ac08-default/origin.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/previous-2/gitwork/ac08-default/origin.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/previous-2/gitwork/ac08-default/origin.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/previous-2/gitwork/ac08-default/origin.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/previous-2/gitwork/ac08-default/origin.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/previous-2/gitwork/ac08-default/origin.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/previous-2/gitwork/ac08-default/origin.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/previous-2/gitwork/ac08-default/origin.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/previous-2/gitwork/ac08-default/origin.git/objects/07/&lt;redacted> (SHA-256 `079f1bdabc291e37d2dd4d739c68befb5836f0d0ffb306ee9fd9e81378670d18`)
- evidence/previous-2/gitwork/ac08-default/origin.git/objects/1e/&lt;redacted> (SHA-256 `eea63587a34471c3d8269944202cc7d00db0e00daa649f09773124a31d212b06`)
- evidence/previous-2/gitwork/ac08-default/origin.git/objects/1f/&lt;redacted> (SHA-256 `a12b5d566433e1653a43dabcba20d297c060593c93ffa297ebae7738ee9fcf86`)
- evidence/previous-2/gitwork/ac08-default/origin.git/objects/2f/&lt;redacted> (SHA-256 `b9481233d2241d50521180f061262052980864a3063a1d51b2b5ca53ea04ff86`)
- evidence/previous-2/gitwork/ac08-default/origin.git/objects/62/&lt;redacted> (SHA-256 `24c36497eb9e21e440b892cebbc8d5d62d21f637f748ff7d29689ec0e61225ec`)
- evidence/previous-2/gitwork/ac08-default/origin.git/objects/69/&lt;redacted> (SHA-256 `5834a4346f92e5c8901e96792fb09b17694a233b81a93c52180c15d3f465162b`)
- evidence/previous-2/gitwork/ac08-default/origin.git/objects/71/&lt;redacted> (SHA-256 `509a0b861e63364be061a5953ec8521a8f20ffc9be3c2897cc9c6420bb27a50c`)
- evidence/previous-2/gitwork/ac08-default/origin.git/objects/94/&lt;redacted> (SHA-256 `e2c34afb54505fa75ecacd94d973a01b8af15e7c75505426df57762ffc3f1127`)
- evidence/previous-2/gitwork/ac08-default/origin.git/objects/a0/&lt;redacted> (SHA-256 `83e863826328bb39b47485a0a31005ac2d28009c008f1d11f449c4925ea097a0`)
- evidence/previous-2/gitwork/ac08-default/origin.git/objects/a8/&lt;redacted> (SHA-256 `2477ac354c9f15018424c3f6dfcf9656a770109874a6aca6dfde4a7667a03a2e`)
- evidence/previous-2/gitwork/ac08-default/origin.git/objects/ca/&lt;redacted> (SHA-256 `abba82cf44693ff291e11c0807ecf2af39935bb03459615459e99a429b2731fa`)
- evidence/previous-2/gitwork/ac08-default/origin.git/objects/d1/&lt;redacted> (SHA-256 `766e0a68f730088c9d42ffbbaf22bb4fca7a39f0aff57a8cfa35ace20b4bcada`)
- evidence/previous-2/gitwork/ac08-default/origin.git/objects/dc/&lt;redacted> (SHA-256 `f1d107b34779d466ed95999229f00d4e845e86e539661fe4162f83312dcfe874`)
- evidence/previous-2/gitwork/ac08-default/origin.git/objects/e7/&lt;redacted> (SHA-256 `583d65c7c1b8877d94cc85d50abb0178bdb9412479d5943813072cffd27b31c8`)
- evidence/previous-2/gitwork/ac08-default/origin.git/objects/f1/&lt;redacted> (SHA-256 `8b9913d8c6c8279095a4224a2f4303a17558146ea4924c43f9fb76a460387c39`)
- evidence/previous-2/gitwork/ac08-default/origin.git/refs/heads/data (SHA-256 `ec403e831a8b5c5e5a0e7a6d50ec2b72a5de9c9829fa82eaa9f01ed81b5e75fd`)
- evidence/previous-2/gitwork/ac08-default/origin.git/refs/heads/main (SHA-256 `f02a5dfde1b3a77d72c3030ccc216d780ef3d67dad75cb08815c8ad7ea30de34`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/COMMIT_EDITMSG (SHA-256 `7b947057885e8312449da11560aa3f84eadef84119b5c2b5983035ae802861d1`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/HEAD (SHA-256 `eb8a967779fc293177c3298e9b901518ba501926cc99fdc8bafa9fd120bea715`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/config (SHA-256 `e93a85a16dda7874bbdd462f53467474d4b2e282751e769a29dabb1181312cd8`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/index (SHA-256 `d0fb6d0b1cfb30d48b759f5d72808f511220c38c8a5a4ae71a1a671866122db9`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/logs/HEAD (SHA-256 `0d68e1afb44fc6f7a34b711eafe8b0ba60cdfd5c6af87755d21330f8aa50bea0`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/logs/refs/heads/data (SHA-256 `6ab4476996f9800a545d478dbe0dfb1d0fc550ca6f5ecabe587bfc0134c41b49`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/logs/refs/heads/main (SHA-256 `66a0ba914cd979829dd629d70a0f538a891329f5263d46c6f06e2946dad3b8f9`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/logs/refs/remotes/origin/HEAD (SHA-256 `66a0ba914cd979829dd629d70a0f538a891329f5263d46c6f06e2946dad3b8f9`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/logs/refs/remotes/origin/data (SHA-256 `7a80315c11f7f8ed07207a4306352db872dc21c4ebf9d598b76cb312fff65431`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/objects/1e/&lt;redacted> (SHA-256 `eea63587a34471c3d8269944202cc7d00db0e00daa649f09773124a31d212b06`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/objects/1f/&lt;redacted> (SHA-256 `a12b5d566433e1653a43dabcba20d297c060593c93ffa297ebae7738ee9fcf86`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/objects/62/&lt;redacted> (SHA-256 `24c36497eb9e21e440b892cebbc8d5d62d21f637f748ff7d29689ec0e61225ec`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/objects/a0/&lt;redacted> (SHA-256 `83e863826328bb39b47485a0a31005ac2d28009c008f1d11f449c4925ea097a0`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/objects/a8/&lt;redacted> (SHA-256 `2477ac354c9f15018424c3f6dfcf9656a770109874a6aca6dfde4a7667a03a2e`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/objects/d1/&lt;redacted> (SHA-256 `766e0a68f730088c9d42ffbbaf22bb4fca7a39f0aff57a8cfa35ace20b4bcada`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/objects/e7/&lt;redacted> (SHA-256 `583d65c7c1b8877d94cc85d50abb0178bdb9412479d5943813072cffd27b31c8`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/packed-refs (SHA-256 `197a6bdd3b78ce3d3fadc330ce7051867c0dc246dfc2515ad5fed9bd01fd8e51`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/refs/heads/data (SHA-256 `435ef2853a359cae2454f62a22d6bc776b11bfe7e86ef703120df2a932bd15cc`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/refs/heads/main (SHA-256 `83721036d284b6e395a323ad748b5d61d768610e6cae0c7e1d6ec74875ea02a7`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/refs/remotes/origin/HEAD (SHA-256 `2bb6a24aa0fc6c484100f5d51a29bbad841cd2c755f5d93faa204e5dbb4eb2b4`)
- evidence/previous-2/gitwork/ac08-default/seeder/.git/refs/remotes/origin/data (SHA-256 `435ef2853a359cae2454f62a22d6bc776b11bfe7e86ef703120df2a932bd15cc`)
- evidence/previous-2/gitwork/ac08-default/seeder/state/items.json (SHA-256 `d9d20502a6eb0e7b4744da8c60a66b85c2c4b17f186865be46a2dc1b6a1e5df8`)
- evidence/previous-2/gitwork/ac08-default/work/.git/COMMIT_EDITMSG (SHA-256 `006f086dd09ea507ff3cc7a08c34b8f77c1ae9d55a8900eaf019ac84898640fe`)
- evidence/previous-2/gitwork/ac08-default/work/.git/FETCH_HEAD (SHA-256 `a1da6508ac45f05f2c1d9552e8052352350e3b6aa228914f63a44e3ec543a364`)
- evidence/previous-2/gitwork/ac08-default/work/.git/HEAD (SHA-256 `28d25bf82af4c0e2b72f50959b2beb859e3e60b9630a5e8c603dad4ddb2b6e80`)
- evidence/previous-2/gitwork/ac08-default/work/.git/config (SHA-256 `9faffd2f5cc13b68a15287e8a207d89aea5569a2c76ae0dfec195feb7c96953d`)
- evidence/previous-2/gitwork/ac08-default/work/.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/post-checkout (SHA-256 `8cdd5b688438d3b8ff38aefae6020775b8e2f05916a0ddc337feaecc66f077cb`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/post-commit (SHA-256 `e10484f8f2e6d6e5370ed2f3eefdbb266863e06b264b174fe1b39ea42be5ee6a`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/post-merge (SHA-256 `d37d0177feb8041c5bff934c9c5676f4b1ce845e9772acd6e2c80787e42f9e03`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/pre-commit (SHA-256 `f1602d8cb22b2baf2c5b913d163604ee5fa47ac24720b328072c2fef43337567`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/pre-push (SHA-256 `ccc2ac864a7b47a1c6f50ee154e6a4c11f4f0efa6b32f1d1b7d7afdb7530f1f7`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/reference-transaction (SHA-256 `3049cea65aa2e4e8a56f4f8a2eddebc9178a349579efc483f4652c316da60f5b`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/previous-2/gitwork/ac08-default/work/.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/previous-2/gitwork/ac08-default/work/.git/index (SHA-256 `3961ae808c503866e6d8ea7edc5a9953ddc0d5456bf144438438ed6fd8b97e36`)
- evidence/previous-2/gitwork/ac08-default/work/.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/previous-2/gitwork/ac08-default/work/.git/logs/HEAD (SHA-256 `e014582659a629105d3da273639a0b792aaf8d61e13dac0d35a5707f6deb8bbf`)
- evidence/previous-2/gitwork/ac08-default/work/.git/logs/refs/heads/main (SHA-256 `e014582659a629105d3da273639a0b792aaf8d61e13dac0d35a5707f6deb8bbf`)
- evidence/previous-2/gitwork/ac08-default/work/.git/logs/refs/remotes/origin/data (SHA-256 `1e51d060e51f723c8f0936113527833015084fe5c75c2eae2070a5b70d501077`)
- evidence/previous-2/gitwork/ac08-default/work/.git/logs/refs/remotes/origin/main (SHA-256 `e113eadeb38d95e92590de17bd74bbcc1bb788953ba1771cd50a86d39deca75c`)
- evidence/previous-2/gitwork/ac08-default/work/.git/objects/07/&lt;redacted> (SHA-256 `079f1bdabc291e37d2dd4d739c68befb5836f0d0ffb306ee9fd9e81378670d18`)
- evidence/previous-2/gitwork/ac08-default/work/.git/objects/1e/&lt;redacted> (SHA-256 `eea63587a34471c3d8269944202cc7d00db0e00daa649f09773124a31d212b06`)
- evidence/previous-2/gitwork/ac08-default/work/.git/objects/1f/&lt;redacted> (SHA-256 `a12b5d566433e1653a43dabcba20d297c060593c93ffa297ebae7738ee9fcf86`)
- evidence/previous-2/gitwork/ac08-default/work/.git/objects/2f/&lt;redacted> (SHA-256 `b9481233d2241d50521180f061262052980864a3063a1d51b2b5ca53ea04ff86`)
- evidence/previous-2/gitwork/ac08-default/work/.git/objects/62/&lt;redacted> (SHA-256 `24c36497eb9e21e440b892cebbc8d5d62d21f637f748ff7d29689ec0e61225ec`)
- evidence/previous-2/gitwork/ac08-default/work/.git/objects/69/&lt;redacted> (SHA-256 `5834a4346f92e5c8901e96792fb09b17694a233b81a93c52180c15d3f465162b`)
- evidence/previous-2/gitwork/ac08-default/work/.git/objects/71/&lt;redacted> (SHA-256 `509a0b861e63364be061a5953ec8521a8f20ffc9be3c2897cc9c6420bb27a50c`)
- evidence/previous-2/gitwork/ac08-default/work/.git/objects/94/&lt;redacted> (SHA-256 `e2c34afb54505fa75ecacd94d973a01b8af15e7c75505426df57762ffc3f1127`)
- evidence/previous-2/gitwork/ac08-default/work/.git/objects/a0/&lt;redacted> (SHA-256 `83e863826328bb39b47485a0a31005ac2d28009c008f1d11f449c4925ea097a0`)
- evidence/previous-2/gitwork/ac08-default/work/.git/objects/a8/&lt;redacted> (SHA-256 `2477ac354c9f15018424c3f6dfcf9656a770109874a6aca6dfde4a7667a03a2e`)
- evidence/previous-2/gitwork/ac08-default/work/.git/objects/ca/&lt;redacted> (SHA-256 `abba82cf44693ff291e11c0807ecf2af39935bb03459615459e99a429b2731fa`)
- evidence/previous-2/gitwork/ac08-default/work/.git/objects/d1/&lt;redacted> (SHA-256 `766e0a68f730088c9d42ffbbaf22bb4fca7a39f0aff57a8cfa35ace20b4bcada`)
- evidence/previous-2/gitwork/ac08-default/work/.git/objects/dc/&lt;redacted> (SHA-256 `f1d107b34779d466ed95999229f00d4e845e86e539661fe4162f83312dcfe874`)
- evidence/previous-2/gitwork/ac08-default/work/.git/objects/e7/&lt;redacted> (SHA-256 `583d65c7c1b8877d94cc85d50abb0178bdb9412479d5943813072cffd27b31c8`)
- evidence/previous-2/gitwork/ac08-default/work/.git/objects/f1/&lt;redacted> (SHA-256 `8b9913d8c6c8279095a4224a2f4303a17558146ea4924c43f9fb76a460387c39`)
- evidence/previous-2/gitwork/ac08-default/work/.git/refs/heads/main (SHA-256 `f02a5dfde1b3a77d72c3030ccc216d780ef3d67dad75cb08815c8ad7ea30de34`)
- evidence/previous-2/gitwork/ac08-default/work/.git/refs/remotes/origin/data (SHA-256 `ec403e831a8b5c5e5a0e7a6d50ec2b72a5de9c9829fa82eaa9f01ed81b5e75fd`)
- evidence/previous-2/gitwork/ac08-default/work/.git/refs/remotes/origin/main (SHA-256 `f02a5dfde1b3a77d72c3030ccc216d780ef3d67dad75cb08815c8ad7ea30de34`)
- evidence/previous-2/gitwork/ac08-default/work/.git/shallow (SHA-256 `435ef2853a359cae2454f62a22d6bc776b11bfe7e86ef703120df2a932bd15cc`)
- evidence/previous-2/gitwork/ac08-default/work/.github/heartbeat (SHA-256 `ff4e100700584c6328e6fb010466365ba1007de17d7cfa03648cd196cb3ceb19`)
- evidence/previous-2/gitwork/ac08-default/work/README.md (SHA-256 `0e02decaecf3c1dc396259babd3312688650a17b4ef9237b5edfd05242970afd`)
- evidence/previous-2/gitwork/ac08-default/work/state/items.json (SHA-256 `504c4832f391481596d0de1677e04235c025e393da3482d56df4cf5fe7bf3c31`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/HEAD (SHA-256 `28d25bf82af4c0e2b72f50959b2beb859e3e60b9630a5e8c603dad4ddb2b6e80`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/config (SHA-256 `87b20719db7e9fed0d82c2467f4110e4f926d0cab8755dd6a3445937be98adcd`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/post-checkout (SHA-256 `3f9e661dd69cfbaeb339c723bacfc2acf5e7ea7e8ae967e123b36a3cefd43923`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/post-commit (SHA-256 `94c2abed62ee7ea3fb21a743574bfa3dc996d156c26bb29db207d708ce9778c0`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/post-merge (SHA-256 `42deac9a693639913f18019c331d519b2ba40acbf43692b82393c76ab31f0000`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/pre-commit (SHA-256 `315cb1c18ca7504afe283b79494034711698c04bad75e4334e1b62812b3c0167`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/pre-push (SHA-256 `c445397d24562a03f7d1fc4716de5cd919942fa003ccb6e171addfca86522caa`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/reference-transaction (SHA-256 `6e37048ab3555ee0a1e0cac1c12223e6a5a2e12b2ed1c5cf4b2b6ef2b0bdb604`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/index (SHA-256 `b8e11d12d217b8c8f1481f0ecc12a97c78261bcee3861d9f2d355b8bb07f8b58`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/logs/HEAD (SHA-256 `8208cbdb43458a80ff3e6d3d760c36b6c5551d5106a9cdfaa715f56dc5ebf6d5`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/logs/refs/heads/main (SHA-256 `8208cbdb43458a80ff3e6d3d760c36b6c5551d5106a9cdfaa715f56dc5ebf6d5`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/logs/refs/remotes/origin/HEAD (SHA-256 `8208cbdb43458a80ff3e6d3d760c36b6c5551d5106a9cdfaa715f56dc5ebf6d5`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/objects/1e/&lt;redacted> (SHA-256 `eea63587a34471c3d8269944202cc7d00db0e00daa649f09773124a31d212b06`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/objects/1f/&lt;redacted> (SHA-256 `a12b5d566433e1653a43dabcba20d297c060593c93ffa297ebae7738ee9fcf86`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/objects/a0/&lt;redacted> (SHA-256 `83e863826328bb39b47485a0a31005ac2d28009c008f1d11f449c4925ea097a0`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/objects/a8/&lt;redacted> (SHA-256 `2477ac354c9f15018424c3f6dfcf9656a770109874a6aca6dfde4a7667a03a2e`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/objects/d1/&lt;redacted> (SHA-256 `766e0a68f730088c9d42ffbbaf22bb4fca7a39f0aff57a8cfa35ace20b4bcada`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/objects/dc/&lt;redacted> (SHA-256 `394b21fa23071544c1fce2f20676599f88cb1a4bff4b54ff81904ad53e495615`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/objects/e7/&lt;redacted> (SHA-256 `583d65c7c1b8877d94cc85d50abb0178bdb9412479d5943813072cffd27b31c8`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/packed-refs (SHA-256 `97a4ab38209ff324bab6a7a719bace4cac350b592a029af404d3ddd52a8badb8`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/refs/heads/main (SHA-256 `83721036d284b6e395a323ad748b5d61d768610e6cae0c7e1d6ec74875ea02a7`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/.git/refs/remotes/origin/HEAD (SHA-256 `2bb6a24aa0fc6c484100f5d51a29bbad841cd2c755f5d93faa204e5dbb4eb2b4`)
- evidence/previous-2/gitwork/ac08-hookspath/ac08-hookspath-control/README.md (SHA-256 `0e02decaecf3c1dc396259babd3312688650a17b4ef9237b5edfd05242970afd`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/HEAD (SHA-256 `28d25bf82af4c0e2b72f50959b2beb859e3e60b9630a5e8c603dad4ddb2b6e80`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/config (SHA-256 `9f5b07f8475245a1313b76fa806166668a07798de51657e4b81f533b932a7e53`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/description (SHA-256 `85ab6c163d43a17ea9cf7788308bca1466f1b0a8d1cc92e26e9bf63da4062aee`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/hooks/applypatch-msg.sample (SHA-256 `0223497a0b8b033aa58a3a521b8629869386cf7ab0e2f101963d328aa62193f7`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/hooks/commit-msg.sample (SHA-256 `1f74d5e9292979b573ebd59741d46cb93ff391acdd083d340b94370753d92437`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/hooks/fsmonitor-watchman.sample (SHA-256 `e0549964e93897b519bd8e333c037e51fff0f88ba13e086a331592bf801fa1d0`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/hooks/post-update.sample (SHA-256 `81765af2daef323061dcbc5e61fc16481cb74b3bac9ad8a174b186523586f6c5`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/hooks/pre-applypatch.sample (SHA-256 `e15c5b469ea3e0a695bea6f2c82bcf8e62821074939ddd85b77e0007ff165475`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/hooks/pre-commit.sample (SHA-256 `f9af7d95eb1231ecf2eba9770fedfa8d4797a12b02d7240e98d568201251244a`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/hooks/pre-merge-commit.sample (SHA-256 `d3825a70337940ebbd0a5c072984e13245920cdf8898bd225c8d27a6dfc9cb53`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/hooks/pre-push.sample (SHA-256 `ecce9c7e04d3f5dd9d8ada81753dd1d549a9634b26770042b58dda00217d086a`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/hooks/pre-rebase.sample (SHA-256 `4febce867790052338076f4e66cc47efb14879d18097d1d61c8261859eaaa7b3`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/hooks/pre-receive.sample (SHA-256 `a4c3d2b9c7bb3fd8d1441c31bd4ee71a595d66b44fcf49ddb310252320169989`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/hooks/prepare-commit-msg.sample (SHA-256 `e9ddcaa4189fddd25ed97fc8c789eca7b6ca16390b2392ae3276f0c8e1aa4619`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/hooks/push-to-checkout.sample (SHA-256 `a53d0741798b287c6dd7afa64aee473f305e65d3f49463bb9d7408ec3b12bf5f`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/hooks/sendemail-validate.sample (SHA-256 `44ebfc923dc5466bc009602f0ecf067b9c65459abfe8868ddc49b78e6ced7a92`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/hooks/update.sample (SHA-256 `8d5f2fa83e103cf08b57eaa67521df9194f45cbdbcb37da52ad586097a14d106`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/info/exclude (SHA-256 `6671fe83b7a07c8932ee89164d1f2793b2318058eb8b98dc5c06ee0a5a3b0ec1`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/objects/07/&lt;redacted> (SHA-256 `079f1bdabc291e37d2dd4d739c68befb5836f0d0ffb306ee9fd9e81378670d18`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/objects/0d/&lt;redacted> (SHA-256 `b044b74d4b140bd9b18444e8187b22718748f4372bdde41c0ccaa81930c6eb42`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/objects/1e/&lt;redacted> (SHA-256 `eea63587a34471c3d8269944202cc7d00db0e00daa649f09773124a31d212b06`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/objects/1f/&lt;redacted> (SHA-256 `a12b5d566433e1653a43dabcba20d297c060593c93ffa297ebae7738ee9fcf86`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/objects/69/&lt;redacted> (SHA-256 `5834a4346f92e5c8901e96792fb09b17694a233b81a93c52180c15d3f465162b`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/objects/71/&lt;redacted> (SHA-256 `509a0b861e63364be061a5953ec8521a8f20ffc9be3c2897cc9c6420bb27a50c`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/objects/94/&lt;redacted> (SHA-256 `e2c34afb54505fa75ecacd94d973a01b8af15e7c75505426df57762ffc3f1127`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/objects/a0/&lt;redacted> (SHA-256 `83e863826328bb39b47485a0a31005ac2d28009c008f1d11f449c4925ea097a0`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/objects/a8/&lt;redacted> (SHA-256 `2477ac354c9f15018424c3f6dfcf9656a770109874a6aca6dfde4a7667a03a2e`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/objects/ca/&lt;redacted> (SHA-256 `abba82cf44693ff291e11c0807ecf2af39935bb03459615459e99a429b2731fa`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/objects/d1/&lt;redacted> (SHA-256 `766e0a68f730088c9d42ffbbaf22bb4fca7a39f0aff57a8cfa35ace20b4bcada`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/objects/dc/&lt;redacted> (SHA-256 `394b21fa23071544c1fce2f20676599f88cb1a4bff4b54ff81904ad53e495615`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/objects/e7/&lt;redacted> (SHA-256 `583d65c7c1b8877d94cc85d50abb0178bdb9412479d5943813072cffd27b31c8`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/objects/f1/&lt;redacted> (SHA-256 `8b9913d8c6c8279095a4224a2f4303a17558146ea4924c43f9fb76a460387c39`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/objects/ff/&lt;redacted> (SHA-256 `c10a22641f12e735390b9ba8b45e41039992cd4823acf17a88f7669ae0354151`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/refs/heads/data (SHA-256 `a9c829826f078b73a2b02be796b19fd6b915887281cf003da17f87e1af2bf387`)
- evidence/previous-2/gitwork/ac08-hookspath/origin.git/refs/heads/main (SHA-256 `8162aef4cda5e0b374a53d3331b723fe0574198730164308f54a394324fc414e`)
- evidence/previous-2/gitwork/ac08-hookspath/seeder/.git/COMMIT_EDITMSG (SHA-256 `7b947057885e8312449da11560aa3f84eadef84119b5c2b5983035ae802861d1`)
- evidence/previous-2/gitwork/ac08-hookspath/seeder/.git/HEAD (SHA-256 `eb8a967779fc293177c3298e9b901518ba501926cc99fdc8bafa9fd120bea715`)
- evidence/previous-2/gitwork/ac08-hookspath/seeder/.git/config (SHA-256 `87b20719db7e9fed0d82c2467f4110e4f926d0cab8755dd6a3445937be98adcd`)
- 1549 more files not listed here; every one is in the archive.

### Run 3 of 3: PASS

Review loop 2, at commit `edf4ca3a607065869293d1d0be408c5b814376f4`, recorded 2026-12-05T20:52:46+00:00. Test suite rerun by the verifier: passed.

- AC-01 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- AC-02 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- AC-03 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- AC-04 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`); evidence/exit-codes.json (SHA-256 `ab5bb22f259720668fbe5d8e8f06f5a6ab241cc5443a0aab7c99444e48c8bfc2`).
- AC-05 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- AC-06 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- AC-07 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- AC-08 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- AC-09 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- AC-10 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- AC-11 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- AC-12 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- AC-13 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- AC-14 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- AC-15 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- AC-16 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- AC-17 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- AC-18 (scenario): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- R1 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- R2 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- R3 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- R4 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- R5 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- R6 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- R7 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- R8 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- R9 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).
- R10 (matrix rule): pass. Evidence: evidence/consumer-run.log (SHA-256 `5a6c2bb3fdf0221a91823daf58dfca266ffddf0cfd899cd704b5d6d30d8b3552`).

Other evidence files from this run:

- evidence/contract-check.log (SHA-256 `5ef0276f356c2a8d64282d0ee0ab61ddb708f813fb1a166886f96cd992aad54e`)
- evidence/driver.py (SHA-256 `650ce2b3654f0b01eecc3cbaeec13deedbda8c06d5cdbe34088377152e3282cc`)
- evidence/test-suite.log (SHA-256 `0b0ce178fbdf2fe56e3d0d621d8448a2557db79379103b4734314984862bb71e`)

## Review

### Round 2: REJECTED

Risk tier High; 2 approvals, 3 needed; reviewed commit `59d03b235fc67835ead554c59ebf41bda098e665`; decided 2026-12-03T03:01:03+00:00.

Votes:

- architecture: REJECT
- product: APPROVE
- security: APPROVE

Findings:

- architecture, blocker: **New tests copy existing test scaffolding instead of reusing it** CLAUDE.md, 'Reuse before you copy', says to search for an existing helper and call or move it, with shared test helpers going in conftest.py. The plan says the same: 'Shared scaffolding is reused, never copied'. The change breaks this in these places. (1) engine/tests/test_slice032_sign_in.py lines 18-27 copy 'write_state' from test_slice004_state_branch.py:14 word for word, along with its constants: STATE_PATH, SEEDED (= FIRST_STATE) and CHANGED (= SECOND_STATE). test_slice032_decision_matrix.py then imports the copy. (2) The 'run feed-engine check-state and capture code, stdout and stderr'… (cut) Cites: CLAUDE.md: Reuse before you copy. File: engine/tests/test_slice032_sign_in.py:24.
- architecture, note, important: **Nothing local proves the job hand-over or the real token &lt;redacted>** Engineering decisions ('What the tests cannot prove') say that some behaviour is never exercised locally. That covers artifacts passing between jobs (upload-artifact storing state/items.json as a bare items.json), the save and keepalive pushes with the job's own token, the read-only load with the refresh job's token, and the Pages publish from the new publish job. The simulator and the stand-in host prove the logic, not GitHub's behaviour. The person approving this High-risk change should ask for the first live run's log before relying on it. In particular, check-memory must accept the artifa… (cut) Cites: plan.md Engineering decisions: What the tests cannot prove. File: .github/workflows/refresh.yml:120.
- architecture, note, nit: **An unreadable items.json is reported as 'not the single file'** check_state.check_memory maps any failure of _read_limited to the FR-05 refusal, including a regular file that cannot be opened (permissions, or one swapped for a link after the scandir). The contract's not-single-state-file description lists only a missing or empty folder, more than one entry, or an entry that is not a regular file named items.json. A swap to a link fits that description, but a permission error does not. Add 'or cannot be opened as a regular file' to the contract's description, which is an additive wording change, or document the mapping in the module docstring. File: engine/src/feed_engine/check_state.py:74.
- architecture, note, nit: **pass-site does not fail when the site folder is missing** pass-memory sets if-no-files-found: error, but pass-site leaves the default, which only warns. A missing site folder would then fail later in the publish job's take-site, one job further from the cause. Setting if-no-files-found: error on pass-site would fail it at the source, in the same way as pass-memory. File: .github/workflows/refresh.yml:93.
- architecture, note, nit: **RecordedRequest keeps fields nothing reads** GitHostStandIn records 'method' and 'path' for every request, but no test reads either. Only 'authorization' is used. Drop them, or use them in an assertion, for example that the refused cases made no request to /origin.git/git-receive-pack. File: engine/tests/git_host_stand_in.py:26.
- architecture, note, nit: **The new header comment line in refresh-git.sh is longer than the rest of the comment block** Line 25 of the script's header comment was extended in round 1 to about 130 characters. Every other line of the block is wrapped at about 105. Rewrap it so the comment reads like the rest of the block. File: .github/scripts/refresh-git.sh:25.
- product, note, important: **The workflow scenarios are proved only in the simulator; the first live run must confirm them** AC-01 to AC-04 and AC-12 to AC-17 are shown against the workflow simulator (engine/tests/refresh_workflow.py) and the parsed refresh.yml, not a real Actions run. This is what ADR-0004 and the spec's last assumption call for, so it is not a defect. It does mean nothing here has yet shown: the save job's push to the data branch with the job's own token &lt;redacted> as the only sign-in; the artifact hand-over (state/items.json arriving as items.json at the download root, which check-state relies on); and deploy-pages publishing from a separate job that holds no checkout. Before closing the ticket,… (cut) Cites: AC-04. File: .github/workflows/refresh.yml:84.
- product, note, nit: **AC-08 test pushes to a local file origin, not to the HTTP stand-in host the scenario names** test_a_hook_planted_in_the_checkout_never_runs and test_a_hook_in_a_folder_named_by_core_hooks_path_never_runs push to the sandbox's file-path origin. AC-08's Then says both pushes reach the stand-in code host. Hooks fire whatever the transport, so the test would still catch a hook that runs, and git-script-run.log shows receive-pack POSTs reaching the HTTP stand-in. Using the git_host fixture would make the test match the scenario word for word. Cites: AC-08. File: engine/tests/test_slice032_sign_in.py:157.
- product, note, nit: **The SLICE-004 AC-06 'nothing carries on past a failure' loop still reads only the refresh job** In test_ac06 of test_slice004_scenarios.py, the always() check still loops over steps_of(workflow, 'refresh'). The upload, deploy and save-memory steps it used to cover have moved to the publish and save jobs. The publish job is still covered by SLICE-030 AC-05 and SLICE-032 AC-13, and the simulated check-memory failure shows save-memory is skipped. INV-06 asked only for re-pointing, so this is within the rule, but the loop now covers less than it did. Cites: INV-06. File: engine/tests/test_slice004_scenarios.py:276.
- security, note, important, security, medium impact: **The write-access save job runs setup-uv, which may restore an Actions cache the untrusted refresh job can write** The save job (contents: write) runs astral-sh/setup-uv and then 'uv run --frozen --project engine feed-engine check-state' before the save step. The refresh job runs the untrusted feed build and 'npm ci' in the same run on the same branch. On a GitHub-hosted runner that code has sudo, can recover the runner's cache token, and can write or replace Actions cache entries for the branch (the known cache-poisoning technique). If setup-uv restores a uv cache in the save job, a poisoned cache entry would run code in the save job before the save step. That code could rewrite .github/scripts/refresh-g… (cut) Cites: INV-02. File: .github/workflows/refresh.yml:114.
- security, note, important, security, low impact: **The already-signed-in check does not look at the push address of origin** configure_git refuses when an http.*extraheader setting exists or when 'git remote get-url origin' carries a user. That command shows the fetch address, with insteadOf applied. A checkout whose remote.origin.pushurl, or a url.*.pushInsteadOf rewrite, carries user:password &lt;redacted> not refused. save-state and keepalive push to that address with the script's own header added, so FR-11 can miss a sign-in the checkout holds. A stored credential helper is not considered either. The risk is low in the workflow as written, because every checkout is fresh with persist-credentials: false. Fix: also… (cut) Cites: FR-11. File: .github/scripts/refresh-git.sh:119.

Security scan: nothing flagged.

### Round 3: APPROVED

Risk tier High; 3 approvals, 3 needed; reviewed commit `edf4ca3a607065869293d1d0be408c5b814376f4`; decided 2026-12-05T20:54:42+00:00.

Votes:

- architecture: APPROVE
- product: APPROVE
- security: APPROVE

Findings:

- architecture, note, nit: **One more inline check-state call and artifact build is left in the SLICE-032 scenarios** In test_slice032_scenarios.py lines 215-222, the save-path scenario still builds the artifact folder by hand (mkdir plus shutil.copy) and calls main(['check-state', ...]) directly. It does not use put_memory(artifact, built) and run_check_state(artifact, out, STATE_SCHEMA) from slice032_scaffolding. This spot was not in the round-2 list, and it only asserts the exit code, so it does not block. Switching it to the shared helpers would leave one way to run check-state across the slice's tests. File: engine/tests/test_slice032_scenarios.py:221.
- architecture, note, nit: **cache_restores has blind spots the INV-02 guard does not state** _can_write in refresh_workflow.py reads only the job's own permissions block. A job with no permissions block inherits the workflow-level permissions (contents: read today), so if the top-level block were ever raised to write, that job's cache steps would not be reported. _may_restore_cache also treats an actions/setup-* step as cache-free unless it names 'cache'. Some setup actions, such as setup-go, cache by default. The real workflow passes today, and the tests cover the cases that exist in it. Either resolve inherited permissions, or say in the docstring that only job-level permissions an… (cut) File: engine/tests/refresh_workflow.py:131.
- architecture, note, nit: **Leftover type alias Run = CheckRun** test_slice032_check_state.py now defines Run = CheckRun only to keep the old name in the signatures. Using CheckRun directly would remove an alias that no longer adds anything. File: engine/tests/test_slice032_check_state.py:27.
- security, note, important, security, low impact: **The write-job cache check sees only contents: write, not other write scopes** refresh_workflow._can_write treats a job as able to write only when its permissions are 'write-all' or contents: write. Its docstring and the test module's docstring promise more: that no job with write access restores a cache. The publish job holds pages: write and id-token: &lt;redacted> and it is excluded. So are actions: write, packages: write and the other write scopes. Today the publish job restores no cache, so nothing can be exploited yet. But if someone later adds a cache-restoring step (or setup-node with cache:) to the publish job, the check would stay green. A cache entry poisoned by… (cut) Cites: INV-02. File: engine/tests/refresh_workflow.py:131.

Approved by a person: James (Feed owner), recorded 2026-12-05T20:56:10+00:00. Their note: "Approved in chat on 2026-12-05 after the 3/3 panel (round 3)."

Security scan: nothing flagged.

## Build

Revision 2 was the last build. Tests seen failing before their code was written: 26.

Overrides the builder recorded, each with its reason:

- T28, test-passed-first-run: T28 guards INV-06 after the planned re-points in T08 to T12; the full make test run is its evidence
- R2-T01, test-amended: engine/tests/conftest.py, engine/tests/git_host_stand_in.py, engine/tests/test_slice032_check_state.py, engine/tests/test_slice032_decision_matrix.py, engine/tests/test_slice032_scenarios.py, engine/tests/test_slice032_sign_in.py, engine/tests/test_slice032_sign_in_unscoped.py: Round 2 architecture blocker (CLAUDE.md Reuse before you copy): the task is a refactor of test scaffolding itself, so it must edit committed test files. Copies of write_state, the check-state runner, the items.json plus hooks builder, the Basic header and open_host are replaced by imports of one shared helper; no asser… (cut)
- R2-T03, test-amended: engine/tests/refresh_workflow.py: refresh_workflow.py is the committed workflow test helper; the only change is the new cache_restores function (plus its two private helpers) that the new INV-02 test imports, as the revision brief asked for a check in the refresh_workflow.py style. No existing function was changed.

## Commits

- Approved by review: `edf4ca3a607065869293d1d0be408c5b814376f4`
- Brought up to date with the main branch (at `f32dd2b5fd45e18b5c03822d65d8b283e466890b`) and tested again: `61bc5de9f3a20eee7eb93c3c2434c84d19b5929b`
- This record was added on top of: `61bc5de9f3a20eee7eb93c3c2434c84d19b5929b`
- The commit that adds this record, and the merge into the main branch, come after it was written: Git's history and the run record (`.factory/archive/runs.jsonl`) name them.
