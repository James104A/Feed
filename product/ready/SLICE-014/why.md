# Intent: Config mistakes cannot break my feed

- **Slice:** SLICE-014 at specs/slices/SLICE-014-config-mistakes-cannot-break-my-feed.md
- **PRD:** PRD-01 (sha256 fab20b49336f7ac129b902a074625e215d08871bd97078e894cb0393f71155a7), lines 117-122
- **Status:** Ready for approval

## Why

- **Problem:** Editing settings on an iPad keyboard invites typos that could break every refresh.
- **Who it is for:** Reader
- **Success looks like:** A typo is named in plain English and never empties the feed.

## Goal ancestry

- **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
- **Epic:** EPIC-004: Reddit, safely
- **Slice:** SLICE-014: Settings are checked, refreshes fall back, links are checked weekly.

## Constraints

- Broken settings must never empty the feed (INV-01).

## Risk

- **Tier:** Medium
- **Reason:** Ordinary product behavior.

## Deferred work

- Editing settings from inside the page (SLICE-023)
