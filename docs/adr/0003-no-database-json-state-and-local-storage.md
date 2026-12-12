---
status: accepted
date: 2026-11-23
decision-makers: Feed owner (pending acceptance)
applies-to:
  - topic:storage
  - path:engine/src/feed_engine/state*
  - path:web/src/**/storage*
---

# Keep engine state as JSON on a data branch and personal state in browser storage; no database

## Context and Problem Statement

The engine must remember which items it already scored (so Claude scores each item once), source fetch metadata, the daily budget and the last good config. Personal state (seen, opened, scroll position, chosen topic, visits) is per device. The budget is $0 infrastructure.

## Considered Options

- JSON file on a dedicated `data` branch, committed by the refresh workflow
- JSON committed on the default branch
- A hosted database (SQLite file in a release, Supabase, KV store)
- GitHub Actions cache

## Decision Outcome

Engine state lives in `state/items.json` on an orphan **`data` branch**, read at the start of every refresh and committed at the end, pruned to 72 hours. That keeps the default branch's history clean (NFR-11). Personal state lives in **`localStorage`** under one versioned key (`feed:v1`), pruned to 72 hours, never sent anywhere. Nothing syncs across devices in the MVP (PRD R12).

### Consequences

- Zero cost and fully inspectable in GitHub.
- Losing the data branch only costs re-scoring one day of items.
- The default branch gets a keepalive commit at most every 45 days so GitHub doesn't disable the schedule (FR-28).

See also: [architecture](../architecture.md).
