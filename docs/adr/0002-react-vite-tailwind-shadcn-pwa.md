---
status: accepted
date: 2026-11-23
decision-makers: Feed owner (pending acceptance)
applies-to:
  - topic:framework
  - path:web/**
---

# Build the web app with React, Vite, Tailwind CSS and the shadcn/ui design system as a static PWA

## Context and Problem Statement

The page experience is the product (PRD §1). The owner asked for an existing open-source design system "like React Native Reusables". The page must load in under 1s on a phone and ship under 150KB of gzipped JS+CSS (NFR-1). There is no native app (PRD non-goal).

## Considered Options

- React Native Reusables (RNR) with Expo + React Native Web
- shadcn/ui (the web original RNR is ported from) with React + Vite + Tailwind
- Plain HTML/CSS templates rendered by the engine
- A different web kit (MUI, Chakra)

## Decision Outcome

Use **shadcn/ui** (MIT) on **React 19 + Vite + Tailwind CSS v4**, built as a static, installable PWA. RNR targets React Native; on the web it requires React Native Web and Expo's runtime, roughly 3–4x the JavaScript, which breaks the performance budget for a web-only product. shadcn/ui is the same component API, tokens and look that RNR mirrors, so a future native app could adopt RNR with visual parity. Components are vendored as source under `web/src/components/ui/` (shadcn's model) on the `radix-ui` primitives. No client-side router: one screen. A hand-written service worker and web manifest make it installable.

### Consequences

- Small, fast bundle (about 60KB gzip at the start); the budget is enforced by `npm run size` in `make build`.
- Vendored components are ours to edit; updates are pulled deliberately.
- If a native app is ever wanted, RNR is the natural port.

See also: [architecture](../architecture.md).
