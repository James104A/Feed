# SLICE-044: My daily games are in my feed

## Summary

- **Actor:** Reader
- **Trigger:** A feed refresh writes the feed file while the source list has games listed
- **Outcome:** Each listed game appears in the feed as one card for the day, under a Games topic, ranked by freshness like an article, and opens the game when tapped

## Scope

### In scope

- A new games list in the source list: each game has a name and a link, at most 10 games
- One card per listed game per day, titled with the game's name and the day's date, with the line "Today's puzzle", no picture, opening the game's link
- A "Games" topic for game cards, so they show under "All" and under their own "Games" chip
- Ranking game cards by freshness like articles, dated at the start of the reader's active hours that day
- Game cards are extra: they never take one of the max_items places and never count toward a source's limit or the Reddit limit
- Refusing a games list with more than 10 games, a game with no name or a name longer than 60 characters, or a game link that does not start with https://, the same way other out-of-range settings are refused, and naming each in the settings check

### Out of scope

- None.

## Preconditions

- SLICE-007 has shipped: eligible items are ranked by quality times freshness times one plus their boosts, and an item with no quality score is ranked at a middle quality
- SLICE-008 has shipped: a card counts as seen once it has been on screen, and seen cards sink below the "Seen · <n>" divider
- SLICE-040 (ticket LOCAL-033) is built and merged first: each source has a limit on its items in one published feed
- SLICE-010 has shipped: a chip is shown for each topic that has items
- SLICE-014 and SLICE-026 have shipped: a source list with an out-of-range setting is broken; the refresh then uses the last good settings when they exist, and is refused with a one-line reason when they do not
- "The day" of a refresh is its date in the reader's timezone setting
- "The game's daily card" is the one card a game has for a given day: the same card on every refresh that day, and a new card the next day
- "A game's number" is its place in the games list, counting from 1

## Invariants

- **INV-01:** A published feed MUST NOT hold more than one card for a game on a day.
- **INV-02:** Game cards MUST NOT take any of the max_items places, nor count toward a source's limit or the Reddit limit.
- **INV-03:** A refresh MUST NOT build a feed from a games list of more than 10 games, a game whose name is empty or longer than 60 characters, or a game whose link is not a secure web link.
- **INV-04:** A game card MUST NOT be sent to the quality judge, and MUST NOT be left out by the quality floor.
- **INV-05:** The reason given for an out-of-range window_hours or max_items setting MUST stay exactly as shipped, whatever the games list holds.

## Functional requirements

- **FR-01:** [Event-driven] When a refresh writes the feed file, the system SHALL add one card for each listed game, for the day of the refresh.
- **FR-02:** [Ubiquitous] The system SHALL title a game's card "<name> · <weekday>, <month> <day>", with the weekday and month in short English form, such as "Krillion · Thu, Dec 17".
- **FR-03:** [Ubiquitous] The system SHALL give a game's card the teaser "Today's puzzle", no picture, the game's link, the topic "Games", and the game's name as its source.
- **FR-04:** [Ubiquitous] The system SHALL date a game's card at the first hour of the reader's active hours on the day of the refresh, in the reader's timezone.
- **FR-05:** [Ubiquitous] The system SHALL rank a game's card with the other items by freshness at a middle quality, with no boosts.
- **FR-06:** [Event-driven] When the reader opens a game's card, the system SHALL open the game's link.
- **FR-07:** [State-driven] While the feed holds a game card, the system SHALL show a "Games" chip like any other topic chip.
- **FR-08:** [Unwanted behavior] If the window_hours and max_items settings are in range and the games list is out of range, then the system SHALL treat the source list as broken with the reason "The source list <path> is not usable: <problems>", naming each games problem in file order, joined by "; ".
- **FR-09:** [Ubiquitous] The system SHALL name a games list longer than 10 as "games must list at most 10 games, not <count>", a bad name as "game <number> name must be text of 1 to 60 characters", and a bad link as "game <number> link must start with https://".
- **FR-10:** [Event-driven] When the reader checks the settings, the system SHALL list each games problem as one problem line that names its line in the source list and uses the wording of FR-09.
- **FR-11:** [State-driven] While the source list has no games list or an empty one, the system SHALL add no game card and show no "Games" chip.

## Acceptance criteria

### Decision matrix

| Rule | Feed limits in range | Games list in range | Last good settings exist | Games listed | Expected outcome | Side effects | Covers |
|------|----------------------|---------------------|--------------------------|--------------|------------------|--------------|--------|
| R1   | No                   | -                   | -                        | -            | Settings handled exactly as shipped: refused with the shipped window_hours or max_items reason, or the feed built from the last good settings | As shipped by SLICE-014 and SLICE-026 | INV-05 |
| R2   | Yes                  | No                  | No                       | -            | Refresh refused with "The source list <path> is not usable: <problems>"; the last published feed stays | None | FR-08, FR-09, INV-03 |
| R3   | Yes                  | No                  | Yes                      | -            | Feed built from the last good settings; status line ends with " · Using last good config" | Feed file written | FR-08, INV-03 |
| R4   | Yes                  | Yes                 | -                        | No           | No game card and no "Games" chip | Feed file written | FR-11 |
| R5   | Yes                  | Yes                 | -                        | Yes          | One card per game for the day, under "Games", ranked by freshness with the other items, on top of the max_items places | Feed file written | FR-01, FR-02, FR-03, FR-04, FR-05, FR-07, INV-01, INV-02, INV-04 |

### Scenarios

#### AC-01: Each listed game gets one card for the day

- **Covers:** FR-01, FR-02, FR-03, FR-04, INV-01
- **Given** a source list with timezone America/New_York, active hours from 6, and the games "Krillion" at "https://krillion.io/" and "Daily Orbs" at "https://dailyorbs.com/"
- **When** refreshes run at 10:00 and at 14:00 New York time on Thursday 17 December 2026
- **Then** after each refresh the feed holds exactly one card titled "Krillion · Thu, Dec 17" and exactly one titled "Daily Orbs · Thu, Dec 17"
- **And** each has the teaser "Today's puzzle", no picture, the topic "Games", its game's name as its source, its game's link, and the date 06:00 New York time on 17 December 2026

#### AC-02: A new day brings a new card

- **Covers:** FR-01, FR-02, INV-01
- **Given** the game "Krillion" at "https://krillion.io/", and a feed whose last refresh added "Krillion · Thu, Dec 17"
- **When** a refresh runs at 07:00 New York time on Friday 18 December 2026
- **Then** the feed holds one Krillion card, titled "Krillion · Fri, Dec 18"

#### AC-03: Game cards are extra places

- **Covers:** INV-02, FR-01
- **Given** a source list with max_items 60, the two games, and sources with 100 eligible items, none of them with more than 9
- **When** a refresh runs
- **Then** the feed holds 62 cards: 60 articles and the 2 game cards

#### AC-04: Game cards rank by freshness among the articles

- **Covers:** FR-05, INV-04
- **Given** the game "Krillion", an article dated 05:00 and an article dated 09:00 on the same day, both with the same quality score
- **When** a refresh runs at 10:00 that day
- **Then** the feed lists the 09:00 article, then the Krillion card, then the 05:00 article
- **And** the quality judge was not asked about the Krillion card

#### AC-05: The Games chip filters to the games

- **Covers:** FR-07, FR-06
- **Given** a published feed with the two game cards and 10 articles under "Steelers"
- **When** the reader taps the "Games" chip
- **Then** only the two game cards are shown
- **And** tapping the Krillion card opens "https://krillion.io/"

#### AC-06: With no games listed, nothing changes

- **Covers:** FR-11
- **Given** a source list with no games list
- **When** a refresh runs and the reader opens Feed
- **Then** the feed holds no game card and no "Games" chip is shown

#### AC-07: A bad games list is refused when there are no last good settings

- **Covers:** FR-08, FR-09, INV-03
- **Given** no last good settings, and a source list "feeds.yaml" with window_hours 36 and max_items 60 whose second game has an empty name and whose third game has the link "http://example.com/"
- **When** the reader runs the refresh command
- **Then** the refresh is refused with the one line "The source list feeds.yaml is not usable: game 2 name must be text of 1 to 60 characters; game 3 link must start with https://"
- **And** the last published feed is unchanged

#### AC-08: Too many games is refused

- **Covers:** FR-09, INV-03
- **Given** no last good settings, and a source list "feeds.yaml" with window_hours 36 and max_items 60 listing 11 games
- **When** the reader runs the refresh command
- **Then** the refresh is refused with the one line "The source list feeds.yaml is not usable: games must list at most 10 games, not 11"

#### AC-09: A bad games list with last good settings still completes the refresh

- **Covers:** FR-08, INV-03
- **Given** last good settings exist, and the source list "feeds.yaml" now lists a game whose name is 61 characters long
- **When** the reader runs the refresh command
- **Then** the command ends successfully and writes a valid feed built from the last good settings
- **And** the status line ends with " · Using last good config"

#### AC-10: The settings check names each games problem with its line

- **Covers:** FR-10, FR-09
- **Given** a source list "feeds.yaml" whose first game on line 30 has the link "krillion.io"
- **When** the reader checks the settings
- **Then** the check lists "feeds.yaml line 30: game 1 link must start with https://"

#### AC-11: The shipped reasons for window_hours and max_items do not change

- **Covers:** INV-05
- **Given** no last good settings, and a source list "feeds.yaml" with window_hours 36, max_items 61 and 11 games
- **When** the reader runs the refresh command
- **Then** the refresh is refused with exactly "The source list feeds.yaml is not usable: max_items must be a whole number from 1 to 60, not 61"

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-001/INV-01 | changed | INV-02 | The owner chose game cards as extra: the feed holds at most 60 articles plus one card per listed game, at most 70 cards. |
| SLICE-045/FR-02 | kept | AC-03 | The feed still keeps the eligible articles with the highest spread rank up to max_items within their limits; game cards come on top. |
| SLICE-007/FR-02 | kept | AC-04 | The quality floor still applies to articles; game cards are never judged. |
| SLICE-010/FR-01 | kept | AC-05 | Chips still show "All" first, then each topic with items; "Games" is one more such topic. |
| SLICE-014/R2 | kept | AC-09 | Broken settings with last good settings still build the feed from the last good ones. |
| SLICE-014/R3 | kept | AC-07 | Broken settings with no last good settings are still refused and the last published feed stays. |

## Dependencies and permissions

- **External dependencies:** None. The refresh does not contact the games' sites.
- **Required permissions:** None.

## Assumptions

- The owner's request: put links to the daily games the owner plays, Krillion (https://krillion.io/) and Daily Orbs (https://dailyorbs.com/), in the feed as items, listed in the settings file so more can be added later (.factory/tickets/LOCAL-034.md).
- The owner chose: game cards ranked like articles and sinking when seen like any card (Q1); extra, never taking article places or counting toward caps (Q2); a Games topic (Q3); the card title, teaser, no picture and 6am date (Q4); up to 10 games with a name up to 60 characters and an https link, refused like other settings mistakes (Q5) (interview, 17 December 2026).
- The reader's timezone is America/New_York and active hours run from 6 to 24 (feeds.yaml settings timezone and active_hours).
- Topics shown today are Steelers, NFL, Fantasy, AI, Markets, DC, Wheel of Time and Culture; none is called Games (published feed.json, 16 December 2026).
- Out-of-range settings are refused with "The source list <path> is not usable: <problems>", and the settings check lists "<path> line <n>: <reason>" (engine/src/feed_engine/config.py, engine/src/feed_engine/config_check.py).
- Krillion's official site is krillion.io (Euronews, 5 December 2026); the Daily Orbs link is the owner's.

## Accepted defaults

- None.

## Open questions

- None.

## Amendments

Decisions a person made in the Factory that amended this spec, recorded by MACH. Each amends the product manager's revision named in it.

| Amendment | Date | Decided by | Their words | What changed |
|---|---|---|---|---|
| 1 (rNone) | 2026-12-21 | James | Correct the example weekdays: 17 December 2026 is a Thursday and 18 December 2026 a Friday, so the examples read 'Thu, Dec 17' and 'Fri, Dec 18'. The card format is unchanged. | Example weekdays corrected (17 Dec 2026 is Thu, 18 Dec is Fri); shipped-rule row now names the rule in force |
