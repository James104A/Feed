# Feed: where things stand and what to do next

_Last updated 2026-11-23 (overnight run)._

## Done

| | |
|---|---|
| Planning (BMAD) | [Brief](../product-brief.md) v3 · [PRD](../prd.md) v1.2 · [elicitation](../elicitation/prd-advanced-elicitation.md) · [architecture](../architecture.md) · [epics](../epics.md) |
| Config | [`feeds.yaml`](../../feeds.yaml) (27 sources, 8 topics) · [`interests.md`](../../interests.md) (starter taste profile) |
| MACH | Installed (0.19.0, script install). Doctor: 13 ok, 3 expected warnings. **Readiness check: ready (Gold, 92/100)** |
| Repo skeleton | Python engine (uv, pytest, ruff, mypy) · React web app (Vite, Tailwind, **shadcn/ui** components vendored) · CI with secret scanning · `feed.json` contract. `make test lint build e2e` all pass |
| ADRs | [0001–0010](../adr/), all **proposed** |
| Product Studio | Project "feed", **5 epics, 16 draft slices**, each with drafted answers from `docs/epics.md` |

## Not done, and why

**No app code has been built yet.** MACH won't plan or build anything until the six basic ADRs (language, framework, storage, testing, deployment, coding standards) are **accepted by a person**. Accepting them, and marking slices ready, are deliberately human acts. I was not permitted to do either on your behalf, so the factory is waiting for you at exactly those two gates.

**Feed URLs are unverified.** This session's network blocks every feed host. Best-effort corrections are in [architecture §10](../architecture.md#10-source-verification-fr-21): Stealing Signals is `bengretch.substack.com`, and the Athletic Steelers and DK Pittsburgh URLs are low-confidence. The live check runs from GitHub once the `validate-feeds` workflow is built (SLICE-014).

## Your morning: about 20 minutes to get Epic 1 building

Open a **new** Claude Code session on branch `claude/magical-wright-tqv6w8`. A new session loads MACH's `/mach` commands, which this overnight session couldn't.

1. **Restore the Studio drafts.** They live in a temporary folder, so a new session starts without them.
   ```
   bash docs/mach/restore-studio-drafts.sh
   ```
2. **Read and accept the ADRs.** Skim `docs/adr/`. The one real choice is **ADR-0007**: Claude Haiku 5.5 (~$1/month) rather than Opus 5.5 (~$20/month, over your $5 budget). Then type:
   ```
   /mach adr accept ADR-0001 ADR-0002 ADR-0003 ADR-0004 ADR-0005 ADR-0006 ADR-0007 ADR-0008 ADR-0009 ADR-0010
   ```
   and then: *"commit the accepted ADRs to this branch and push"*. MACH treats the checked-out branch as its main branch.
3. **Approve Epic 1's four slices** in Product Studio:
   ```
   /mach-product-studio continue SLICE-001
   ```
   It shows the drafted answers. Say **"take them all"**, answer any remaining question (each has a recommended default; "you decide" is fine), say **yes** to the write-up, then **"mark SLICE-001 ready"**. Repeat for **SLICE-002, SLICE-003, SLICE-004**.
   - Without GitHub sign-in on the session, each ready slice is written to a folder. Product Studio prints its path.
4. **Start the factory on Epic 1:**
   ```
   /mach product import <the folder Product Studio printed>     (once per slice, if they were saved as folders)
   /mach pull
   ```
   `pull` takes in the ready slices and dispatches the next batch: SLICE-001 and SLICE-002 together, then 003 and 004 after their dependencies merge. It walks each through contracts → plan → build (test-first) → verify → a 3-reviewer panel → merge. It stops only where a person is needed. `/mach status` shows where everything is; `/mach decide` walks you through anything waiting on you.
5. Repeat steps 3–4 for EPIC-002 (SLICE-005 to 007), and so on.

## One-time setup you do in GitHub, Anthropic and Reddit

Do these when Epic 1 is merged. The site can't publish before then. Everything works without the secrets: missing keys switch features off instead of breaking the feed.

1. **Make the repo public** (needed for free GitHub Pages): GitHub → repo **Settings → General** → bottom of the page, **Change visibility → Public**.
2. **Turn on leak protection:** **Settings → Code security** → enable **Secret scanning** and **Push protection**.
3. **Turn on Pages:** **Settings → Pages** → *Build and deployment* → Source: **GitHub Actions**.
4. **Anthropic key** (for the one-line "why read this"):
   1. Go to console.anthropic.com → **API Keys → Create Key** and copy it.
   2. Go to **Billing → Limits** and set a monthly limit of **$5**.
   3. In GitHub, go to **Settings → Secrets and variables → Actions → New repository secret**, with name `ANTHROPIC_API_KEY` and the key as the value.
5. **Reddit access** (Reddit usually blocks GitHub's servers otherwise):
   1. Sign in at reddit.com/prefs/apps → **create another app** → choose **script**. Give it any name, and use `http://localhost:8080` as the redirect URI.
   2. Copy the ID shown under the app name, and the **secret**.
   3. Add two repository secrets: `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET`.
   4. Reddit's developer terms have tightened recently. If app creation asks for approval, request personal, non-commercial use.
6. **Merge to `main`.** GitHub only runs *scheduled* workflows from the default branch. When Epic 1 is built, ask Claude to open a pull request from this branch to `main`, then merge it in the GitHub app.
7. **Watch the first live runs (proves SLICE-004's AC-05 and AC-07 on GitHub itself):**
   - Run the refresh twice in a row by hand: open **Actions → refresh → Run workflow**, then do it again straight away. The second run should show as **queued** until the first finishes, never both running at once.
   - Open any **ci** run and check it has a green tick. It uses only GitHub's automatic per-run token, never a key you stored.
8. **On your iPhone:** open the Pages URL in Safari → **Share → Add to Home Screen**. Put the icon **exactly where Instagram or Reddit was**, and move those apps into a folder on the last page.
