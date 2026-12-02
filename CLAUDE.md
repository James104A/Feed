<!-- mach:begin -->
## MACH software factory

This project is built with MACH (Multi-Agent Construction Harness). Work moves through stations, one ticket at a time: ticket → intent → build → verify → review → merge → cleanup → observe. The stations are skills named `mach-<station>` (`/mach:<station>` when MACH is installed as a plugin).

Rules for every agent working here:

1. **Never work on the main checkout.** Each ticket has a cell at `.factory/worktrees/<ticket_id>/`. Its `repo/` folder is a git worktree on the branch `feature/<ticket_id>`; all code, contracts and the slice spec are written there.
2. **Follow the artifact chain.** `intent.md` (why) → `spec.md` and `spec.json` (what) → contracts → `plan.md` (how), all in the cell folder. `spec.json` is the source of truth for behavior; if code and spec disagree, the code is wrong or the spec needs a new grooming pass. Never edit the spec to match the code.
3. **Tests first.** No implementation is written until a failing test for it exists. Every test traces to a requirement ID (`FR-NN`, `INV-NN`), a decision matrix rule (`RN`) or a scenario (`AC-NN`) in the spec.
4. **No self-certified completion.** Work is done when the verify station has produced evidence in the cell's `evidence/` folder, not when its author says so.
5. **Fresh-context review, three rounds at most.** Reviewers never share context with the builder. After a third failed round of verification or review the ticket is labelled `blocked-requires-sme` and a person decides.
6. **Contracts are boundaries.** Contract files (`proto/`, OpenAPI, schemas) change only additively. Adding a new contract is ordinary work; changing one that already exists makes the ticket High risk. See `REVIEW.md`.
7. **Architecture decisions bind.** Accepted ADRs in `docs/adr/` (MADR files) decide the stack, libraries, structure and standards; plans name the ones they rely on, builders follow them with no override, reviewers check against them. Only people change, accept or supersede an ADR, by pull request. No ticket is planned until each required topic (`adr.required_topics`) has an accepted ADR; `/mach adr baseline` drafts them from the repository.

Where things are: tickets in `.factory/tickets/`, slice specs in `specs/slices/`, factory settings in `.factory/config.json`, review rules in `REVIEW.md`, agent roles in `AGENTS.md`. Run `make mach-status` to see the open cells, and `/mach status` (`/mach:run status` with the plugin) for each ticket's next step.
<!-- mach:end -->

## Rules learned by the factory

- **Bound what comes from outside.** When code reads a size, a count, a number or a duration from a feed, a network response or the reader's settings, it applies an explicit limit before using the value (bytes read, digits parsed, items compared, time spent), and a test sends a value over that limit through the public entry point (`run_refresh` or the CLI) and asserts the refresh still completes.
- **Reuse before you copy.** Before writing a helper, a rule, a piece of markup or test scaffolding, search the package for one that already does it; call or move the existing one (a shared test helper goes in `conftest.py` or `src/test/`) instead of writing a second copy.
- **Show an e2e test failing by itself.** For a `[test]` task that adds a Playwright spec, if `make test` stops earlier at a red Vitest run, run the spec alone (`cd web && npm run build && npm run e2e -- <spec file>`) before `BUILD red`, and confirm it fails because the behavior is missing. Put that failure, naming the spec file, in the task's red record. If the spec cannot be run alone, report a plan defect at that task instead of recording `red-not-attributed`.
- **Check a new test before committing it.** Before `BUILD red` on a `[test]` task, run `make lint` and, for web tests, `cd web && npx tsc -b`, and fix every finding in the new test file. A committed test must not need an edit later only to pass lint or the type check.
