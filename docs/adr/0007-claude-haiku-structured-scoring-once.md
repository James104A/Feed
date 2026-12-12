---
status: accepted
date: 2026-11-23
decision-makers: Feed owner (pending acceptance)
applies-to:
  - topic:ai
  - path:engine/src/feed_engine/score*
---

# Score and summarize each new item once with Claude Haiku 5.5 using structured outputs, within hard cost caps

## Context and Problem Statement

Ranking needs a quality/interest score and a one-line "why read this" per item, guided by `interests.md`. The budget is under $5/month total. About 300 new items a day are expected; the feed refreshes every 30 minutes.

## Considered Options

- Claude Opus 5.5 (the Anthropic default; about $20/month at this volume)
- Claude Haiku 5.5 (about $0.50–$1/month)
- No AI: signals only

## Decision Outcome

Use **`claude-haiku-5-5`** by default (configurable as `ai.model` in `feeds.yaml`); the owner's explicit < $5/month constraint rules out Opus at this volume. Call `client.messages.parse()` with a Pydantic output model (structured output), **no tools**, `effort: low`, in batches of about 25 items; the system prompt (rubric + `interests.md`) carries `cache_control`. Each item is scored **once**: scores, `why` lines and the model name are stored in state and reused by every later refresh, so refresh frequency doesn't multiply cost. Caps: `ai.max_items_per_run` (150) and `ai.max_items_per_day` (600). Tokens and an estimated cost are logged per run. Paywalled items are scored from the publisher teaser only. Refusals, API errors, a missing key or a hit cap switch that batch or run to signals-only ("AI off") instead of failing.

### Consequences

- Owner to confirm the Haiku-over-Opus choice; switching is a one-line config change.
- Prompt injection risk is limited to a bad ranking: no tools, validated output, text-only rendering.

See also: [architecture](../architecture.md).
