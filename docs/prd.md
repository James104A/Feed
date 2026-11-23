# Feed: Product Requirements Document (PRD)

> BMAD phase: **Planning** · Role: PM · Status: Draft v1.1 for approval · Date: 2026-11-23
> Input: [`product-brief.md`](product-brief.md) (v2, approved)
>
> v1.1: incorporates accepted findings from [advanced elicitation](elicitation/prd-advanced-elicitation.md) (E-numbers below).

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
| Scope of replacement | Feed replaces the *reading/scrolling* part of Instagram and Reddit, not the social part (friends' posts, DMs). Success = less time in those apps, not zero. (E5) |

## 3. Users and core journeys

**User:** me, on iPhone (primary reading) and iPad (reading + managing).

- **J1. Morning check (the habit).** I tap the Feed icon → Today loads instantly → I skim Top picks → open 2–3 articles → glance through topics → see "You're caught up" → close. About 5–10 minutes.
- **J2. Later check-in.** I open Feed at lunch → items I've already opened are dimmed, and anything new since my last visit is marked → I'm done quickly.
- **J3. Missed a day.** I open the archive → pick yesterday → same layout.
- **J4. Tune it.** On iPad, I edit `feeds.yaml` (add or remove a source) or `interests.md` (care more or less about X) in the GitHub app → the next run reflects it. I can also trigger a run by hand.
- **J5. Something broke.** A feed dies or a run fails → I can see it (a stale-content banner and status line on the page, plus GitHub's default email on a failed run, the only email Feed ever causes) → I fix it from the iPad with Claude Code.

## 4. Functional requirements

Priority: **M** = MVP must-have · **S** = MVP should-have (cut if it threatens timeline) · **L** = later.

### 4.1 Page experience (the product)

| ID | Requirement | Pri |
|----|-------------|-----|
| FR-1 | **Today view** is the default landing page and shows the latest edition. | M |
| FR-2 | **Top picks**: up to **10** ranked items across all topics. Each shows title, source, topic tag, age, and a one-line Claude summary ("why read this"). On slow-news days, show fewer rather than pad with weak items. (E15) | M |
| FR-3 | **By topic**: remaining worthwhile items grouped by topic (up to ~8 per topic), shown as collapsible sections with counts. Topics with nothing new are hidden. | M |
| FR-4 | **One-tap open**: tapping an item opens the original URL in a new tab. Paywalled sources (The Athletic, The Economist) show headline + publisher teaser only, with no AI summary of full text, and a "paywall" badge. | M |
| FR-5 | **Caught-up ending**: a clear "You're caught up" block at the end. No infinite scroll or "load more". | M |
| FR-6 | **Installable PWA**: web app manifest + icon, so "Add to Home Screen" opens full screen with no browser bars, plus a proper app name and theme color. | M |
| FR-7 | **Card layout with images**: items appear as cards. Use the feed's image or the article's preview image (`og:image`) as a thumbnail when available, and fall back to a clean source/topic placeholder. Preview images are fetched only for items actually shown (≤ ~60 per run). (E14) | S |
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
| FR-25 | **Rank & summarize with Claude**: use `interests.md` + signals (engagement, cross-source coverage, recency, source) to choose Top picks and order topic sections, and write one-line summaries. Summaries use **only feed-provided title + excerpt**; article pages are never fetched for full text, paywalled or not. (E13) | M |
| FR-26 | **Graceful AI fallback**: if the Anthropic API fails or is out of budget, still publish a page ranked by signals alone, with no summaries and a note in the status line. | M |
| FR-27 | **Schedule**: run at **~6:45am ET** (page ready by 7:00) plus refreshes at **~12:00pm and ~6:00pm ET**. Manual "Run now" through GitHub Actions. GitHub's scheduler runs on UTC with no daylight saving, so the job must land correctly in both EST and EDT (E9). The **morning run creates the day's edition**. Later runs never reorder or remove morning Top picks; they only add (see FR-34). (E7) | M |
| FR-28 | **Publish**: build static HTML/CSS/JS + JSON and deploy to GitHub Pages, keeping a 14-day archive. Each run **commits its edition data to the repo**. This keeps the archive in git and stops GitHub from auto-disabling the schedule after 60 days of repo inactivity. (E2) | M |
| FR-29 | **Taste profile**: `interests.md` in plain English, editable from the iPad. A starter version gets drafted from the source list. | M |
| FR-30 | **Cost guard**: cap candidates sent to Claude per run (e.g. ≤150) and log tokens and estimated cost per run. | M |
| FR-31 | **Escape-proof links**: items must never deep-link into the Reddit app (or other social apps). Reddit *link* posts open the external article. Reddit *text* posts show their text in-page (expandable), with a secondary "view thread" link that opens in the browser, not the app. (E1) | M |
| FR-32 | **Stale banner**: if the newest edition is more than ~14 hours old, show a clear banner ("Feed hasn't updated since …") instead of quietly showing old content. (E3) | M |
| FR-33 | **State survives leaving**: when I come back from reading an article (even if iOS reloads the web app), restore my scroll position, expanded sections and read state. (E6) | M |
| FR-34 | **"Since this morning"**: midday/evening runs add up to 5 notable new items in a small section above "By topic", marked New. Morning Top picks stay as they were. (E7) | S |
| FR-35 | **Config safety**: `feeds.yaml` and `interests.md` are validated on every push with a plain-English error. A run with invalid config falls back to the last good config and reports it in the status line. (E8) | M |

## 5. Non-functional requirements

| ID | Requirement |
|----|-------------|
| NFR-1 | **Performance:** Today view's first meaningful paint in < 1s on a phone over 4G. Page weight < 300KB excluding images. Images lazy-loaded. Mobile Lighthouse performance ≥ 90. |
| NFR-2 | **Mobile-first UX:** designed for a 390px-wide iPhone first. Tap targets ≥ 44px. Readable type (≥ 16px body). Works on iPad. |
| NFR-3 | **Cost:** < $5/month total. Expected: GitHub $0 (public repo), Anthropic ≈ $1–2 using a small, fast Claude model. |
| NFR-4 | **Reliability:** today's edition published by 7:15am ET on ≥ 95% of days. Partial source failures degrade gracefully. |
| NFR-5 | **Security:** no secrets in the repo, ever. Keys go only in GitHub Secrets. Push protection + secret scanning on. `.env` git-ignored. Workflows use least-privilege permissions. Secrets are never exposed to fork pull requests (no `pull_request_target`). The page holds no secrets and calls no APIs from the browser. **All feed text and all Claude output are treated as untrusted**: HTML-escaped or sanitized before rendering, with links limited to http(s). Claude gets no tools and returns structured data only, which limits prompt injection to, at worst, a bad ranking. (E10–E12) |
| NFR-6 | **Privacy:** no trackers or analytics. Personal state stays on-device. Thumbnail images load from the source publishers (accepted). (E14) |
| NFR-7 | **Content respect:** paywalled content limited to publisher-provided headline/teaser, always linking to the source. Polite fetching (identifying user agent, once per run). |
| NFR-8 | **Maintainability:** Python, small codebase, plain config files, automated tests against saved sample feeds (`tests/fixtures/`) so development doesn't depend on live network. |
| NFR-9 | **iPad-operable:** every routine task (edit sources or interests, rerun, see failures) can be done from the GitHub app, github.com or a Claude Code cloud session, with no local machine. |
| NFR-10 | **Accessibility:** semantic HTML, sufficient contrast in both themes, alt text on images. |

## 6. Scope

### MVP (Phase 1)
FR-1 to FR-6, FR-10, FR-11, FR-20 to FR-33, FR-35, all NFRs. Should-haves FR-7 to FR-9, FR-12, FR-13 and FR-34 are in unless they threaten the timeline.

**Thin first release (usable within a day):** a working Today page on GitHub Pages, built on schedule from a handful of reliable non-Reddit feeds, with clean mobile layout, PWA install, and caught-up ending. Claude ranking and summaries, Reddit, images and read state follow in quick, separate increments (sequenced in `epics.md`).

### Later (Phase 2+)
FR-14 to FR-17: saved list (**first in line**, E18), filters/mutes, feedback (E16), cross-device sync. Also season- and game-day-aware ranking (E17), topic tabs vs. collapsible sections (decide by trying both on the phone, E22), and a richer reader view.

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
| R10 | Links throw me back into the Reddit app | **High** | **High** | FR-31: never deep-link into social apps. (E1) |
| R11 | Schedule silently stops (60-day inactivity rule, or failures) | Med | High | FR-28 daily data commit + FR-32 stale banner. (E2, E3) |
| R12 | iOS web app reloads and loses my place after reading an article | **High** | Med | FR-33: restore scroll and expanded state. (E6) |

## 8. Success metrics

As defined in the brief §7. MVP-specific instrumentation: FR-13 (on-device streak and visits) replaces third-party analytics, alongside iOS Screen Time and the GitHub Actions run history.

## 9. Assumptions

- I have (or will create) an Anthropic API key with billing enabled and a monthly spend limit.
- I'll make the GitHub repo public and enable Pages + push protection (step-by-step instructions come when needed).
- Feeds that block automated fetching are swapped for alternatives instead of worked around.

## 10. Launch checklist (behavior design, no code) (E4)

The reflex is tied to *where* the icon sits, not to the app itself. On launch day:
1. Add Feed to the iPhone home screen (Safari → Share → Add to Home Screen).
2. Put the Feed icon **in the exact spot where Instagram or Reddit was**, ideally the dock or the first page.
3. Move Instagram and Reddit into a folder on the last page (or turn on Screen Time limits for them).
4. Write down a baseline: last week's Instagram + Reddit minutes from Screen Time.
