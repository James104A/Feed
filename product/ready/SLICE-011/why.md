# Intent: I am told when the feed is broken or stale

- **Slice:** SLICE-011 at specs/slices/SLICE-011-i-am-told-when-the-feed-is-broken.md
- **PRD:** PRD-01 (sha256 fab20b49336f7ac129b902a074625e215d08871bd97078e894cb0393f71155a7), lines 97-101
- **Status:** Ready for approval

## Why

- **Problem:** A feed that silently stops updating looks fine but goes stale.
- **Who it is for:** Reader
- **Success looks like:** The reader always knows when the feed is stale or a source is broken.

## Goal ancestry

- **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
- **Epic:** EPIC-003: It feels like an app, not a web page
- **Slice:** SLICE-011: A stale banner and a failing-sources list.

## Constraints

- No banner overnight (INV-01).

## Risk

- **Tier:** Low
- **Reason:** Wording and display only.

## Deferred work

- Alerts sent outside the page (SLICE-021)
