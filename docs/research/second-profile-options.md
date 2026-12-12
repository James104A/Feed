# A second reader: profiles inside Feed, or a fork for her?

> Requirements elicitation and options analysis · Status: Draft for the owner · Date: 2026-12-12
> Inputs: [`prd.md`](../prd.md), [`architecture.md`](../architecture.md), [`product-brief.md`](../product-brief.md), ADRs [0001](../adr/0001-python-engine-and-typescript-web-app.md) to [0011](../adr/0011-validate-web-test-fixtures-against-the-feed-json-schema-with.md), `interests.md`, `feeds.yaml`, `.github/workflows/refresh.yml`, `engine/src`, `web/src`, and the editor research in [`interests-chat-cx-hai.md`](interests-chat-cx-hai.md).
> No code was changed for this document.

## 0. The short answer

**Build profiles into this Feed (option B). Don't fork.** The engine can already do most of it, a fork gets stuck on sync conflicts every time you edit your own interests, and one codebase means she gets every improvement, including the chat editor, without extra work.

The first step is one slice: *"her feed refreshes and publishes at `/Feed/<her-name>/`"*. It needs **no engine change and no contract change**. It changes the refresh workflow and adds a folder of her files. A second small slice comes before either of you opens both feeds on the same device. Section 5 has the plan.

One fact matters more than any option: **with free GitHub Pages, her interests, her sources and her feed are all public**, the same as yours today. No option in this document makes her taste private while it stays free and on GitHub. If that is a deal-breaker for her, the answer changes (section 3.6).

---

## 1. What I found in the code that shapes the answer

| Finding | Where | Why it matters |
|---|---|---|
| The engine already reads the interests file and keeps its memory **next to whatever `feeds.yaml` it is given**: `--config profiles/x/feeds.yaml` reads `profiles/x/interests.md` and uses `profiles/x/state/items.json`. | `engine/src/feed_engine/cli.py` (`state_path = args.config.parent / STATE_FILE`, interests from `args.config.parent`) | A profile folder works with the engine as it is. The work is in the workflow and the web app. |
| The web build uses relative paths (`base: "./"`) and fetches `data/feed.json` relative to the page. | `web/vite.config.ts`, `web/src/features/feed/feed.ts` | The same built app works unchanged at `/Feed/` and at `/Feed/<name>/`. |
| The workflow hard-codes one config, one output, one memory file and one artifact. | `.github/workflows/refresh.yml`, `.github/scripts/refresh-git.sh` (`STATE_FILE="state/items.json"`), `check-config.yml` and `validate-feeds.yml` (`--config feeds.yaml`) | This is where most of the profile work is. |
| Browser memory uses **one key, `feed:v1`, for the whole origin**. The service worker uses **one cache name, `feed-shell-v1`**, deletes every other cache when it starts, and prunes cached files the current page doesn't use. | `web/src/lib/storage.ts`, `web/src/sw/logic.ts`, `web/src/sw/sw.ts` | Two Feeds on the **same origin** (`james104a.github.io`), opened on the **same device**, would share seen marks, topic choice, scroll position and visit stats, and **each would wipe the other's offline copy**. This applies to option B, option C, and a second repo under your own account. A separate origin (her own GitHub account or a free organization) avoids it. |
| Engine memory stores the **full text of the last good `interests.md`** (`last_good_config`) on the public `data` branch, and the refresh job uploads that memory as an Actions artifact (kept 1 day). | `engine/src/feed_engine/state.py`, `refresh.yml` "Pass on the working memory" | Even with her config files kept elsewhere, her interests would still be published through the data branch and the artifact. Privacy needs more than moving two files. |
| App name is hard-coded as "Feed" (manifest and `apple-mobile-web-app-title`). | `web/public/manifest.webmanifest`, `web/index.html` | Her home-screen icon would default to "Feed". iOS lets you rename it when adding to the home screen; a per-profile name is a small build change. |
| The refresh window (6am to midnight ET) is hard-coded in the guard, not read from `feeds.yaml`. | `engine/src/feed_engine/schedule.py` | Every profile in one repo shares one refresh schedule. That is fine if you both live in the same time zone. |
| A refresh run today: guard 18s, refresh 73s, save 22s, publish 11s, keepalive 10s (about 2.5 minutes from start to finish). | GitHub Actions run of 2026-12-12 | A second profile adds about 30 to 60s to the refresh job. That's free on a public repo, but it counts against the 2,000-minute quota on a private one (section 2.3). |
| The product brief lists **"No multi-user, sign-in or sharing features"** as a non-goal, and the PRD says "single-user". | `docs/product-brief.md` §6, `docs/prd.md` §1 | Any option that changes this repo is a product decision you make first, not something a ticket can decide. |

---

## 2. What she needs, and what you need (elicitation)

### 2.1 Her needs (inferred; to confirm with her, section 6)

| # | Need | Must / Should / Could | Notes |
|---|---|---|---|
| N1 | Her own sources (`feeds.yaml`) and her own interests (`interests.md`), scored by Claude for **her**. | Must | Scores depend on the interests text, so items you both follow are still scored once for each of you. That is correct, not waste. |
| N2 | Her own read/seen/hidden state (and saved items, when FR-16 ships), never mixed with yours. | Must | On separate phones this works today with any option. On one shared device it needs work (section 1). |
| N3 | Her own home-screen icon that opens straight to her feed, ideally with her own name on it. | Must (icon), Could (custom name/colour) | |
| N4 | It just works: fresh all day, says when it's broken, no setup on her side. | Must | She shouldn't need a GitHub account. |
| N5 | Her taste isn't visible to strangers. | **Unknown: ask her** | Free GitHub Pages can't give her this (section 3.6). |
| N6 | Shared items ("James thinks you'd like this"). | Could, later | The iOS share sheet already does this. Don't build it now. |
| N7 | She can change her interests herself, in plain language. | Should, later | This is what the planned chat editor is for. |

### 2.2 Your needs as the maintainer

| # | Need | Notes |
|---|---|---|
| M1 | You maintain both feeds from an iPad, with as few places to touch as possible. | One repo, one set of secrets, one workflow beats two of each. |
| M2 | An improvement to Feed reaches her without extra steps. | This is the main thing that separates the options. |
| M3 | Her config mistakes or broken sources never break your feed, and yours never break hers. | Needs to be a written invariant in whichever option you choose. |
| M4 | Total cost stays under the brief's **$5/month**. | See 2.3. |
| M5 | The factory's rules still hold: tests first, ADRs bind, contracts change only by adding. | Option B needs ADR amendments but **no contract change**, which keeps it out of the High tier for contract reasons. |

### 2.3 Cost (assumptions stated)

| Item | One profile (today) | Two profiles | Basis |
|---|---|---|---|
| Claude Haiku 5.5 scoring | about $0.50 to $1/month | about $1 to $2/month | Haiku 5.5 is $0.10 per million input tokens and $0.50 per million output. With about 300 new items a day at about 250 input and 60 output tokens per item, plus a cached rubric, that comes to roughly $0.02/day per profile. The architecture's estimate is $0.50 to $1/month. Hard ceiling: the caps (150 per run, 600 per day) **apply to each profile separately**, so the worst case is about double. |
| Anthropic keys | 1 | **1 is enough** | The engine already logs tokens and estimated cost per run in each profile's memory and in the job summary, so you can see her spend without a second key. A second key in its own Console workspace only buys a separate spend limit. Raise the one monthly limit to about $5. |
| GitHub Actions minutes | $0 | $0 | Standard runners are free and unlimited on public repos. |
| If any repo were private | n/a | **not free** | About 36 runs/day × 5 jobs, each billed as at least a minute, comes to about 5,400 minutes/month. The Free plan includes 2,000 (Pro: 3,000), so the rest would be billed at GitHub's per-minute rate, likely tens of dollars a month. Pages from a private repo also needs GitHub Pro, and the site is still public. |
| GitHub Pages | $0 | $0 | One Pages site per repo. Option B serves both feeds from the same site. |
| Reddit API | free | free | The same app credentials work for both. Subreddits you share are fetched twice, which is well within limits. |

**Conclusion:** two profiles cost about $1 to $2/month in total, within the $5 budget, with one key.

### 2.4 How updates reach her

| Option | When you improve Feed... |
|---|---|
| A. Fork / template | A fork gets it when someone presses **Sync fork**, and only if there's no conflict (3.1). A template copy never gets it automatically. |
| B. Profiles in this repo | She gets it on the next refresh, automatically. That includes bugs, so CI and review protect you both. |
| C. Profile switcher | Same as B. |
| D2. Private config repo | Same as B for code. |

---

## 3. Options

### 3.1 Option A: Fork or template repo for her, with her own Pages site and secrets

**What it is.** A copy of the whole repo (code, workflows, MACH factory) with her own `feeds.yaml` and `interests.md`, her own secrets, refresh schedule and Pages site.

**Practical constraints:**
- You **can't fork your own repo into your own account**. The fork has to live in her GitHub account (she signs up, adds you as a collaborator) or in a **free GitHub organization you own** (for example `<family>-feeds`, giving `<org>.github.io/Feed/`). A template copy ("Use this template") can live in your account, but then it shares your origin (section 1) and has no link back to the original.
- Forks start with Actions and schedules **switched off**. You then enable Actions, set Pages to "GitHub Actions", turn on secret scanning and push protection, and add `ANTHROPIC_API_KEY` and the two Reddit secrets. That's about 30 to 45 minutes of iPad setup, done once.
- **The sync problem.** Your improvements and both of your configs live on `main`, in the same files (`feeds.yaml`, `interests.md`, and `.github/heartbeat`, which each repo's keepalive commits on its own). Whenever you've edited your interests and she has edited hers, **Sync fork reports a conflict**. GitHub then offers "Discard commits", which **would wipe her config**. For a non-engineer that's a trap, and it comes back every time you sync.
- A fix exists (move each repo's config to a path the other repo never touches and have the workflow read it from a repository variable), but that is an upstream code change. You'd do part of option B's work and still have two repos to maintain.

| Criterion | Assessment |
|---|---|
| Effort to build | **Lowest** at first: no code, about 45 minutes of setup. |
| Effort to maintain | **High**: two repos, two sets of secrets, a Sync fork after each improvement (with conflicts), two places to fix a broken source rule, two Actions histories to watch. The fork also carries the MACH factory she will never use. |
| Cost | Same AI cost; two keys if you want them; $0 Actions (public). |
| Privacy | The same as today: public repo, public site. In her own account it's at least not under your name. |
| Updates | Manual, and they conflict (above). A template gets none. |
| Fit with ADRs | Every ADR holds as written, for each repo separately. No ADR change. |
| Fit with the chat editor | Weak: the editor reaches her only after a sync, and its write access (a token, or a workflow that commits) has to be set up twice. |
| Storage collision | None if the fork is in her account or an org (separate origin). **Present** if it's a template copy under `james104a`. |

**Verdict:** this is a good **zero-code pilot** if you're unsure she'll use it (section 5.4). It is a poor permanent home.

### 3.2 Option B: Profiles inside this repo (recommended)

**What it is.**

```
feeds.yaml, interests.md            # yours, where they are today (no move, no migration)
profiles/<name>/feeds.yaml          # hers
profiles/<name>/interests.md
```

One refresh run builds one feed per profile: yours goes to `site/data/feed.json` as today, hers to `site/<name>/data/feed.json`. One web build is copied into `site/` and `site/<name>/`. One Pages deploy serves `james104a.github.io/Feed/` (you) and `james104a.github.io/Feed/<name>/` (her). Engine memory is one file per profile on the `data` branch (`state/items.json` for you, `profiles/<name>/state/items.json` for her, which is exactly where the engine already looks).

**What has to change:**
1. **Refresh workflow** (`refresh.yml`, `refresh-git.sh`, `check-state`): run the engine once per profile, upload every profile's memory file, check each against the existing engine-state schema, save them all to `data` in one commit, and publish one site. **New invariant:** a refresh that fails for one profile still publishes the others. Today a failure stops the whole run, which is fine for one reader but not for two. The engine rarely refuses (it falls back to the last good config and never fails on a bad source), so this is a guard more than a common path. Your feed stays at the root, so **your URL, icon and saved state don't move**.
2. **Web app, for the same device:** derive the storage key and the service worker's cache name from the site's path (keep `feed:v1` and `feed-shell-v1` for the root, so your state carries over), and only delete caches the worker owns. Give each profile its own manifest `name` and `apple-mobile-web-app-title`. Until this ships, the two feeds must not be used on the same device.
3. **Config checks** (`check-config.yml`, `validate-feeds.yml`): run for every `profiles/*/feeds.yaml` too. This is CI tooling, so under MACH rule 8 it can land with `mach tooling land`, without a ticket.
4. **No change** to `contracts/feed.schema.json` (ADR-0010) or `contracts/data/engine-state.schema.json`: each profile's files have exactly today's shape.

| Criterion | Assessment |
|---|---|
| Effort to build | **Medium**: two or three thin slices (section 5). The engine is already profile-ready, so the risk is in the workflow. |
| Effort to maintain | **Low**: one repo, one set of secrets, one schedule, one place to fix things. Her config is two files you can edit in the GitHub app as you do yours. |
| Cost | About $1 to $2/month AI with one key; $0 Actions; refresh runs about 30 to 60s longer. |
| Privacy | Public: her two files on `main`, her interests text in the `data` branch memory and the 1-day artifact, and her feed at a public URL. Same as yours today. |
| Updates | Automatic and immediate, for both of you. |
| Fit with ADRs | Needs amendments by a person to ADR-0003 (storage) and ADR-0005 (deployment), and a note in ADR-0007 that caps apply per profile. ADR-0010 and ADR-0011 are untouched. Also needs a person to remove the "no multi-user" non-goal from the brief and PRD. |
| Fit with the chat editor | **Best**: the editor ships once to both of you. It must be **profile-aware from day one**: the page knows its own profile from its path, and every change it commits goes to that profile's `interests.md` / `feeds.yaml`. The editor research already plans a "typed change list" committed as a reviewed change. Add "target profile" to that list now; it's cheap now and a retrofit later. Its write path should only ever touch `profiles/<name>/*` and the root config files, never code. |
| Storage collision | Present on a shared device until slice 2 lands (above). |

### 3.3 Option C: One site with a profile switcher in the browser

**What it is.** One page at `/Feed/`, one `data/<profile>/feed.json` per profile, and a switcher ("James / <her name>") remembered in browser storage. Her home-screen icon would open a URL like `/Feed/?p=<name>`.

| Criterion | Assessment |
|---|---|
| Effort to build | Medium-plus: all of option B's engine and workflow work, plus a switcher UI, per-profile state inside one key, and making iOS honor a per-profile start URL for each icon (iOS uses the manifest's `start_url`, so this needs per-profile manifests anyway). |
| Effort to maintain | Low (one repo). |
| Cost / Privacy / Updates | Same as B. |
| Fit with ADRs | Same amendments as B, plus ADR-0002 ("one screen, no router") strains, and the contract would probably gain a profile path, which makes it a contract change. |
| Fit with the chat editor | OK, but the editor has to read the switcher's state to know whose file it is changing, and a wrong switch could edit the wrong person's interests. |
| Product fit | **Poor.** You each use your own phone, so a switcher is UI neither of you needs, and it shows each of you the other's feed one tap away. Its only advantage, one icon on a shared iPad, is better served by two icons. |

**Verdict:** this solves a problem you don't have. Skip it.

### 3.4 Option D1: A fork in a free GitHub organization (the best version of A)

Same as A, but the fork lives in an org you own. **She needs no GitHub account**, you are admin (so you can manage secrets), and the site is on a separate origin (`<org>.github.io/Feed/`), so there's no storage collision. It still has the sync conflicts and the double maintenance. It's the right vehicle **for a pilot**, not as the destination.

### 3.5 Option D2: Fork plus automatic upstream sync

Add a scheduled workflow in the fork that calls GitHub's `merge-upstream` endpoint (the API behind Sync fork) every night. It **fails on the same conflicts**, so it only works after both repos move their config out of shared files, which is again an upstream code change. It makes A tolerable, but you'd still maintain two of everything. Not recommended.

### 3.6 Option D3: A private repo for her config, read by this repo's workflow

**What it is.** A private repo `James104A/feed-<name>` holding her `feeds.yaml` and `interests.md`. The public refresh workflow checks it out with a fine-grained, read-only token stored as a secret.

**Why it doesn't actually give privacy on its own:**
- Her **interests text would still be published** in `last_good_config` inside the engine memory on the public `data` branch, and in the refresh job's memory artifact (downloadable by signed-in users for a day). Fixing that means keeping her memory in the private repo too, which needs a token that can **write** to it, inside the job that runs untrusted feed parsing. That goes against SLICE-032 ("the write token never meets untrusted code") and is High risk under `REVIEW.md` (sign-in and permissions).
- Her **published feed is still public**: titles, topics, and a Claude "why read this" line per item, written from her interests. Anyone with the URL can read her taste from it.
- Real privacy needs hosting with sign-in (for example Cloudflare Pages with Access, free for a few users). That **supersedes ADR-0005** and is a project of its own.

**Verdict:** don't build this unless she says privacy is a must, and if she does, plan the hosting change as its own epic. A cheaper middle ground: write her `interests.md` as topics ("gardening, Premier League, design") rather than personal detail, and accept that it's public. That's how yours works today.

### 3.7 Summary table

| | A. Fork / template | B. Profiles in repo | C. Switcher | D1. Org fork | D3. Private config |
|---|---|---|---|---|---|
| Build effort | Lowest (setup only) | Medium | Medium-plus | Lowest | High |
| Maintain effort | High | **Low** | Low | High | Medium-high |
| Monthly cost | about $1-2 | about $1-2 | about $1-2 | about $1-2 | about $1-2 (+ risk) |
| Her taste private? | No | No | No | No | Partly, and only with more work |
| She gets updates | Manual, conflicts | **Automatic** | Automatic | Manual, conflicts | Automatic |
| ADR changes | None | 0003, 0005 amended; 0007 note | 0002, 0003, 0005, 0010 | None | 0003, 0005 + new security ADR |
| Chat editor fit | Weak | **Best** | OK | Weak | Awkward |
| Needs her GitHub account | Yes (or org) | No | No | No | No |
| Shared-device safe | Yes (other origin) | After slice 2 | After rework | Yes | After slice 2 |

---

## 4. Recommendation

**Option B, profiles inside this repo**, with your feed left exactly where it is and hers added at `/Feed/<name>/`.

Why:
1. **It's the cheapest to own.** The ongoing cost of a feed is maintenance (broken sources, Reddit quirks, improvements), not building. B keeps one of everything. A doubles it, and its sync is a trap for a non-engineer.
2. **The engine is already profile-ready.** Config, interests and memory are all read relative to the `feeds.yaml` path, so the change is in the workflow and a little in the web app, with no contract change.
3. **She gets every improvement automatically**, including the chat editor, which is the feature most likely to make it *her* feed rather than one you configured for her.
4. **Cost stays at about $1 to $2/month with one key.**
5. **It's reversible.** If she stops using it, delete `profiles/<name>/` and the next refresh stops building it.

What B does not solve: **privacy**. If she needs her taste private, none of the free GitHub options do that; it becomes a hosting decision (3.6).

---

## 5. Thinnest first step, in MACH terms

### 5.1 Decisions a person makes first (no ticket can make them)

| # | Decision | How |
|---|---|---|
| P1 | Drop "No multi-user" from the brief's non-goals; PRD §1 becomes "a household's feeds: each reader has their own sources, interests and device state; no sign-in". Record that interests are public by design. | Product Studio (`/mach-studio`): a new epic, e.g. **EPIC: "A second reader in the house"**, plus the PRD/brief edits by PR. |
| P2 | **Amend ADR-0005** (deployment): one refresh builds one feed per profile folder; your feed at the site root and each other profile at `/<name>/` on the same Pages site; one profile's failure never stops another's publish; profile files are public. | ADR PR by a person (rule 7). |
| P3 | **Amend ADR-0003** (storage): engine memory is one file per profile on the `data` branch, next to that profile's path; browser memory and the offline cache are namespaced by the site's path, with the root keeping `feed:v1` and `feed-shell-v1`. | ADR PR by a person. |
| P4 | **Note in ADR-0007** (ai): caps and the budget apply per profile; total target still under $5/month; one key. | ADR PR by a person (small amendment). |
| P5 | Optional new ADR: "Profiles are folders under `profiles/`; the root profile is the owner's" (topic `structure`), if you'd rather not fold it into ADR-0005. | ADR PR by a person. |
| P6 | Unchanged: ADR-0010 (`feed.json` contract), ADR-0011, ADR-0001/0002/0004/0006/0008/0009. | Nothing to do. This is what keeps B out of the "existing contract changed" High-risk trigger. |

### 5.2 Slices (each independently shippable)

**Slice 1: "Her feed refreshes and publishes at /Feed/\<name\>/"** *(the thinnest first step)*
- Scope: `refresh.yml`, `refresh-git.sh` (save/load several memory files), the `check-state` call per profile, publishing one combined site. No engine logic change (the CLI already takes `--config` and `--out`). No contract change.
- Key requirements and invariants to groom: every profile folder found builds its own feed; the root profile is unchanged byte-for-byte in URL, memory path and output; a refusal in one profile doesn't stop the others from publishing (the failed one shows its last status or is skipped, decided during grooming); memory saves stay a single commit on `data` and never touch `main` (existing INV); the write token still never meets the build job (SLICE-032 holds).
- Risk tier: **High** is the safe call, because it reshapes the job that holds the write token, even though no permission is widened. Grooming can argue Medium; the tier can only go up later.
- Content step alongside (not a ticket, the same as editing `feeds.yaml` today): add `profiles/<name>/feeds.yaml` and `profiles/<name>/interests.md`, drafted with her in a 20-minute conversation.
- After this slice she can install her icon **on her own phone** and use it.

**Slice 2: "Two Feeds on one device never mix their memory or offline copy"**
- Scope: `web/src/lib/storage.ts`, `web/src/sw/*`: key and cache name derived from the site path (the root keeps today's names, so you lose nothing); the worker deletes only its own caches; a per-profile manifest `name`/`apple-mobile-web-app-title` written at build time.
- Tier: Medium (product behavior, on-device state, no contract).
- Must land **before** either of you opens both feeds on one device (for example a shared iPad, or you checking hers on your phone).

**Slice 3 (tooling, no ticket): config checks cover every profile**
- `check-config.yml` path filter `profiles/**` and a loop over `profiles/*/feeds.yaml`; the same for `validate-feeds.yml`. These are CI workflows, so they land with `.factory/bin/mach tooling land .github/workflows/check-config.yml .github/workflows/validate-feeds.yml --why "check every profile's sources"`. Run `.factory/bin/mach tooling check` first to confirm they count as tooling.

**Later, in other epics**
- The chat editor epic: add "target profile = the site being viewed" as a requirement of its first slice, and restrict its write path to that profile's two files.
- Optional: show estimated AI cost per profile in each status line; per-profile refresh hours (only if you ever live in different time zones).
- Only if privacy becomes a must: an epic to move hosting behind sign-in (supersedes ADR-0005).

### 5.3 Order

P1 to P4 (person decisions) → Slice 1 → (tooling) Slice 3 → Slice 2 before any shared-device use → the editor epic picks up profile-awareness.

### 5.4 Optional: a zero-code pilot first

If you're not sure she'll use it, test adoption before building: fork into a **free organization you own** (D1), put her files in, add the secrets, and let her use it for two weeks. Don't sync during the pilot. If she reaches for it on most days, build B and retire the fork (she re-adds the icon from the new URL; her 72-hour browser memory is not worth migrating). If she doesn't, you've spent an hour, not a sprint.

---

## 6. Open questions only you (or she) can answer

| # | Question | Who | Recommended answer |
|---|---|---|---|
| Q1 | Does she actually want a feed like this, and what would she open it instead of? | Her | Find out in a 20-minute chat. Her answer to "instead of what?" sets her sources the way Instagram/Reddit set yours. |
| Q2 | Is it acceptable that her sources, her interests text and her feed are **publicly visible** (on GitHub and at a URL anyone could find)? | Her | **Yes, with care**: write interests as topics, not personal details (no health, kids' names, workplace). If the answer is no, stop and plan the hosting change (3.6) before anything else. |
| Q3 | Pilot first (org fork for two weeks) or build profiles straight away? | You | **Build straight away** if she's enthusiastic about Q1; pilot if she's lukewarm. |
| Q4 | What should her path and icon be called (`/Feed/<name>/`, home-screen label)? | Her | A lowercase first name or nickname for the path; her choice of label (for example "Feed" on her phone, which is fine because she won't see yours). |
| Q5 | Who edits her sources and interests? | Both | **You, in the GitHub app, for now** (she needs no GitHub account); **her, through the chat editor** once it ships. Don't give her write access to the repo, since that's write access to the code as well. |
| Q6 | Should she get every improvement as soon as it ships, experiments included? | You | **Yes.** That's the point of one codebase. Put anything risky behind a flag that is off by default (a Low-tier change under `REVIEW.md`). |
| Q7 | One Anthropic key or two? | You | **One key**, with the Console monthly limit raised to about $5. Each profile's cost is already logged separately. |
| Q8 | Same refresh hours (6am to midnight ET)? | Her | **Yes.** Per-profile hours aren't worth building unless you live in different time zones. |
| Q9 | Will either of you ever open both feeds on the same device (shared iPad, you checking hers)? | Both | **Assume yes eventually**, so ship Slice 2 before telling her it's done. |
| Q10 | Does she want shared items ("James flagged this for you")? | Her | **Not now.** The share sheet to Messages covers it. Revisit after a month of use. |
| Q11 | Is it fine that you (and anyone) can see her feed and she can see yours? | Both | **Yes.** It's already public. Don't build hiding between you. |
| Q12 | Could there be a third profile later (kids, a friend)? | You | **Design for many, build for two**: folders under `profiles/` already scale. Revisit cost and Reddit fetch volume at about four or more. |
| Q13 | Does the overall budget stay under $5/month for the household? | You | **Yes.** About $1 to $2 is expected; the per-profile caps hold the worst case near $4. |

---

## 7. Assumptions

1. You and she each use **your own iPhone**; any shared device is an iPad. Each iOS home-screen web app is treated here as possibly sharing storage with Safari for the same origin. This hasn't been checked on a device; Slice 2 makes it irrelevant.
2. She has **no GitHub account** and won't need one under option B.
3. Her sources are RSS/Atom and Reddit, like yours. A source type the engine doesn't support (for example Instagram accounts, TikTok, newsletters without RSS) would be a separate slice.
4. Her volume is similar to yours (about 300 new items/day). Costs scale roughly linearly with it.
5. The repo stays **public** and hosting stays **GitHub Pages** (ADR-0005). Pages from a private repo needs a paid plan, and the site would still be public.
6. Haiku 5.5 pricing of $0.10/$0.50 per million tokens (input/output) holds. Token-per-item figures are estimates; the engine's own per-run logging will give real numbers after the first day.
7. You both live in America/New_York, so one schedule suits both.
8. The chat editor will write changes as commits to the profile files (as `interests-chat-cx-hai.md` §5.1 proposes), not to a separate store. If it ends up using a separate store, the profile-awareness requirement still applies, but the write path differs.
9. Changing `refresh.yml` for profiles is **product work through a ticket**, not a tooling change, because it changes what gets published. Only the config-check workflows (Slice 3) qualify for `mach tooling land`.
10. GitHub's Sync fork conflict behavior and "Discard commits" offer, and Actions being disabled by default in new forks, are taken from GitHub's documented behavior as of this writing. Nothing was tried on a live fork.
