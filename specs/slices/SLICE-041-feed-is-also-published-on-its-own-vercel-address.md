# SLICE-041: Feed is also published on its own Vercel address

## Summary

- **Actor:** Reader
- **Trigger:** A refresh runs from the project's published refresh workflow and saves its working memory
- **Outcome:** The new feed and page are published both to the GitHub Pages address, as today, and as a production deployment of Feed's own Vercel project, so the reader can open and install Feed at its new address while the Pages address keeps working until the cutover

## Scope

### In scope

- A Vercel publish job in the refresh workflow that, only after the save job succeeded, publishes the site the refresh job built, file for file, as a production deployment of the Vercel project "feed" in the owner's team "james-frauens-projects"
- Keeping the GitHub Pages publish job exactly as it is, so the reader's current address keeps receiving every refresh
- Giving the stored Vercel key VERCEL_TOKEN to the Vercel publishing step alone, through a named setting of that step
- Publishing with one exact release of the Vercel publishing tool, named in the project
- A missing Vercel key skipping the Vercel publish with a warning instead of failing the refresh, a refused or failed Vercel publish failing the refresh, and a Vercel publish that runs longer than 10 minutes being stopped
- Hosting settings for the Vercel address so the installed app works there: the page, its manifest, icons and service worker at the root of the address, and the phone always checking for a newer service worker and feed before using a saved one
- Workflow checks in the same style as the SLICE-004, SLICE-030 and SLICE-032 workflow checks, and local proofs with a stand-in for the Vercel publishing tool, never the network

### Out of scope

- Replacing the last GitHub Pages deployment with a page that links to the new address and turning GitHub Pages off (Deferred to SLICE-042)
- The feed relay server function under the address path /api/relay in the same Vercel project (Deferred to SLICE-039)

## Preconditions

- The refresh workflow from SLICE-004, with the SLICE-030 and SLICE-032 changes, is on the integration branch with its workflow checks passing: a refresh job that builds the site and passes it on, a save job, and a publish job that publishes to GitHub Pages only after the save job succeeded
- The built site is the folder the refresh job passes on as "site": the page, its assets, the manifest, the icons, the service worker sw.js at its root and the feed file data/feed.json, all referred to by relative paths
- The Vercel key is a Vercel access token for the owner's team, stored by the owner as the repository's stored key VERCEL_TOKEN; it is "not stored" when that stored key is absent or empty
- The Vercel address is the production address of the Vercel project "feed" in the team "james-frauens-projects", whose team identifier team_IiHPx8FWi4wy400UqhHiVJaI is not a secret
- A Vercel publish "fails" when the Vercel publishing tool ends with an error, including Vercel refusing the key or the deployment

## Invariants

- **INV-01:** The stored Vercel key MUST reach only the Vercel publishing step of the refresh workflow, and no other step of any workflow MUST name it.
- **INV-02:** The Vercel publish job MUST NOT have write access to the repository and MUST NOT run the feed build, install the page's packages or build the page.
- **INV-03:** Nothing MUST be published to the Vercel address unless the working memory was saved earlier in the same run.
- **INV-04:** The Vercel publishing tool MUST be one exact release named in the project, never whatever release is newest when the refresh runs.
- **INV-05:** A Vercel publish MUST NOT run for more than 10 minutes.
- **INV-06:** The site published to the Vercel address MUST contain exactly the files of the site the refresh job built, at the same paths.
- **INV-07:** Every check the SLICE-004, SLICE-030 and SLICE-032 workflow tests made before this slice MUST still be made unchanged, except that the SLICE-004 check of the stored keys the refresh workflow names also lists the stored Vercel key, and the SLICE-030 check that looks for that SLICE-004 check looks for its new form.

## Functional requirements

- **FR-01:** [Event-driven] When the save job has succeeded and the Vercel key is stored, the system SHALL publish the built site as a production deployment of the Vercel project "feed" in the team "james-frauens-projects" from a Vercel publish job of its own.
- **FR-02:** [Event-driven] When the save job has succeeded, the system SHALL publish the built site to the GitHub Pages address from the publish job as it does today.
- **FR-03:** [Ubiquitous] The system SHALL give the stored Vercel key to the Vercel publishing step through a named setting of that step and read it in the step's command inside double quotes.
- **FR-04:** [Unwanted behavior] If the Vercel key is not stored, then the system SHALL skip the Vercel publish with the warning "VERCEL_TOKEN is not stored, so Feed was not published to Vercel." without marking the refresh as failed.
- **FR-05:** [Unwanted behavior] If the Vercel publish fails, then the system SHALL leave the last Vercel deployment in place and mark the refresh as failed.
- **FR-06:** [Unwanted behavior] If the Vercel publish has not finished 10 minutes after it started, then the system SHALL stop it, leave the last Vercel deployment in place and mark the refresh as failed.
- **FR-07:** [Unwanted behavior] If publishing to the GitHub Pages address fails, then the system SHALL still publish to the Vercel address and mark the refresh as failed.
- **FR-08:** [Unwanted behavior] If the save job fails, then the system SHALL publish nothing to the Vercel address and mark the refresh as failed.
- **FR-09:** [Ubiquitous] The system SHALL serve the page, its manifest, its icons and its service worker at the root of the Vercel address, at the same paths relative to the page as in the built site.
- **FR-10:** [Ubiquitous] The system SHALL serve the service worker file and the feed file at the Vercel address with the instruction that the phone check for a newer copy before it uses a saved one.

## Acceptance criteria

### Decision matrix

| Rule | Memory saved | Vercel key stored | Vercel publish succeeds | Pages publish succeeds | Expected outcome | Side effects | Covers |
|------|--------------|-------------------|-------------------------|------------------------|------------------|--------------|--------|
| R1   | No           | -                 | -                       | -                      | Last published feed stays at both addresses; nothing uploaded or published | Refresh recorded as failed | FR-08, INV-03 |
| R2   | Yes          | No                | -                       | Yes                    | New feed and page published at the Pages address; Vercel publish skipped with "VERCEL_TOKEN is not stored, so Feed was not published to Vercel." | Working memory saved; refresh not recorded as failed | FR-02, FR-04 |
| R3   | Yes          | No                | -                       | No                     | Last published feed stays at both addresses; Vercel publish skipped with "VERCEL_TOKEN is not stored, so Feed was not published to Vercel." | Working memory saved; refresh recorded as failed | FR-04, FR-07 |
| R4   | Yes          | Yes               | Yes                     | Yes                    | New feed and page published at both addresses | Working memory saved before either publish | FR-01, FR-02, FR-03, FR-09, FR-10, INV-01, INV-02, INV-04, INV-06 |
| R5   | Yes          | Yes               | No                      | Yes                    | New feed and page published at the Pages address; last Vercel deployment stays | Working memory saved; refresh recorded as failed | FR-02, FR-05, FR-06, INV-05 |
| R6   | Yes          | Yes               | Yes                     | No                     | New feed and page published at the Vercel address; last Pages deployment stays | Working memory saved; refresh recorded as failed | FR-01, FR-07 |
| R7   | Yes          | Yes               | No                      | No                     | Last published feed stays at both addresses | Working memory saved; refresh recorded as failed | FR-05, FR-07 |

### Scenarios

#### AC-01: A daytime refresh publishes to both addresses after the memory is saved

- **Covers:** FR-01, FR-02, INV-03
- **Given** it is 9:00am Eastern time on a weekday, a source list with one sample blog feed, and the Vercel key "test-vercel-key" stored
- **When** the scheduled refresh runs
- **Then** the save job saves the working memory, and only after that the publish job publishes the new feed and page to the GitHub Pages address and the Vercel publish job publishes them as a production deployment of the project "feed" in the team "james-frauens-projects"
- **And** the run is not recorded as failed and the main history gains no routine refresh record

#### AC-02: Only the Vercel publishing step receives the Vercel key

- **Covers:** INV-01, FR-03
- **Given** the refresh, checks, settings-check and feed-check workflow files as they will be published
- **When** they are checked before launch
- **Then** the Vercel publishing step is the only step of any workflow that names the stored Vercel key, and it receives it through a named setting read inside double quotes in its command
- **And** the stored scoring key and the Reddit sign-in keys still reach only the refresh job's feed-building step, and the checks workflow names no stored key

#### AC-03: The Vercel publish job cannot write, builds nothing and uses one fixed tool release

- **Covers:** INV-02, INV-04, INV-05
- **Given** the refresh workflow file as it will be published
- **When** it is checked before launch
- **Then** the Vercel publish job has no write access to the repository, runs no feed build, installs none of the page's packages and does not build the page
- **And** the Vercel publishing tool it runs is named by one exact release, every outside action it uses is fixed to a full commit identifier with its tag, and every checkout in it leaves no sign-in in the checkout
- **And** the Vercel publish job is stopped if it runs for more than 10 minutes

#### AC-04: A refresh with no Vercel key stored still publishes to Pages and does not fail

- **Covers:** FR-04, FR-02
- **Given** it is 9:00am Eastern time on a weekday and no Vercel key stored
- **When** the scheduled refresh runs
- **Then** the new feed and page are published to the GitHub Pages address
- **And** the Vercel publishing tool is not run, the run shows the warning "VERCEL_TOKEN is not stored, so Feed was not published to Vercel." and the refresh is not recorded as failed

#### AC-05: A refused Vercel publish fails the refresh but keeps the memory and the Pages publish

- **Covers:** FR-05
- **Given** the Vercel key "test-vercel-key" stored and a stand-in Vercel publishing tool that refuses the key
- **When** a refresh started by hand runs
- **Then** the working memory is saved and the new feed and page are published to the GitHub Pages address
- **And** the last Vercel deployment stays in place and the refresh is recorded as failed

#### AC-06: A Vercel publish that runs past 10 minutes is stopped

- **Covers:** FR-06, INV-05
- **Given** the Vercel key "test-vercel-key" stored and a stand-in Vercel publishing tool that never finishes
- **When** the Vercel publish has run for 10 minutes
- **Then** it is stopped, the last Vercel deployment stays in place and the refresh is recorded as failed
- **And** the working memory saved earlier in the run is kept

#### AC-07: A failed Pages publish still lets the Vercel publish go ahead

- **Covers:** FR-07
- **Given** the Vercel key "test-vercel-key" stored and the GitHub Pages publish failing
- **When** a refresh started by hand runs
- **Then** the new feed and page are published to the Vercel address
- **And** the last Pages deployment stays in place and the refresh is recorded as failed

#### AC-08: A failed save or a failed build publishes nothing anywhere

- **Covers:** FR-08, INV-03
- **Given** a 9:00am refresh that published to both addresses and a 9:30am refresh whose feed fails its check
- **When** the 9:30am refresh runs
- **Then** the save job, the publish job and the Vercel publish job are skipped, and the 9:00am feed and page stay at both addresses
- **And** a 10:00am refresh whose save fails also publishes nothing to either address, and both runs are recorded as failed

#### AC-09: The installed app works at the Vercel address

- **Covers:** FR-09, FR-10, INV-06
- **Given** the site a refresh built from a sample blog feed
- **When** it is prepared for the Vercel publish
- **Then** the files handed to Vercel are exactly the files of the built site, at the same paths, with the page, the manifest, the icons and sw.js at the root of the address and the manifest's start and scope still "./"
- **And** the hosting settings tell the phone to check for a newer service worker and feed file before it uses a saved copy, and leave every other path served as the file at that path

#### AC-10: Every earlier workflow check still holds

- **Covers:** INV-07
- **Given** the SLICE-004, SLICE-030 and SLICE-032 workflow tests as they were before this slice
- **When** the full project test run runs on this slice's workflow files
- **Then** every one of those checks is still made unchanged and passes, except the SLICE-004 check of the stored keys the refresh workflow names, which also lists the stored Vercel key, and the SLICE-030 check that looks for it in its new form
- **And** no test of those slices is removed, renamed or skipped

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-004/FR-03 | kept | AC-01 | A refresh still builds the feed and the page and publishes both, now to two addresses. |
| SLICE-004/FR-07 | kept | AC-08 | A failed build leaves the last published feed in place at both addresses. |
| SLICE-004/INV-04 | kept | AC-02 | The checks workflow names no stored key, the Vercel key included. |
| SLICE-030/FR-02 | kept | AC-02 | The Vercel key reaches its step through a named setting read inside double quotes. |
| SLICE-030/FR-05 | kept | AC-05 | A failed Vercel publish keeps the saved working memory and fails the refresh. |
| SLICE-030/INV-01 | kept | AC-03 | Every outside action the Vercel publish job uses is fixed to a full commit identifier with its tag. |
| SLICE-030/INV-02 | kept | AC-02 | No shell command holds a workflow value. |
| SLICE-030/INV-03 | kept | AC-08 | Nothing is published to either address unless the memory was saved earlier in the run. |
| SLICE-030/INV-05 | kept | AC-02 | The scoring key and the Reddit sign-in keys still reach only the feed-building step. |
| SLICE-032/FR-08 | kept | AC-01 | The publish job still uploads and publishes to GitHub Pages after the save job; the Vercel publish is a further separate job. Its AC-04 check of the exact list of jobs a daytime run has waits for open question 1. |
| SLICE-032/FR-13 | kept | AC-08 | A failed save publishes nothing to either address. |
| SLICE-032/INV-01 | kept | AC-03 | The Vercel publish job runs no feed build and installs none of the page's packages. |
| SLICE-032/INV-02 | kept | AC-03 | The Vercel publish job has no write access; only the save and keepalive jobs do. |
| SLICE-032/INV-03 | kept | AC-03 | Any checkout in the Vercel publish job leaves no sign-in in the checkout. |
| SLICE-032/INV-06 | changed | INV-07 | Answered yes by James (Feed owner): the SLICE-004 check of the stored keys the refresh workflow names also lists VERCEL_TOKEN (allowed only in the Vercel publishing step), the SLICE-030 check that looks for it looks for its new form, and every other earlier workflow check stays unchanged. |
| SLICE-003/FR-01 | kept | AC-09 | The manifest, its icons and its full-screen display are served at the Vercel address unchanged. |
| SLICE-003/FR-02 | kept | AC-09 | The service worker at the root of the Vercel address keeps a saved copy of the page and feed, and the phone checks for a newer one. |

## Dependencies and permissions

- **External dependencies:** Vercel, which receives and serves the production deployment (failure: FR-05); GitHub Pages, which keeps receiving the site as today (failure: FR-07)
- **Required permissions:** None. The refresh runs on the reader's behalf; the Vercel publishing step holds only the stored Vercel key, and the Vercel publish job has no write access to the repository.

## Assumptions

- docs/adr/0013-publish-on-vercel-and-keep-keys-in-server-functions.md (accepted 2026-12-12) decides that the refresh workflow's publish job deploys the built site folder as a prebuilt production deployment with the Vercel CLI, to one Vercel project named "feed" in the team "james-frauens-projects", authenticated by a token held only in the GitHub Actions secret VERCEL_TOKEN, with the project and team identifiers in the workflow as non-secrets; that the schedule, workflow_dispatch, the data branch, concurrency "refresh", the ci workflow and least-privilege permissions stand; and that cutover runs alongside Pages first, then replaces Pages with a link page and turns Pages off.
- The team identifier is team_IiHPx8FWi4wy400UqhHiVJaI (slug james-frauens-projects) and the project "feed" does not exist yet; the Vercel CLI creates and links it on the first publish (given by the engineer who requested the grooming of LOCAL-031, .factory/tickets/LOCAL-031.md).
- Today (.github/workflows/refresh.yml) the publish job takes the site, uploads it with actions/upload-pages-artifact v3 and publishes it with actions/deploy-pages v4, needs the refresh and save jobs, and holds only pages and identity access; the refresh workflow names exactly the stored keys ANTHROPIC_API_KEY, REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET.
- engine/tests/test_slice004_scenarios.py (test_ac07) asserts that the refresh workflow names exactly those three stored keys and fails on any use of stored keys it cannot read, engine/tests/test_slice030_scenarios.py (REPLACED_CHECKS, test_inv04) requires that assertion to keep its present form, and engine/tests/test_slice032_scenarios.py requires the publish job's steps to stay "take-site", "upload", "deploy" with pages and identity access and no stored key in the save, publish and keepalive jobs; so the Vercel publish needs a job of its own, and the stored-keys check is the one earlier check this slice cannot keep unchanged (INV-07).
- web/vite.config.ts builds with base "./", emits sw.js at the site root and every other script under assets/ with a hashed name; web/public/manifest.webmanifest has start_url and scope "./"; web/src/features/offline/registerServiceWorker.ts registers "./sw.js" with scope "./". The built site therefore works at the root of any address unchanged.
- docs/adr/0005-github-actions-schedule-and-github-pages.md says a missing stored key degrades a feature, never the run, and docs/adr/0004-tests-use-fixtures-never-the-network.md keeps tests offline: every proof here uses the workflow simulator in engine/tests/refresh_workflow.py and a stand-in for the Vercel publishing tool on the test machine, never Vercel.
- docs/adr/0012-read-feeds-that-block-github-through-a-small-relay-on-vercel.md and ticket LOCAL-030 put the feed relay in the same Vercel project under api/relay; the plan must build the Vercel deployment so that a later slice can add server functions under /api/ in the same project.
- Decided without a PM: this slice publishes to Vercel alongside GitHub Pages and leaves the Pages publish job untouched; the link page and turning Pages off are the next slice (SLICE-042), after the owner has checked the new address, because ADR-0013's cutover asks for that order and it keeps the reader's current address working.
- Decided without a PM: a missing Vercel key skips the Vercel publish with a warning and does not fail the refresh (FR-04), because the owner creates the key after this lands and ADR-0005 says a missing stored key never fails the run while Pages still publishes; SLICE-042 is expected to make a missing key fail the refresh once Pages is turned off.
- Decided without a PM: the Pages publish and the Vercel publish run in separate jobs that each wait only for the save job, so an outage at one host never holds back the other, and either failing marks the refresh as failed (FR-05, FR-07), as a failed publish does today.
- Decided without a PM: a Vercel publish is stopped after 10 minutes (INV-05, FR-06), bounding time spent on an outside service as CLAUDE.md asks; a prebuilt deployment of a site this size normally finishes in about a minute, and 10 minutes stays well inside the 30-minute refresh interval.
- Decided without a PM: the service worker and the feed file are served with the instruction to check for a newer copy before using a saved one (FR-10), so a refresh reaches an installed app at the next open as it does on Pages; the hashed assets need no such instruction.
- Decided without a PM: the warning text "VERCEL_TOKEN is not stored, so Feed was not published to Vercel." follows the plain one-line style of the refresh's existing messages.
- Answered by James (Feed owner) (2026-12-12T14:44:28Z, in conversation): should SLICE-032/INV-06 change so that the SLICE-004 check of the stored keys the refresh workflow names also lists VERCEL_TOKEN (allowed only in the Vercel publishing step), and the SLICE-030 check that looks for that check looks for its new form, with every other earlier workflow check unchanged (INV-07)? "Yes." Source: .factory/local/answers/LOCAL-031.json.
- Owner's one-time setup, from ADR-0013's consequences: create a Vercel access token scoped to the team james-frauens-projects; store it in the GitHub repository as the Actions secret VERCEL_TOKEN; do not connect the repository through Vercel's own Git integration, so only the refresh publishes; after the first Vercel publish, open the new address and add it to the home screen.

## Accepted defaults

- None.

## Open questions

- Should this slice's INV-07 also allow the SLICE-032 AC-04 check that a daytime refresh runs exactly the jobs guard, refresh, save, publish and keepalive, each succeeding (engine/tests/test_slice032_scenarios.py, test_ac04, `assert {name: job.status for name, job in result.jobs.items()} == dict.fromkeys(JOBS, "success")` with JOBS = ("guard", "refresh", "save", "publish", "keepalive")), to also list the Vercel publish job, with every other earlier workflow check unchanged? Recommended: yes, because FR-01 puts the Vercel publish in a job of its own in the refresh workflow, so a daytime run has six jobs and that check cannot stay exactly as it is; folding the Vercel publish into the publish job instead would break the SLICE-032 check that the publish job's steps are exactly "take-site", "upload", "deploy". Found while planning, after the first answer was folded in. Follow up: the product owner (James).
