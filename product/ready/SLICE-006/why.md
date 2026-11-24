# Intent: Each new item gets a one-line reason to read it

- **Slice:** SLICE-006 at specs/slices/SLICE-006-each-new-item-gets-a-one-line-reason.md
- **PRD:** PRD-01 (sha256 fab20b49336f7ac129b902a074625e215d08871bd97078e894cb0393f71155a7), lines 62-69
- **Status:** Ready for approval

## Why

- **Problem:** Fresh items are not the same as worthwhile items; the reader needs to know why to tap.
- **Who it is for:** Reader
- **Success looks like:** Each new item shows a one-line reason, and judging costs stay under the monthly budget.

## Goal ancestry

- **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
- **Epic:** EPIC-002: The best stuff rises to the top
- **Slice:** SLICE-006: Each new item is judged once and gets a one-line reason.

## Constraints

- The whole product must cost under $5 a month (INV-02).
- Paywalled publishers' text is limited to their teaser (INV-04).

## Risk

- **Tier:** Medium
- **Reason:** It spends a capped amount on an outside service but handles no payments, sign-in or personal data.

## Deferred work

- Ordering the feed by quality and freshness (SLICE-007)
- Thumbs up and down feedback that tunes judging (SLICE-018)
