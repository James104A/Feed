---
status: accepted
decision-makers: James (Feed owner)
date: 2026-11-24
applies-to:
  - path:web/src/test/**
  - topic:contracts
---

# Validate web test fixtures against the feed.json schema with Ajv

## Context and Problem Statement

ADR-0010 requires the web app's test fixtures to validate against `contracts/feed.schema.json` (JSON Schema 2020-12), so that the web app is never tested against a `feed.json` the engine could not publish. The web app has no JSON Schema validator: the only one in `web/node_modules` is Ajv 6, pulled in by ESLint, which supports draft-07 and cannot load a 2020-12 schema. SLICE-002 is the first slice whose web tests build feed fixtures, so the choice is needed now.

## Considered Options

- Ajv 8 (`ajv`, its `Ajv2020` class) as a pinned dev dependency, used only by tests
- A hand-written structural check of the fixtures in TypeScript
- Rely on the TypeScript types that mirror the schema, with no runtime validation

## Decision Outcome

Use **Ajv 8** (`ajv@8.17.1`, MIT), pinned, as a **devDependency** of `web/`, loaded only from test code (`web/src/test/**` and the tests that import it) through `ajv/dist/2020`, with `strict: false` and `validateFormats: false` so the schema loads as written without adding `ajv-formats`. It is the reference JSON Schema validator for JavaScript and supports draft 2020-12. A hand-written check would drift from the schema it is meant to enforce, and TypeScript types cannot express the schema's patterns, length caps or `additionalProperties: false`.

### Consequences

- Good, because every web fixture is checked against the one contract, as ADR-0010 asks, and a contract change that breaks a fixture fails the web tests.
- Good, because it is test-only: nothing is added to the shipped bundle, so the 150 KB budget is untouched.
- Bad, because `format` keywords (such as `date-time`) are not checked; the fixture builders produce ISO timestamps with `Date.prototype.toISOString`, which keeps that gap small.
- Bad, because it is one more dev dependency to keep up to date.
