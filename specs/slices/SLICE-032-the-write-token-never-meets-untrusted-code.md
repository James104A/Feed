# SLICE-032: The write token never meets untrusted code

## Summary

- **Actor:** Reader
- **Trigger:** A refresh runs from the project's published refresh workflow
- **Outcome:** The steps that read outside feed text or install the page's packages run in a job that can only read the repository and never receive a write token, while the working memory is still checked, saved before the site is uploaded, and a failed save still publishes nothing

## Scope

### In scope

- Running the feed build and the page build in the refresh job with read-only access to the repository and no write token
- Passing on from the refresh job only the working memory file, and the built site, to later jobs of the same run
- A separate save job, the only refresh job with write access besides the keepalive, that checks out the project fresh with no sign-in left in the checkout, takes only the working memory, checks it, and saves it to the data history with its own token given to the save step alone
- A separate publish job that uploads and publishes the built site only after the save job succeeded
- Every checkout in the refresh workflow leaving no sign-in in the checkout; the load step, the save step and the keepalive step each receive their own job's token and sign in with it, sending at most one sign-in
- Git commands of the refresh scripts running no hook found in the checkout
- Workflow checks in the same style as the SLICE-004 and SLICE-030 workflow checks, and local proofs against a stand-in code host on the test machine

### Out of scope

- None.

## Preconditions

- The refresh and checks workflows from SLICE-004, with the SLICE-030 changes, are on the integration branch with their workflow checks passing
- The working memory is the single file state/items.json that the feed build writes, and its contract is the engine state contract in contracts/data/engine-state.schema.json
- A write token is a token that can change the repository; each job's own token can only do what that job's access allows
- A sign-in is one authorization header sent to the code host with a fetch or a push
- Uploading the site means handing the built site to the code-hosting service's website for publishing; passing files between the jobs of one run is not uploading the site
- Untrusted code is the feed build, which reads outside feed text, and the installing of the page's packages, which runs their install scripts

## Invariants

- **INV-01:** A job that runs the feed build or installs the page's packages MUST have read-only access to the repository and MUST NOT receive any write token.
- **INV-02:** Write access to the repository MUST be held only by the save job and the keepalive job, and neither of them MUST run the feed build or install the page's packages.
- **INV-03:** Every checkout in the refresh workflow MUST leave no sign-in stored in the checkout.
- **INV-04:** A fetch or push made by the refresh scripts MUST send at most one sign-in.
- **INV-05:** The save job MUST save only a working memory that is the single state file, is at most 5,000,000 bytes and matches the engine state contract, and MUST NOT take any other file from the refresh job.
- **INV-06:** Every check the SLICE-004 and SLICE-030 workflow tests made before this slice MUST still be made unchanged, except that a check naming the refresh job as the place of the save, upload or publish step names the save job or the publish job instead, the check of the keepalive step's settings also allows the keepalive job's own token, and the table of fixed actions also lists the two actions that pass files between jobs.
- **INV-07:** The refresh scripts MUST NOT run any hook found in the checkout while they save the working memory or add the keepalive change.

## Functional requirements

- **FR-01:** [Ubiquitous] The system SHALL run the feed build and the page build in the refresh job with read-only access to the repository.
- **FR-02:** [Event-driven] When the refresh job has built the feed and the page, the system SHALL pass on the working memory file and the built site, and nothing else, to the later jobs of the same run.
- **FR-03:** [Event-driven] When the save job starts, the system SHALL check out the project fresh with no sign-in left in the checkout and take only the working memory the refresh job passed on.
- **FR-04:** [Event-driven] When the working memory passes its checks, the system SHALL save it to the data history, signing in with the save job's own token given to the save step alone.
- **FR-05:** [Unwanted behavior] If what the refresh job passed on as working memory is anything other than the single state file, then the system SHALL refuse to save it with "The working memory to save must be the single file state/items.json; nothing was saved."
- **FR-06:** [Unwanted behavior] If the working memory is larger than 5,000,000 bytes, then the system SHALL refuse to save it with "The working memory to save is larger than 5000000 bytes; nothing was saved."
- **FR-07:** [Unwanted behavior] If the working memory does not match the engine state contract, then the system SHALL refuse to save it with "The working memory to save does not match its contract; nothing was saved."
- **FR-08:** [Event-driven] When the save job has succeeded, the system SHALL upload and publish the built site in a separate publish job.
- **FR-09:** [Event-driven] When the keepalive adds its change, the system SHALL push it signing in with the keepalive job's own token given to the keepalive step alone.
- **FR-10:** [Event-driven] When the refresh job loads the working memory, the system SHALL sign in with the refresh job's read-only token given to the load step alone.
- **FR-11:** [Unwanted behavior] If a token is given to the refresh scripts and the checkout already holds a sign-in for the code host, then the system SHALL refuse with "refresh-git.sh: the checkout already holds a sign-in for origin; refusing to send a second one" and change nothing.
- **FR-12:** [State-driven] While no token is given to the refresh scripts, the system SHALL send no sign-in of its own.
- **FR-13:** [Unwanted behavior] If the save job fails, then the system SHALL publish nothing and mark the refresh as failed.

## Acceptance criteria

### Decision matrix

| Rule | Step (Refresh / Sign in to the code host) | Build succeeds | Memory is the single state file | Memory within 5,000,000 bytes | Memory matches its contract | Save succeeds | Publish succeeds | Token given | Checkout already signed in | Expected outcome | Side effects | Covers |
|------|-------------------------------------------|----------------|---------------------------------|-------------------------------|-----------------------------|---------------|------------------|-------------|----------------------------|------------------|--------------|--------|
| R1   | Refresh                                   | No             | -                               | -                             | -                           | -             | -                | -           | -                          | Last published feed stays; working memory not saved; nothing uploaded or published | Refresh recorded as failed | FR-01 |
| R2   | Refresh                                   | Yes            | No                              | -                             | -                           | -             | -                | -           | -                          | Save refused with "The working memory to save must be the single file state/items.json; nothing was saved."; last published feed stays; nothing uploaded or published | Refresh recorded as failed | FR-05, INV-05 |
| R3   | Refresh                                   | Yes            | Yes                             | No                            | -                           | -             | -                | -           | -                          | Save refused with "The working memory to save is larger than 5000000 bytes; nothing was saved."; last published feed stays; nothing uploaded or published | Refresh recorded as failed | FR-06, INV-05 |
| R4   | Refresh                                   | Yes            | Yes                             | Yes                           | No                          | -             | -                | -           | -                          | Save refused with "The working memory to save does not match its contract; nothing was saved."; last published feed stays; nothing uploaded or published | Refresh recorded as failed | FR-07, INV-05 |
| R5   | Refresh                                   | Yes            | Yes                             | Yes                           | Yes                         | No            | -                | -           | -                          | Last published feed stays; nothing uploaded or published | Refresh recorded as failed | FR-13 |
| R6   | Refresh                                   | Yes            | Yes                             | Yes                           | Yes                         | Yes           | No               | -           | -                          | Last published feed stays | Working memory saved to the data history; refresh recorded as failed | FR-04, FR-08 |
| R7   | Refresh                                   | Yes            | Yes                             | Yes                           | Yes                         | Yes           | Yes              | -           | -                          | New feed and page published | Working memory saved to the data history before the site is uploaded | FR-01, FR-02, FR-03, FR-04, FR-08, INV-01, INV-02 |
| R8   | Sign in to the code host                  | -              | -                               | -                             | -                           | -             | -                | No          | -                          | The fetch or push goes ahead with no sign-in of the script's own | Whatever the command fetches or pushes | FR-12, INV-04 |
| R9   | Sign in to the code host                  | -              | -                               | -                             | -                           | -             | -                | Yes         | Yes                        | Refused with "refresh-git.sh: the checkout already holds a sign-in for origin; refusing to send a second one" | None | FR-11, INV-04 |
| R10  | Sign in to the code host                  | -              | -                               | -                             | -                           | -             | -                | Yes         | No                         | The fetch or push goes ahead with exactly one sign-in, made with the given token | Whatever the command fetches or pushes | FR-04, FR-09, FR-10, INV-03, INV-04 |

### Scenarios

#### AC-01: The build runs in a job that can only read

- **Covers:** FR-01, INV-01
- **Given** the refresh workflow file as it will be published
- **When** it is checked before launch
- **Then** the feed build and the page build are steps of the refresh job, and the refresh job has read-only access to the repository
- **And** no step of the refresh job receives a write token, and only its load step receives the job's own token

#### AC-02: Only the save job and the keepalive job can write, and only one step in each holds the token

- **Covers:** INV-02, FR-04, FR-09
- **Given** the refresh workflow file as it will be published
- **When** it is checked before launch
- **Then** the save job and the keepalive job are the only jobs with write access to the repository
- **And** neither of them runs the feed build or installs the page's packages
- **And** in the save job only the save step, and in the keepalive job only the keepalive step, receives the job's own token

#### AC-03: No checkout keeps a sign-in

- **Covers:** INV-03
- **Given** the refresh workflow file as it will be published
- **When** it is checked before launch
- **Then** every checkout step of every job in it leaves no sign-in stored in the checkout

#### AC-04: A daytime refresh saves the checked memory in its own job and then publishes

- **Covers:** FR-02, FR-03, FR-04, FR-08
- **Given** it is 9:00am Eastern time on a weekday and a source list with one sample blog feed
- **When** the scheduled refresh runs
- **Then** the refresh job builds the feed and the page and passes on only the working memory file and the built site
- **And** the save job starts from a fresh checkout of the project, takes only the working memory, finds it is the single state file within 5,000,000 bytes matching its contract, and saves exactly that file to the data history
- **And** the publish job uploads and publishes the new feed and page only after the save job succeeded, and the main history gains no routine refresh record

#### AC-05: Extra files passed on as working memory are refused

- **Covers:** FR-05
- **Given** the refresh job passed on the working memory together with a second file named "hooks/pre-push"
- **When** the save job checks what it was given
- **Then** it refuses with "The working memory to save must be the single file state/items.json; nothing was saved."
- **And** the data history is unchanged, nothing is uploaded or published, and the refresh is marked failed

#### AC-06: An oversized working memory is refused and the run still ends

- **Covers:** FR-06, INV-05
- **Given** the refresh job passed on a working memory file of 5,000,001 bytes
- **When** the save job checks it
- **Then** it refuses with "The working memory to save is larger than 5000000 bytes; nothing was saved." without reading past the limit
- **And** the run ends, the data history is unchanged, nothing is uploaded or published, and the refresh is marked failed
- **But** a working memory of exactly 5,000,000 bytes that matches its contract is not refused for its size

#### AC-07: A working memory that breaks its contract is refused

- **Covers:** FR-07
- **Given** the refresh job passed on a working memory file that has no record of the judging budget
- **When** the save job checks it
- **Then** it refuses with "The working memory to save does not match its contract; nothing was saved."
- **And** the data history is unchanged, nothing is uploaded or published, and the refresh is marked failed

#### AC-08: A hook planted in the checkout never runs

- **Covers:** INV-07
- **Given** a checkout whose hooks folder holds a pre-push hook and a pre-commit hook that each leave a marker file
- **When** the working memory is saved and, after 46 quiet days, the keepalive change is pushed
- **Then** both pushes reach the stand-in code host and neither marker file exists

#### AC-09: Each push and fetch sends exactly one sign-in, made with the step's own token

- **Covers:** FR-04, FR-09, FR-10, INV-04
- **Given** a stand-in code host on the test machine that refuses any request without a sign-in and records every sign-in it receives
- **And** a checkout of it that holds no sign-in
- **When** the working memory is loaded, the working memory is saved, and the keepalive change is pushed, each with the token "test-token-123" given to its step
- **Then** each of the three succeeds, so loading works as it would for a private repository
- **And** every request the stand-in host received carried exactly one sign-in, made with "test-token-123"

#### AC-10: A checkout that already holds a sign-in is refused instead of sending two

- **Covers:** FR-11
- **Given** a checkout that already holds a sign-in for the stand-in code host
- **When** the working memory is saved with the token "test-token-123" given to the step
- **Then** the script refuses with "refresh-git.sh: the checkout already holds a sign-in for origin; refusing to send a second one"
- **And** the stand-in code host received no request and the data history is unchanged

#### AC-11: With no token the scripts send no sign-in of their own

- **Covers:** FR-12
- **Given** a stand-in code host that accepts requests without a sign-in and records every sign-in it receives
- **When** the working memory is loaded and saved with no token given
- **Then** both succeed and the stand-in host received no sign-in

#### AC-12: A failed save publishes nothing

- **Covers:** FR-13
- **Given** the feed published at 9:00am and the 9:30am refresh builds the feed and the page but its save step fails
- **When** the 9:30am refresh runs
- **Then** the publish job does not run, nothing is uploaded or published, the 9:00am feed is still published, and the refresh is marked failed

#### AC-13: A failed publish keeps the saved memory

- **Covers:** FR-04, FR-08
- **Given** the 9:30am refresh saves its working memory and then its upload or its publish step fails
- **When** the 9:30am refresh runs
- **Then** the working memory saved by the 9:30am refresh stays saved, the 9:00am feed is still published, and the refresh is marked failed
- **And** no step after the save runs on a failure or touches the data history

#### AC-14: A failed build saves nothing and publishes nothing

- **Covers:** FR-01
- **Given** the feed published at 9:00am and a build error in the feed build or the page build of the 9:30am refresh
- **When** the 9:30am refresh runs
- **Then** the save job and the publish job do not run, the working memory is not saved, the 9:00am feed is still published, and the refresh is marked failed

#### AC-15: The stored keys still reach only the feed-building step

- **Covers:** INV-01
- **Given** the refresh and checks workflow files as they will be published, and a reader with no Reddit sign-in keys stored
- **When** they are checked before launch and the feed-building step's commands run with both Reddit keys as empty text
- **Then** the refresh job's feed-building step is the only step of any workflow that reads the stored scoring key and Reddit sign-in keys, and the checks workflow names none of them
- **And** the feed is built and passes its check without the Reddit keys

#### AC-16: The schedule, the guard, the queue and the keepalive still behave as before

- **Covers:** FR-09
- **Given** the refresh workflow file as it will be published
- **When** a refresh is started by hand at 1:00am Eastern time, a scheduled one starts at 2:00am, and the keepalive runs after 46 quiet days
- **Then** the hand-started refresh runs and publishes through the publish job, the scheduled one is held back with no job after the guard running, and the keepalive adds its one change to the default branch
- **And** every job of the run is in the one refresh queue, nothing is cancelled, and no shell command in the file contains a workflow value

#### AC-17: Every action, the new ones included, is fixed to an exact commit

- **Covers:** INV-02
- **Given** the refresh and checks workflow files as they will be published
- **When** the workflow checks read them
- **Then** every outside action, including the two that pass files between jobs, is named by the full commit identifier listed for its tag under Assumptions, followed by a comment naming that tag, and the checks pass
- **And** a copy of the refresh workflow whose save job names "actions/download-artifact@v4" fails the checks with "refresh.yml: step <step> uses actions/download-artifact@v4 without a full commit identifier and its tag"
- **And** the checks workflow still runs the project's tests and checks on every change

#### AC-18: Every other SLICE-004 and SLICE-030 workflow check still holds

- **Covers:** INV-06
- **Given** the SLICE-004 and SLICE-030 workflow tests as they were before this slice
- **When** the full project test run runs on this slice's workflow files
- **Then** every one of those checks is still made unchanged and passes, except the checks that named the refresh job as the place of the save, upload or publish step, which name the save job or the publish job instead, the check of the keepalive step's settings, which also allows the keepalive job's own token, and the table of fixed actions, which also lists the two actions that pass files between jobs
- **And** no test of either slice is removed, renamed or skipped

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-004/FR-01 | kept | AC-16 | The schedule and the guard are unchanged. |
| SLICE-004/FR-02 | kept | AC-16 | A hand-started refresh still runs at once and publishes. |
| SLICE-004/FR-03 | kept | AC-04 | The feed and the page are still built and published; publishing moves to its own job. |
| SLICE-004/FR-04 | kept | AC-04 | Memory is still saved separately, now from its own job. |
| SLICE-004/FR-05 | kept | AC-16 | The keepalive still adds one change after 45 quiet days; only how it signs in changes. |
| SLICE-004/FR-06 | kept | AC-17 | The checks workflow still runs on every change. |
| SLICE-004/FR-07 | kept | AC-14 | A failed build still leaves the last feed and fails the run. |
| SLICE-004/FR-08 | kept | AC-16 | Every job stays in the one refresh queue. |
| SLICE-004/INV-01 | kept | AC-16 | Scheduled refreshes are still held back overnight. |
| SLICE-004/INV-02 | kept | AC-16 | The single refresh queue is unchanged. |
| SLICE-004/INV-03 | kept | AC-04 | Memory still goes to the data history, never the main one. |
| SLICE-004/INV-04 | kept | AC-15 | The checks workflow still uses no stored key. |
| SLICE-004/R1 | kept | AC-16 | Overnight scheduled starts still run nothing. |
| SLICE-004/R2 | kept | AC-04 | A daytime scheduled refresh still publishes and saves memory. |
| SLICE-004/R3 | kept | AC-16 | A hand-started refresh still publishes and saves memory. |
| SLICE-004/R4 | kept | AC-14 | A failed scheduled build still keeps the last feed. |
| SLICE-004/R5 | kept | AC-14 | A failed hand-started build still keeps the last feed. |
| SLICE-030/FR-01 | kept | AC-17 | The actions fixed before stay on the same commits. |
| SLICE-030/FR-02 | kept | AC-16 | Workflow values still reach shell commands only through named step settings. |
| SLICE-030/FR-03 | kept | AC-04 | The save still comes after both builds and before the site is uploaded. |
| SLICE-030/FR-04 | kept | AC-12 | A failed save still publishes nothing and fails the run. |
| SLICE-030/FR-05 | kept | AC-13 | A failed upload or publish still keeps the saved memory. |
| SLICE-030/FR-06 | kept | AC-17 | The checks still catch an action not fixed to a commit, in the new jobs too. |
| SLICE-030/FR-07 | kept | AC-16 | The checks still catch a workflow value in a shell command. |
| SLICE-030/FR-08 | kept | AC-15 | The Reddit keys still reach the feed-building step with the scoring key. |
| SLICE-030/FR-09 | kept | AC-15 | A refresh with no Reddit keys still builds the feed. |
| SLICE-030/INV-01 | kept | AC-17 | Every action, the two new ones included, is fixed to a commit with its tag. |
| SLICE-030/INV-02 | kept | AC-16 | No shell command contains a workflow value. |
| SLICE-030/INV-03 | kept | AC-12 | The site is still uploaded only after the memory was saved in the same run. |
| SLICE-030/INV-04 | changed | INV-06 | The product owner's answer of 2026-12-03. The SLICE-004 and SLICE-030 checks that name the refresh job as the place of the save, upload or publish step name the save job or the publish job instead: in SLICE-004, AC-01 (the deploy and save-memory results, and the order build-page, save-memory, upload), AC-03 (the deploy result), AC-06 (the skipped upload, deploy and save-memory, the deployed run, and deploy as the only publishing step after both builds) and R2, R3, R4 and R5 of the decision matrix test (the deploy, save-memory and upload results); in SLICE-030, the same steps in AC-03, AC-04, AC-05, AC-09, R1 to R4 of the decision matrix test, and the replaced order check that the INV-04 test looks for. By the owner's second answer of 2026-12-03, two more SLICE-030 checks change: the AC-02 check of the keepalive step's settings also allows the keepalive job's own token, and the AC-01 table of fixed actions also lists actions/upload-artifact v4 and actions/download-artifact v4. Every other check stays unchanged. |
| SLICE-030/INV-05 | kept | AC-15 | The stored keys still reach only the refresh job's feed-building step. |
| SLICE-030/R1 | kept | AC-14 | A failed build still saves nothing. |
| SLICE-030/R2 | kept | AC-12 | A failed save still publishes nothing. |
| SLICE-030/R3 | kept | AC-13 | A failed publish still keeps the saved memory. |
| SLICE-030/R4 | kept | AC-04 | A good run still saves before it publishes. |
| SLICE-030/R5 | kept | AC-17 | An unfixed action still fails the checks. |
| SLICE-030/R6 | kept | AC-16 | A workflow value in a shell command still fails the checks. |
| SLICE-030/R7 | kept | AC-17 | Clean workflow files still pass the checks. |

## Dependencies and permissions

- **External dependencies:** The data history the save job saves the working memory to (failure: FR-13); the code-hosting service's sign-in, refused when a second one would be sent (failure: FR-11)
- **Required permissions:** None. The refresh runs on the reader's behalf; each job's own token carries only the access that job is given.

## Assumptions

- The ticket LOCAL-024 (.factory/tickets/LOCAL-024.md), from the LOCAL-022 round-2 security and architecture reviews, asks that the write token never share a job or workspace with steps that run untrusted code: a separate save job with write access that checks out fresh with hooks off, downloads only state/items.json from the build job, checks it against contracts/data/engine-state.schema.json and pushes; a build job with read-only access; SLICE-004 and SLICE-030 behaviour kept; tests in the existing workflow-check style.
- The ticket's notes ask for the credential handling as its own requirement (FR-04, FR-09, FR-10, FR-11, INV-03, INV-04), for the keepalive to push either with its token and no stored sign-in or never so two sign-ins cannot be sent, for no sign-in left by the refresh checkout, for the token to reach only the step that pushes, for the push to be proved against the code host on the first live run, and for loading the memory to keep working if the repository is ever private.
- Today (.github/workflows/refresh.yml) one refresh job with write, pages and identity access runs the load, the feed build, the page build with "npm ci", the save, the upload and the publish in one workspace, and its checkout and the keepalive checkout keep the job's sign-in in the checkout (the checkout action's default); .github/scripts/refresh-git.sh pushes with whatever sign-in the checkout holds.
- The SLICE-004 tests (engine/tests/test_slice004_scenarios.py, test_slice004_decision_matrix.py) and the SLICE-030 tests (engine/tests/test_slice030_scenarios.py, test_slice030_decision_matrix.py) check that the save, upload and publish steps are steps of the refresh job, for example result.jobs["refresh"].steps["deploy"] and publishing == [("refresh", "deploy")]; no job layout that moves the save out of the refresh job can keep those checks unchanged.
- The engine reads and writes the working memory as state/items.json beside the source list, and its shape is contracts/data/engine-state.schema.json (engine/src/feed_engine/state.py, engine/src/feed_engine/cli.py); engine/src/feed_engine/check_feed.py already reports one line per way a document does not match a contract, and engine/src/feed_engine/fetch.py caps one source at 5,000,000 bytes (MAX_SOURCE_BYTES).
- The full commit identifiers of the two new actions, read on 2026-12-03 with git ls-remote against the action repositories (both v4 tags point straight at a commit; the session's GitHub REST access was refused, so they were not read through it): actions/upload-artifact v4 = ea165f8d65b6e75b540449e92b4886f43607fa02; actions/download-artifact v4 = d3f86a106a0bac45b974a628896c90dbdf5c8093. The actions fixed by SLICE-030 keep their commits: actions/checkout v4 = 11d5960a326750d5838078e36cf38b85af677262; astral-sh/setup-uv v5 = d4b2f3b6ecc6e67c4457f6d3e41ec42d3d0fcb86; actions/setup-python v5 = a26af69be951a213d495a4c3e4e4022e16d87065; actions/setup-node v4 = 49933ea5288caeca8642d1e84afbd3f7d6820020; actions/upload-pages-artifact v3 = 56afc609e74202658d3ffba0e8f6dda462b719fa; actions/deploy-pages v4 = d6db90164ac5ed86f2b6aed7e0febac5b3c0c03e; gitleaks/gitleaks-action v2 = ff98106e4c7b2bc287b24eaf42907196329070c7.
- docs/adr/0005-github-actions-schedule-and-github-pages.md asks for least-privilege workflow permissions and no secrets on changes; docs/adr/0004-tests-use-fixtures-never-the-network.md keeps tests offline, so every proof here uses the workflow simulator in engine/tests/refresh_workflow.py and a stand-in code host on the test machine, never the real code host.
- Decided without a PM: the job that builds keeps the name refresh, so SLICE-030/INV-05 and every check that finds the feed-building step in the refresh job still hold; the new jobs are the save job and the publish job.
- Decided without a PM: the built site is passed from the refresh job to the publish job between jobs of the same run, and only the publish job uploads it to the website, after the save job succeeded, so SLICE-030/FR-03 and INV-03 hold as written; uploading the site in the refresh job would hand it to the website before the memory is saved.
- Decided without a PM: the save job runs the engine's own memory check from the project's locked dependencies, as the guard job already does, and never installs the page's packages; the locked engine dependencies are not treated as untrusted code, because the ticket names only the feed build and the page's package installs.
- Decided without a PM: the working memory is capped at 5,000,000 bytes, the same cap the engine applies to one source, checked before the file is read as a document, because the file comes from a job that read outside text; the cap is far above any real memory, which holds at most three days of judged items.
- Decided without a PM: a memory that fails a check fails the run before anything is published (the strictest reading: refuse rather than allow), exactly as a failed save does under SLICE-030/FR-04.
- Decided without a PM: the load step gets the refresh job's read-only token, because the ticket asks that loading keep working for a private repository and the load runs before any untrusted code in that job; the keepalive pushes with its token from a checkout that keeps no sign-in, rather than never pushing, because SLICE-004/FR-05 still needs the keepalive change.
- Decided without a PM: the scripts refuse, rather than replace, a sign-in the checkout already holds when a token is given, so two sign-ins can never be sent and a misconfigured checkout fails loudly; with no token they send no sign-in of their own, so the existing local tests run as before.
- Decided without a PM: the tokens are each job's own token from the run, never a stored key, so SLICE-004/INV-04 and SLICE-030/INV-05 are untouched and the reader stores nothing new.
- Decided without a PM: the refusal messages copy the voice of the existing refresh-git.sh and check-feed messages.
- The product owner (James) answered on 2026-12-03: yes, SLICE-030/INV-04 becomes this slice's INV-06; the SLICE-004 and SLICE-030 workflow checks that name the refresh job as the place of the save, upload or publish step name the save job or the publish job instead, and every other check stays unchanged.
- The product owner (James) answered a second question on 2026-12-03: yes, the SLICE-030 AC-02 check of the keepalive step's settings may also allow the keepalive job's own token, and the SLICE-030 AC-01 table of fixed actions may also list actions/upload-artifact v4 (ea165f8d65b6e75b540449e92b4886f43607fa02) and actions/download-artifact v4 (d3f86a106a0bac45b974a628896c90dbdf5c8093); every other assertion stays as it is.
- Must be confirmed on the first live run, because the tests cannot reach the real code host: the save job's push to the data branch and the keepalive's push succeed with the job's own token sent as the one sign-in; the working memory and the built site pass between the jobs; the publish job publishes the site; and the run's log shows no step of the refresh job with write access.

## Accepted defaults

- None.

## Open questions

- None.
