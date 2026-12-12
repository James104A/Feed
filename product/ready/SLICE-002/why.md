# Intent: A phone-first feed page I enjoy opening

- **Slice:** SLICE-002 at specs/slices/SLICE-002-phone-first-feed-page.md
- **PRD:** PRD-01 (sha256 fab20b49336f7ac129b902a074625e215d08871bd97078e894cb0393f71155a7), lines 25-33
- **Status:** Ready for approval

## Why

- **Problem:** Social apps are pleasant to open; a plain list of links would not pull the reader away from them.
- **Who it is for:** Reader
- **Success looks like:** On a phone the reader sees readable cards, can open any article in one tap, knows how fresh the feed is, and reaches a clear end.

## Goal ancestry

- **Goal:** The reader reaches for Feed instead of Instagram or Reddit on at least 5 of 7 days.
- **Epic:** EPIC-001: A live feed on my phone
- **Slice:** SLICE-002: The reader sees the feed as readable phone-first cards with a status line and a clear end.

## Constraints

- Feed text is third-party and must never run as page markup (INV-01).
- The page must stay small enough to open in under a second on a phone (INV-03).
- Paywalled publishers' content is limited to their teaser (INV-04).

## Risk

- **Tier:** Medium
- **Reason:** Ordinary product behavior on a public page with no sign-in or personal data.

## Deferred work

- Installing Feed on the home screen and offline use (SLICE-003)
- Unseen-first ordering and the seen divider (SLICE-008)
- Topic chips (SLICE-010)
- A stale banner and the list of failing sources (SLICE-011)
- Expanding Reddit text posts in the page (SLICE-013)
- Pictures on cards (SLICE-015)
- Dark mode and visit stats (SLICE-016)
