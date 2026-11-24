# Intent: Reddit items never open the Reddit app

- **Slice:** SLICE-013 at specs/slices/SLICE-013-reddit-items-never-open-the-reddit-app.md
- **PRD:** PRD-01 (sha256 fab20b49336f7ac129b902a074625e215d08871bd97078e894cb0393f71155a7), lines 112-116
- **Status:** Ready for approval

## Why

- **Problem:** Tapping a Reddit link on iPhone opens the Reddit app, dropping the reader back into the scroll Feed replaces.
- **Who it is for:** Reader
- **Success looks like:** No tap in Feed ever opens the Reddit app.

## Goal ancestry

- **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
- **Epic:** EPIC-004: Reddit, safely
- **Slice:** SLICE-013: Reddit items open articles or expand in the page.

## Constraints

- Only normal web links are ever rendered (INV-02).

## Risk

- **Tier:** Medium
- **Reason:** It touches link safety on a public page.

## Deferred work

- Reading Reddit comments in the page (SLICE-022)
