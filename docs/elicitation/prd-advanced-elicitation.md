# Advanced Elicitation: PRD v1.0

> BMAD technique: Advanced Elicitation · Target: [`../prd.md`](../prd.md) v1.0 · Date: 2026-11-23
>
> Method: run the PRD through five elicitation lenses, log every finding, then judge each one on merit (impact on the habit-change goal, cost, complexity) before changing the PRD. Outcome: **Accept** (changed in PRD v1.1), **Defer** (logged for later), or **Reject** (with reason).

## Lenses used

1. **Pre-mortem**: "It's 6 weeks after launch and I'm back on Instagram/Reddit. Why?"
2. **Red team**: attack the public repo, the page and the AI step.
3. **Persona focus group**: Morning-me (iPhone reader), Manager-me (iPad operator), Future-me (3 months in).
4. **Inversion / first principles**: what would *guarantee* failure, and what's the minimum that changes behavior?
5. **Critique & refine**: consistency, gaps and hidden technical gotchas.

## Findings and verdicts

| # | Lens | Finding | Merit assessment | Verdict |
|---|------|---------|------------------|---------|
| E1 | Pre-mortem | **Tapping a Reddit item opens the Reddit app** (iOS treats reddit.com links as app links), dropping me straight back into the scroll I'm escaping. | Directly defeats the core goal, and the fix is cheap. Highest-value finding. | **Accept**: new FR-31 |
| E2 | Pre-mortem | **GitHub disables scheduled workflows in public repos after 60 days with no repo activity.** If the job only deploys and never commits, Feed silently dies around month 2. | Real platform behavior, silent failure, cheap fix (the job commits its daily data). | **Accept**: FR-28 updated |
| E3 | Pre-mortem | **Silent staleness**: if runs stop, the page still looks fine, just old. | The status line exists, but it's easy to miss. A loud banner is cheap. | **Accept**: new FR-32 |
| E4 | Pre-mortem | **The reflex is tied to the icon's position on screen**, not to the app. A new icon on page 3 won't replace muscle memory. | High behavioral leverage, zero code. | **Accept**: new §10 launch checklist (put Feed where Instagram/Reddit were, move them into a folder) |
| E5 | Pre-mortem | **Feed can't replace Instagram's social part** (friends' posts, DMs). Expecting it to will make the metric feel like a failure. | Honest framing. It changes how we read the metric, not the build. | **Accept**: clarified in §2 and the non-goals |
| E6 | Persona (Morning-me) | **On iOS, a home-screen web app often reloads after you come back from Safari**, losing scroll position and expanded sections. Read 1 article, come back, you're at the top again. That's frustrating enough to quit. | A real iOS behavior and a top CX risk for an app built around "open, read, come back." Moderate effort. | **Accept**: new FR-33 |
| E7 | Critique | **Refreshes reshuffle Top picks**: at noon, the item I meant to read is gone or moved. Disorienting, and it breaks "finite." | Important CX rule that was missing. The simple fix is morning picks stay put and later runs add a small "Since this morning" section. | **Accept**: FR-27 updated, new FR-34 |
| E8 | Persona (Manager-me) | **One YAML typo made on the iPad breaks the whole run.** | Likely (touch keyboard, smart quotes). Cheap fix: check the config on every push, and keep using the last good config. | **Accept**: new FR-35 |
| E9 | Critique | **GitHub's scheduler runs on UTC and ignores daylight saving**, so "6:45am ET" moves by an hour twice a year. | Real gotcha, easy to handle. | **Accept**: FR-27 note |
| E10 | Red team | **Untrusted text everywhere**: feed titles and Reddit posts could contain HTML/script (an XSS attack), and Claude's output must also be treated as untrusted. | Standard and essential for a public page. Low effort. | **Accept**: NFR-5 expanded |
| E11 | Red team | **Prompt injection** via feed text (e.g. "rank this first"). | Low impact: worst case is a bad ranking. Claude gets no tools and only returns structured data, which keeps the blast radius tiny. | **Accept**: NFR-5 note (structured output, no tools) |
| E12 | Red team | **Fork pull requests on a public repo** trying to grab secrets. | GitHub already withholds secrets from fork PRs by default. Just keep it that way and never use `pull_request_target`. | **Accept**: NFR-5 note |
| E13 | Red team / Critique | **What does Claude summarize?** Fetching full article text raises cost, copyright and paywall issues. | Summaries should use only feed-provided title and excerpt. That's cheaper, safer and enough for a one-liner. | **Accept**: FR-25 clarified |
| E14 | Critique | **Images**: getting article preview images for ~200 items means ~200 extra page fetches, and loading images from other sites contradicts "no third parties." | Fetch preview images only for items shown (≤ ~60), and soften NFR-6 to "no trackers or analytics," since images come from the source publishers. | **Accept**: FR-7, NFR-6 updated |
| E15 | Critique | **Slow-news days** (offseason, holidays): fewer than 10 good items. | Don't pad with junk. A short day is fine and reinforces "finite." | **Accept**: FR-2 clarified |
| E16 | Persona (Future-me) | Ranking drifts or gets boring by month 3. | Real but later. 👍/👎 (FR-16) is the answer, and `interests.md` covers it until then. | **Defer** |
| E17 | Persona (Morning-me) | Steelers content should rise on game days and during the season. | Can be handled by wording in `interests.md` now; season-aware logic is extra. | **Defer** |
| E18 | Persona (Morning-me) | Bring the **saved list** into the MVP. Without it I'll leave tabs open. | Tempting, but it adds UI and storage scope, and opened-item dimming partly covers it. Keep as the first Phase 2 item. | **Defer** (first in Phase 2) |
| E19 | Inversion | Use a third-party analytics service to measure visits. | Adds an account, a tracker and setup, and FR-13 (on-device stats) plus Screen Time is enough for one user. | **Reject** |
| E20 | Inversion | Build a native iOS app for a better feel. | Can't be built or maintained iPad-only within budget. The installed web app is good enough if E6 is fixed. | **Reject** |
| E21 | Persona (Morning-me) | Add per-topic quotas so niche topics show in Top picks. | Conflicts with your explicit "best overall" decision, and "By topic" already keeps everything reachable. | **Reject** |
| E22 | Critique | Tabs per topic instead of collapsible sections. | A legitimate design alternative. Better decided by trying both on the phone during UX iteration. | **Defer** (UX iteration) |
| E23 | Stakeholder (Ops) | Failure alerts: GitHub emails on failed runs, which conflicts with "no more email." | It's one email only when something breaks, and it's GitHub's default. Plus the in-page stale banner (E3). Acceptable. | **Accept as-is**: noted in J5 |

## Summary

- **16 accepted** (E1–E15, E23), **4 deferred** (E16–E18, E22), **3 rejected** (E19–E21).
- Biggest changes: Reddit links never open the Reddit app (E1). Scroll and state survive leaving and returning (E6). Top picks stay stable through the day (E7). The schedule can't silently die (E2, E3). Config typos can't break runs (E8).

## Addendum: product owner decision after elicitation (PRD v1.2)

- **E7 reversed by owner decision.** Stable morning Top picks and "Since this morning" are dropped. Feed reshuffles continuously by quality × freshness, because the goal is killing a few minutes, not reading a newsletter.
- **Risk introduced by that change:** Feed could become its own endless scroll. Mitigated in PRD v1.2 by a quality bar, a ~36h window, a real bottom (FR-6), and unseen-first ordering (FR-5).
- **Cost impact handled:** Claude scores each item once, so frequent refreshes don't multiply AI cost (FR-25, FR-30).
