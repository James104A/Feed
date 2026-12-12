# Intent: Recent items from my sources become one feed file

- **Slice:** SLICE-001 at specs/slices/SLICE-001-recent-items-become-one-feed-file.md
- **PRD:** PRD-01 (sha256 fab20b49336f7ac129b902a074625e215d08871bd97078e894cb0393f71155a7), lines 13-24
- **Status:** Ready for approval

## Why

- **Problem:** The reader's sources are scattered across many sites, so getting the good parts means visiting each one.
- **Who it is for:** Reader
- **Success looks like:** A refresh produces one feed file of recent items from all working sources, and a broken source never empties the feed.

## Goal ancestry

- **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
- **Epic:** EPIC-001: A live feed on my phone
- **Slice:** SLICE-001: Recent items from the reader's sources become one feed file of at most 60 items, newest first.

## Constraints

- The feed must have a bottom, so it never holds more than 60 items (INV-01).
- Only recent items are shown (INV-02).
- Third-party text is shown as plain text only (INV-03).

## Risk

- **Tier:** Medium
- **Reason:** Ordinary product behavior with no sign-in, money or personal data, but it defines the feed file every later slice reads.

## Deferred work

- Cross-source duplicate and junk removal (SLICE-005)
- Quality judging and one-line reasons (SLICE-006)
- Ranking by quality and freshness (SLICE-007)
- Reddit sources (SLICE-012)
- Config checks and weekly feed link checks (SLICE-014)
- Pictures on items (SLICE-015)
