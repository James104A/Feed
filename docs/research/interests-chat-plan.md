# Interests editor with an AI chat agent: build plan

_Drafted 2026-12-12 by Claude from two research notes: [elicitation and architecture](interests-chat-elicitation.md) and [CX / human-AI interaction](interests-chat-cx-hai.md). Nothing here is built or accepted yet._

## The idea in one paragraph

An **Interests** screen in Feed shows your topics (each at Less / Normal / More), your sources, and your more-of-this / less-of-this notes. A chat panel slides up from the bottom. You say "less Wheel of Time, more Steelers draft talk". The agent restates what it understood in the screen's own terms, and shows a card of proposed changes (before → after, one tick box per line). The screen previews the result in the current feed. Nothing is saved until you tap **Apply**. Apply saves to `feeds.yaml` / `interests.md` in your repo through a guarded pull request that the app merges itself, which starts a refresh. Undo is one tap.

## How it works without a server

- **Two keys live only on your iPhone/iPad**, pasted once on a setup screen, never in the repo or the site:
  - an Anthropic key in its own workspace with a small monthly limit;
  - a GitHub token for this one repo that can only open and merge pull requests.
- **The agent never edits files.** It can only propose from a fixed menu of changes (set a topic's weight, mute or unmute a source, later add a note or a source). The app checks every proposal against limits.
- **A GitHub check guards every save.** It rejects any change that touches anything other than the two settings files, or that fails the settings check. A leaked token can therefore only change two files that are already public.
- **Feed content is never fed to the agent** in the first slices. Later, when it is, it is quoted as untrusted data and cannot give instructions.

## CX rules every slice follows (from the research)

1. The screen is the source of truth; chat only proposes.
2. Every proposal is a card: before → after, a reason, per-line tick boxes, Apply / Edit / Discard.
3. A preview on the screen before saving, and an honest note on timing ("shows from the next refresh, about 3 minutes").
4. "Less" lowers a step and never bans; hiding takes an explicit ask.
5. When the request is ambiguous, ask with tappable choices instead of guessing.
6. An Undo toast after Apply; a change history comes in S4.
7. iPhone: a bottom sheet, the text box stays above the keyboard, 16px text, 44pt tap targets, replies of about two sentences, suggestion chips.
8. Show the approximate cost per chat and cap turns per day.
9. Warn that saved interests are public; chat transcripts stay on the device only.

## Slices (each one MACH ticket, built and reviewed in order)

| # | Slice | What you get |
|---|---|---|
| **S1** | See my interests; change a topic's weight or mute a source by chat | The whole loop end to end: screen, key setup, chat, proposal card, preview, guarded save, a refresh on save, weights applied in ranking |
| S2 | More/less-of-this notes by chat and by hand | Edit the plain-English notes from the screen or the chat |
| S3 | Changes reach items already in the feed | Re-score the current items after an interests change (about 1¢ per change, capped per day) |
| S4 | Remove sources; history and undo | A list of past changes, each one-tap revertible |
| S5 | Add a source by chat | Live feed check before saving; paid subscriber links refused (the repo is public) |
| S6 | "Find the feed for me" | The agent looks up a site's feed address |
| S7 | "Less like this" from a card | Opens the chat with that article as quoted data |

## Before S1 can be groomed

1. **Decisions only James can make** (recommended answer in bold; the full list of 15 is in the elicitation note, section 4):
   - Allow the site to hold your keys on your own devices and call Anthropic and GitHub from the browser? **Yes, with spend-limited, repo-scoped keys.** This changes PRD NFR-5.
   - Chat model: **Decided 2026-12-12 by James: Sonnet 5.5** (about 2¢ per turn, roughly $2/month at light use), switchable in one setting. Haiku 5.5 is the cheap fallback.
   - Hosting and keys: **proposed in ADR-0013**. Feed moves to Vercel, the keys live in Vercel server functions behind a passcode, and the shared-origin question goes away.
   - Do you have, or plan, any other GitHub Pages site? Pages sites on one account share browser storage, so the keys would be exposed to them. **If yes, give Feed its own subdomain (about $12/year); if no, record a "no other Pages sites" rule.**
   - Should the app merge its own guarded PR? **Yes.** You already approved the change in Feed.
2. **ADR changes, by pull request, accepted by James:** amend PRD NFR-5 and ADRs 0003, 0005, 0006, 0007 and 0009, and add one new ADR, "Device-held keys and in-site chat". Claude can draft them; only James accepts them.
3. **Four one-hour spikes** (no product code), described in section 5 of the elicitation note:
   - browser calls from the installed iPhone app;
   - a required check that cannot be bypassed;
   - editing `feeds.yaml` without losing its comments;
   - the size of the chat code.
4. Then S1 goes through MACH: Product Studio slice, then groom, build, verify, review and merge.
