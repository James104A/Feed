# Intent: Cards show pictures

- **Slice:** SLICE-015 at specs/slices/SLICE-015-cards-show-pictures.md
- **PRD:** PRD-01 (sha256 fab20b49336f7ac129b902a074625e215d08871bd97078e894cb0393f71155a7), lines 126-130
- **Status:** Ready for approval

## Why

- **Problem:** Text-only cards feel like a list of links, not something pleasant to open.
- **Who it is for:** Reader
- **Success looks like:** Most cards show a picture and the page never jumps while they load.

## Goal ancestry

- **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
- **Epic:** EPIC-005: Polish
- **Slice:** SLICE-015: Cards show thumbnails or topic placeholders.

## Constraints

- Picture lookups are limited per refresh (INV-01).

## Risk

- **Tier:** Low
- **Reason:** Presentation only.

## Deferred work

- A full-screen picture viewer (SLICE-024)
