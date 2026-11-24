# Intent: My subreddits' best posts are in the feed

- **Slice:** SLICE-012 at specs/slices/SLICE-012-my-subreddits-best-posts-are-in-the-feed.md
- **PRD:** PRD-01 (sha256 fab20b49336f7ac129b902a074625e215d08871bd97078e894cb0393f71155a7), lines 103-111
- **Status:** Ready for approval

## Why

- **Problem:** Reddit often blocks cloud servers, and several of the reader's interests live there.
- **Who it is for:** Reader
- **Success looks like:** The reader's subreddits' top posts appear, or the source is marked failing without breaking the feed.

## Goal ancestry

- **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
- **Epic:** EPIC-004: Reddit, safely
- **Slice:** SLICE-012: Top-of-day posts from listed subreddits are fetched.

## Constraints

- Automated checks must never contact Reddit (INV-01).

## Risk

- **Tier:** Medium
- **Reason:** It uses the reader's Reddit keys but changes no money, permissions or personal data.

## Deferred work

- Showing text posts in the page without opening Reddit (SLICE-013)
- Reddit pictures on cards (SLICE-015)
