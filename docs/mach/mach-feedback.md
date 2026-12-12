# MACH feedback log

Hiccups found while using MACH 0.19.0 (script install) to build Feed, written up for the MACH maintainer.

**Setup:** Claude Code cloud session (Linux container, iPad-only owner), one person acting as both product manager and engineer on the same machine, local ticket provider, GitHub repo reachable but `gh` restricted by the sandbox (REST search only; GraphQL and attestation refused), no Fable credits on the account.

Each entry: what happened → impact → workaround used → suggestion. Newest at the bottom; add more as they come up.

---

## Install and setup

### 1. Installer can't find the newest release when the GitHub API is rate-limited
- **What:** `install.sh` failed with "the newest MACH release … could not be found".
- **Workaround:** `MACH_VERSION=0.19.0`.
- **Suggestion:** fall back to the `releases/latest` redirect (no API quota), or print the exact `MACH_VERSION=<latest known>` line to copy.

### 2. A restricted `gh` makes provenance verification refuse the whole install
- **What:** the checksum matched, but `gh attestation verify` failed because the sandboxed `gh` can't call the attestation API. The installer treated this as a failed verification and refused.
- **Impact:** an install that would have succeeded with no `gh` at all was refused because `gh` was present.
- **Workaround:** ran the installer with `gh` removed from `PATH`, which took the documented "provenance not verified (GitHub CLI not available)" path.
- **Suggestion:** distinguish "could not verify (gh can't reach the API / not authorized)" from "verified and failed". Treat the first like no `gh`, unless `MACH_REQUIRE_PROVENANCE=1` is set.

### 3. Script install needs a Claude Code restart before `/mach` commands exist
- **What:** cloud sessions can't restart mid-conversation, so `/mach doctor` and the other skills weren't available in the installing session.
- **Workaround:** ran `.claude/skills/*/scripts/*.py` directly until a new session picked the skills up.
- **Suggestion:** mention in the install output that the scripts can be run directly, with the doctor command line.

### 4. The default planning model (Fable) fails with no fallback
- **What:** `models.planning: fable` failed: "Fable 5.2 requires usage credits" (HTTP 429). The grooming worker died.
- **Workaround:** set `models.planning` to `opus`.
- **Suggestion:** have `doctor` check that each configured model tier is usable, or fall back one tier with a note.

## GitHub detection

### 5. A partly working `gh` blocks Product Studio and intake instead of falling back to folders
- **What:** `studio.py slice ready` refused with "GitHub GraphQL is not available from Claude Code sessions". It did not use the documented ready-folder path. `run.py pull` also reported "GitHub could not be read (forbidden)" on every run.
- **Workaround:** ran Studio and intake with `gh` hidden from `PATH`, then used `product import <folder>`.
- **Suggestion:** when `gh` is installed but GitHub refuses (403, GraphQL blocked, or not authorized), offer or auto-select the folder handoff, with a setting such as `tickets.github.enabled: false` to force it.

## Integration branch

### 6. Integration-branch settings are split and mostly undocumented
- **What:** the owner can't push to `main`, so the factory had to integrate on a development branch.
  - Dispatch refused with "The main checkout is not on 'main'…".
  - Intake honours `factory.integration_branch` (found by reading `intake.py`).
  - The merge station only reads `merge.into`, and refused with "The main checkout is not on main" until that was set too.
- **Workaround:** set both `factory.integration_branch` and `merge.into` to the development branch.
- **Suggestion:** use one setting read by every station (intake, dispatch, build `update_from_main`, merge, cleanup, release), and list it in the README's Settings table.

## Product Studio and factory on one machine

### 7. Spec file names clash between Studio drafts and cells (`duplicate-slice-id`)
- **What:** Studio lets the agent choose `SLICE-NNN-<name>.md`. Dispatch writes the cell's copy as `spec_name()`, the first 8 words of the title. `cell.py registries()` includes the Studio draft folder, and the sibling check only skips files with the same name. Dispatch of SLICE-001 was refused because the same slice existed under two names.
- **Workaround:** renamed the Studio draft specs to the `spec_name()` form and updated `spec_path` in the four Studio slice records (content and SHA unchanged).
- **Suggestion:** pick one rule.
  - Studio could enforce `spec_name()` itself, or
  - dispatch could reuse the Studio file name, or
  - the duplicate check could ignore a sibling with the same slice ID and the same spec SHA-256.

### 8. Intake reports already-imported folders as "not accepted"
- **What:** after `product import`, every later `pull` lists each imported slice under "Not accepted, never built: … already taken in from its import". It reads like a failure.
- **Suggestion:** list these as "already taken in (LOCAL-00N)" or leave them out.

## Grooming and planning

### 9. The contract engineer can't be started from inside the intent skill's sub-agent
- **What:** the `plan` step's worker reported "no way to start a separate contract-engineer agent here" and wrote contracts and plan itself. This happened on both tickets.
- **Suggestion:** have `RUN next` name `mach-contract-engineer` as the `agent_type` for `plan`, so the supervisor starts it directly, not nested.

### 10. A plan's test command can disagree with the build station's
- **What:**
  - The plan said the suite was `make test e2e`.
  - `build.py start` recorded `make test`, picked up by the audit from the Makefile, and ignored the plan.
  - The test-first task for a Playwright test could then never be seen failing.
  - The recorded `test_cmd` can't be changed after start.
- **Workaround:** made the project's `make test` include e2e, then merged the integration branch into the cell so the recorded command ran it. No replan was needed.
- **Suggestion:** at `start`, warn or refuse when the plan's declared test command differs from the one recorded. Or let a person change `test_cmd` on a started cell.

## Build station

### 11. Fresh cells have no installed dependencies, and the error blames the plan
- **What:** every new worktree lacks `node_modules`, so the baseline run fails with `vitest: not found` (exit 127). The station's message suggested re-planning or abandoning the ticket.
- **Workaround:** a person runs `make setup` in each new cell.
- **Suggestion:** add an optional `build.commands.setup`, run once when a cell is created or before the baseline. Diagnose exit 127 ("command not found") as an environment problem, not a grooming problem.

### 12. Builders can't install a dependency their plan adds
- **What:** a plan task added `ajv@8.17.1` as a devDependency (with a proposed ADR). The builder may only run `BUILD` commands, so it stopped and asked a person to run `npm install`.
- **Suggestion:** let the build station install exactly the dependencies the plan declares (pinned), recorded for the security reviewer like other dependency changes.

### 13. Formatting and lint can't be fixed inside the station (happened on 3 of 3 tickets)
- **What:**
  - Per-task `red`/`green` gates run the tests but not the formatter.
  - `finish` runs `make lint` (ruff format check, Prettier check) and refused on formatting of committed test files.
  - The builder can't amend done tasks, `add-task` works only in a revision round, and `finish` refuses uncommitted changes.
  - So no in-station path existed.
- **Workaround:** the owner approved a standing rule. When the formatter is the only failing check, a person commits its output, labelled formatting-only.
- **Also:** LOCAL-017 hit the same wall with ruff E501 (line too long) in two committed tests. The formatter can't fix that, so the owner extended the standing rule to layout-only line wrapping.
- **Suggestion:** run the formatter check (or auto-format) at each `red`/`green`. Or allow one `[style]` commit at `finish` that the station checks is formatter-only.

### 14. A mistaken requirement ID in a revision task's text can't be removed
- **What:** a builder typed "(FR-04, INV-05)" into a revision task, but INV-05 doesn't exist. `red` required every ID in the task text to appear in the test, and there was no way to edit the task text. A wrong trace ended up in a test docstring.
- **Suggestion:** validate IDs in `add-task` against `spec.json`, or allow correcting a pending task's text.

## Review and ADRs

### 15. A Medium-risk ticket's proposed ADR can't be accepted after it's built
- **What:** `cell.py adr-accept LOCAL-002 --adr ADR-0011` refused with "accepted after its plan is checked and before it is built; LOCAL-002 is 'built'". Medium-risk builds don't wait for acceptance, so by the time the owner decides, the ticket is usually built.
- **Workaround:** let it land as proposed, then accept on the integration branch with `run.py adr accept`.
- **Suggestion:** allow `adr-accept` on the ticket branch until merge, for tickets whose builds didn't wait on it.

## Cloud and ephemeral environments

### 16. Important records live in git-ignored folders that a cloud container loses
- **What:** Studio drafts (`.factory/studio/`), tickets, the intake ledger and archives (`.factory/archive/*.tar.gz`, `runs.jsonl`) are all git-ignored. In a reclaimed cloud container they're gone.
- **Workaround:** committed the ready folders (`product/ready/`) and a script that recreates the Studio drafts.
- **Suggestion:** add a documented "ephemeral machine" mode that commits archives and run records, or a `records.publish_command` recipe for that case.

### 17. A merged dependency change makes the main checkout audit as "not ready"
- **What:** LOCAL-002 merged a lockfile change (a new devDependency). The main checkout's installed packages weren't refreshed, so the next readiness check failed the build and tests (Bronze, "BLOCKED"). That held every ticket until a person reinstalled.
- **Workaround:** ran `make setup` in the main checkout, then re-ran the audit (Gold again).
- **Suggestion:** after a merge that changes a manifest or lockfile, have the merge station (or the audit) run the configured setup command before judging the repository. At least say "dependencies changed since install" instead of "the build fails".

### 18a. Starting `mach-contract-engineer` directly gives inconsistent results
- **What:** started as an agent type with the routing sheet's plan prompt (`/mach-intent LOCAL-00N`), it planned LOCAL-003 and LOCAL-004 fine. For LOCAL-005 it refused, saying its prompt lacked the brief path, the cell JSON, the plan template and `cell.py` (inputs only the intent skill supplies).
- **Workaround:** a general sub-agent on the planning model with the routing sheet's prompt, as the run skill says.
- **Suggestion:** have `RUN next` print the full contract-engineer prompt (with those four inputs) for the `plan` step, together with `agent_type: mach-contract-engineer`. Then the supervisor can start it directly and the result is the same every time.

### 18. Headless grooming can't start the contract engineer either
- **What:** like item 9, the headless intent worker wrote contracts and plan itself, because it couldn't start `mach-contract-engineer`. Starting the contract engineer directly from the supervisor (as the agent type for the `plan` step) worked as a workaround for the next tickets.

### 19. Parallel tickets collide on shared local resources (a fixed test-server port)
- **What:** with 3 tickets building at once, two cells ran the Playwright suite at the same time. Both previews used port 4173, so one baseline failed with "port already used". The station read it as a grooming problem and suggested re-planning.
- **Workaround:** changed the project's Playwright config so each checkout gets its own port, derived from a hash of the working directory.
- **Suggestion:** have `audit` warn about fixed ports or shared temp paths in test configs when `factory.max_parallel` > 1. Expose the cell index as an environment variable (for example `MACH_CELL_INDEX`) that projects can use to pick ports.

### 20. Missing type stubs block `finish`, and the builder can't add the config fix
- **What:** LOCAL-004 imported `jsonschema` in engine code for the first time. `mypy --strict` failed ("Library stubs not installed"). The builder had no way to change `engine/pyproject.toml` after its tasks were done, the same trap as item 13.
- **Workaround:** with the owner's approval, a person extended the existing `[[tool.mypy.overrides]] ignore_missing_imports` entry to cover `jsonschema`.
- **Suggestion:** when a plan adds a first import of a library, have the contract engineer add the type-checker setting or stub dependency as a plan task. Better still, run lint and type checks per task (see item 13).

### 21. A worker restart loses sub-agents' final reports, and the cell state is the only truth
- **What:** the cloud session's worker restarted twice. Background builders and planners that finished just before were reported only as "completed", with their transcripts cut off before the final message.
- **Workaround:** read `build.py status` and `run.py next` for each ticket. MACH's own records were complete and correct, which is the design working as intended ("believe the records, not the reports").
- **Suggestion:** none needed for MACH. One idea: a `run.py status --since <time>` that summarises what each station recorded recently, for catching up after interruptions.

### 22. Web verification depends on the verifier finding a browser route by itself
- **What:** the station's Python had no `playwright` module. LOCAL-002's and LOCAL-003's verifiers worked around this by driving the project's Node Playwright from a Python driver. LOCAL-005's verifier decided that wasn't allowed and returned INCOMPLETE_EVIDENCE: no browser proof for the card's "+1 sources".
- **Workaround:** a fresh verifier was told the machine fact (Node Playwright is available) and re-ran.
- **Suggestion:** have `verify start` report the browser tooling it detected (Python or Node Playwright, browser path) and the sanctioned way to call it. Then every verifier takes the same route.

### 23. Scenarios that only the live platform can show can't pass verify, and fixing the spec costs a full rebuild
- **What:** SLICE-004's AC-05 ("refreshes never overlap") and AC-07 ("checks run without secrets") describe how GitHub Actions behaves. The verifier proved the other 12 items but couldn't prove these two before deployment, so the result was INCOMPLETE_EVIDENCE. Re-verifying would just loop.
- **Workaround:**
  1. The owner reworded both as checks of the published settings.
  2. Studio `slice reopen` and `slice ready` made revision 2.
  3. Because work already in the line is never changed, LOCAL-004 had to be abandoned (archived with a branch bundle) and rebuilt from scratch on the same ticket.
- **Suggestion:**
  - Have the interview (or the plan check) flag scenarios whose "When" needs a deployed platform, and ask for a pre-deploy form plus a post-deploy check.
  - Or allow a recorded "proven after release" item that release qualification picks up, instead of blocking verify.

### 24. Changing the project's test command can break CI without any station noticing
- **What:** adding the Playwright tests to `make test` (item 10's workaround) made every GitHub CI run fail from then on, because CI installed the browser only in a later step. Nothing in MACH looks at CI results, so it went unnoticed for 12 pushes, until the run list was checked by hand.
- **Workaround:** moved the browser install before `make test` in `ci.yml`.
- **Suggestion:** have `audit` (or `doctor`) read the latest CI conclusion for the integration branch when GitHub is reachable, and flag a red CI as "the factory's local green doesn't match CI".

### 25. Two parallel tickets edited the same engine files and conflicted at merge
- **What:** the scheduler ran LOCAL-005 (cleaning) and LOCAL-006 (judging) at the same time, though both changed `refresh.py` and `build.py`. LOCAL-005 merged first. LOCAL-006's merge was refused with a conflict for a person to resolve, and its approval was voided, so it needed a fresh verify and review.
- **Workaround:** on the owner's approval, a person resolved it, keeping both sides (clean, then select, then judge). It was 301 + 131 + 5 tests green, then back to verify and review.
- **Suggestion:** the overlap rule compares the files plans *list*. LOCAL-005's plan listed `refresh.py` and LOCAL-006's plan listed `refresh.py` too, but LOCAL-006 was planned while LOCAL-005 was already building. Re-check overlap when a ticket's plan is recorded against tickets already in the line, and hold the later one.

### 26. A ticket waiting for a dependency still holds one of the three places
- **What:** LOCAL-010 (revision 2, which now depends on LOCAL-008) counts against `factory.max_parallel` while it waits for LOCAL-008 to be integrated. Six other ready slices wait for a free place meanwhile.
- **Suggestion:** don't count a ticket whose dependencies aren't integrated as occupying a place, or release its place until they are.

### 27. Missing slice dependency found only at planning (author's slip, caught well)
- **What:** the PRD-to-slices map (written by the PM's delegate) made SLICE-010 depend only on SLICE-002, though its FR-02 needs SLICE-008's seen divider. The contract engineer caught it with `cell.py spec-question`, and the PM answered with a revision adding the dependency. This is MACH working as designed.
- **Suggestion:** at `prd map` / `slice check`, warn when a spec names behaviour ("seen divider") that another slice's spec introduces but the slice doesn't depend on.

### 28. Planner couldn't start the contract engineer from a subagent
- **What:** for LOCAL-009 rev 2, the planning worker (itself a subagent) couldn't start `mach-contract-engineer`, so it wrote plan.md itself from the engineer's brief. The plan check passed, but no fresh-context worker produced the plan.
- **Suggestion:** let the plan station record who wrote the plan (fresh contract engineer or fallback), and have review flag a fallback plan for an extra look.

### 29. Builders stopped by a usage limit leave claims to lapse
- **What:** all three running builders hit the account's 5-hour usage limit at once and stopped mid-task. Their claims would have lapsed after 90 minutes. `run.py next --holder` renewed them cleanly once the limit reset, and the builders resumed from their saved state.
- **Suggestion:** document "resume after a provider rate limit" in the build station, and consider a claim state like `paused-rate-limit` so status doesn't show the ticket as abandoned.

### 30. A lint failure found at `finish` can't be fixed inside the build station
- **What:** LOCAL-007's last check (mypy strict) failed on one line of a task's own code. `finish` refuses uncommitted changes, and `add-task` is allowed only in a revision round, so the builder had no way to commit the one-line, behaviour-neutral fix. A person approved it and the coordinator committed it outside the station.
- **Suggestion:** let `finish` accept a lint-only fixup commit on files the plan already covers (recorded as a deviation), or run lint at each task's `green` gate so the failure shows up while the task is still open.

### 31. Flaky web test seen by two builders
- **What:** `web/src/features/seen/` tests (`ac01-view-marks-seen`, `matrix` R2-1) failed once each in LOCAL-010's and LOCAL-007's runs with no related change, then passed on rerun. MACH's gates refused the step correctly, but had no notion of a known-flaky test.
- **Suggestion:** have the build station record a test that fails then passes on identical code as "suspected flaky" in the run record, so observe can surface it.

### 32. Reviewer seats stop when the coordinator's prompt lacks the brief paths
- **What:** I started three reviewers with only the packet path. Each correctly stopped, because the brief, checklist and review script paths were missing. The exact prompt is in mach-review's SKILL.md, but `review.py start` only says "start one fresh reviewer per panel seat".
- **Suggestion:** have `review.py start` print the ready-to-use prompt for each seat, with absolute paths, as `run.py next` does for other stations.

### 33. A flaky inherited test sends an approved ticket back for a revision round
- **What:** LOCAL-010 was approved 3/3, then the merge recheck failed on a flaky SLICE-008 test it never touched. The ticket went to `revise`, used one of its three rounds, and needed a full re-verify and re-review, though its own code didn't change.
- **Suggestion:** when the merge recheck fails only in tests outside the ticket's touch map, rerun once, or offer the person a "retry merge" decision instead of a counted revision round.

### 34. No way to prioritise a ready slice
- **What:** SLICE-004 (auto-refresh, needed to go live) was re-issued at rev 2, so "oldest ready first" puts it behind four newer-epic slices across epics. `product dispatch SLICE-004` is refused while places are reserved for the slices ahead.
- **Suggestion:** a PM- or engineer-set priority (`product dispatch --first SLICE-004`, or epic order across epics) that the dispatch order honours.
  - **Workaround used:** with the owner's go-ahead, raised `factory.max_parallel` to 7 for one `product dispatch SLICE-004` (only that slice was dispatched), then set it straight back to 3. Raising it to 4 wasn't enough, because places are reserved for every ready slice ahead in the order.

### 35. Parallel web tickets conflicted on the same page file (same pattern as item 25)
- **What:** LOCAL-009 (scroll restore) and LOCAL-010 (topic chips) were planned and built at the same time, and both edited `FeedPage.tsx` and `App.tsx`. LOCAL-009 merged first. LOCAL-010, approved twice by then, was refused at merge with a conflict for a person to resolve, and must be verified and reviewed a third time. Both planners were told to keep their footprint on the page small, but each still needed new props and new JSX in the same list element.
- **Suggestion:** as in item 25, check overlap against tickets already in the line when a plan is recorded. For web apps, consider flagging a shared "page shell" file in two concurrent plans as a scheduling conflict.

### 36. A coordinator can widen a revision beyond the spec, and the panel then rejects it
- **What:** on LOCAL-022's first revision, the coordinator (me) told the builder to also act on a security reviewer's non-blocking note: keep the job token out of the build steps. That was sound security but not in SLICE-030's spec. The build station accepted the extra revision tasks. The product seat then correctly rejected round 2 for building what the spec doesn't ask for. On a High-risk ticket (3/3 needed) that used the second of three rounds, and round 3 is spent undoing it.
- **Suggestion:** have `build.py revise` (or `add-task`) refuse a revision task that traces only to a reviewer *note* rather than a blocker, or that cites a requirement whose text doesn't match. Point the coordinator to "file a follow-up ticket" instead.

### 37. `finish` demands a test naming an evidence-only scenario
- **What:** LOCAL-025's spec has AC-05, a stability scenario: 30 runs of a folder and 20 of the suite. The plan treated it as verify evidence, not a unit test, and the plan check accepted that. But `BUILD finish` refused with "No test names these spec IDs: AC-05". There's no override, and the builder may not amend a frozen test or add an unplanned one, so a person has to step in for a one-line comment.
- **Suggestion:** have `check-plan` refuse a plan where a spec ID has no test task (catch it at plan time), or let the spec mark a scenario "proved at verify", which `finish` then skips.

### 38. Upgrading 0.19 → 0.50.8 on Linux needs a Go build, and MACH now lives outside Git
- **What:** 0.50 ships a prebuilt `mach` for macOS on Apple silicon only. In a Linux cloud session, `install.sh` stops and says to build from source. `make mach-linux` (Go 1.24 auto-fetched Go 1.27) and running the built binary's `install` worked cleanly: it removed the 106 Python files, kept tickets, cells and settings, added 14 new settings, and moved MACH's CLAUDE.md section to CLAUDE.local.md. The two apps (Studio and Floor) were refused because `gh attestation verify` couldn't reach tuf-repo.github.com or sigstore through the session proxy. The older copies were kept.
- **Impact:** MACH is now untracked, so a fresh cloud container (reclaimed between sessions) has no MACH until someone rebuilds it with Go. Ephemeral cloud sessions are a common way to run Claude Code.
- **Suggestion:** publish linux-amd64 and linux-arm64 builds of `mach` (the apps already ship for Linux), or document a one-line "cloud session setup script" recipe. Also treat an attestation service blocked by a proxy as "not verified" rather than "refused" for the apps, as install.sh already does for `mach` itself.
