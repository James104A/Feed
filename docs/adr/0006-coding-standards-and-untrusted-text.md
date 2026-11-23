---
status: proposed
date: 2026-11-23
decision-makers: Feed owner (pending acceptance)
applies-to:
  - topic:coding-standards
---

# Lint and format with ruff and ESLint/Prettier, type-check strictly, and treat all feed and model text as untrusted

## Context and Problem Statement

Feed renders third-party text (feeds, Reddit) and model output on a public page. Code is written by agents and must stay consistent.

## Considered Options

- ruff (lint + format) + mypy strict; ESLint + typescript-eslint + Prettier; explicit untrusted-text rules
- Looser, convention-only standards

## Decision Outcome

Python: **ruff** (rules E,F,W,I,B,UP,S,SIM,RUF; line length 110) for lint and format, **mypy --strict**. TypeScript: **ESLint** (typescript-eslint recommended, react-hooks) and **Prettier** (no semicolons, width 110). **Untrusted text rules:** the engine converts every excerpt and body to plain text and caps lengths; the web app renders text only (ESLint forbids `dangerouslySetInnerHTML`); every URL rendered as a link passes an http(s)-only sanitizer; nothing from a feed or the model is ever treated as an instruction. Small pure functions; side effects (network, clock, filesystem, storage) are injected.

### Consequences

- `make lint` must pass before merge.
- Security reviewers check the untrusted-text rules on every change.

See also: [architecture](../architecture.md).
