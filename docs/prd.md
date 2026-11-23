# Feed: Product Requirements Document (PRD)

> BMAD phase: **Planning** · Role: PM · Status: Draft v1.2 for approval · Date: 2026-11-23
> Input: [`product-brief.md`](product-brief.md) (v3)
>
> - v1.1: incorporated accepted findings from [advanced elicitation](elicitation/prd-advanced-elicitation.md) (E-numbers below).
> - **v1.2: Feed is a continuously updating feed, not a daily edition.** It reshuffles all day based on the latest from every source. It's for killing a few minutes, not reading a newsletter. This replaces the morning "edition", stable Top picks (E7), "Since this morning", and the daily archive.

## 1. Summary

Feed is a single-user, mobile-first web app (installed to the home screen) that I open whenever I'd otherwise open Instagram or Reddit. Every time I open it, the best and newest items from all my sources are at the top, ranked by how good they are and how fresh they are, and the stuff I've already seen is pushed down. A GitHub Actions job refreshes it roughly every 30 minutes through the day. Claude scores and summarizes each new item **once**, so constant reshuffling doesn't mean constant AI cost.

**Design principle: fresh every time, but with a bottom.** Feed is a *better* way to kill a few minutes, not another endless one.

## 2. Decisions carried in

| Topic | Decision |
|-------|----------|
| Product shape | **A living, continuously reshuffled feed.** No editions, no newsletter, no email. |
| Session goal | Kill a few minutes (≈2–10) with things I actually care about, then hit a clear bottom. |
| Hosting | **Public repo + GitHub Pages** (free, no extra accounts). Secrets live only in GitHub Secrets, with push protection and secret scanning on. |
| Ranking | "Best overall" by **quality score × freshness**. The quality score comes from Claude, using `interests.md` plus inferred signals. |
| Finite by design | Only items above a quality bar, from the last ~36h, are eligible. The feed ends with a "that's everything worth your time right now" state. |
| Budget | < $5/month total; target ≈ $1–3 (Anthropic API only). |
| Ops | Everything editable and operable from an iPad (GitHub app / github.com + Claude Code cloud). |
| Scope of replacement | Feed replaces the *reading/scrolling* part of Instagram and Reddit, not the social part (friends' posts, DMs). Success = less time in those apps, not zero. (E5) |

## 3. Users and core journeys

**User:** me, on iPhone (primary) and iPad (reading + managing).

- **J1. Spare minutes (the core loop).** I tap the Feed icon (in line, at lunch, on the couch) → it loads instantly → the top shows what's new and best since I last looked → I skim, expand a Reddit post, open an article or two → I hit "you're caught up" or just close. Next time I open it, the top is different.
- **J2. Narrow to one interest.** I tap a topic chip (e.g. *Steelers*) → only that topic → back to *All*.
- **J3. Read an article and come back.** I open an article → come back → I'm exactly where I was, and that item is marked as read.
- **J4. Tune it.** On iPad, I edit `feeds.yaml` (sources) or `interests.md` (taste) in the GitHub app → the next refresh reflects it. I can also trigger a refresh by hand.
- **J5. Something broke.** A source dies or refreshes stop → I see it on the page (status line, stale banner) and get GitHub's default email on a failed run (the only email Feed ever causes) → I fix it from the iPad with Claude Code.

## 4. Functional requirements

Priority: **M** = MVP must-have · **S** = MVP should-have (cut if it threatens timeline) · **L** = later.

### 4.1 Page experience (the product)

| ID | Requirement | Pri |
|----|-------------|-----|
| FR-1 | **The feed** is the landing page: a single ranked stream of items from all sources, newest-and-best first. | M |
| FR-2 | **Live ranking**: order = quality score × freshness decay (newer items rise, older ones sink), boosted by live engagement (Reddit score, HN points) and cross-source coverage. Ranking is recomputed on every refresh. | M |
| FR-3 | **Item display**: title, source, topic tag, age ("42m"), a one-line Claude summary ("why read this"), and a "+N sources" note when a story is covered more than once. | M |
| FR-4 | **One-tap open**: open the original in the browser. Paywalled sources (The Athletic, The Economist) show headline + publisher teaser only, with a "paywall" badge. | M |
| FR-5 | **Unseen first**: items I've already seen or opened sink below a "Seen" divider (dimmed) so each visit leads with something new. Tracked in browser storage on this device. | M |
| FR-6 | **Has a bottom**: only items above the quality bar from roughly the last 36h are eligible. The feed ends with "That's everything worth your time right now · next refresh ~2:30pm". No infinite loading. | M |
| FR-7 | **Installable web app (PWA)**: manifest + icon, so "Add to Home Screen" opens full screen with no browser bars. When opened from the background, it quietly picks up the latest data. | M |
| FR-8 | **Topic chips**: a row of chips at the top (All · Steelers · NFL · Fantasy · AI · Markets · DC · Wheel of Time …) to filter by topic. Generated from `feeds.yaml`. | M |
| FR-9 | **Escape-proof links**: never deep-link into the Reddit app or other social apps. Reddit *link* posts open the external article. Reddit *text* posts expand in-page, with a secondary "view thread" link that opens in the browser. (E1) | M |
| FR-10 | **State survives leaving**: after reading an article (even if iOS reloads the app), restore scroll position, expanded items, active topic chip and seen/read state. (E6) | M |
| FR-11 | **Status line**: "Updated 2:04pm · 212 items from 27 sources · 2 sources failing". | M |
| FR-12 | **Stale banner**: if the data is more than ~3 hours old during the day (6am–midnight ET), show "Feed hasn't updated since …". (E3) | M |
| FR-13 | **Card layout with images**: items appear as cards with a thumbnail (from the feed's image or the article's preview image), falling back to a clean source/topic placeholder. Preview images are fetched only for eligible items, once per item. (E14) | S |
| FR-14 | **Light/dark mode** that follows the system setting. | S |
| FR-15 | **Personal stats** (on-device, subtle): visits today and this week, average visit length. This is also how the habit metric gets measured, with no analytics service. | S |
| FR-16 | **Saved list**: save an item for later. **First in line for Phase 2.** (E18) | L |
| FR-17 | Per-source filters / keyword mutes in the UI. | L |
| FR-18 | 👍/👎 feedback that tunes ranking. (E16) | L |
| FR-19 | Seen/read/saved state that syncs across iPhone and iPad. | L |

### 4.2 Content engine (supporting)

| ID | Requirement | Pri |
|----|-------------|-----|
| FR-20 | **Source config**: all sources live in `feeds.yaml`, grouped by topic, with optional per-source flags (`paywalled`, `min_score`, `max_items`). | M |
| FR-21 | **Feed validation**: a check (runnable on demand and in CI) that each URL returns a valid feed, with a report of failures and suggested alternatives. | M |
| FR-22 | **Fetch** all sources with timeouts. One failing source never fails the refresh. | M |
| FR-23 | **Reddit access**: top/hot posts per subreddit, with a fallback when cloud IPs are blocked (official Reddit API, free personal app). | M |
| FR-24 | **Clean**: drop items older than ~36h (configurable), exact and near-duplicate stories (keep the best source and record "+N sources"), and junk (memes, low-score Reddit posts, HN below the score threshold). | M |
| FR-25 | **Score once with Claude**: each *new* item is sent to Claude once to get a quality/interest score (based on `interests.md` and the item's signals) and a one-line summary. Results are stored and reused on every later refresh. Summaries use **only feed-provided title + excerpt**; article pages are never fetched for full text. (E13) | M |
| FR-26 | **Graceful AI fallback**: if the Anthropic API fails or the budget is hit, keep publishing, ranking unscored items by signals and freshness only, and note it in the status line. | M |
| FR-27 | **Refresh schedule**: about **every 30 minutes, 6am–midnight ET**, plus a manual "Refresh now". Handle UTC/daylight-saving correctly (E9). GitHub may run scheduled jobs late, so the page must cope with gaps. | M |
| FR-28 | **Publish**: build a static page + JSON data and deploy to GitHub Pages. Persist item state (scores, summaries, first-seen times) in git so it survives between runs. Regular commits also stop GitHub from auto-disabling the schedule after 60 days of repo inactivity. (E2) | M |
| FR-29 | **Taste profile**: `interests.md` in plain English, editable from the iPad. A starter version gets drafted from the source list. | M |
| FR-30 | **Cost guard**: cap new items scored per refresh and per day, log tokens and estimated cost per run, and stop scoring (fall back to FR-26) if the daily cap is hit. | M |
| FR-31 | **Config safety**: `feeds.yaml` and `interests.md` are validated on every push with a plain-English error. Invalid config → keep using the last good config and say so in the status line. (E8) | M |

## 5. Non-functional requirements

| ID | Requirement |
|----|-------------|
| NFR-1 | **Performance:** first meaningful paint in < 1s on a phone over 4G. Page weight < 300KB excluding images. Images lazy-loaded. Mobile Lighthouse performance ≥ 90. |
| NFR-2 | **Mobile-first UX:** designed for a 390px-wide iPhone first. Tap targets ≥ 44px. Body text ≥ 16px. Works on iPad. |
| NFR-3 | **Cost:** < $5/month total. GitHub $0 (public repo). Anthropic ≈ $1–3, because each item is scored once with a small, fast Claude model, so refresh frequency doesn't multiply AI cost. |
| NFR-4 | **Freshness/reliability:** during 6am–midnight ET, data is normally under 60 minutes old and never silently stale (FR-12). Partial source failures degrade gracefully. |
| NFR-5 | **Security:** no secrets in the repo, ever. Keys go only in GitHub Secrets. Push protection + secret scanning on. `.env` git-ignored. Least-privilege workflow permissions. Secrets never exposed to fork pull requests (no `pull_request_target`). The page holds no secrets and calls no APIs from the browser. **All feed text and Claude output are untrusted**: HTML-escaped or sanitized, with links limited to http(s). Claude gets no tools and returns structured data only. (E10–E12) |
| NFR-6 | **Privacy:** no trackers or analytics. Personal state stays on-device. Thumbnails load from the source publishers (accepted). (E14) |
| NFR-7 | **Content respect:** paywalled content limited to publisher-provided headline/teaser, always linking to the source. Polite fetching (identifying user agent, at most once per refresh per feed). |
| NFR-8 | **Maintainability:** Python, small codebase, plain config files, automated tests against saved sample feeds (`tests/fixtures/`) so development doesn't depend on live network. |
| NFR-9 | **iPad-operable:** every routine task can be done from the GitHub app, github.com or a Claude Code cloud session. |
| NFR-10 | **Accessibility:** semantic HTML, sufficient contrast in both themes, alt text on images. |
| NFR-11 | **Repo hygiene:** frequent automated data commits must not bury real code history (e.g. keep data on a dedicated branch or folder, decided in Architecture). |

## 6. Scope

### MVP (Phase 1)
All **M** requirements and all NFRs. Should-haves FR-13 to FR-15 are in unless they threaten the timeline.

**Thin first release (usable within a day):** the feed live on GitHub Pages, refreshing on schedule from a handful of reliable non-Reddit sources, ranked by freshness and signals, with a clean mobile layout, home-screen install and a bottom. Then quick separate increments: Claude scoring and summaries → unseen-first and state restore → topic chips → Reddit → images.

### Later (Phase 2+)
FR-16 saved list (first), FR-17 filters/mutes, FR-18 feedback, FR-19 cross-device sync, season- and game-day-aware ranking (E17), a short history/archive view, richer reader view.

## 7. Risks and mitigations

| # | Risk | Likelihood | Impact | Mitigation |
|---|------|-----------|--------|------------|
| R1 | Page feels like a plain list of links → habit doesn't change | Med | **High** | UX first-class: cards, images, speed, PWA, topic chips. Test on the phone after every increment. |
| R2 | **Feed becomes its own endless scroll** | Med | High | Quality bar + 36h window + a real bottom (FR-6). Unseen-first makes short visits rewarding instead of long ones. Watch visit length (FR-15). |
| R3 | Reddit blocks GitHub Actions IPs | **High** | Med | Official Reddit API (free personal OAuth app), RSS as a try-first fallback. Separate increment so it can't block launch. |
| R4 | Secret accidentally committed to public repo | Low | **High** | Push protection, secret scanning, `.gitignore`, keys only in Secrets. |
| R5 | Not enough new content between visits → "nothing new" feels dull | Med | Med | 27+ sources and ~30-min refresh. Seen items stay available below the divider. Add sources if needed. |
| R6 | Feed URLs missing or changing (Athletic Steelers feed, Economist sections, DK Pittsburgh Sports) | Med | Low | Validation script + status line. Alternatives found during Architecture. |
| R7 | Claude scoring mediocre or inconsistent | Med | Med | Signals-only fallback. Iterate prompt + `interests.md`. Spot-check in weeks 1–2. |
| R8 | GitHub scheduled runs delayed or skipped at busy times | Med | Low | ~30-min cadence tolerates misses. Stale banner if gaps get long. |
| R9 | Links throw me back into the Reddit app | **High** | **High** | FR-9. (E1) |
| R10 | Schedule silently stops | Med | High | FR-28 regular commits + FR-12 stale banner. (E2, E3) |
| R11 | iOS web app reloads and loses my place | **High** | Med | FR-10. (E6) |
| R12 | Browser storage cleared or not shared across devices | Med | Low | Accept for MVP. Sync is Phase 2. |
| R13 | API cost creep from frequent refreshes | Low | Med | Score each item once (FR-25), daily cap (FR-30), monthly spend limit in the Anthropic console. |

## 8. Success metrics

As in the brief §7: **≥5 of 7 days I reach for Feed instead of Instagram/Reddit**, −50% Instagram + Reddit time by week 4 (iOS Screen Time), visits that stay short (median ≤ 10 min) and end naturally, < 1s load, < $5/month. Measured with FR-15 (on-device stats), Screen Time and the GitHub Actions run history.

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
