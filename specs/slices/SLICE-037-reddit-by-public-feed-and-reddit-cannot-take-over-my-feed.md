# SLICE-037: Reddit by public feed, and Reddit cannot take over my feed

## Summary

- **Actor:** Reader
- **Trigger:** A feed refresh runs with Reddit sources on the source list and no Reddit keys set up
- **Outcome:** Each subreddit is read from its public feed, trying old Reddit once when the main site refuses, and the published feed holds no more Reddit items than the reader's Reddit share allows, keeping the best-ranked ones

## Scope

### In scope

- Reading each subreddit's public top-of-day feed as the normal way in, with no Reddit keys
- Reading the same feed once from old Reddit when the main Reddit site refuses, cannot be reached, times out or does not send a readable feed, asked for the same feed-reader way SLICE-036 asks the main site
- Listing a subreddit that still cannot be read as failing with its reason, without stopping the refresh
- A new reddit_share setting under settings in the source list: the most Reddit items one published feed may hold, as a whole-number percent of the feed's max_items setting, 25 when absent
- Honouring a Reddit source's own max_items setting: the most items that subreddit may put in one published feed
- Keeping the best-ranked Reddit items when a limit applies, and giving the places left to the next-best other items
- Refusing a reddit_share outside 0 to 100, or a Reddit source max_items outside 1 to 60, the same way out-of-range window_hours and max_items are refused today, and naming each in the settings check

### Out of scope

- Honouring the max_items setting of sources that are not Reddit sources (Deferred to SLICE-040)

## Preconditions

- SLICE-012 has shipped: a Reddit source is a source with kind reddit and a subreddit; without Reddit keys the refresh reads the subreddit's public top-of-day feed, and a subreddit Reddit refuses is listed as failing
- SLICE-036 (ticket LOCAL-028) is built and merged first: every subreddit public feed request asks for RSS, Atom and XML feeds and carries the reader identity "Mozilla/5.0 (compatible; feed-engine/<version>; +https://github.com/James104A/Feed)"
- SLICE-007 has shipped: eligible items are ranked, and the feed keeps at most the max_items setting's number of them, in rank order
- SLICE-014 and SLICE-026 have shipped: a source list with an out-of-range setting is broken; the refresh then uses the last good settings when they exist, and is refused with a one-line reason when they do not
- The Reddit keys stay unset: Reddit closed self-service keys in November 2025, so the public feed is the normal way in
- "A Reddit item" is an item kept in the feed whose own source is a Reddit source; an item kept from another source that a subreddit also covered is not a Reddit item
- "A read fails" means the site refuses, cannot be reached, times out, sends more than 5 MB, breaks with an error of the web reader's own kinds, or sends something that is not a readable feed
- "The feed's Reddit limit" is the reddit_share setting's percent of the max_items setting, rounded down: 15 for 25% of 60
- "A whole number" excludes true and false, fractions, text and an empty value

## Invariants

- **INV-01:** A published feed MUST NOT hold more Reddit items than the feed's Reddit limit.
- **INV-02:** A published feed MUST NOT hold more items from one Reddit source than that source's max_items setting.
- **INV-03:** A refresh MUST NOT build a feed with a reddit_share setting outside the whole numbers 0 to 100 or a Reddit source max_items setting outside the whole numbers 1 to 60.
- **INV-04:** A refresh MUST request a subreddit's public feed at most twice: once from the main Reddit site and at most once from old Reddit.
- **INV-05:** The reason given for an out-of-range window_hours or max_items setting MUST stay exactly as shipped, whatever the Reddit settings hold.
- **INV-06:** A subreddit that cannot be read MUST NOT stop the refresh.

## Functional requirements

- **FR-01:** [Event-driven] When a refresh writes the feed file, the system SHALL keep the highest-ranked eligible items in rank order up to the max_items setting, passing over each Reddit item that would take the feed past its Reddit limit or its source past that source's max_items setting.
- **FR-02:** [Ubiquitous] The system SHALL set the feed's Reddit limit to the reddit_share setting's percent of the max_items setting, rounded down.
- **FR-03:** [State-driven] While the source list has no reddit_share setting, the system SHALL use a reddit_share of 25.
- **FR-04:** [Unwanted behavior] If the window_hours and max_items settings are in range and the reddit_share setting or a Reddit source's max_items setting is out of range, then the system SHALL treat the source list as broken with the reason "The source list <path> is not usable: <problems>", naming each out-of-range Reddit setting in file order, joined by "; ".
- **FR-05:** [Ubiquitous] The system SHALL name an out-of-range reddit_share setting as "reddit_share must be a whole number from 0 to 100, not <value>".
- **FR-06:** [Ubiquitous] The system SHALL name an out-of-range Reddit source max_items setting as "source <id> max_items must be a whole number from 1 to 60, not <value>".
- **FR-07:** [Event-driven] When the reader checks the settings, the system SHALL list each out-of-range Reddit setting as one problem line that names its line in the source list and uses the wording of FR-05 or FR-06.
- **FR-08:** [Event-driven] When the system reads a subreddit's public feed from old Reddit, the system SHALL ask for it exactly as SLICE-036 asks the main Reddit site: preferring RSS, Atom and XML feeds and carrying the reader identity.
- **FR-09:** [Unwanted behavior] If reading a subreddit's public feed from the main Reddit site fails, then the system SHALL read the same top-of-day feed once from old Reddit.
- **FR-10:** [Event-driven] When old Reddit sends a readable feed after the main site failed, the system SHALL add its posts to the refresh as posts of that subreddit and not list the subreddit as failing.
- **FR-11:** [Unwanted behavior] If the read from old Reddit also fails, then the system SHALL list the subreddit as failing with "Reddit refused or could not be reached: <reason>", where the reason is that of the old Reddit read, and go on with the rest of the refresh.

## Acceptance criteria

### Decision matrix

| Rule | Feed limits in range | Reddit settings in range | Last good settings exist | Public feed read (Main site answers / Only old Reddit answers / Neither answers) | Reddit items past a limit | Expected outcome | Side effects | Covers |
|------|----------------------|--------------------------|--------------------------|----------------------------------------------------------------------------------|---------------------------|------------------|--------------|--------|
| R1   | No                   | -                        | -                        | -                                                                                | -                         | Settings handled exactly as shipped: refused with the shipped window_hours or max_items reason, or the feed built from the last good settings | As shipped by SLICE-014 and SLICE-026 | INV-05 |
| R2   | Yes                  | No                       | No                       | -                                                                                | -                         | Refresh refused with "The source list <path> is not usable: <problems>"; the last published feed stays | None | FR-04, FR-05, FR-06, INV-03 |
| R3   | Yes                  | No                       | Yes                      | -                                                                                | -                         | Feed built from the last good settings; status line ends with " · Using last good config" | Feed file written | FR-04, INV-03 |
| R4   | Yes                  | Yes                      | -                        | Main site answers or Only old Reddit answers                                     | No                        | The subreddit's eligible posts are ranked with the other items and appear by rank | Feed file written | FR-01, FR-08, FR-09, FR-10 |
| R5   | Yes                  | Yes                      | -                        | Main site answers or Only old Reddit answers                                     | Yes                       | Only the best-ranked Reddit items within the feed's Reddit limit and each source's max_items appear; the places left go to the next-best other items | Feed file written | FR-01, FR-02, FR-03, INV-01, INV-02 |
| R6   | Yes                  | Yes                      | -                        | Neither answers                                                                  | -                         | Subreddit listed as failing with "Reddit refused or could not be reached: <reason>"; the rest of the feed appears | Failure recorded; feed file written | FR-09, FR-11, INV-04, INV-06 |

### Scenarios

#### AC-01: With no reddit_share setting, Reddit holds at most 15 of 60 places

- **Covers:** FR-01, FR-02, FR-03, INV-01
- **Given** a source list with max_items 60, no reddit_share setting, seven Reddit sources whose public feeds each send 25 eligible posts, and blog sources with 30 eligible items in all
- **When** a refresh runs
- **Then** the feed holds exactly 15 Reddit items and all 30 blog items, 45 items in all
- **And** the 15 Reddit items are the 15 highest-ranked of the 175 Reddit posts, in rank order

#### AC-02: The places Reddit cannot take go to the next-best other items

- **Covers:** FR-01, FR-02, INV-01
- **Given** a source list with max_items 60 and reddit_share 25, Reddit sources with 100 eligible posts that all rank above every blog item, and blog sources with 80 eligible items
- **When** a refresh runs
- **Then** the feed holds 60 items: the 15 highest-ranked Reddit posts and the 45 highest-ranked blog items, in rank order

#### AC-03: A reddit_share of 0 keeps Reddit out of the feed

- **Covers:** FR-01, FR-02, INV-01
- **Given** a source list with reddit_share 0, two Reddit sources with 10 eligible posts each, and blog sources with 5 eligible items
- **When** a refresh runs
- **Then** the feed holds the 5 blog items and no Reddit item
- **And** neither Reddit source is listed as failing

#### AC-04: A reddit_share of 100 leaves only the feed's own bottom

- **Covers:** FR-01, FR-02, INV-01
- **Given** a source list with max_items 60 and reddit_share 100, and Reddit sources with 175 eligible posts that all rank above every blog item
- **When** a refresh runs
- **Then** the feed holds 60 items, all of them Reddit items, the 60 highest-ranked

#### AC-05: A subreddit's own max_items keeps only its best-ranked posts

- **Covers:** FR-01, INV-02
- **Given** a source list with reddit_share 50, the Reddit source "reddit-nfl" with max_items 5 whose public feed sends 25 eligible posts, the Reddit source "reddit-steelers" with no max_items and 10 eligible posts, and blog sources with 20 eligible items
- **When** a refresh runs
- **Then** the feed holds exactly 5 items from "reddit-nfl", the 5 highest-ranked of its 25
- **And** it holds all 10 items from "reddit-steelers" and all 20 blog items

#### AC-06: An out-of-range reddit_share is refused when there are no last good settings

- **Covers:** FR-04, FR-05, INV-03
- **Given** no last good settings, and a source list "feeds.yaml" with window_hours 36 and max_items 60 whose reddit_share is, in turn, 101, -1, 25.5, true, "lots", empty and 100000000000000000000
- **When** the reader runs the refresh command for each
- **Then** each refresh is refused with the one line "The source list feeds.yaml is not usable: reddit_share must be a whole number from 0 to 100, not <value>", with the value as written
- **And** the last published feed is unchanged

#### AC-07: An out-of-range Reddit setting with last good settings still completes the refresh

- **Covers:** FR-04, INV-03, INV-06
- **Given** last good settings exist, and the source list "feeds.yaml" now sets reddit_share to 100000000000000000000 and the Reddit source "reddit-nfl" max_items to 61
- **When** the reader runs the refresh command
- **Then** the command ends successfully and writes a valid feed built from the last good settings
- **And** the status line ends with " · Using last good config"

#### AC-08: An out-of-range Reddit source max_items is refused with its source named

- **Covers:** FR-04, FR-06, INV-03
- **Given** no last good settings, and a source list "feeds.yaml" with window_hours 36, max_items 60, reddit_share 200 and the Reddit source "reddit-nfl" with max_items 0
- **When** the reader runs the refresh command
- **Then** the refresh is refused with the one line "The source list feeds.yaml is not usable: reddit_share must be a whole number from 0 to 100, not 200; source reddit-nfl max_items must be a whole number from 1 to 60, not 0"

#### AC-09: The settings check names each out-of-range Reddit setting with its line

- **Covers:** FR-07, FR-05, FR-06
- **Given** a source list "feeds.yaml" whose reddit_share on line 4 is 150 and whose Reddit source "reddit-nfl" on line 12 has max_items 61
- **When** the reader checks the settings
- **Then** the check lists "feeds.yaml line 4: reddit_share must be a whole number from 0 to 100, not 150"
- **And** it lists "feeds.yaml line 12: source reddit-nfl max_items must be a whole number from 1 to 60, not 61"

#### AC-10: When the main site answers, old Reddit is not asked

- **Covers:** INV-04, FR-01
- **Given** the Reddit source "reddit-steelers" for the subreddit "steelers", no Reddit keys, and a recorded public feed answer with 3 posts
- **When** a refresh runs
- **Then** exactly one request was made for the subreddit, to the main Reddit site for the steelers top-of-day feed
- **And** the 3 posts are in the feed and old Reddit is not asked

#### AC-11: When the main site refuses, old Reddit is tried once and its posts appear

- **Covers:** FR-09, FR-10, FR-08, INV-04
- **Given** the Reddit source "reddit-steelers", no Reddit keys, a main Reddit site that refuses the public feed as forbidden, and old Reddit answering the same feed with 3 posts
- **When** a refresh runs
- **Then** the 3 posts are in the feed and "reddit-steelers" is not listed as failing
- **And** exactly two requests were made for the subreddit, the second to old Reddit for the same top-of-day feed
- **And** the old Reddit request preferred RSS, Atom and XML feeds and carried "Mozilla/5.0 (compatible; feed-engine/<version>; +https://github.com/James104A/Feed)" with the engine's version

#### AC-12: A subreddit both sites refuse is listed as failing and the refresh completes

- **Covers:** FR-11, FR-09, INV-04, INV-06
- **Given** the Reddit source "reddit-steelers", no Reddit keys, the main site refusing as forbidden and old Reddit answering "too many requests", and a blog source "good-blog" with one eligible item
- **When** a refresh runs
- **Then** "reddit-steelers" is listed as failing with "Reddit refused or could not be reached: The source answered with HTTP status 429"
- **And** the item from "good-blog" is in the feed and the feed is valid
- **And** exactly two requests were made for the subreddit

#### AC-13: A main site that sends something unreadable also falls back to old Reddit

- **Covers:** FR-09, FR-10
- **Given** the Reddit source "reddit-steelers", no Reddit keys, the main site answering with a page that is not a feed, and old Reddit answering the feed with 2 posts
- **When** a refresh runs
- **Then** the 2 posts are in the feed and "reddit-steelers" is not listed as failing

#### AC-14: Every read breaking still gives the shipped reason

- **Covers:** FR-11, INV-06
- **Given** the Reddit source "reddit-steelers", no Reddit keys, both public feed reads breaking with an already-used answer, and the blog source "good-blog" with one eligible item
- **When** a refresh runs
- **Then** "reddit-steelers" is listed as failing with "Reddit refused or could not be reached: The source could not be fetched (StreamConsumed)"
- **And** the item from "good-blog" is in the feed

#### AC-15: The shipped reasons for window_hours and max_items do not change

- **Covers:** INV-05
- **Given** no last good settings, and a source list "feeds.yaml" with window_hours 36, max_items 61 and reddit_share 150
- **When** the reader runs the refresh command
- **Then** the refresh is refused with exactly "The source list feeds.yaml is not usable: max_items must be a whole number from 1 to 60, not 61"

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-007/FR-06 | changed | FR-01 | The ticket asks for exactly this: the feed still keeps at most max_items items in rank order, but passes over Reddit items past the Reddit limit or their source's max_items. |
| SLICE-001/INV-01 | kept | AC-04 | The feed still holds at most 60 items, even with reddit_share 100. |
| SLICE-012/FR-03 | kept | AC-10 | Without keys, each subreddit's public top-of-day feed is still read. |
| SLICE-012/R2 | kept | AC-11 | Posts from the public feed still appear, now also when only old Reddit answers. |
| SLICE-012/FR-04 | kept | AC-12 | A subreddit Reddit refuses is still listed as failing and the refresh continues. |
| SLICE-012/R3 | kept | AC-12 | The rest of the feed still appears. |
| SLICE-012/INV-01 | kept | AC-10 | Every check answers Reddit's part from recorded answers; Reddit is never contacted. |
| SLICE-035/FR-04 | kept | AC-14 | The reason when every way in breaks keeps its shipped wording. |
| SLICE-014/R2 | kept | AC-07 | Broken settings with last good settings still build the feed from the last good ones. |
| SLICE-014/R3 | kept | AC-06 | Broken settings with no last good settings are still refused and the last published feed stays. |

## Dependencies and permissions

- **External dependencies:** Reddit's main site, read for a subreddit's public top-of-day feed (failure: FR-09); old Reddit, read for the same feed when the main site fails (failure: FR-11); SLICE-036 (built and merged first)
- **Required permissions:** None. The refresh reads public feeds with no sign-in.

## Assumptions

- The owner's request: read Reddit by its public feeds as the normal path, try the request form Reddit accepts (feed-reader request, then old Reddit if the main site refuses), list a subreddit that still fails with its reason without stopping the refresh, cap Reddit's share of one published feed with a feeds.yaml setting that has a sensible default and is bounded, keep the best-ranked Reddit items, and make per-subreddit max_items work (.factory/tickets/LOCAL-029.md).
- Today the public feed is read from "https://www.reddit.com/r/<sub>/top/.rss?t=day" with the engine's plain name "feed-engine/<version> (personal feed reader)" and no request for a feed format, and a failure is reported as "Reddit refused or could not be reached: <reason>" (engine/src/feed_engine/sources/reddit.py, engine/src/feed_engine/fetch.py).
- Today no source's own max_items setting is read at all: the source list ignores it, although feeds.yaml documents it for every source (engine/src/feed_engine/config.py, feeds.yaml).
- The public feed carries no score or comment count, so a source's min_score cannot leave out public-feed posts, and 7 subreddits of 25 posts each outnumber the about 60 items from all other sources (.factory/tickets/LOCAL-029.md; engine/src/feed_engine/clean.py).
- Out-of-range window_hours and max_items are refused with "The source list <path> is not usable: <name> must be a whole number from <low> to <high>, not <value>", and the settings check lists "<path> line <n>: <same reason>" (engine/src/feed_engine/config.py, engine/src/feed_engine/config_check.py).
- The project's home page is https://github.com/James104A/Feed (the repository's origin).
- SLICE-036 (ticket LOCAL-028, groomed at the same time) makes every feed read, the subreddit public feed included, prefer RSS, Atom and XML feeds and carry the reader identity, reserves SLICE-037 for this feature, and says LOCAL-029 reuses its change instead of adding its own; this slice therefore depends on it and adds only the old Reddit read, asked for the same way (.factory/worktrees/LOCAL-028/repo/specs/slices/SLICE-036-feeds-are-asked-for-as-a-feed-reader.md).
- Decided without a PM: the ticket asks for exactly the Reddit cap and for the best-ranked Reddit items to be kept, so changing SLICE-007/FR-06 is the ticket's own decision, not an unresolved conflict; the other shipped rules found are kept.
- Decided without a PM: the Reddit limit is a whole-number percent of the max_items setting, 25 by default (15 of 60), bounded 0 to 100, because the owner's recommended choice is a share of the feed and the setting stays meaningful when max_items changes.
- Decided without a PM: the limit counts against the max_items setting, not against how many items happen to be published, so the number is known before ranking; when there are too few other items, the feed is shorter rather than letting Reddit past its limit (strictest reading).
- Decided without a PM: a Reddit source's max_items applies however the subreddit is read and keeps that subreddit's best-ranked items; it is bounded 1 to 60 like the feed's max_items; sources that are not Reddit sources keep today's behaviour, deferred to SLICE-040, to keep the slice thin.
- Decided without a PM: an out-of-range Reddit setting is reported only when window_hours and max_items are in range, so the shipped reasons for those two stay exactly as they are; several Reddit problems are joined with "; " in file order, as the shipped reason joins its two.
- Decided without a PM: an empty or null reddit_share is out of range, like an empty window_hours today; only a missing reddit_share takes the default.
- Decided without a PM: any failure of the main-site read, not only a refusal, triggers the one old Reddit read, and the reason shown when both fail is that of the old Reddit read, keeping one short line.
- Decided without a PM: SLICE-036 asks one feed address at most once per refresh; old Reddit is a second address for the same feed, read at most once, so INV-04 bounds a subreddit to two requests and about 30 seconds of waiting.
- Decided without a PM: an item merged from several sources counts as a Reddit item only when the item kept is from a Reddit source.

## Accepted defaults

- None.

## Open questions

- None.
