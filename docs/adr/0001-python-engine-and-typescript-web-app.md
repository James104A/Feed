---
status: accepted
date: 2026-11-23
decision-makers: Feed owner (pending acceptance)
applies-to:
  - topic:language
  - path:engine/**
  - path:web/**
---

# Use Python 3.12 for the engine and strict TypeScript for the web app

## Context and Problem Statement

Feed has two parts: a scheduled content engine (fetch, parse, score, rank) and a phone-first web page. The owner prefers Python. The page must run in a browser.

## Considered Options

- Python 3.12 for the engine, TypeScript (strict) for the web app
- TypeScript for both (Node engine)
- Python for both (server-rendered HTML)

## Decision Outcome

Python 3.12 for `engine/` (best-in-class feed parsing with feedparser, first-party Anthropic SDK, the owner's preference). TypeScript with `strict`, `noUncheckedIndexedAccess` for `web/`, because a browser app needs JavaScript and types catch contract drift against `feed.json`.

### Consequences

- Two toolchains (uv + npm), unified behind `make setup|build|test|lint`.
- The two halves share only the JSON contract (ADR-0010), so neither imports the other.

See also: [architecture](../architecture.md).
