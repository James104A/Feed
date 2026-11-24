# Intent: The feed refreshes and publishes itself

- **Slice:** SLICE-004 at specs/slices/SLICE-004-feed-refreshes-and-publishes-itself.md
- **PRD:** PRD-01 (sha256 fab20b49336f7ac129b902a074625e215d08871bd97078e894cb0393f71155a7), lines 40-48
- **Status:** Ready for approval

## Why

- **Problem:** A feed that only updates when someone runs it by hand goes stale, and the reader has no server to run it on.
- **Who it is for:** Reader
- **Success looks like:** During the reader's day the published feed is normally less than an hour old, at no hosting cost, with nothing for the reader to do.

## Goal ancestry

- **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
- **Epic:** EPIC-001: A live feed on my phone
- **Slice:** SLICE-004: The feed is rebuilt about every 30 minutes during the reader's day and published for free.

## Constraints

- Hosting must cost nothing, using the project's free code-hosting scheduler and website.
- Secret keys must never reach the automatic checks of project changes (INV-04).
- Routine refreshes must not clutter the project's main history (INV-03).

## Risk

- **Tier:** Medium
- **Reason:** It publishes to a public website and handles secret keys in the refresh, but changes no money, personal data or permissions.

## Deferred work

- Quality judging during the refresh (SLICE-006)
- Reddit fetching during the refresh (SLICE-012)
- Config checks and weekly feed link checks (SLICE-014)
