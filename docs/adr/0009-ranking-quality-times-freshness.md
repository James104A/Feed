---
status: accepted
date: 2026-11-23
decision-makers: Feed owner (pending acceptance)
applies-to:
  - topic:ranking
  - path:engine/src/feed_engine/rank*
  - path:web/src/**/order*
---

# Rank by quality x freshness with engagement and coverage boosts, and put unseen items first on the device

## Context and Problem Statement

The feed must reshuffle continuously by what is good and new (PRD v1.2), have a bottom, and lead each visit with something new.

## Considered Options

- quality x freshness decay x (1 + boosts), cut at max_items
- Pure recency
- Pure Claude ordering per run

## Decision Outcome

`hot = (score/100) x 1/(1 + age_h/8)^1.4 x (1 + min(0.5, 0.1·log10(1+engagement_norm)) + min(0.3, 0.1·coverage))`. Items need age ≤ `window_hours` (36) and score ≥ `quality_floor` (35; not applied in AI-off mode, where the score is 50 plus a small source prior). The list is cut at `max_items` (60). Deterministic for the same inputs and `now`. The web app then splits the ranked list into unseen (rank order) and seen (below a divider) using local storage.

### Consequences

- Tunable in `feeds.yaml` without code changes.
- Per-device ordering stays in the browser; the engine output is the same for every reader.

See also: [architecture](../architecture.md).
