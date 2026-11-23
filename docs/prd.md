# Feed: Product Requirements Document (PRD)

> BMAD phase: **Planning** · Role: PM · Status: Draft for approval · Date: 2026-11-23
> Input: [`product-brief.md`](product-brief.md) (v2, approved)

## 1. Summary

Feed is a single-user, mobile-first web app (a PWA saved to the home screen) that I open instead of Instagram/Reddit. A scheduled GitHub Actions job pulls my feeds, cleans and ranks them with Claude, and publishes a static page to GitHub Pages. The page experience is the product. Ranking and summaries feed into it.

## 2. Decisions carried in from the brief

| Topic | Decision |
|-------|----------|
| Delivery | Web page only. No email. |
| Hosting | **Public repo + GitHub Pages** (free, no extra accounts). Secrets live only in GitHub Secrets, with push protection and secret scanning on. |
| Ranking | "Best overall" Top picks, using the written profile (`interests.md`) plus inferred signals. |
| Topic coverage | A "By topic" section guarantees every topic stays reachable. |
| Budget | < $5/month total; target ≈ $1–2 (Anthropic API only). |
| Ops | Everything editable and operable from an iPad (GitHub app / github.com + Claude Code cloud). |

## 3. Users and core journeys

**User:** me, on iPhone (primary reading) and iPad (reading + managing).

- **J1. Morning check (the habit).** I tap the Feed icon → Today loads instantly → I skim Top picks → open 2–3 articles → glance through topics → see "You're caught up" → close. About 5–10 minutes.
- **J2. Later check-in.** I open Feed at lunch → items I've already opened are dimmed, and anything new since my last visit is marked → I'm done quickly.
- **J3. Missed a day.** I open the archive → pick yesterday → same layout.
- **J4. Tune it.** On iPad, I edit `feeds.yaml` (add or remove a source) or `interests.md` (care more or less about X) in the GitHub app → the next run reflects it. I can also trigger a run by hand.
- **J5. Something broke.** A feed dies or a run fails → I can see it (a status line on the page and a failed Actions run with GitHub's default email) → I fix it from the iPad with Claude Code.

## 4. Functional requirements

Priority: **M** = MVP must-have · **S** = MVP should-have (cut if it threatens timeline) · **L** = later.

### 4.1 Page experience (the product)

| ID | Requirement | Pri |
|----|-------------|-----|
| FR-1 | **Today view** is the default landing page and shows the latest edition. | M |
| FR-2 | **Top picks**: up to **10** ranked items across all topics. Each shows title, source, topic tag, age, and a one-line Claude summary ("why read this"). | M |
| FR-3 | **By topic**: remaining worthwhile items grouped by topic (up to ~8 per topic), shown as collapsible sections with counts. Topics with nothing new are hidden. | M |
| FR-4 | **One-tap open**: tapping an item opens the original URL in a new tab. Paywalled sources (The Athletic, The Economist) show headline + publisher teaser only, with no AI summary of full text, and a "paywall" badge. | M |
| FR-5 | **Caught-up ending**: a clear "You're caught up" block at the end. No infinite scroll or "load more". | M |
| FR-6 | **Installable PWA**: web app manifest + icon, so "Add to Home Screen" opens full screen with no browser bars, plus a proper app name and theme color. | M |
| FR-7 | **Card layout with images**: items appear as cards. Use the feed's image or the article's preview image (`og:image`) as a thumbnail when available, and fall back to a clean source/topic placeholder. | S |
| FR-8 | **Read state (on-device)**: opened items are dimmed and remembered in browser storage. Doesn't sync across devices in MVP. | S |
| FR-9 | **"New since last visit"** marker on items that appeared after my previous visit. | S |
| FR-10 | **Archive**: the previous **14 days** of editions, reachable from a simple date list. | M |
| FR-11 | **Freshness/status line**: "Updated 7:02am · 186 items from 27 sources · 2 sources failing". | M |
| FR-12 | **Light/dark mode** that follows the system setting. | S |
| FR-13 | **Personal stats** (on-device): visit streak and visits this week, shown subtly. This is also how the primary success metric gets measured, with no third-party analytics. | S |
| FR-14 | **Saved list**: save an item for later. | L |
| FR-15 | **Per-source filters / keyword mutes** in the UI. | L |
| FR-16 | 👍/👎 feedback that tunes ranking. | L |
| FR-17 | Read/saved state that syncs across iPhone and iPad. | L |

### 4.2 Content engine (supporting)

| ID | Requirement | Pri |
|----|-------------|-----|
| FR-20 | **Source config**: all sources live in `feeds.yaml`, grouped by topic, with optional per-source flags (`paywalled`, `min_score`, `max_items`). | M |
| FR-21 | **Feed validation**: a check (runnable on demand and in CI) that each URL returns a valid feed, with a report of failures and suggested alternatives. | M |
| FR-22 | **Fetch** all sources with timeouts. One failing source never fails the whole run. | M |
| FR-23 | **Reddit access**: top-of-day per subreddit, with a fallback path when cloud IPs are blocked (official Reddit API, free personal app). | M |
| FR-24 | **Clean**: drop items older than ~36h (configurable), exact and near-duplicate stories (keep the best source and note "+N other sources"), and junk (memes, low-score Reddit posts, HN below the score threshold). | M |
| FR-25 | **Rank & summarize with Claude**: use `interests.md` + signals (engagement, cross-source coverage, recency, source) to choose Top picks and order topic sections, and write one-line summaries. Never summarize paywalled full text. | M |
| FR-26 | **Graceful AI fallback**: if the Anthropic API fails or is out of budget, still publish a page ranked by signals alone, with no summaries and a note in the status line. | M |
| FR-27 | **Schedule**: run at **~6:45am ET** (page ready by 7:00) plus refreshes at **~12:00pm and ~6:00pm ET**. Manual "Run now" through GitHub Actions. | M |
| FR-28 | **Publish**: build static HTML/CSS/JS + JSON and deploy to GitHub Pages, keeping a 14-day archive. | M |
| FR-29 | **Taste profile**: `interests.md` in plain English, editable from the iPad. A starter version gets drafted from the source list. | M |
| FR-30 | **Cost guard**: cap candidates sent to Claude per run (e.g. ≤150) and log tokens and estimated cost per run. | M |

## 5. Non-functional requirements

| ID | Requirement |
|----|-------------|
| NFR-1 | **Performance:** Today view's first meaningful paint in < 1s on a phone over 4G. Page weight < 300KB excluding images. Images lazy-loaded. Mobile Lighthouse performance ≥ 90. |
| NFR-2 | **Mobile-first UX:** designed for a 390px-wide iPhone first. Tap targets ≥ 44px. Readable type (≥ 16px body). Works on iPad. |
| NFR-3 | **Cost:** < $5/month total. Expected: GitHub $0 (public repo), Anthropic ≈ $1–2 using a small, fast Claude model. |
| NFR-4 | **Reliability:** today's edition published by 7:15am ET on ≥ 95% of days. Partial source failures degrade gracefully. |
| NFR-5 | **Security:** no secrets in the repo, ever. Keys go only in GitHub Secrets. Push protection + secret scanning on. `.env` git-ignored. Workflows use least-privilege permissions. The page holds no secrets and calls no APIs from the browser. |
| NFR-6 | **Privacy:** no third-party trackers or analytics. On-device storage only. |
| NFR-7 | **Content respect:** paywalled content limited to publisher-provided headline/teaser, always linking to the source. Polite fetching (identifying user agent, once per run). |
| NFR-8 | **Maintainability:** Python, small codebase, plain config files, automated tests against saved sample feeds (`tests/fixtures/`) so development doesn't depend on live network. |
| NFR-9 | **iPad-operable:** every routine task (edit sources or interests, rerun, see failures) can be done from the GitHub app, github.com or a Claude Code cloud session, with no local machine. |
| NFR-10 | **Accessibility:** semantic HTML, sufficient contrast in both themes, alt text on images. |

## 6. Scope

### MVP (Phase 1)
FR-1 to FR-6, FR-10, FR-11, FR-20 to FR-30, all NFRs. Should-haves FR-7 to FR-9 and FR-12 to FR-13 are in unless they threaten the timeline.

**Thin first release (usable within a day):** a working Today page on GitHub Pages, built on schedule from a handful of reliable non-Reddit feeds, with clean mobile layout, PWA install, and caught-up ending. Claude ranking and summaries, Reddit, images and read state follow in quick, separate increments (sequenced in `epics.md`).

### Later (Phase 2+)
FR-14 to FR-17 (saved list, filters/mutes, feedback, cross-device sync), evening/game-day editions, richer reader view.

## 7. Risks and mitigations

| # | Risk | Likelihood | Impact | Mitigation |
|---|------|-----------|--------|------------|
| R1 | Page feels like a plain list of links → habit doesn't change | Med | **High** | Treat UX as first-class: cards, images, speed, PWA. Test on the phone after every increment and iterate the design early. |
| R2 | Reddit blocks GitHub Actions IPs | **High** | Med | Official Reddit API (free personal OAuth app) as the primary path for Reddit, with RSS as a try-first fallback. Reddit is a separate increment so it can't block launch. |
| R3 | Secret accidentally committed to public repo | Low | **High** | Push protection, secret scanning, `.gitignore`, keys only in Secrets, CI check. |
| R4 | Quiet topics never reach Top picks | Med | Low | "By topic" section always shows them. Boost via `interests.md`. |
| R5 | Feed URLs missing or changing (Athletic Steelers feed, Economist sections, DK Pittsburgh Sports) | Med | Low | Validation script + status line. Find alternatives during Architecture. |
| R6 | Claude ranking is mediocre or inconsistent | Med | Med | Signals-only fallback. Iterate prompt + `interests.md`. Spot-check in weeks 1–2. |
| R7 | GitHub Actions schedule delays (cron can run 5–30 min late at peak) | Med | Low | Schedule the morning run ~15 min early. Midday/evening refreshes cover gaps. |
| R8 | Browser storage cleared or not shared across devices | Med | Low | Accept for MVP (state is a nice-to-have). Sync is Phase 2. |
| R9 | API cost creep | Low | Low | Candidate cap, small model, per-run cost log, monthly spend limit set in the Anthropic console. |

## 8. Success metrics

As defined in the brief §7. MVP-specific instrumentation: FR-13 (on-device streak and visits) replaces third-party analytics, alongside iOS Screen Time and the GitHub Actions run history.

## 9. Assumptions

- I have (or will create) an Anthropic API key with billing enabled and a monthly spend limit.
- I'll make the GitHub repo public and enable Pages + push protection (step-by-step instructions come when needed).
- Feeds that block automated fetching are swapped for alternatives instead of worked around.
