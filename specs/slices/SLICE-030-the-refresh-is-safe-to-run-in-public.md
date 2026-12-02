# SLICE-030: The refresh is safe to run in public

## Summary

- **Actor:** Reader
- **Trigger:** A refresh runs, or a change to the project is checked, from the project's published workflow files
- **Outcome:** Every workflow runs only outside actions fixed to an exact commit, no workflow value is pasted into a shell command, a published feed never has unsaved working memory, and the feed-building step alone receives the reader's stored Reddit sign-in keys

## Scope

### In scope

- Fixing every outside action in every workflow file to the full 40-character commit identifier its current release tag points to, with that tag written in a comment on the same line
- Passing every workflow value a shell command needs through a named setting of its step, read inside double quotes, instead of writing it into the command
- Saving the refresh's working memory after the feed and the page are built and before the site is uploaded and published, so a failed save fails the run before anything is published
- Giving the refresh job's feed-building step, and no other step, the reader's stored Reddit sign-in keys (client ID and client secret) next to the scoring key, so a refresh with no Reddit keys stored still runs
- Checks, in the same style as the SLICE-004 workflow checks, that fail on an unfixed action or a workflow value inside a shell command in any workflow file, and that prove the new save order
- Replacing the four SLICE-004 checks that pinned the old save order, the old way two values reached shell commands, and the scoring key as the refresh's only stored key; every other SLICE-004 check stays as it is

### Out of scope

- Automatic proposals to move fixed actions to newer releases (Deferred to SLICE-031)

## Preconditions

- The refresh and checks workflows from SLICE-004 are on the integration branch, with their workflow checks passing
- An outside action is any step's "uses" entry that is not a path inside the project (a path starting with "./")
- A workflow value is any text of the form "${{ ... }}" in a workflow file
- A full commit identifier is exactly 40 lowercase hexadecimal characters

## Invariants

- **INV-01:** Every outside action in every workflow file MUST be named by a full commit identifier followed on the same line by a comment naming the release tag it stands for.
- **INV-02:** A shell command in any workflow file MUST NOT contain a workflow value.
- **INV-03:** The refresh MUST NOT upload or publish the site unless its working memory was saved earlier in the same run.
- **INV-04:** Every check the SLICE-004 workflow tests made before this slice MUST still be made unchanged, except the four this slice replaces (the save-after-publish order, the default branch written into the keepalive command, the event name written into the guard command, and the scoring key as the refresh workflow's only stored key).
- **INV-05:** The stored scoring key and Reddit sign-in keys MUST reach only the refresh job's feed-building step, and the checks workflow MUST NOT name any of them.

## Functional requirements

- **FR-01:** [Ubiquitous] The system SHALL refer to each outside action by the full commit identifier that the release tag it used before this slice points to, with that tag in a comment on the same line.
- **FR-02:** [Ubiquitous] The system SHALL pass each workflow value that a shell command needs through a named setting of that step and read it in the command inside double quotes.
- **FR-03:** [Event-driven] When a refresh has built the feed and the page, the system SHALL save its working memory before uploading and publishing the site.
- **FR-04:** [Unwanted behavior] If saving the working memory fails, then the system SHALL leave the last published feed in place and mark the refresh as failed.
- **FR-05:** [Unwanted behavior] If uploading or publishing the site fails after the working memory was saved, then the system SHALL keep the saved working memory and mark the refresh as failed.
- **FR-08:** [Event-driven] When a refresh builds the feed, the system SHALL give the feed-building step the reader's stored Reddit client ID and Reddit client secret alongside the scoring key.
- **FR-09:** [Unwanted behavior] If the reader has not stored the Reddit sign-in keys, then the system SHALL build the feed without them and not fail the refresh for their absence.
- **FR-06:** [Unwanted behavior] If a workflow file names an outside action without a full commit identifier and a tag comment, then the workflow checks SHALL fail with "<file>: step <step> uses <action> without a full commit identifier and its tag".
- **FR-07:** [Unwanted behavior] If a shell command in a workflow file contains a workflow value, then the workflow checks SHALL fail with "<file>: step <step> puts a workflow value inside its shell command".

## Acceptance criteria

### Decision matrix

| Rule | Step (Refresh / Workflow check) | Build succeeds | Memory saved | Publish succeeds | Every action fixed | Value in a shell command | Expected outcome | Side effects | Covers |
|------|---------------------------------|----------------|--------------|------------------|--------------------|--------------------------|------------------|--------------|--------|
| R1   | Refresh                         | No             | -            | -                | -                  | -                        | Last published feed stays; working memory not saved | Refresh recorded as failed | INV-03 |
| R2   | Refresh                         | Yes            | No           | -                | -                  | -                        | Last published feed stays; nothing uploaded or published | Refresh recorded as failed | FR-04, INV-03 |
| R3   | Refresh                         | Yes            | Yes          | No               | -                  | -                        | Last published feed stays | Working memory saved separately; refresh recorded as failed | FR-05 |
| R4   | Refresh                         | Yes            | Yes          | Yes              | -                  | -                        | New feed and page published | Working memory saved separately before publishing | FR-03, INV-03 |
| R5   | Workflow check                  | -              | -            | -                | No                 | -                        | Checks fail with "<file>: step <step> uses <action> without a full commit identifier and its tag" | None | FR-06, INV-01 |
| R6   | Workflow check                  | -              | -            | -                | Yes                | Yes                      | Checks fail with "<file>: step <step> puts a workflow value inside its shell command" | None | FR-07, INV-02 |
| R7   | Workflow check                  | -              | -            | -                | Yes                | No                       | Checks pass; No message shown | None | FR-01, FR-02, INV-01, INV-02 |

### Scenarios

#### AC-01: Every action in the published workflows is fixed to an exact commit

- **Covers:** FR-01, INV-01
- **Given** the refresh and checks workflow files as they will be published
- **When** they are checked before launch
- **Then** every outside action in them is named by the full commit identifier listed for its tag under Assumptions, followed by a comment naming that tag, including the uv setup step in the refresh job that holds the scoring key
- **And** the checks workflow still names no secret key the reader stores and still runs the project's tests and checks on every change

#### AC-02: Workflow values reach shell commands only through named step settings

- **Covers:** FR-02, INV-02
- **Given** the refresh workflow file as it will be published
- **When** it is checked before launch
- **Then** no shell command in any workflow file contains a workflow value
- **And** the guard reads how the run was started, and the keepalive reads the default branch name, from a named setting of their step inside double quotes
- **And** a refresh started by hand at 1:00am Eastern time is still let through, a scheduled one at 2:00am is still held back, and the keepalive still adds its one change to the default branch after 46 quiet days

#### AC-03: A daytime refresh saves its memory before it publishes

- **Covers:** FR-03, INV-03
- **Given** it is 9:00am Eastern time on a weekday
- **When** the scheduled refresh runs
- **Then** the working memory is saved separately from the main history after the feed and the page are built and before the site is uploaded
- **And** a new feed and page are published and the main history gains no routine refresh record

#### AC-04: A failed save publishes nothing

- **Covers:** FR-04, INV-03
- **Given** the feed published at 9:00am and the 9:30am refresh builds the feed and the page but cannot save its working memory
- **When** the 9:30am refresh runs
- **Then** nothing is uploaded or published, the 9:00am feed is still published, and the refresh is marked failed

#### AC-05: A failed publish keeps the saved memory

- **Covers:** FR-05
- **Given** the 9:30am refresh saves its working memory and then cannot publish the site
- **When** the 9:30am refresh runs
- **Then** the working memory saved by the 9:30am refresh stays saved, the 9:00am feed is still published, and the refresh is marked failed

#### AC-06: The checks catch an action that is not fixed to a commit

- **Covers:** FR-06
- **Given** a copy of the refresh workflow whose step "Set up uv" names "astral-sh/setup-uv@v5"
- **When** the workflow checks read it
- **Then** they fail with "refresh.yml: step Set up uv uses astral-sh/setup-uv@v5 without a full commit identifier and its tag"

#### AC-07: The checks catch a workflow value inside a shell command

- **Covers:** FR-07
- **Given** a copy of the refresh workflow whose step "keepalive" writes the default branch value straight into its shell command
- **When** the workflow checks read it
- **Then** they fail with "refresh.yml: step keepalive puts a workflow value inside its shell command"

#### AC-10: Only the feed-building step receives the Reddit sign-in keys

- **Covers:** FR-08, INV-05
- **Given** the refresh and checks workflow files as they will be published
- **When** they are checked before launch
- **Then** the refresh job's feed-building step reads the stored Reddit client ID, Reddit client secret and scoring key, and no other step of any workflow reads any of the three
- **And** the checks workflow names none of them

#### AC-11: A refresh with no Reddit keys stored still builds the feed

- **Covers:** FR-09
- **Given** the reader has stored no Reddit sign-in keys, so the feed-building step receives them as empty text, and a source list with one sample blog feed
- **When** the feed-building step's commands run
- **Then** the feed is built and passes its check, and nothing in the workflow makes the step or the refresh depend on the keys being stored

#### AC-08: Every other SLICE-004 workflow check still holds

- **Covers:** INV-04
- **Given** the SLICE-004 workflow tests as they were before this slice
- **When** the full project test run runs on this slice's workflow files
- **Then** every SLICE-004 check is still made unchanged and passes, except the four this slice replaces, each with a check proving the new rule

#### AC-09: A failed build saves nothing and publishes nothing

- **Covers:** INV-03
- **Given** the feed published at 9:00am and a build error in the 9:30am refresh
- **When** the 9:30am refresh runs
- **Then** the working memory is not saved, nothing is uploaded or published, the 9:00am feed is still published, and the refresh is marked failed

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-004/FR-01 | kept | AC-02 | The schedule and the guard's decision are unchanged; only how the guard reads the event changes. |
| SLICE-004/FR-02 | kept | AC-02 | A hand-started refresh is still let through at any time. |
| SLICE-004/FR-03 | kept | AC-03 | The feed and the page are still built and published. |
| SLICE-004/FR-04 | kept | AC-03 | Memory is still saved separately; it is now saved before publishing. |
| SLICE-004/FR-05 | kept | AC-02 | The keepalive still pushes to the default branch after 45 quiet days. |
| SLICE-004/FR-06 | kept | AC-01 | The checks workflow still runs on every change. |
| SLICE-004/FR-07 | kept | AC-09 | A failed build still leaves the last feed and fails the run. |
| SLICE-004/FR-08 | kept | AC-08 | The single refresh queue is unchanged. |
| SLICE-004/INV-01 | kept | AC-02 | Scheduled refreshes are still held back overnight. |
| SLICE-004/INV-02 | kept | AC-08 | The single refresh queue is unchanged. |
| SLICE-004/INV-03 | kept | AC-03 | Memory still goes to the separate data history, never the main one. |
| SLICE-004/INV-04 | kept | AC-10 | The checks workflow still names no stored key; the Reddit keys go to the refresh job only. |
| SLICE-004/R1 | kept | AC-02 | Overnight scheduled starts still run nothing. |
| SLICE-004/R2 | kept | AC-03 | A daytime scheduled refresh still publishes and saves memory. |
| SLICE-004/R3 | kept | AC-03 | A hand-started refresh still publishes and saves memory. |
| SLICE-004/R4 | kept | AC-09 | A failed scheduled build still keeps the last feed. |
| SLICE-004/R5 | kept | AC-09 | A failed hand-started build still keeps the last feed. |

## Dependencies and permissions

- **External dependencies:** The data history the refresh saves its working memory to (failure: FR-04); the code-hosting service's free website, which publishes the site (failure: FR-05)
- **Required permissions:** None. The refresh runs on the reader's behalf, and the workflow checks run on every change with no stored key.

## Assumptions

- The ticket LOCAL-022 (.factory/tickets/LOCAL-022.md) asks for exactly these three changes from LOCAL-004's security review, with tests in the SLICE-004 workflow-test style and no other behaviour change.
- The workflow files today are .github/workflows/refresh.yml and .github/workflows/ci.yml; together they use actions/checkout@v4, astral-sh/setup-uv@v5, actions/setup-python@v5, actions/setup-node@v4, actions/upload-pages-artifact@v3, actions/deploy-pages@v4 and gitleaks/gitleaks-action@v2. Two shell commands hold a workflow value: the guard step "due" (the event name) and the keepalive step "keepalive" (the default branch), both in refresh.yml.
- Today the refresh job saves its working memory after it publishes (.github/workflows/refresh.yml, step "save-memory" after "deploy"), and test_ac01 in engine/tests/test_slice004_scenarios.py asserts that order; test_ac04 there asserts the default branch value is written into the keepalive command, and guard_decision in engine/tests/test_slice004_decision_matrix.py asserts the event name value is written into the guard command. test_ac07 there also asserts the scoring key is the refresh workflow's only stored key. These are the four checks INV-04 lets this slice replace.
- The full commit identifiers each tag pointed to on 2026-12-02, read from the action repositories with git ls-remote (the commit a tag peels to, where the tag is annotated); the session's GitHub REST access was refused, so these were not read through it: actions/checkout v4 = 11d5960a326750d5838078e36cf38b85af677262; astral-sh/setup-uv v5 = d4b2f3b6ecc6e67c4457f6d3e41ec42d3d0fcb86; actions/setup-python v5 = a26af69be951a213d495a4c3e4e4022e16d87065; actions/setup-node v4 = 49933ea5288caeca8642d1e84afbd3f7d6820020; actions/upload-pages-artifact v3 = 56afc609e74202658d3ffba0e8f6dda462b719fa; actions/deploy-pages v4 = d6db90164ac5ed86f2b6aed7e0febac5b3c0c03e; gitleaks/gitleaks-action v2 = ff98106e4c7b2bc287b24eaf42907196329070c7.
- Item 5 of the ticket (.factory/tickets/LOCAL-022.md, from LOCAL-012's plan) asks for the Reddit client ID and client secret to reach the refresh job's engine step from the repository's stored keys, next to the scoring key, through that step's own settings only, with missing keys never failing the run; docs/adr/0005-github-actions-schedule-and-github-pages.md and docs/adr/0008-reddit-api-with-rss-fallback-and-escape-proof-links.md name them REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET and say a missing one degrades a feature, never the run.
- The engine on the integration branch does not read the Reddit keys yet (no mention under engine/src); Reddit fetching arrives with SLICE-012, so today the keys are only handed to the step. The code-hosting service gives a stored key that does not exist as empty text.
- Hosting, scheduling and publishing stay on the services decided in docs/adr/0005-github-actions-schedule-and-github-pages.md, which already asks for least-privilege workflows and no secrets on changes; tests stay offline as docs/adr/0004-tests-use-fixtures-never-the-network.md requires, so the checks verify the form of each identifier and the table above, never the network.
- Decided without a PM: each action is fixed to the commit its current tag points to, with no move to a newer release, because the ticket asks for no behaviour change; the comment names the tag used today (for example "v4").
- Decided without a PM: the save comes after both the feed and the page are built and before the upload, not straight after the feed is built, so a failed build still saves nothing, as SLICE-004 does today; this is the smallest change that meets the ticket's rule.
- Decided without a PM: when publishing fails after the save, the saved memory stays (FR-05), because undoing it would bring back the repeat scoring the ticket exists to prevent.
- Decided without a PM: the rules cover every workflow file in .github/workflows (".yml" or ".yaml"), so a workflow added later is checked too; a path inside the project ("./...") is not an outside action and needs no commit identifier.
- Decided without a PM: workflow values stay allowed outside shell commands (step settings, conditions, job outputs and action inputs), because only shell commands are open to injection; the named settings are written in capitals, for example EVENT_NAME and DEFAULT_BRANCH.
- Decided without a PM: AC-11 is proved offline by running the feed-building step's own commands with both Reddit keys set to empty text against a saved sample feed, and by checking that no condition in the refresh workflow reads them, because the live service cannot be reached from tests.
- Decided without a PM: the two check failure messages (FR-06, FR-07) are worded in the style of the existing SLICE-004 check messages, and an unfixed action is reported before a value in a shell command when one file has both.

## Accepted defaults

- None.

## Open questions

- None.
