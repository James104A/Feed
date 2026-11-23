# Feed: Epics and Stories

> BMAD phase: **Solutioning → Implementation planning** · Role: PO/SM · Status: Draft · Date: 2026-11-23
> Inputs: [`prd.md`](prd.md) v1.2 · [`architecture.md`](architecture.md)
> MACH mapping: each epic → `EPIC-NNN`, each story → `SLICE-NNN` (see the IDs in brackets). Slices live in `product/` and `specs/slices/`.

**Ordering rule:** every story is independently shippable and leaves the app usable. **Epic 1 alone gives a live, installable feed on your phone within a day.** Later epics make it smarter and more app-like.

Acceptance criteria use Given / When / Then. "Fixtures" means the saved sample feeds in `engine/tests/fixtures/`, so every criterion is testable without live network or secrets.

---

## Epic 1: A live feed on my phone (walking skeleton) [EPIC-001]

*Outcome: I can tap a home-screen icon and see a fresh, readable feed of recent items from my non-Reddit sources, with a clear bottom.*

### Story 1.1: Engine turns my sources into a feed file [SLICE-001]
As the reader, I want my sources pulled and turned into one recent, ordered list, so the page has something worth reading.
- **AC1:** Given `feeds.yaml` with RSS and Atom sources, when the engine runs in fixtures mode, then it writes `site/data/feed.json` that validates against `contracts/feed.schema.json`.
- **AC2:** Given items older than `window_hours` (36), when the feed is built, then they are excluded.
- **AC3:** Given more eligible items than `max_items` (60), when the feed is built, then only the newest 60 appear (freshness order until AI ranking lands).
- **AC4:** Given one source returns an error or invalid XML, when the engine runs, then the other sources still appear and the failing one is listed in `status.sources_failing`.
- **AC5:** Given an item's excerpt contains HTML or script, when it is normalized, then the excerpt is plain text of at most 600 characters.

### Story 1.2: A mobile feed page I'd enjoy opening [SLICE-002]
As the reader, I want a clean, phone-first page of cards built on shadcn/ui, so reading feels good.
- **AC1:** Given a `feed.json`, when I open the page on a 390px-wide screen, then I see cards with title, source, topic badge, relative age ("42m") and summary/excerpt, with no horizontal scrolling.
- **AC2:** Given I tap a card, then the original URL opens in a new tab.
- **AC3:** Given a paywalled item, then it shows a "Paywall" badge and only the teaser.
- **AC4:** Given I reach the last card, then I see "That's everything worth your time right now" with the next refresh time. Nothing more loads.
- **AC5:** Given the page loads, then a status line shows when the data was updated, the item and source counts, and how many sources are failing.
- **AC6:** JS + CSS ship under 150KB gzip. Text is never rendered as HTML.

### Story 1.3: Add Feed to my home screen like an app [SLICE-003]
As the reader, I want to install Feed on my iPhone home screen, so it opens full screen like Instagram does.
- **AC1:** Given the site, then it serves a valid web manifest (`display: standalone`, name "Feed", icons 192/512, theme color) and iOS `apple-touch-icon` / `apple-mobile-web-app-capable` tags.
- **AC2:** Given I've visited once, when I open Feed offline, then the last feed shows with a "Showing saved copy" note.
- **AC3:** Given a new `feed.json` is published, when I next open the app, then I see the new data without a manual reload.

### Story 1.4: It refreshes itself and publishes to the web [SLICE-004]
As the reader, I want the feed rebuilt about every 30 minutes and published for free, so it's always fresh without me doing anything.
- **AC1:** Given the `refresh` workflow, then it is scheduled about every 30 minutes, runs only between 6am and midnight America/New_York (handling daylight saving), and can be started by hand.
- **AC2:** When it runs, then it builds the engine output and the web app and deploys them to GitHub Pages.
- **AC3:** Engine state is committed to the `data` branch, never to the default branch (except the keepalive below).
- **AC4:** Given the default branch has had no commits for 45+ days, when refresh runs, then it commits `.github/heartbeat`.
- **AC5:** A `ci` workflow runs engine and web tests on every push and pull request with no secrets.
- **AC6:** Runs never overlap (concurrency group).

---

## Epic 2: The best stuff rises to the top [EPIC-002]

*Outcome: what I see first is what I'd actually want, without duplicates or junk.*

### Story 2.1: No duplicates, no junk [SLICE-005]
- **AC1:** Given the same URL from two sources (tracking params, `www` or a trailing slash differing), then one item remains, with `also_covered_by` naming the other source.
- **AC2:** Given two items whose normalized titles overlap ≥ 60% within 24h, then they merge into one, keeping the higher-engagement or earlier source.
- **AC3:** Given a source `min_score`, then items below it are dropped.
- **AC4:** Given an image-only or removed post, then it is dropped.
- **AC5:** The card shows "+N sources" when `also_covered_by` is non-empty.

### Story 2.2: Claude reads each new item once and tells me why it matters [SLICE-006]
- **AC1:** Given new items and `interests.md`, when the engine runs with an API key, then each new item gets a quality score (0–100) and a "why read this" line (≤140 chars) via structured output, in batches.
- **AC2:** Given an item already scored in state, then it is never sent to Claude again.
- **AC3:** Given no API key, an API error, a refusal or the daily cap, then the run still publishes in "AI off" mode, with the summary taken from the excerpt and the status line saying so.
- **AC4:** Given a paywalled item, then the prompt contains only its feed teaser.
- **AC5:** Every run records tokens and estimated cost in state and the Actions job summary. Per-run and per-day caps from `feeds.yaml` are enforced.
- **AC6:** Tests use a fake client. No real API calls in CI.

### Story 2.3: The feed reshuffles by what's good and fresh [SLICE-007]
- **AC1:** Given scored items, then order = quality × freshness × (1 + engagement + coverage boosts) as specified in architecture §4.
- **AC2:** Items below `quality_floor` are excluded (in AI-off mode, the floor isn't applied).
- **AC3:** Given the same inputs and the same "now", then ranking is deterministic.
- **AC4:** Given an item that ages 8 hours, then it drops below an equally good brand-new item.

---

## Epic 3: It feels like an app, not a web page [EPIC-003]

*Outcome: every open shows something new, I never lose my place, and I can narrow to one interest.*

### Story 3.1: New stuff first, seen stuff sinks [SLICE-008]
- **AC1:** Given a card has been ≥50% visible for ≥1s or was opened, then it's marked seen in local storage.
- **AC2:** When I next open Feed, then unseen items appear first (in rank order), followed by a "Seen · N" divider and the dimmed seen items.
- **AC3:** Items that appeared since my last visit carry a "New" marker.
- **AC4:** Seen records older than 72h are pruned.

### Story 3.2: I never lose my place [SLICE-009]
- **AC1:** Given I scroll, expand an item and pick a topic, then open an article and come back (even after iOS reloads the page), then the same topic, expanded items and scroll position (anchored to the item I was on) are restored.
- **AC2:** Given that anchor item no longer exists, then the page opens at the top without errors.

### Story 3.3: Narrow to one topic with chips [SLICE-010]
- **AC1:** Given topics in `feeds.yaml`, then a horizontally scrollable chip row shows "All" plus each topic that has items, with counts.
- **AC2:** When I tap a chip, then only that topic's items show (with the seen divider and end-of-feed still correct). Tapping "All" restores everything.
- **AC3:** The chosen chip persists across visits.

### Story 3.4: I'm told when something's broken [SLICE-011]
- **AC1:** Given `generated_at` is more than 3 hours old between 6am and midnight ET, then a banner says "Feed hasn't updated since <time>".
- **AC2:** Given failing sources, then the status line count is tappable and lists the failing sources with their last error.

---

## Epic 4: Reddit, safely [EPIC-004]

*Outcome: my subreddits are in the feed, and tapping them never drops me into the Reddit app.*

### Story 4.1: My subreddits' best posts are in the feed [SLICE-012]
- **AC1:** Given `kind: reddit` sources and Reddit credentials, then the engine fetches top-of-day posts via the official API (app-only OAuth), with score, comments, text/link kind, link URL, body and preview image.
- **AC2:** Given no credentials, then it tries the subreddit's RSS. If that is refused, the source is marked failing and the run continues.
- **AC3:** Tests use fixtures for both API JSON and RSS. No live calls.

### Story 4.2: Reddit links never open the Reddit app [SLICE-013]
- **AC1:** Given a Reddit link post, then the card opens the linked article URL, not reddit.com.
- **AC2:** Given a Reddit text post, then tapping expands its body in-page, and a secondary "View thread" link points to `old.reddit.com` with `rel="noopener noreferrer"`.
- **AC3:** Given any URL that isn't http(s), then it is not rendered as a link.

### Story 4.3: Config typos can't break my feed [SLICE-014]
- **AC1:** Given a push that changes `feeds.yaml` or `interests.md`, then CI validates them and fails with a plain-English message naming the line/field.
- **AC2:** Given an invalid config at refresh time, then the engine uses the last good config from state and the status line says "Using last good config".
- **AC3:** A `validate-feeds` workflow (weekly + manual) checks every URL live from GitHub's network and writes a report to the job summary.

---

## Epic 5: Polish [EPIC-005]

### Story 5.1: Cards with pictures [SLICE-015]
- **AC1:** Given a feed or Reddit preview image, then the card shows it as a lazy-loaded thumbnail in a fixed-ratio box.
- **AC2:** Given no image, then the engine fetches the article's `og:image` once (only for eligible items, capped per run) and caches it in state. Otherwise the card shows a topic placeholder.
- **AC3:** Images never shift the layout while loading.

### Story 5.2: Dark mode and my visit stats [SLICE-016]
- **AC1:** Given the system is in dark mode, then Feed uses the dark theme with sufficient contrast.
- **AC2:** The footer quietly shows visits today, this week and average visit length, from on-device data only.

---

## Later (Phase 2): reserved, not scheduled
Saved list (first), per-source filters/mutes, 👍/👎 feedback, cross-device sync, season- and game-day-aware ranking, short history view.
