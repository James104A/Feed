---
status: accepted
date: 2026-11-23
decision-makers: Feed owner (pending acceptance)
applies-to:
  - topic:deployment
  - path:.github/workflows/**
---

# Run the engine on a GitHub Actions schedule and publish the static site to GitHub Pages from a public repo

## Context and Problem Statement

Infrastructure must cost $0, need no servers and be operable from an iPad. A private repo would need a paid plan for Pages; the owner accepted a public repo as long as no secrets are exposed.

## Considered Options

- GitHub Actions cron + GitHub Pages (public repo)
- Cloudflare Pages / Workers
- A private repo publishing to a second public repo
- A small VPS

## Decision Outcome

A `refresh` workflow runs on `schedule` about every 30 minutes, guarded to 06:00–24:00 America/New_York (handling daylight saving), plus `workflow_dispatch`. It builds the engine output and the web app, deploys with `actions/deploy-pages`, and commits state to the `data` branch. `concurrency: refresh` prevents overlaps. Secrets (`ANTHROPIC_API_KEY`, `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`) live only in Actions secrets and are optional: a missing one degrades a feature, never the run. Workflows use least-privilege `permissions`, never use `pull_request_target`, and never expose secrets to pull requests. A `ci` workflow (no secrets) runs lint, tests, build and the phone smoke test on every push.

### Consequences

- $0 hosting. Scheduled runs can be delayed at busy times; the page shows a stale banner past 3 hours (FR-12).
- The owner must make the repo public, set Pages to "GitHub Actions", and turn on secret scanning and push protection.

**Proposed change (ADR-0013, pending the owner's acceptance):** publishing moves from GitHub Pages to Vercel. The schedule, the `data` branch, the `ci` workflow and the rules on permissions and secrets in this ADR stay as they are.

See also: [architecture](../architecture.md).
