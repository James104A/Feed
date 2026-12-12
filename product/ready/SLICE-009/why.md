# Intent: I never lose my place

- **Slice:** SLICE-009 at specs/slices/SLICE-009-i-never-lose-my-place.md
- **PRD:** PRD-01 (sha256 fab20b49336f7ac129b902a074625e215d08871bd97078e894cb0393f71155a7), lines 88-91
- **Status:** Ready for approval

## Why

- **Problem:** On iPhone the home-screen app can reload after the reader reads an article, losing their place.
- **Who it is for:** Reader
- **Success looks like:** After reading an article the reader is back at the same item in the list.

## Goal ancestry

- **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
- **Epic:** EPIC-003: It feels like an app, not a web page
- **Slice:** SLICE-009: The reader's position in the list is restored after leaving to read.

## Constraints

- The remembered position stays on the reader's phone (INV-01).

## Risk

- **Tier:** Medium
- **Reason:** Ordinary product behavior; device-only data.

## Deferred work

- Remembering the chosen topic chip (SLICE-010)
- Remembering which Reddit text posts were expanded (SLICE-013)
- Position shared between phone and tablet (SLICE-020)
