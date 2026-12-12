# Feed: Product Brief

> BMAD phase: **Analysis** · Role: Analyst · Status: v3 · Date: 2026-11-23
>
> - v2: the **web page experience is the product**, and email is dropped.
> - v3: **a living feed for spare minutes, not a daily edition.** It reshuffles continuously from all sources. Repo is public (free GitHub Pages), with no secrets in it.

## 1. One-liner

Feed is a home-screen web app that I open instead of Instagram or Reddit. Every time I open it, the best and newest items from sources I trust are at the top. It's a better way to kill a few minutes, it's fast and pleasant to use, and it has a bottom.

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
1. It **loads instantly** (static page, no spinner).
2. A single **live feed**, continuously reshuffled by quality × freshness across all sources. What's new and best *right now* is at the top. Morning content shows up only if I open it in the morning.
3. Things I've **already seen sink** below a divider, so every visit leads with something new.
4. **Topic chips** (Steelers, NFL, AI, Markets…) narrow the feed when I want one thing.
5. Every item has a one-line "why read this" from Claude and opens the original in one tap. Paywalled sources show headline + teaser only. Reddit links never open the Reddit app.
6. It **has a bottom**: only good items from roughly the last day and a half, then "that's everything worth your time right now."

Ranking and summaries are *ingredients* of this experience. **The page experience comes first**, because that's what changes the behavior.

### The engine (supporting)
About every 30 minutes during the day, a scheduled job pulls every feed in `feeds.yaml`, removes duplicates and junk, has Claude score and summarize each *new* item once, re-ranks everything, and publishes the static page. Scoring combines:
- **A written profile** (`interests.md`): plain English, editable from the iPad.
- **Inferred signals**: Reddit score/comments, HN points, how many sources cover the same story, recency, and source reputation.

### Hosting
- **Public** GitHub repo + GitHub Pages (free). Code, `feeds.yaml` and `interests.md` are visible; keys live only in GitHub Secrets, with push protection on.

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
| **Habit replacement** (primary) | I reach for Feed instead of Instagram/Reddit on **≥5 of 7 days** | On-device visit stats + weekly self-check |
| Social-app time | **−50%** combined Instagram + Reddit daily time by week 4 | iOS Screen Time weekly report |
| Feels good to use | Loads in **< 1 second** on phone; I'd rather open it than Reddit | Lighthouse/perf check + weekly gut check |
| Finite session | Typical visit **≤ 10 minutes** and ends at "caught up" | Analytics session length (if available) + self-report |
| Content quality | Most top picks are "glad I saw it" | Spot-check ratings in weeks 1–2 |
| Freshness / reliability | During 6am–midnight ET, data normally **< 60 min old**, never silently stale | GitHub Actions run history + stale banner |
| Cost | **< $5/month** total | Anthropic console + hosting bills |
| Maintenance | **≤ 15 min/week** | Self-report |

## 8. Key assumptions and risks (to carry into the PRD)

1. **The experience is the whole bet.** If the page feels like a plain list of links, I'll go back to Instagram. *Mitigation:* treat look and feel (layout, images, speed, PWA install) as first-class requirements, and try it on my phone early and often.
2. **Quiet topics may vanish from Top picks.** "Best overall" ranking will favor high-volume topics. *Mitigation:* the "By topic" section below Top picks keeps every topic reachable, and the written profile can boost niche interests.
3. **Reddit blocks cloud IPs.** *Mitigation:* the official Reddit API (free personal OAuth app) or RSSHub, decided in Architecture.
4. **Public repo** exposes code and interests, not secrets. *Accepted*; push protection and secret scanning guard against leaked keys.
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
- *(Resolved in PRD v1.2: refresh ~every 30 min; no daily archive in MVP.)*
