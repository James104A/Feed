---
status: proposed
date: 2026-11-23
decision-makers: Feed owner (pending acceptance)
applies-to:
  - topic:contracts
  - path:contracts/**
---

# Make feed.json, described by contracts/feed.schema.json, the only interface between engine and web app

## Context and Problem Statement

The engine and web app are built and tested separately and deploy together. A single, validated contract lets either side change safely.

## Considered Options

- JSON Schema file validated in engine tests and typed in the web app
- Ad-hoc JSON

## Decision Outcome

`contracts/feed.schema.json` (JSON Schema 2020-12) describes `feed.json`. The engine validates its output against it in tests (and before publishing). The web app's TypeScript types mirror it, and its fixtures validate against it. Changes are **additive only**: new optional fields; never remove, rename or narrow (MACH contract rule).

### Consequences

- A breaking change needs a version bump (`version: 2`) and a superseding ADR.

See also: [architecture](../architecture.md).
