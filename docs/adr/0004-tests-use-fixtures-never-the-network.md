---
status: accepted
date: 2026-11-23
decision-makers: Feed owner (pending acceptance)
applies-to:
  - topic:testing
  - path:engine/tests/**
  - path:web/src/**
  - path:web/e2e/**
---

# Test with pytest, Vitest + Testing Library and a Playwright phone smoke test, always against fixtures

## Context and Problem Statement

Feed hosts are unreachable from the development environment, and tests must never spend API money or need secrets. CI must be deterministic.

## Considered Options

- pytest + saved fixtures; Vitest + Testing Library; Playwright smoke at an iPhone viewport
- Live-network integration tests
- Recorded HTTP cassettes (vcrpy)

## Decision Outcome

Engine: **pytest**, with sample feeds saved under `engine/tests/fixtures/` and network access injected (an HTTP client parameter or fake). The Anthropic client is always a fake in tests. Time is injected (`now`) so ranking and windows are deterministic. Web: **Vitest + Testing Library** (jsdom) for components and logic, **Playwright** (iPhone 13 profile, Chromium) smoke tests against the built site with fixture `feed.json`. The live check of real feed URLs is a separate, manual or weekly workflow, not a test.

### Consequences

- `make test` runs everything offline in seconds.
- Every requirement, rule and scenario traces to a test (MACH rule 3).

See also: [architecture](../architecture.md).
