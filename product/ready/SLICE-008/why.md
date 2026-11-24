# Intent: New things first, seen things sink

- **Slice:** SLICE-008 at specs/slices/SLICE-008-new-things-first-seen-things-sink.md
- **PRD:** PRD-01 (sha256 fab20b49336f7ac129b902a074625e215d08871bd97078e894cb0393f71155a7), lines 78-87
- **Status:** Ready for approval

## Why

- **Problem:** Opening Feed twice in an hour shows the same top items, which makes short visits pointless.
- **Who it is for:** Reader
- **Success looks like:** Every visit leads with unseen items.

## Goal ancestry

- **Goal:** Each visit leads with something new and ends naturally within a few minutes.
- **Epic:** EPIC-003: It feels like an app, not a web page
- **Slice:** SLICE-008: Unseen items lead; seen items sink below a divider.

## Constraints

- Reading habits stay on the reader's phone (INV-01).

## Risk

- **Tier:** Medium
- **Reason:** Ordinary product behavior; device-only data.

## Deferred work

- Restoring scroll position after leaving (SLICE-009)
- Seen state shared between phone and tablet (SLICE-020)
