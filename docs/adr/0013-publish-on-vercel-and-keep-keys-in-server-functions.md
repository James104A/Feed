---
status: accepted
decision-makers: James (Feed owner)
date: 2026-12-12
applies-to:
  - topic:deployment
  - path:.github/workflows/**
  - path:relay/**
  - path:api/**
  - path:vercel.json
---

# Publish Feed on Vercel, and keep keys in Vercel server functions

## Context and Problem Statement

Feed publishes a static site to GitHub Pages (ADR-0005). Three needs have outgrown Pages:

1. **Feeds that block GitHub.** substack.com answers GitHub's servers with HTTP 403, but answers Vercel's servers normally. This was shown by a probe on 2026-12-12 (ADR-0012).
2. **The interests chat.** The planned in-site chat must call Claude and save changes through GitHub. On Pages, with no server, the keys would have to live on the owner's devices.
3. **A shared web address.** Every Pages site on an account shares the origin `james104a.github.io`. Any other Pages site could therefore read what Feed stores in the browser.

The owner already has a Vercel account, and Vercel's free Hobby plan covers personal, non-commercial use.

## Considered Options

- **Publish on Vercel, with server functions in the same project (chosen).**
- **Stay on Pages, with keys on the owner's devices.** No new host, but every device holds the keys, and Feed shares its origin with any other Pages site.
- **Stay on Pages, with a separate Vercel or Cloudflare project for functions only.** This splits the site and its functions across two hosts and two origins, and needs cross-origin calls.
- **Move everything, including the schedule, to Vercel Cron.** Vercel's Hobby plan allows only daily cron jobs, which is too coarse for a 30-minute refresh.

## Decision Outcome

**Publish the web app on Vercel instead of GitHub Pages**, as one Vercel project named `feed` in the owner's team (`james-frauens-projects`), on its own `*.vercel.app` address. Everything else in ADR-0005 stands:

- the GitHub Actions schedule (every 30 minutes, 06:00 to 24:00 Eastern);
- `workflow_dispatch`;
- the `data` branch and `concurrency: refresh`;
- the `ci` workflow;
- least-privilege permissions, with no secrets for pull requests.

The refresh workflow's `publish` job replaces `actions/deploy-pages`:

- It deploys the built `site/` folder as a prebuilt production deployment using the Vercel CLI.
- The CLI authenticates with a Vercel token held only in the GitHub Actions secret `VERCEL_TOKEN`, scoped to the owner's team.
- The project and team IDs are not secrets and live in the workflow.

That is about 36 deployments a day, under the Hobby plan's limit of 100 a day.

**Server functions live in the same project** under `api/`, all on the same origin as the site:

- `api/relay`: the feed relay of ADR-0012. It needs no key.
- `api/chat` and any other function that spends money or writes: these come later, each with its own ticket.

**Keys for the server functions live only in Vercel's encrypted environment variables.** They are never in the repo, the built site or the browser. Examples are the chat's Anthropic key and a GitHub token limited to this repository.

**Every function that spends money or writes data requires a passcode.**

- The owner sets a long passcode, stored in Vercel only as a salted hash.
- The owner enters the passcode once per device, and the device keeps it in its own storage.
- The function compares it in constant time and limits how often it can be called.
- Changing the passcode in Vercel signs out every device.

Read-only functions with a fixed allowlist, like the relay, need no passcode.

**Cutover:**

1. The first Vercel publish runs alongside Pages.
2. The owner checks the new address and adds it to the home screen.
3. The last Pages deployment is replaced by a page that links to the new address.
4. Pages is turned off.

### Consequences

- **Good:** each of Feed's addresses is its own origin, so the "no other Pages sites" rule is not needed.
- **Good:** no key ever sits on a device, and a lost phone exposes only a passcode, which can be changed in a minute.
- **Good:** the site, the relay and the chat share one host and one origin, with no cross-origin calls.
- **Good:** hosting still costs $0.
- **Bad:** Feed has a second provider. If Vercel is down the site is unreachable, though GitHub keeps refreshing and saving state, and the next publish restores the site.
- **Bad:** the owner creates a Vercel token and adds it as a GitHub secret. This is a one-time step, with instructions in the go-live guide.
- **Bad:** the home-screen icon must be added again for the new address.
- **Neutral:** the repository stays public for now. Vercel can publish from a private repository, but GitHub's free Actions minutes for private repositories do not cover a 30-minute refresh, so going private is a separate decision.
- **Supersedes** ADR-0005's "publish the static site to GitHub Pages" and "set Pages to GitHub Actions". The rest of ADR-0005 stands.

See also: [ADR-0005](0005-github-actions-schedule-and-github-pages.md), [ADR-0012](0012-read-feeds-that-block-github-through-a-small-relay-on-vercel.md), [interests chat plan](../research/interests-chat-plan.md).
