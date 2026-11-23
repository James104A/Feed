# Feed: Product Brief

> BMAD phase: **Analysis** · Role: Analyst · Status: Draft for approval · Date: 2026-11-23

## 1. One-liner

Feed is a short, finite morning digest of the ~10 best things from sources I already trust. Its job is to replace my habit of opening Instagram and Reddit with something that ends.

## 2. Problem

- **Endless scroll.** Social apps have no natural stopping point. Algorithmic feeds are tuned for time spent, not value, so "a quick check" turns into 30+ minutes.
- **Signal is scattered.** The things I actually want (Steelers and NFL news, dynasty fantasy analysis, AI tooling, fintech and markets writing, DC local news, a few favorite writers) are spread across Reddit, Substack, paywalled publications and blogs. Getting the good parts means visiting many places.
- **Duplicates and junk.** One story (a trade, a model release) shows up in 5 sources. Reddit top-of-day mixes good posts with memes and low-effort threads.
- **RSS readers don't fix it.** They solve aggregation but not prioritization. An unread count of 400 is just another kind of scroll.

## 3. Target user

**Me (single user).** A Product Director who:
- Reads mostly on an **iPhone/iPad** and manages everything from an **iPad** (no laptop in the loop).
- Has deep interests in a few areas: the Steelers/NFL, dynasty fantasy football, AI/Claude, fintech and markets, DC, and Wheel of Time.
- Subscribes to The Athletic and The Economist and is happy to click through to read paywalled pieces there.
- Is comfortable editing a YAML or markdown file in the GitHub app, but doesn't want to run or babysit servers.

Not a target: other people, teams, or a general audience. Nothing is built for multi-user or sharing.

## 4. Proposed solution (MVP shape)

Once a day, around **7:00am ET**, a scheduled job:
1. **Pulls** every feed listed in `feeds.yaml` (grouped by topic).
2. **Cleans**: drops duplicates (same story from several sources), stale items, and junk.
3. **Ranks** with Claude (Anthropic API), using two inputs together:
   - **Written profile** (`interests.md`): my plain-English statement of what I care about and what to skip. Editable anytime from the iPad.
   - **Inferred quality signals**: engagement (Reddit score/comments, HN points), how many sources cover the same story, recency, and source reputation. Claude weighs these alongside the profile so it can surface strong items I didn't think to describe.
4. **Writes** a one-line summary for each of the top **~10** items. Paywalled sources (The Athletic, The Economist) get headline + teaser only, with a link out and no summary of full text.
5. **Groups** the selected items by topic.
6. **Delivers** the same digest two ways:
   - an **email** with the full digest inline, and
   - a **mobile-friendly web page** on GitHub Pages (public repo), with a short archive of past days, that I can pin to my home screen.

## 5. Goals

| # | Goal |
|---|------|
| G1 | Give me a morning read that **ends** (~10 items, about 5 minutes) and feels finished. |
| G2 | Surface the **best** items across all my sources, not just the newest. |
| G3 | Reach me where I already am every morning: inbox + home-screen page. |
| G4 | Be **cheap** (< $5/month all-in) and **low-maintenance**: no servers, and fixable from an iPad. |
| G5 | Let me **tune** what I see by editing plain files (`feeds.yaml`, `interests.md`), with no code changes. |

## 6. Non-goals (MVP)

- Not a full RSS reader: no read/unread state, no saved list, no per-source filters (planned for the "Reader" phase).
- No images or card layout (Reader phase).
- No 👍/👎 feedback loop yet. Taste comes from the written profile plus inferred signals. Explicit feedback is a later item.
- No multi-user, sign-in or sharing features.
- No reproducing paywalled content. Headlines and publisher-provided teasers only.
- No native iOS app and no push notifications beyond the email.
- No real-time updates. One digest per day (a second "evening" edition is a later idea, not MVP).

## 7. Success metrics

Measured over the first 4 weeks after the MVP ships.

| Metric | Target | How measured |
|--------|--------|--------------|
| **Habit replacement** (primary) | I open Feed instead of Instagram/Reddit on **≥5 of 7 mornings** | Weekly self-check, backed by iOS Screen Time: Instagram + Reddit morning minutes trend down vs. the week before launch |
| Social-app time | **−50%** combined Instagram + Reddit daily time by week 4 | iOS Screen Time weekly report |
| Digest quality | **≥7 of 10** items rated "glad I saw it" | Quick self-rating 2×/week for the first 2 weeks, then spot checks |
| Finite read | Median read of **≤7 minutes** | Self-report (feel), sanity-checked by digest length |
| Reliability | Digest delivered by **7:15am ET** on **≥95%** of days | GitHub Actions run history + email arrival |
| Cost | **< $5/month** total | Anthropic console usage + GitHub billing ($0 expected for a public repo) |
| Maintenance | **≤15 min/week** spent fixing or tuning | Self-report |

## 8. Key assumptions and risks (to carry into the PRD)

1. **No topic quotas + 10 slots → quiet topics may vanish.** With "best overall," high-volume topics (NFL, AI) may crowd out Wheel of Time, DC or fintech for days. *Mitigation:* the written profile can say "include X when something notable happens," and we'll check topic coverage in week 1. Revisit quotas if it's a problem.
2. **Reddit blocks cloud IPs.** GitHub Actions requests to reddit.com RSS are often refused. *Mitigation:* fall back to Reddit's official API (free OAuth app for personal use) or RSSHub, decided in Architecture.
3. **Public repo = public interests.** `feeds.yaml`, `interests.md` and the digest archive will be visible to anyone who looks. No secrets are exposed, since keys live in GitHub Secrets. *Accepted* for simplicity. The page URL just isn't advertised.
4. **Paywalled sources.** We only use publisher RSS headlines and teasers and always link out. Some feeds (e.g. a Steelers-specific Athletic feed, Economist sections) may not exist or may move, and URL checks happen in Architecture.
5. **Email deliverability.** A daily automated email can land in spam. *Mitigation:* send from my own Gmail via an app password (or a free transactional provider), decided in Architecture.
6. **LLM cost and behavior.** ~10 summaries/day from a few hundred candidates should cost cents per day with a small, fast Claude model and pre-filtering. Costs are capped by limiting candidates sent to the model.

## 9. Later phases (context, not commitments)

- **Reader**: card layout with images, read/unread, saved list, per-source filters and keywords.
- **Feedback**: 👍/👎 links that feed back into ranking.
- **Editions**: optional evening or game-day digest.

## 10. Open questions for the PM phase

- Should the digest include a short "also notable" line (e.g. 3 extra headlines, no summaries) to soften the strict 10-item cut, or does that undermine "finite"?
- Weekend behavior: same digest, or a lighter/longer weekend edition?
- How long should the web archive go back (7 days? 30?).
