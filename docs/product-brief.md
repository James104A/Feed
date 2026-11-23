# Feed: Product Brief

> BMAD phase: **Analysis** · Role: Analyst · Status: Draft v2 for approval · Date: 2026-11-23
>
> v2 changes: the **web page experience is the product**, and email is dropped. The repo is private, the page is public.

## 1. One-liner

Feed is a home-screen web app that I open instead of Instagram or Reddit. It shows today's best items from sources I already trust, it's fast and pleasant to use, and it has a clear end.

## 2. Problem

- **Endless scroll.** Social apps have no natural stopping point. Algorithmic feeds are tuned for time spent, not value, so "a quick check" turns into 30+ minutes.
- **The habit is the tap, not the content.** I reach for an app icon by reflex. To replace that, something just as easy has to be behind a home-screen icon, and it has to *feel* as good to use: fast, visual, easy to swipe or scroll on a phone.
- **Signal is scattered.** The things I want (Steelers/NFL, dynasty fantasy, AI/Claude, fintech and markets, DC, Wheel of Time, a few favorite writers) are spread across Reddit, Substack, paywalled publications and blogs.
- **Duplicates and junk.** One story shows up in 5 sources. Reddit top-of-day mixes good posts with memes and low-effort threads.
- **RSS readers don't fix it.** They aggregate but don't prioritize, and the experience feels like an inbox, not something you *want* to open.

## 3. Target user

**Me (single user).** A Product Director who:
- Reads on an **iPhone/iPad** and manages everything from an **iPad** (no laptop in the loop).
- Has deep interests in a few areas: the Steelers/NFL, dynasty fantasy football, AI/Claude, fintech and markets, DC, and Wheel of Time.
- Subscribes to The Athletic and The Economist and is happy to click through to read paywalled pieces there.
- Is comfortable editing a YAML or markdown file in the GitHub app, but doesn't want to run or babysit servers.

Not a target: other people, teams, or a general audience.

## 4. Proposed solution

### The experience (primary)
A **mobile-first web page** saved to the home screen as an app icon (a PWA: it opens full screen with no browser bars). When I tap it:
1. It **loads instantly** (static page, no spinner) and opens on **Today**.
2. **Top picks** come first: a short, ranked set of the best items across everything, each with a one-line "why read this" summary from Claude.
3. **By topic** comes below: the rest of today's worthwhile items grouped by topic, easy to scan and expand.
4. Every item opens the original article in one tap. Paywalled sources (The Athletic, The Economist) show headline + teaser only and link out.
5. It **ends**: a clear "You're caught up" state at the bottom, with no infinite loading.
6. A short **archive** (previous days) is one tap away for when I miss a morning.

The ranking and summary "digest" is one *ingredient* of this page, not a separate product. **Its quality matters, but the page experience comes first**, because that's what changes the behavior.

### The engine (supporting)
Each morning (~7:00am ET, possibly refreshed a few times a day), a scheduled job pulls every feed in `feeds.yaml`, removes duplicates and junk, uses Claude to rank items and write the one-liners, and publishes the static page. Ranking combines:
- **A written profile** (`interests.md`): plain English, editable from the iPad.
- **Inferred signals**: Reddit score/comments, HN points, how many sources cover the same story, recency, and source reputation.

### Hosting
- **Private** GitHub repo (code, `feeds.yaml`, `interests.md`, and keys in GitHub Secrets).
- **Public** page. It's fine if someone stumbles on it, as long as the URL isn't advertised.
- Note for Architecture: GitHub Pages from a *private* repo needs a paid GitHub plan (~$4/mo), which would use most of the budget. Free options include Cloudflare Pages or publishing the built page to a small separate public repo. Architecture will pick one.

## 5. Goals

| # | Goal |
|---|------|
| G1 | **Replace the reflex.** Feed is as easy to reach (home-screen icon) and as pleasant to use as the apps it replaces. |
| G2 | **Feel great on a phone:** instant load, thumb-friendly, readable, visually scannable. |
| G3 | **Have an end:** a "caught up" moment instead of infinite scroll. |
| G4 | **Show what's worth reading:** best items first, with no duplicates and no junk. |
| G5 | **Cheap and low-maintenance:** < $5/month, no servers, fixable from an iPad. |
| G6 | **Tunable by editing files** (`feeds.yaml`, `interests.md`), with no code changes. |

## 6. Non-goals (MVP)

- **No email** or other push delivery.
- No multi-user, sign-in or sharing features.
- No reproducing paywalled content. Headlines and publisher teasers only.
- No native iOS app (the PWA is the "app").
- No 👍/👎 feedback loop yet (later).
- No real-time updates. A few refreshes a day at most.
- *Moved out of "non-goals":* card layout, images, and read/saved state are now **candidates for the MVP** because they are central to the experience. The PM phase will decide which make the first cut.

## 7. Success metrics

Measured over the first 4 weeks after the MVP ships.

| Metric | Target | How measured |
|--------|--------|--------------|
| **Habit replacement** (primary) | I open Feed instead of Instagram/Reddit on **≥5 of 7 mornings** | Privacy-friendly page analytics (visits per day), plus a weekly self-check |
| Social-app time | **−50%** combined Instagram + Reddit daily time by week 4 | iOS Screen Time weekly report |
| Feels good to use | Loads in **< 1 second** on phone; I'd rather open it than Reddit | Lighthouse/perf check + weekly gut check |
| Finite session | Typical visit **≤ 10 minutes** and ends at "caught up" | Analytics session length (if available) + self-report |
| Content quality | Most top picks are "glad I saw it" | Spot-check ratings in weeks 1–2 |
| Freshness / reliability | Today's page is published by **7:15am ET** on **≥95%** of days | GitHub Actions run history |
| Cost | **< $5/month** total | Anthropic console + hosting bills |
| Maintenance | **≤ 15 min/week** | Self-report |

## 8. Key assumptions and risks (to carry into the PRD)

1. **The experience is the whole bet.** If the page feels like a plain list of links, I'll go back to Instagram. *Mitigation:* treat look and feel (layout, images, speed, PWA install) as first-class requirements, and try it on my phone early and often.
2. **Quiet topics may vanish from Top picks.** "Best overall" ranking will favor high-volume topics. *Mitigation:* the "By topic" section below Top picks keeps every topic reachable, and the written profile can boost niche interests.
3. **Reddit blocks cloud IPs.** *Mitigation:* the official Reddit API (free personal OAuth app) or RSSHub, decided in Architecture.
4. **Hosting a public page from a private repo** needs either a paid GitHub plan or a free third-party host. Decided in Architecture.
5. **Paywalled feeds** (Athletic Steelers feed, Economist sections) may not exist or may move. URLs get verified in Architecture.
6. **Read/saved state on a static page** has to live somewhere. Browser storage is simplest but doesn't sync between iPhone and iPad. Decided in PRD/Architecture.
7. **LLM cost.** Pre-filtering plus a small, fast Claude model should keep this at cents per day.

## 9. Later phases (context, not commitments)

- 👍/👎 feedback that tunes ranking.
- Per-source filters and keywords.
- Read and saved state that syncs across devices.
- Optional evening or game-day refresh.

## 10. Open questions for the PM phase

- Which experience features make the MVP cut: images/cards, read state, saved list?
- How many Top picks before "By topic" (5? 10?), and how many items per topic?
- How often to refresh: once a morning, or several times a day?
- How long should the archive go back (7 or 14 days)?
