# Intent: No duplicates and no junk

- **Slice:** SLICE-005 at specs/slices/SLICE-005-no-duplicates-and-no-junk.md
- **PRD:** PRD-01 (sha256 fab20b49336f7ac129b902a074625e215d08871bd97078e894cb0393f71155a7), lines 51-61
- **Status:** Ready for approval

## Why

- **Problem:** The same story shows up from several sources, and junk posts waste the reader's few minutes.
- **Who it is for:** Reader
- **Success looks like:** Each story appears once with '+N sources', and no junk or low-score posts appear.

## Goal ancestry

- **Goal:** Each visit leads with something new and ends naturally within a few minutes.
- **Epic:** EPIC-002: The best stuff rises to the top
- **Slice:** SLICE-005: Each story appears once and junk is left out.

## Constraints

- Duplicates must never show twice (INV-01).

## Risk

- **Tier:** Medium
- **Reason:** Ordinary product behavior on public content.

## Deferred work

- Judging quality against the reader's interests (SLICE-006)
- Per-source filters and keyword mutes in the page (SLICE-017)
