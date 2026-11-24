# Intent: The feed reshuffles by what is good and fresh

- **Slice:** SLICE-007 at specs/slices/SLICE-007-the-feed-reshuffles-by-what-is-good-and.md
- **PRD:** PRD-01 (sha256 fab20b49336f7ac129b902a074625e215d08871bd97078e894cb0393f71155a7), lines 70-76
- **Status:** Ready for approval

## Why

- **Problem:** A purely newest-first feed buries the best things and surfaces filler.
- **Who it is for:** Reader
- **Success looks like:** The best fresh items lead the feed, and the order changes as news ages.

## Goal ancestry

- **Goal:** Each visit leads with something new and ends naturally within a few minutes.
- **Epic:** EPIC-002: The best stuff rises to the top
- **Slice:** SLICE-007: The feed is ordered by quality and freshness.

## Constraints

- Boosts are capped so popularity alone cannot dominate (INV-01).

## Risk

- **Tier:** Medium
- **Reason:** Ordinary product behavior.

## Deferred work

- Putting unseen items first on the reader's phone (SLICE-008)
- Season-aware and game-day ranking (SLICE-019)
