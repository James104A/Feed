# Intent: Return to my place only if I am back soon

- **Slice:** SLICE-028 at specs/slices/SLICE-028-return-to-my-place-only-if-i-am-back-soon.md
- **Status:** Ready for approval

## Why

- **Problem:** Feed always returns the reader to the card they were on, even hours later, when a fresh visit should start at the top with what is new.
- **Who it is for:** Reader
- **Success looks like:** A reader back within 30 minutes is at the card they left; a reader back later starts at the top.

## Goal ancestry

- **Goal:** Each visit leads with something new and ends naturally within a few minutes.
- **Epic:** EPIC-003: It feels like an app, not a web page
- **Slice:** SLICE-028: Feed returns to the reader's place only if they left less than 30 minutes ago.

## Constraints

- The 72-hour forgetting of the remembered position stays as shipped in SLICE-009 (SLICE-009 INV-02).

## Risk

- **Tier:** Medium
- **Reason:** Ordinary product behavior; device-only data.

## Deferred work

- None.
