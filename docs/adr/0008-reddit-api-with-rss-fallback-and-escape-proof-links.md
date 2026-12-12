---
status: accepted
date: 2026-11-23
decision-makers: Feed owner (pending acceptance)
applies-to:
  - topic:integration
  - path:engine/src/feed_engine/sources/reddit*
  - path:web/src/**/links*
---

# Fetch Reddit through its official API with an RSS fallback, and never link into the Reddit app

## Context and Problem Statement

Reddit often blocks requests from cloud IPs like GitHub Actions. Tapping a reddit.com link on iOS opens the Reddit app, the very scroll Feed replaces (PRD FR-9, elicitation E1).

## Considered Options

- Official API with app-only OAuth (free personal app) + RSS fallback
- RSS only
- RSSHub or another proxy

## Decision Outcome

With `REDDIT_CLIENT_ID`/`REDDIT_CLIENT_SECRET`, use app-only OAuth (`client_credentials`) and `GET https://oauth.reddit.com/r/<sub>/top?t=day`. Without them, try `https://www.reddit.com/r/<sub>/top/.rss?t=day`; if refused, mark the source failing and continue. Link posts link to their external URL. Text posts carry their body (plain text, capped) for in-page expansion, plus a secondary thread link on `old.reddit.com`. Any other reddit.com URL is rewritten to `old.reddit.com`.

### Consequences

- Open point: confirm on device that `old.reddit.com` doesn't trigger the Reddit app; if it does, drop the thread link.
- The owner creates a free Reddit "script" app and adds two secrets (instructions in the handoff).

See also: [architecture](../architecture.md).
