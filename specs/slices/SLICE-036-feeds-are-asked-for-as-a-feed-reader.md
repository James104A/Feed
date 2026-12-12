# SLICE-036: Feeds are asked for as a feed reader

## Summary

- **Actor:** Reader
- **Trigger:** A feed refresh, or the weekly link check, asks a source's host for its feed, including a free newsletter on a substack.com address and a subreddit's public feed
- **Outcome:** Every feed is asked for the way feed readers ask for one, naming the formats it accepts and a reader-style identity that still names Feed, so hosts that turn away unknown visitors serve the feed; a source still refused is listed as failing with a one-line reason and the refresh completes from the other sources

## Scope

### In scope

- Asking for every source's feed, in a refresh and in the weekly link check, as a feed reader that prefers RSS, Atom and XML feeds
- Asking for each subreddit's public top-of-day feed the same way, so the Reddit work in a later slice reuses it
- One reader-style identity, "Mozilla/5.0 (compatible; feed-engine/<version>; +https://github.com/James104A/Feed)", on every web request the refresh and the link check make, in place of today's "feed-engine/<version> (personal feed reader)"
- Keeping a source whose host still refuses it, or answers with a page that is not a feed (such as a check that the visitor is a person), listed as failing with today's one-line reason, while the refresh completes from the other sources

### Out of scope

- Reddit read by its public feed as the normal path, with a cap on Reddit's share of the feed (Deferred to SLICE-037)
- Request settings for a single source in the source list, such as its own identity or extra request details (Deferred to SLICE-038)
- Another route to a feed whose host refuses the refresh's servers whatever the request says, such as reading it through a feed proxy, or dropping the source (Deferred to SLICE-039)

## Preconditions

- SLICE-001 has shipped: a source that cannot be reached or read is left out, listed as failing with a one-line reason, and the feed file is still written from the other sources
- SLICE-012 has shipped: with no Reddit keys set up, each subreddit's public top-of-day feed is read, and a subreddit Reddit refuses is listed as failing
- SLICE-014 has shipped: the weekly link check tries every feed link and reports which work and which fail
- SLICE-035 has shipped: a source whose read fails for a reason the web reader reports today keeps that reason
- "Asked for as a feed reader" means the request says which feed formats the refresh prefers (RSS, Atom and XML feeds first, anything else after them) and carries the reader identity
- "The reader identity" is "Mozilla/5.0 (compatible; feed-engine/<version>; +https://github.com/James104A/Feed)", with the version of the feed engine that runs as its version
- "A host refuses" means it answers with anything other than the feed it was asked for, such as turning the request away or asking it to slow down
- "A page that is not a feed" means the host answers as if it succeeded but with something that is not a readable RSS or Atom feed, such as a check that the visitor is a person
- Feed reads are a source's feed in a refresh, a source's feed in the weekly link check, and a subreddit's public feed; every other web request (an article page read for its picture, the Reddit sign-in and the Reddit listing) is not a feed read

## Invariants

- **INV-01:** Every web request a refresh or the weekly link check makes MUST carry the reader identity "Mozilla/5.0 (compatible; feed-engine/<version>; +https://github.com/James104A/Feed)", with the running engine's version as its version.
- **INV-02:** The reader identity and the feed formats asked for MUST be the same for every source and MUST NOT depend on the source list or any other setting the reader edits.
- **INV-03:** A refresh MUST NOT ask any one feed address for its feed more than once, even when its host refuses it.
- **INV-04:** A web request that is not a feed read MUST NOT ask for feed formats.

## Functional requirements

- **FR-01:** [Ubiquitous] The system SHALL ask for each source's feed, in a refresh and in the weekly link check, as a feed reader that prefers RSS, Atom and XML feeds.
- **FR-02:** [Ubiquitous] The system SHALL ask for each subreddit's public top-of-day feed as a feed reader that prefers RSS, Atom and XML feeds.
- **FR-03:** [Ubiquitous] The system SHALL send each article page read, Reddit sign-in and Reddit listing read with the reader identity and as it sends them today otherwise.
- **FR-04:** [Unwanted behavior] If a source's host refuses the feed request, then the system SHALL leave that source out and list it as failing with "The source answered with HTTP status <status>".
- **FR-05:** [Unwanted behavior] If a source's host answers the feed request with a page that is not a feed, then the system SHALL leave that source out and list it as failing with "The source did not return a readable RSS or Atom feed".
- **FR-06:** [Unwanted behavior] If Reddit refuses a subreddit's public feed request or answers it with a page that is not a feed, then the system SHALL list the subreddit as failing with "Reddit refused or could not be reached: <reason>".
- **FR-07:** [Event-driven] When a source or a subreddit has been listed as failing, the system SHALL go on reading the remaining sources and write the feed file from them.

## Acceptance criteria

### Decision matrix

| Rule | Request (Source feed / Subreddit public feed / Other web request) | Host answer (Feed / Refused / Not a feed) | Expected outcome | Side effects | Covers |
|------|-------------------------------------------------------------------|-------------------------------------------|------------------|--------------|--------|
| R1   | Source feed                                                       | Feed                                      | The source's items appear; it was asked for as a feed reader with the reader identity | Feed file written with the source's items | FR-01, INV-01, INV-02 |
| R2   | Source feed                                                       | Refused                                   | Source listed as failing with "The source answered with HTTP status <status>"; refresh completes and other sources still appear | Feed file written without this source | FR-04, FR-07, INV-03 |
| R3   | Source feed                                                       | Not a feed                                | Source listed as failing with "The source did not return a readable RSS or Atom feed"; refresh completes and other sources still appear | Feed file written without this source | FR-05, FR-07, INV-03 |
| R4   | Subreddit public feed                                             | Feed                                      | The subreddit's posts appear; its feed was asked for as a feed reader with the reader identity | Feed file written with the subreddit's posts | FR-02, INV-01, INV-02 |
| R5   | Subreddit public feed                                             | Refused or Not a feed                     | Subreddit listed as failing with "Reddit refused or could not be reached: <reason>"; refresh completes and other sources still appear | Feed file written without this subreddit | FR-06, FR-07, INV-03 |
| R6   | Other web request                                                 | -                                         | The request carries the reader identity, asks for no feed formats, and its result is used as it is today | Whatever the request is used for today, unchanged | FR-03, INV-01, INV-04 |

### Scenarios

#### AC-01: A newsletter whose host serves only feed readers is read

- **Covers:** FR-01, INV-01, INV-02
- **Given** a source "stealing-signals" whose link is "https://bengretch.substack.com/feed"
- **And** its host, a stand-in for the web, serves one readable item only to a request that asks for RSS, Atom and XML feeds and carries the reader identity, and refuses any other request
- **When** a refresh runs
- **Then** the item from "stealing-signals" is in the feed and the source is not listed as failing
- **And** the request for its feed carried "Mozilla/5.0 (compatible; feed-engine/<version>; +https://github.com/James104A/Feed)" with the engine's version and asked for RSS, Atom and XML feeds

#### AC-02: A source its host turns away stays failing and the refresh completes

- **Covers:** FR-04, FR-07, INV-03
- **Given** a source "clouded-judgement" whose host turns away every request, and a source "good-blog" with one readable item
- **When** a refresh runs
- **Then** "clouded-judgement" is listed as failing with "The source answered with HTTP status 403"
- **And** the item from "good-blog" is in the feed and the feed file is valid
- **And** the host of "clouded-judgement" was asked for its feed once

#### AC-03: A source whose host asks the refresh to slow down stays failing

- **Covers:** FR-04, FR-07, INV-03
- **Given** a source "fintech-business-weekly" whose host answers every request by asking it to slow down, and the same "good-blog"
- **When** a refresh runs
- **Then** "fintech-business-weekly" is listed as failing with "The source answered with HTTP status 429"
- **And** the item from "good-blog" is in the feed
- **And** the host of "fintech-business-weekly" was asked for its feed once

#### AC-04: A source that answers with a check that the visitor is a person stays failing

- **Covers:** FR-05, FR-07, INV-03
- **Given** a source "clouded-judgement" whose host answers as if it succeeded with a web page asking the visitor to prove they are a person, and the same "good-blog"
- **When** a refresh runs
- **Then** "clouded-judgement" is listed as failing with "The source did not return a readable RSS or Atom feed"
- **And** the item from "good-blog" is in the feed and the feed file is valid

#### AC-05: A subreddit's public feed is asked for as a feed reader

- **Covers:** FR-02, INV-01, INV-02
- **Given** no Reddit keys are set up and a Reddit source for the subreddit "steelers"
- **And** a stand-in for Reddit serves the subreddit's public feed with one post only to a request that asks for RSS, Atom and XML feeds and carries the reader identity
- **When** a refresh runs with the Reddit reader on
- **Then** the post from "steelers" is in the feed and the subreddit is not listed as failing
- **And** the request for the public feed carried the reader identity and asked for RSS, Atom and XML feeds

#### AC-06: A subreddit Reddit turns away stays failing and the refresh completes

- **Covers:** FR-06, FR-07, INV-03
- **Given** no Reddit keys are set up, a Reddit source for the subreddit "steelers" whose public feed Reddit turns away, and the same "good-blog"
- **When** a refresh runs with the Reddit reader on
- **Then** the subreddit is listed as failing with "Reddit refused or could not be reached: The source answered with HTTP status 403"
- **And** the item from "good-blog" is in the feed
- **And** the subreddit's public feed was asked for once

#### AC-07: Requests that are not feed reads carry the identity and ask for no feed formats

- **Covers:** FR-03, INV-01, INV-04
- **Given** a blog source with one item whose article page "https://example.com/post/1" has a preview picture and has never been looked up
- **And** Reddit keys are set up and a Reddit source for the subreddit "steelers" whose sign-in and listing a stand-in for Reddit answers
- **When** a refresh runs with picture lookups and the Reddit reader on
- **Then** the article page read, the Reddit sign-in and the Reddit listing read each carried the reader identity
- **And** none of them asked for feed formats
- **And** the item shows its preview picture and the subreddit's posts are in the feed

#### AC-08: The weekly link check asks as a feed reader and reports a refused link

- **Covers:** FR-01, INV-01
- **Given** a source list with "stealing-signals", whose host serves its feed only to a request asked for as a feed reader, and "clouded-judgement", whose host turns away every request
- **When** the weekly link check runs
- **Then** "stealing-signals" is reported as working
- **And** "clouded-judgement" is reported as failing with "The source answered with HTTP status 403"

#### AC-09: Every source is asked for the same way

- **Covers:** INV-02
- **Given** a source list with two sources on different hosts, "go-long" and "net-interest", each with one readable item
- **When** a refresh runs
- **Then** both feed requests carried the same reader identity and asked for the same feed formats

#### AC-10: The refresh command completes with all three newsletters turned away

- **Covers:** FR-04, FR-07, INV-03
- **Given** a source list with "stealing-signals", "clouded-judgement" and "fintech-business-weekly", whose hosts turn away every request, and "good-blog" with one readable item
- **When** the reader runs the refresh command
- **Then** the command ends successfully and writes a valid feed file holding the item from "good-blog"
- **And** the feed file lists the three newsletters as failing, each with the one-line reason "The source answered with HTTP status 403"

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-001/FR-04 | kept | AC-02 | A source its host refuses is still left out and listed with a one-line reason. |
| SLICE-001/R1 | kept | AC-04 | A source that gives no readable feed is still listed as failing and the other sources still appear. |
| SLICE-001/FR-07 | kept | AC-10 | The feed file still records which sources failed. |
| SLICE-012/FR-03 | kept | AC-05 | With no Reddit keys, each subreddit's public top-of-day feed is still read. |
| SLICE-012/FR-04 | kept | AC-06 | A subreddit Reddit refuses is still listed as failing and the refresh continues. |
| SLICE-012/R3 | kept | AC-06 | The rest of the feed still appears when Reddit cannot be read. |
| SLICE-014/FR-04 | kept | AC-08 | The weekly link check still reports which links work and which fail. |
| SLICE-026/INV-05 | kept | AC-10 | Every reason for a refused source is still one line. |
| SLICE-035/INV-04 | kept | AC-02 | A source the host refuses keeps today's reason, "The source answered with HTTP status <status>". |

## Dependencies and permissions

- **External dependencies:** Source feeds on the web, read for their items (failure: FR-04); Reddit, read for a subreddit's public feed (failure: FR-06)
- **Required permissions:** None. The refresh runs for the reader with no sign-in.

## Assumptions

- The ticket names the three failing newsletters and their links, says four newsletters on their own domains succeeded from the same servers in the same run, and proposes asking for feeds with the formats a feed reader accepts and a reader-style identity that still names feed-engine (.factory/tickets/LOCAL-028.md).
- Today every request carries "feed-engine/<version> (personal feed reader)" and no feed formats, and no source can set its own request details (engine/src/feed_engine/fetch.py, `USER_AGENT` and `_read`; `HttpFetcher.fetch`).
- The feed engine's version is "0.1.0" today (engine/src/feed_engine/__init__.py) and the project's public home is https://github.com/James104A/Feed (the repository's origin remote).
- Today's reasons are "The source answered with HTTP status <status>" for a refusal (engine/src/feed_engine/fetch.py), "The source did not return a readable RSS or Atom feed" for an answer that is not a feed (engine/src/feed_engine/normalize.py), and "Reddit refused or could not be reached: " before the last reason for a subreddit (engine/src/feed_engine/sources/reddit.py).
- The weekly link check reads each feed link through the same web reader as the refresh (engine/src/feed_engine/link_check.py, `LinkFetcher`), and the subreddit public feed is read at "https://www.reddit.com/r/<subreddit>/top/.rss?t=day" (engine/src/feed_engine/sources/reddit.py, `RedditReader.posts`).
- The product promises polite fetching: an identifying user agent and at most one fetch per feed per refresh (docs/prd.md, NFR-7); the new identity still names feed-engine and links to the project, and INV-03 keeps the one fetch.
- Automated checks never use the network (docs/adr/0004-tests-use-fixtures-never-the-network.md) and never contact Reddit (SLICE-012/INV-01), so every scenario's host is a stand-in.
- Decided without a PM: the exact reasons from the live run could not be read, so the slice is written to be right whether substack.com turns the request away, asks it to slow down, or answers with a check that the visitor is a person; in each case the source keeps today's reason and the refresh completes.
- Decided without a PM: one identity and one set of feed formats for every source, with no per-source setting, keeps the slice thin and adds no new value from the reader's settings to bound; per-source settings are deferred to SLICE-038 and taken up only if the live run shows they are needed.
- Decided without a PM: the identity is used on every web request, not only feed reads, because today one identity is used everywhere and a single identity is the simplest polite answer; feed formats are asked for only on feed reads, because article pages and the Reddit sign-in and listing are not feeds (INV-04).
- Decided without a PM: feed formats are preferred, not demanded, so a host that cannot answer in a feed format still answers and the feed parser decides, as it does today.
- Decided without a PM: a refused source is not asked again in the same refresh (INV-03), keeping NFR-7's one fetch per feed per refresh; a retry would also lengthen the refresh.
- Decided without a PM: the subreddit public feed is a feed read and is asked for the same way, so that LOCAL-029 (Reddit by its public feed, with a cap) reuses this change instead of adding its own.
- Decided without a PM: confirming on a live refresh that the three newsletters now succeed, and reading the exact reasons from the earlier run, is the owner's step after merge (the ticket's "Done when"); if substack.com still refuses the refresh's servers whatever the request says, the owner decides the fallback (SLICE-039).

## Accepted defaults

- None.

## Open questions

- None.
