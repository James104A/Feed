# Intent: Feed installs on my home screen like an app

- **Slice:** SLICE-003 at specs/slices/SLICE-003-feed-installs-on-home-screen.md
- **PRD:** PRD-01 (sha256 fab20b49336f7ac129b902a074625e215d08871bd97078e894cb0393f71155a7), lines 34-39
- **Status:** Ready for approval

## Why

- **Problem:** The reader's habit is tapping an app icon; a website in a browser tab can't sit where Instagram was.
- **Who it is for:** Reader
- **Success looks like:** Feed sits on the home screen, opens full screen, works offline with the last feed and shows newer feeds without a manual reload.

## Goal ancestry

- **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
- **Epic:** EPIC-001: A live feed on my phone
- **Slice:** SLICE-003: Feed installs on the home screen, opens full screen, works offline and picks up newer feeds.

## Constraints

- Feed must open without browser bars from the icon (INV-01).

## Risk

- **Tier:** Medium
- **Reason:** Ordinary product behavior with no sign-in, money or personal data.

## Deferred work

- Restoring scroll position and opened items after leaving (SLICE-009)
- A stale banner when the feed is old (SLICE-011)
