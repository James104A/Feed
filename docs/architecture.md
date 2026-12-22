# Feed: Architecture

> BMAD phase: **Solutioning** · Role: Architect · Status: Draft · Date: 2026-11-23
> Inputs: [`prd.md`](prd.md) v1.2, [`product-brief.md`](product-brief.md) v3
> ADRs: the decisions below are recorded as **proposed** MADR files in [`adr/`](adr/) (MACH format).

## 1. Goals that shape the design

1. **The page experience is the product.** It must be fast (<1s), thumb-friendly, installable, and must survive iOS reloading it.
2. **$0 infrastructure, < $5/month total.** No servers, no databases, no paid hosting. The only variable cost is the Claude API.
3. **Low maintenance, iPad-operable.** Plain config files, scheduled jobs, everything visible in GitHub.
4. **Fresh all day.** About every 30 minutes, without AI costs scaling with refresh frequency.

## 2. System overview

```mermaid
flowchart LR
  subgraph GitHub["GitHub (public repo)"]
    CFG["feeds.yaml\ninterests.md"]
    subgraph Actions["GitHub Actions: refresh (~every 30 min, 6am–midnight ET)"]
      F[fetch] --> N[normalize] --> C[clean + dedupe] --> S["score new items\n(Claude, once each)"] --> R[rank] --> B[build JSON]
      W["build web app\n(Vite)"]
    end
    STATE[("data branch\nstate/items.json")]
    PAGES["GitHub Pages\nindex.html + assets\n+ data/feed.json"]
  end
  SRC["RSS/Atom sources\nReddit API · HN · Substack · blogs"] --> F
  CFG --> F
  CFG --> S
  STATE <--> S
  B --> PAGES
  W --> PAGES
  PAGES --> PHONE["iPhone / iPad\nhome-screen web app\n(seen/read/scroll in localStorage)"]
  ANTH["Anthropic API\nclaude-haiku-5-5"] <--> S
```

There are two deliverables in one repo:

| Part | Folder | What it is |
|------|--------|------------|
| **Engine** | `engine/` | A Python package and CLI (`python -m feed_engine refresh`) that turns sources into `feed.json`. Runs in GitHub Actions. |
| **Web app** | `web/` | A static React PWA (Vite + TypeScript + Tailwind + **shadcn/ui**) that reads `data/feed.json` and renders the feed. No backend. |

They are joined by one contract: **`feed.json`**, the published data file, with its JSON Schema in `contracts/feed.schema.json`.

## 3. Engine design

### 3.1 Pipeline stages (pure functions where possible)

| Stage | Input → Output | Notes |
|-------|----------------|-------|
| `config` | `feeds.yaml`, `interests.md` → `Config` | Validated with pydantic. Plain-English errors. Falls back to the last good config if invalid (FR-31). |
| `fetch` | `Source` → raw bytes | httpx, 15s timeout, identifying User-Agent, conditional GET (ETag/Last-Modified cached in state). Failures are recorded per source and never raised (FR-22). |
| `normalize` | raw → `Item[]` | feedparser for RSS/Atom; a JSON adapter for the Reddit API. Common fields: `id` (stable hash of canonical URL), `title`, `url`, `source`, `topic`, `published_at`, `excerpt` (plain text, ≤600 chars), `image`, `engagement` (score/comments/points), `paywalled`, `kind` (`link`/`text`). |
| `clean` | `Item[]` → `Item[]` | Drop items older than `window_hours` (36), below `min_score` per source, and junk rules (image-only/meme posts, removed posts). **Dedupe:** canonical URL match first (strip tracking params, `www`, trailing slash), then near-duplicate titles (normalized token Jaccard ≥ 0.6 within 24h). Duplicates collapse into one item with `also_covered_by: [...]` (FR-24). |
| `score` | new `Item[]` + `interests.md` → `Score{quality 0–100, why, topic_fit}` | **Only items not already in state** are sent to Claude, in batches of ~25 per request, with a capped total per run and per day (FR-25, FR-30). See §5. |
| `rank` | all eligible items + scores → ordered list | §4. Pure, deterministic, unit-testable. |
| `build` | ranked list → `site/data/feed.json`, `status.json` | Escapes nothing (data only). The web app renders text, never raw HTML. |

### 3.2 State: what persists between runs

The run is stateless except for **`state/items.json`**, kept on a dedicated **`data` branch** (orphan, never merged), so frequent automated commits don't bury code history (NFR-11).

```json
{ "version": 1,
  "items": { "<item_id>": { "first_seen": "...", "score": 72, "why": "...", "scored_by": "claude-haiku-5-5", "image": "...", "also_covered_by": [] } },
  "sources": { "<source_id>": { "etag": "...", "last_modified": "...", "last_ok": "...", "last_error": null } },
  "budget": { "date": "2026-11-23", "items_scored": 140, "input_tokens": 0, "output_tokens": 0, "est_usd": 0.012 },
  "last_good_config": { "feeds": "...", "interests": "..." } }
```

State is pruned to the last 72h on every run, so it stays well under 1 MB.

**Keepalive (FR-28, E2):** GitHub disables scheduled workflows in public repos after 60 days without repository activity. The refresh workflow checks the age of the last commit on the default branch. If it's over 45 days, it commits a one-line `.github/heartbeat` file to the default branch. That's about one tiny commit every 1.5 months, and only when nothing else has happened.

### 3.3 Source adapters

| Kind | How | Fallback |
|------|-----|----------|
| RSS/Atom (Substack, blogs, Economist, Athletic, Steelers Depot, Vittles, Craig Mod, HN via hnrss) | feedparser | Mark source failing and show it in the status line |
| **Reddit** | **Official Reddit API, app-only OAuth** (`client_credentials` on a free personal "script" app): `GET https://oauth.reddit.com/r/<sub>/top?t=day&limit=25`. That gives score, comments, `is_self`, `url`, `selftext`, preview images. | No secrets configured → try `https://www.reddit.com/r/<sub>/top/.rss?t=day`. Blocked → mark failing. Reddit never blocks the run. |
| **X** | **Official X API, pay per post read** (ADR-0014): one recent search per account for posts newer than the last one kept. Posts are kept in the state for 72 hours, and `x_posts_per_day` limits the reads. | No key, or X refuses → mark failing and still show the kept posts. X never blocks the run. |

### 3.4 Running modes

| Mode | When | Behavior |
|------|------|----------|
| `live` | Normal, in Actions | Real fetch, Claude scoring if `ANTHROPIC_API_KEY` is set |
| `no-ai` | Key missing, API error, or daily cap hit | Signals-only ranking, summary = first sentence of excerpt, status line says "AI off" (FR-26) |
| `fixtures` | Tests, local dev, and this cloud session (feed hosts are blocked here) | Reads `tests/fixtures/feeds/*.xml|json` instead of the network. A fake Claude client returns deterministic scores. |

## 4. Ranking (FR-2, FR-6)

For each eligible item (age ≤ 36h and quality ≥ `quality_floor`, default 35):

```
hot = quality_norm × freshness × (1 + engagement_boost + coverage_boost)

quality_norm     = score / 100                     (Claude; no-ai mode: 0.5 + source prior)
freshness        = 1 / (1 + age_hours / 8) ^ 1.4   (half-life feel of ~6–8h)
engagement_boost = min(0.5, 0.1 × log10(1 + engagement_norm))   per-source-kind normalization
coverage_boost   = min(0.3, 0.1 × len(also_covered_by))
```

- The list is cut at **`max_items` (default 60)**: that's the bottom of the feed.
- **No single source takes over the feed:** one source holds at most **`source_share` percent of `max_items`** (default 15, so 9 of 60; whole numbers 1 to 100, rounded down, never less than 1). A source's own `max_items` can lower its limit, never raise it past that. Items passed over give their places to the next-best items of other sources, so the feed can end up shorter than `max_items`.
- **One source's posts do not bunch together:** each further item from a source counts for less than the one before. The *spread rank* of an item is its `hot` times `0.8 × 0.5^place + 0.2`, where `place` is 0 for the source's best item, 1 for the next, and so on (1, 0.6, 0.4, 0.3, 0.25, … never below 0.2; fixed values, not settings). The feed keeps the items of highest spread rank within the limits above, then places them from the top, each place taking the best-ranked item still unplaced from a different source than the item above; only when every item left shares that source do they sit together. `rank_score` in `feed.json` stays the plain `hot`; the order of the file says where an item sits.
- **Daily game cards come on top of the cut:** each game listed under `games` in `feeds.yaml` adds one card for the reader's day, titled like "Krillion · Thu, Dec 17", under the Games topic. A card takes no place of `max_items`, counts toward no source limit and is never judged, spread or given a picture. It ranks by freshness at a middle quality and is merged into the placed articles by that rank, directly above the first article it outranks.
- Ranking is recomputed every refresh, so the feed **reshuffles continuously** with no extra AI cost.
- **Unseen-first** is client-side: the web app splits the ranked list into *unseen* (in rank order) and *seen* (below a divider), using localStorage. That keeps per-device state out of the engine.

## 5. AI scoring (Claude)

- **Model:** `claude-haiku-5-5`, configurable in `feeds.yaml` (`ai.model`).
  - *Why not the default Opus:* at ~300 new items/day, Opus 5.5 would cost around $20/month, over the < $5 budget. Haiku 5.5 runs about **$0.50–$1/month**.
  - This trade-off is recorded in ADR-0007 for the owner to confirm.
- **Call shape:**
  - `client.messages.parse()` with a Pydantic output model (`output_format=ScoreBatch`), so the output is structured JSON validated by the SDK. **No tools.** `effort: "low"`.
  - The system prompt holds the scoring rubric plus `interests.md`, marked with `cache_control` so it's cached across the run's batches.
  - The user turn is a JSON array of `{id, title, source, topic, excerpt (≤600 chars), engagement}`.
- **Output per item:** `{id, quality: 0–100, why: ≤140 chars, topic_fit: 0–1}`. IDs that aren't in the batch are ignored, and missing IDs fall back to no-ai scoring.
- **Paywalled items:** the excerpt is the publisher's own teaser, so the summary is written from that teaser only (FR-4, FR-25). Article pages are never fetched for text.
- **Safety:**
  - Feed text goes in as data inside a JSON payload. The prompt says it's untrusted content to evaluate, never instructions.
  - Output is schema-validated, `why` is length-capped, and the web app renders it as text (NFR-5).
  - `stop_reason == "refusal"` or any API error → no-ai for that batch.
- **Cost guard:**
  - `ai.max_items_per_run` (150) and `ai.max_items_per_day` (600).
  - Each run logs tokens from `response.usage` and estimates cost into `state.budget` and the Actions summary.
  - A monthly spend limit is also set in the Anthropic console (owner step).

## 6. Web app design

### 6.1 Stack and design system

- **Vite + React 18 + TypeScript (strict) + Tailwind CSS v4.**
- **Design system: shadcn/ui** (open source, MIT), the web original that **React Native Reusables** is ported from.
  - *Why not React Native Reusables directly:* RNR targets React Native/Expo. Shipping it to the web means React Native Web and Expo's runtime, roughly 3–4× the JavaScript. That would blow the <1s / 300KB budget (NFR-1) for a product that is web-only by decision (PRD: no native app).
  - shadcn/ui gives the same component API, tokens and look, so a future native app could adopt RNR with visual parity (ADR-0002).
  - Components are vendored as source in `web/src/components/ui/`, which is shadcn's normal model (copied in, not an npm dependency): Card, Badge, Button, ToggleGroup (topic chips), Separator, Alert (stale banner), Skeleton, Collapsible.
- **Theme:** shadcn CSS variables with light and dark via `prefers-color-scheme` (FR-14).

### 6.2 Screens and components

Single route (`/`):

```
<AppShell>
  <StatusLine/>         "Updated 2:04pm · 212 items · 27 sources · 2 failing"   (FR-11)
  <StaleBanner/>        shadcn Alert when data > 3h old in daytime            (FR-12)
  <TopicChips/>         ToggleGroup: All · Steelers · NFL · …                 (FR-8)
  <FeedList>
    <FeedCard/>…        unseen, ranked                                         (FR-1..4, FR-13)
    <SeenDivider/>      "Seen · 12"                                            (FR-5)
    <FeedCard dimmed/>…
    <EndOfFeed/>        "That's everything worth your time right now · next refresh ~2:30pm" (FR-6)
  </FeedList>
  <VisitStats/>         subtle footer: visits today/this week                  (FR-15)
</AppShell>
```

**FeedCard** shows a thumbnail (lazy, fixed aspect ratio, placeholder by topic), title, source · topic badge · age, "+N sources", Claude's one-liner, and a paywall badge. Reddit text posts get an expandable body with "View thread" (FR-9).

### 6.3 Escape-proof links (FR-9, E1)

- Link posts → the article URL itself.
- Reddit text posts → the body is expanded in-page. "View thread" points to `https://old.reddit.com/...`, with `target="_blank" rel="noopener noreferrer"`.
- Open point to check on device: whether iOS universal links capture `old.reddit.com` once the Reddit app is installed. If they do, switch to a read-only mirror or drop the link. Tracked as an ADR-0008 open point.
- A link sanitizer allows only `http(s)` and rewrites `reddit.com` permalinks.

### 6.4 State that survives leaving (FR-5, FR-10)

`localStorage` key `feed:v1` holds:

```
{ seen: {id: ts}, opened: {id: ts}, lastVisit, scroll: {y, anchorId}, topic, expanded: [ids], visits: [...] }
```

- An item counts as *seen* once its card has been ≥50% visible for ≥1s (IntersectionObserver), or when it's opened.
- On `visibilitychange: hidden` and `pagehide`, the app saves the scroll position as an **anchor item ID plus offset**. That's more robust than a raw `y`, because the list may have reshuffled.
- On load, the app restores the topic, expanded items and scroll anchor before first paint. If the anchor item has disappeared, it falls back to the top.
- Entries are pruned after 72h.

### 6.5 Data loading and PWA (FR-7)

- `fetch('data/feed.json', {cache: 'no-cache'})` on load and on `visibilitychange: visible` if the data is over 10 minutes old.
- A minimal hand-written service worker:
  - precaches the app shell (network-first for `feed.json`, cache-first for hashed assets);
  - serves the last data offline, with a "showing cached" note.
- `manifest.webmanifest` sets `display: standalone`, icons, theme color, `start_url: ./`, and the iOS `apple-touch-icon` and `apple-mobile-web-app-*` meta tags.

### 6.6 Performance budget (NFR-1)

- JS + CSS < **150KB gzip**. React + Radix pieces + app is around 70–90KB.
- No web fonts: the system font stack (SF on iOS).
- Images use `loading="lazy"`, `decoding="async"` and fixed boxes, so nothing jumps around while they load.
- CI runs a bundle-size check. Lighthouse is a manual check from the phone.

## 7. Delivery pipeline (GitHub Actions)

| Workflow | Trigger | Does |
|----------|---------|------|
| `ci.yml` | push, pull_request | ruff + pytest (engine), tsc + eslint + vitest + build + size check (web), Playwright smoke at iPhone viewport against fixture data, `feed_engine validate-config`. **No secrets.** |
| `refresh.yml` | `schedule: */30 10-23,0-4 * * *` (UTC, covers 6am–midnight ET in both EST and EDT, with a script guard that skips outside 06:00–24:00 America/New_York), `workflow_dispatch` ("Refresh now") | Check out main + `data` branch → `feed_engine refresh` → build web → upload Pages artifact → deploy → commit state to `data` → keepalive check. Uses `concurrency: refresh` so runs never overlap. Least-privilege permissions: `contents: write`, `pages: write`, `id-token: write`. |
| `validate-feeds.yml` | weekly + `workflow_dispatch` | Live check of every URL in `feeds.yaml` **from GitHub's network** (this dev session can't reach feed hosts). Writes a Markdown report to the job summary (FR-21). |

**Secrets (GitHub → Settings → Secrets → Actions):** `ANTHROPIC_API_KEY`, `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, `X_BEARER_TOKEN`. All optional: each missing one degrades a feature, never the run. Secrets are never used in `pull_request` workflows, and `pull_request_target` is never used.

**Repository settings (owner steps):** make the repo public, Pages source "GitHub Actions", turn on secret scanning and push protection.

## 8. Security summary (NFR-5)

| Threat | Control |
|--------|---------|
| Leaked key in a public repo | Keys only in Actions secrets. Push protection + secret scanning. `.env*` in `.gitignore`. MACH's build-station secret gate. |
| XSS via feed content or Claude output | The engine strips HTML from excerpts to plain text. React renders text only (no `dangerouslySetInnerHTML`). The URL sanitizer allows only http(s). The schema caps lengths. |
| Prompt injection | Claude has no tools. Structured output only. Worst case is a bad ranking. |
| Fork PR secret theft | Secret-using workflows don't run on `pull_request`. No `pull_request_target`. |
| Supply chain | Pinned versions (`uv.lock`, `package-lock.json`). Actions pinned to major versions from GitHub/official orgs. Minimal dependency set. |

## 9. Repository layout

```
feeds.yaml                 sources, grouped by topic (+ ai/ranking settings)
interests.md               plain-English taste profile
contracts/feed.schema.json the engine → web contract
engine/                    Python package feed_engine (pyproject, uv)
  src/feed_engine/{config,fetch,normalize,clean,score,rank,build,state,cli}.py
  tests/  tests/fixtures/feeds/*.xml|json
web/                       Vite React app
  src/components/ui/       vendored shadcn/ui
  src/features/feed/…      FeedCard, TopicChips, …
  public/manifest.webmanifest, sw.js, icons
  e2e/                     Playwright smoke
.github/workflows/         ci.yml, refresh.yml, validate-feeds.yml
docs/                      brief, PRD, architecture, epics, adr/
```

## 10. Source verification (FR-21)

**Status: the URLs could not be fetched from this development session.** Its network policy blocks every feed host (proxy 403 / DNS refusal), and server-side fetching was also refused for these hosts. URLs were checked against web search where possible. `validate-feeds.yml` does the authoritative live check from GitHub's network on first run.

| Source | URL in `feeds.yaml` | Confidence | Notes / alternative |
|--------|---------------------|-----------|---------------------|
| r/steelers, r/nfl, r/DynastyFF, r/fantasyfootball, r/ClaudeAI, r/washingtondc, r/wheeloftime | Reddit API (`/r/<sub>/top?t=day`), RSS fallback `/r/<sub>/top/.rss?t=day` | High (format) / **RSS likely blocked from Actions** | Needs the free Reddit app credentials. See setup steps. |
| The Athletic NFL | `https://www.nytimes.com/athletic/rss/nfl/` | Medium | Given by owner |
| The Athletic Steelers | `https://www.nytimes.com/athletic/rss/nfl/steelers/` | **Low**: a directory lists an Athletic Steelers feed under `/athletic/rss/nfl/…`, but the exact path is unconfirmed | Alternative: drop it and rely on Athletic NFL + a Steelers keyword boost in `interests.md` |
| The Economist latest / Finance & economics / Business | `https://www.economist.com/{latest,finance-and-economics,business}/rss.xml` | Medium-high (long-standing pattern) | |
| Go Long (Tyler Dunne) | `https://www.golongtd.com/feed` | Medium | Substack custom domain |
| Stealing Signals (Ben Gretch) | **`https://bengretch.substack.com/feed`** | High: the publication lives at bengretch.substack.com, *not* stealingsignals.substack.com | Corrected from the vision doc |
| One Useful Thing | `https://www.oneusefulthing.org/feed` | High | |
| Clouded Judgement | `https://cloudedjudgement.substack.com/feed` | High | |
| Net Interest | `https://www.netinterest.co/feed` | Medium-high | |
| Fintech Business Weekly | `https://fintechbusinessweekly.substack.com/feed` | High (confirmed domain) | |
| Fabricated Knowledge | `https://www.fabricatedknowledge.com/feed` | Medium-high | |
| Simon Willison | `https://simonwillison.net/atom/everything/` | High | |
| Steelers Depot | `https://steelersdepot.com/feed/` | High (WordPress) | |
| DK Pittsburgh Sports | `https://www.dkpittsburghsports.com/rss` | **Low**: a directory lists `/rss`. The site's `/team/<x>/feed` pages are HTML, not RSS. | Alternative: their Steelers podcast feed, or drop it |
| Hacker News (high-scoring) | `https://hnrss.org/frontpage?points=150` | High | Threshold tunable |
| Vittles | `https://www.vittlesmagazine.com/feed` | Medium | Substack custom domain |
| Craig Mod | `https://craigmod.com/index.xml` | Medium | Alternative: `https://craigmod.com/feed.xml` or his Ridgeline newsletter feed |

## 11. ADR candidates → MACH ADRs (all **proposed**)

| ADR | Decision | MACH topic |
|-----|----------|------------|
| 0001 | Python 3.12 for the engine, TypeScript (strict) for the web app | `language` |
| 0002 | React + Vite + Tailwind + **shadcn/ui** design system, static PWA (not React Native Reusables, see §6.1) | `framework` |
| 0003 | No database: engine state as JSON on a `data` branch; personal state in browser localStorage | `storage` |
| 0004 | pytest + fixtures (no live network in tests), vitest + Testing Library, Playwright smoke at iPhone viewport | `testing` |
| 0005 | GitHub Actions schedule + GitHub Pages, public repo, secrets in Actions | `deployment` |
| 0006 | ruff (lint + format), TS strict + eslint, untrusted-text rules, no `dangerouslySetInnerHTML` | `coding-standards` |
| 0007 | Claude Haiku 5.5 with structured outputs, score-once cache, cost caps | `ai` |
| 0008 | Reddit via official API (app-only OAuth), RSS fallback, escape-proof links | `integration` |
| 0009 | Ranking formula (quality × freshness × boosts), client-side unseen-first | `ranking` |
| 0010 | `feed.json` contract (JSON Schema, additive changes only) | `contracts` |

## 12. Open points

1. Confirm the Haiku-over-Opus model choice (cost) in ADR-0007.
2. On device: does `old.reddit.com` open the Reddit app? (ADR-0008)
3. First `validate-feeds` run decides the Athletic Steelers, DK Pittsburgh and Craig Mod URLs.
4. Cron delays at busy times: if gaps over 60 minutes are common, consider a 20-minute cadence (still free on a public repo).
