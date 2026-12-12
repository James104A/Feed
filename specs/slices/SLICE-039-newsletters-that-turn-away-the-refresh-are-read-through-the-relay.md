# SLICE-039: Newsletters that turn away the refresh are read through the relay

## Summary

- **Actor:** Reader
- **Trigger:** A feed refresh, or the weekly link check, reads a source the reader has marked to be read through Feed's relay, such as the substack.com newsletters stealing-signals, clouded-judgement and fintech-business-weekly
- **Outcome:** Each marked source is read through Feed's own relay on its Vercel site, which asks only for feed links on its fixed list, so the three newsletters' items appear in the feed again; a relayed source that still cannot be read is listed as failing with the same one-line reason a direct read gives, and the refresh completes from the other sources

## Scope

### In scope

- A relay on Feed's own site that, asked for a link on its fixed list of allowed feeds, asks that link's host once for its feed the way the refresh does and passes the host's answer back unchanged, and refuses every other request
- An optional per-source setting in the source list, relay: true, and a setting relay_url naming the relay's address, both checked like the other settings with plain-English problems that name the line
- Reading a source marked relay: true through the relay, in a refresh and in the weekly link check, and judging the answer exactly as a direct read is judged (same reading, the same 5 MB and 15-second limits, the same one-line reasons)
- Marking stealing-signals, clouded-judgement and fintech-business-weekly relay: true, with the relay's list holding exactly their three links
- A project check that fails when a source marked relay: true is missing from the relay's list, or the list holds a link no relayed source uses
- Publishing the relay with Feed's site, at the path /api/relay of the same Vercel project, each time the site is published

### Out of scope

- Reading Reddit through the relay or by another route that Reddit does not turn away (Deferred to SLICE-043)

## Preconditions

- LOCAL-031 (SLICE-041) has been merged: Feed's site is published on Vercel as the project "feed", and its publish is built so that a later slice can add server functions under /api/ in the same project
- SLICE-036 has shipped: every feed read asks as a feed reader that prefers RSS, Atom and XML feeds, with the reader identity "Mozilla/5.0 (compatible; feed-engine/<version>; +https://github.com/James104A/Feed)"
- SLICE-026 and SLICE-035 have shipped: a source's answer is never read past 5 MB, a read gives up after 15 seconds, and a failing source is listed with a one-line reason of at most 300 characters that never contains its link
- SLICE-014 has shipped: the settings check reports each problem in the source list in plain English with its line, and a refresh that finds the source list broken uses the last good settings
- "The relay's list of allowed feeds" is a fixed list of exact feed links that is part of the relay itself and changes only through a reviewed change to the project
- "A link on the list" means the requested link is, character for character, one of the links on that list
- "Relayed source" means a source on the source list with relay: true; every other source is read directly from its host as today
- "The relay's address" is the value of relay_url in the source list's settings

## Invariants

- **INV-01:** The relay MUST NOT ask any host for anything other than a link on its list of allowed feeds, matched character for character.
- **INV-02:** The relay's list of allowed feeds MUST be part of the relay itself and MUST NOT be changed by anything a request carries or by any setting outside the project's reviewed files.
- **INV-03:** The relay MUST NOT read more than 5,000,000 bytes of a feed host's answer and MUST NOT spend more than 15 seconds on one request to a feed host.
- **INV-04:** The relay MUST ask a feed host with the reader identity and the feed formats the refresh uses and MUST NOT pass on any sign-in, cookie or other request detail its caller sent.
- **INV-05:** The relay MUST pass back only the feed host's outcome, its feed text and the kind of text it is, and MUST NOT pass back cookies or any other detail the host sent.
- **INV-06:** The relay MUST ask the feed host afresh for every request it accepts and MUST NOT answer from a kept copy.
- **INV-07:** A refresh MUST ask the relay for a relayed source's feed at most once and MUST NOT also ask that source's host directly.
- **INV-08:** The relay MUST NOT hold or need any key, password or sign-in.
- **INV-09:** A refresh MUST NOT use a relay_url that does not start with "https://", is longer than 200 characters, or has a "?", "#" or "@" in it.
- **INV-10:** The relay MUST refuse a requested link longer than 2,048 characters without comparing it to its list.
- **INV-11:** The relay MUST follow at most 5 redirects from an allowed link.
- **INV-12:** The reason a relayed source is listed with MUST be one of the reasons this slice or a shipped slice names and MUST NOT contain any text taken from the relay's answer other than the host's answer number.

## Functional requirements

- **FR-01:** [Optional feature] Where a source on the source list has relay: true, the system SHALL read that source's feed by asking the relay at relay_url for exactly that source's link.
- **FR-02:** [Ubiquitous] The system SHALL read every source without relay: true directly from its host, as it does today.
- **FR-03:** [Event-driven] When the relay passes back a feed host's answer, the system SHALL judge that answer exactly as it judges the same answer read directly from the host.
- **FR-04:** [Event-driven] When the relay receives a request for exactly one link on its list of allowed feeds, the relay SHALL ask that link's host once for its feed as a feed reader and pass the host's answer back unchanged.
- **FR-05:** [Unwanted behavior] If a request reaching the relay asks for anything other than exactly one link on its list of allowed feeds, then the relay SHALL refuse it with "This feed is not on the relay's list." and ask no feed host.
- **FR-06:** [Unwanted behavior] If the relay refuses a source's link as not on its list, then the system SHALL leave the source out and list it as failing with "The relay does not allow this source's link".
- **FR-07:** [Unwanted behavior] If a feed host sends the relay more than 5,000,000 bytes, then the system SHALL leave the source out and list it as failing with "The source sent more than 5 MB".
- **FR-08:** [Unwanted behavior] If a feed host does not finish its answer to the relay within 15 seconds, then the system SHALL leave the source out and list it as failing with "The source timed out after 15 seconds".
- **FR-09:** [Unwanted behavior] If the relay cannot connect to a feed host, then the system SHALL leave the source out and list it as failing with "Could not connect to the source".
- **FR-10:** [Unwanted behavior] If the relay's read of a feed host fails in any other way, including more than 5 redirects, then the system SHALL leave the source out and list it as failing with "The source could not be fetched (relay)".
- **FR-11:** [Unwanted behavior] If the relay itself cannot be reached, does not answer or answers with something other than a feed host's answer or one of its own refusals, then the system SHALL leave each relayed source out and list it with the reason a direct read gives today for that failure.
- **FR-12:** [Event-driven] When the weekly link check runs, the system SHALL check each relayed source through the relay and report it with the reason a refresh would give.
- **FR-13:** [Unwanted behavior] If a source's relay setting is anything other than true or false, then the system SHALL report "<file> line <line>: topics[<topic>].sources[<source>].relay must be true or false".
- **FR-14:** [Unwanted behavior] If a source has relay: true and the source list sets no relay_url, then the system SHALL report "<file> line <line>: source <id> has relay: true but settings.relay_url is not set".
- **FR-15:** [Unwanted behavior] If relay_url is set and does not start with "https://", is longer than 200 characters, or has a "?", "#" or "@" in it, then the system SHALL report "<file> line <line>: relay_url must be an https address of at most 200 characters with no ?, # or @".
- **FR-16:** [Unwanted behavior] If a Reddit source has relay: true, then the system SHALL report "<file> line <line>: source <id> is a Reddit source and cannot be read through the relay".
- **FR-17:** [Unwanted behavior] If a source with relay: true has a link that is not on the relay's list of allowed feeds, then the project's checks SHALL fail with "feeds.yaml: source <id> has relay: true but its link is not on the relay's list of allowed feeds".
- **FR-18:** [Unwanted behavior] If the relay's list of allowed feeds holds a link that no source with relay: true uses, then the project's checks SHALL fail with "The relay's list of allowed feeds holds a link no source with relay: true uses: <link>".
- **FR-19:** [Ubiquitous] The project's source list SHALL mark stealing-signals, clouded-judgement and fintech-business-weekly with relay: true, mark no other source, and set relay_url to the relay's address on Feed's own Vercel site.
- **FR-20:** [Event-driven] When the refresh publishes Feed's site, the system SHALL publish the relay with it at the path "/api/relay" of the same Vercel project.

## Acceptance criteria

### Decision matrix

| Rule | Step (Refresh reads a source / Relay gets a request) | Source has relay true | Link on the relay's list | Feed host answer (Feed / Refused / Not a feed / Over 5 MB / Too slow / Unreachable / Other failure) | Relay reachable | Expected outcome | Side effects | Covers |
|------|------|------|------|------|------|------|------|------|
| R1 | Refresh reads a source | No | - | - | - | Source read directly from its host as today; the relay is not asked | Feed file written as today | FR-02 |
| R2 | Refresh reads a source | Yes | - | - | No | Source listed as failing with the reason a direct read gives for that failure, such as "Could not connect to the source"; refresh completes and other sources still appear | Feed file written without this source | FR-11, INV-07 |
| R3 | Refresh reads a source | Yes | No | - | Yes | Source listed as failing with "The relay does not allow this source's link"; refresh completes and other sources still appear | Feed file written without this source | FR-06, INV-07 |
| R4 | Refresh reads a source | Yes | Yes | Feed | Yes | The source's items appear; the relay was asked once and the source's host was not asked directly | Feed file written with the source's items | FR-01, FR-03, INV-07 |
| R5 | Refresh reads a source | Yes | Yes | Refused | Yes | Source listed as failing with "The source answered with HTTP status <status>"; other sources still appear | Feed file written without this source | FR-03, INV-07 |
| R6 | Refresh reads a source | Yes | Yes | Not a feed | Yes | Source listed as failing with "The source did not return a readable RSS or Atom feed"; other sources still appear | Feed file written without this source | FR-03 |
| R7 | Refresh reads a source | Yes | Yes | Over 5 MB | Yes | Source listed as failing with "The source sent more than 5 MB"; other sources still appear | Feed file written without this source | FR-07 |
| R8 | Refresh reads a source | Yes | Yes | Too slow | Yes | Source listed as failing with "The source timed out after 15 seconds"; other sources still appear | Feed file written without this source | FR-08 |
| R9 | Refresh reads a source | Yes | Yes | Unreachable | Yes | Source listed as failing with "Could not connect to the source"; other sources still appear | Feed file written without this source | FR-09 |
| R10 | Refresh reads a source | Yes | Yes | Other failure | Yes | Source listed as failing with "The source could not be fetched (relay)"; other sources still appear | Feed file written without this source | FR-10, INV-12 |
| R11 | Relay gets a request | - | No | - | - | Refused with "This feed is not on the relay's list." and no feed host is asked | None | FR-05, INV-01, INV-10 |
| R12 | Relay gets a request | - | Yes | Feed or Refused or Not a feed | - | The feed host is asked once with the reader identity and feed formats, and its answer is passed back unchanged | The host's outcome and feed text passed back to the caller | FR-04, INV-04, INV-05, INV-06 |
| R13 | Relay gets a request | - | Yes | Over 5 MB or Too slow or Unreachable or Other failure | - | The relay stops within 5,000,000 bytes and 15 seconds and tells the caller which of the four failures happened, passing back no feed text | The failure passed back to the caller | INV-03, INV-11, FR-07, FR-08, FR-09, FR-10 |

### Scenarios

#### AC-01: A newsletter marked for the relay is read through it

- **Covers:** FR-01, FR-03, INV-07
- **Given** a source "stealing-signals" with the link "https://bengretch.substack.com/feed" and relay: true, and relay_url "https://feed.example.com/api/relay"
- **And** a stand-in for the relay passes back one readable item for that link and a stand-in for bengretch.substack.com refuses every request
- **When** a refresh runs
- **Then** the item from "stealing-signals" is in the feed and the source is not listed as failing
- **And** the relay was asked once, for exactly "https://bengretch.substack.com/feed", with the reader identity and asking for RSS, Atom and XML feeds
- **And** bengretch.substack.com was not asked anything

#### AC-02: The relay passes back an allowed feed unchanged and keeps nothing

- **Covers:** FR-04, INV-04, INV-05, INV-06, INV-08
- **Given** the relay's list holds "https://bengretch.substack.com/feed", no key or setting is given to the relay, and a stand-in for that host serves its feed only to a request with the reader identity that asks for RSS, Atom and XML feeds, and sets a cookie
- **When** a request for that link carrying a cookie and a sign-in reaches the relay twice
- **Then** each time the relay passes back the host's feed text, its outcome and the kind of text unchanged
- **And** the host was asked twice, each time with the reader identity and the feed formats and without the caller's cookie or sign-in
- **And** the host's cookie was not passed back

#### AC-03: The relay refuses everything not on its list and asks no host

- **Covers:** FR-05, INV-01, INV-02, INV-10
- **Given** the relay's list holds "https://bengretch.substack.com/feed"
- **When** requests reach the relay for "https://elsewhere.example.com/feed", for "https://bengretch.substack.com/feed?page=2", for "HTTPS://bengretch.substack.com/feed", with no link, with that link twice, with that link and a list of other links, as a request that sends data instead of asking, and for a link of 3,000 characters
- **Then** each is refused with "This feed is not on the relay's list."
- **And** no host was asked anything

#### AC-04: A relayed source whose link the relay refuses is listed with a clear reason

- **Covers:** FR-06, INV-07
- **Given** a source "new-letter" with relay: true and a link the stand-in relay refuses as not on its list, and "good-blog" read directly with one readable item
- **When** a refresh runs
- **Then** "new-letter" is listed as failing with "The relay does not allow this source's link"
- **And** the item from "good-blog" is in the feed and the feed file is valid

#### AC-05: A host that still refuses through the relay keeps today's reason

- **Covers:** FR-03, INV-07
- **Given** "clouded-judgement" with relay: true, whose host's refusal the stand-in relay passes back as answer 403, and "good-blog" with one readable item
- **When** a refresh runs
- **Then** "clouded-judgement" is listed as failing with "The source answered with HTTP status 403"
- **And** the item from "good-blog" is in the feed
- **And** the relay was asked once for "clouded-judgement" and its host was not asked directly

#### AC-06: A page that is not a feed passed back through the relay keeps today's reason

- **Covers:** FR-03
- **Given** "fintech-business-weekly" with relay: true, for which the stand-in relay passes back a web page asking the visitor to prove they are a person, and "good-blog" with one readable item
- **When** a refresh runs
- **Then** "fintech-business-weekly" is listed as failing with "The source did not return a readable RSS or Atom feed"
- **And** the item from "good-blog" is in the feed

#### AC-07: The relay stops at 5 MB and at 15 seconds

- **Covers:** INV-03, FR-07, FR-08
- **Given** the relay's list holds "https://bengretch.substack.com/feed" and "https://cloudedjudgement.substack.com/feed"
- **And** a stand-in for the first host sends 6,000,000 bytes and a stand-in for the second sends one byte every 2 seconds for 60 seconds
- **When** a request for each link reaches the relay
- **Then** the relay read at most 5,000,000 bytes of the first and told the caller the feed was over 5 MB
- **And** the relay gave up on the second within 15 seconds and told the caller the host was too slow
- **And** neither answer passed back any feed text

#### AC-08: The refresh lists a relayed feed over 5 MB or too slow with today's reasons

- **Covers:** FR-07, FR-08
- **Given** "stealing-signals" and "clouded-judgement" with relay: true, for which the stand-in relay reports over 5 MB and too slow, and "good-blog" with one readable item
- **When** the reader runs the refresh command
- **Then** the command ends successfully and the feed file lists "stealing-signals" as failing with "The source sent more than 5 MB" and "clouded-judgement" with "The source timed out after 15 seconds"
- **And** the item from "good-blog" is in the feed

#### AC-09: The refresh never reads more than 5 MB from the relay itself

- **Covers:** FR-03
- **Given** "stealing-signals" with relay: true, and a stand-in relay that answers with 6,000,000 bytes of feed text
- **When** a refresh runs
- **Then** "stealing-signals" is listed as failing with "The source sent more than 5 MB" and no more than 5,000,001 bytes of the answer were read
- **And** the refresh completes and the feed file is valid

#### AC-10: The relay reports a host it cannot reach and a host that redirects too often

- **Covers:** FR-09, FR-10, INV-11
- **Given** the relay's list holds two links: one whose stand-in host accepts no connection, and one whose stand-in host redirects 6 times in a row
- **When** a request for each link reaches the relay
- **Then** the relay told the caller it could not connect for the first and that the read failed otherwise for the second
- **And** the second host was asked no more than 6 times in all

#### AC-11: The refresh lists unreachable and other relay failures with one-line reasons

- **Covers:** FR-09, FR-10, INV-12
- **Given** "stealing-signals" and "clouded-judgement" with relay: true, for which the stand-in relay reports could not connect and failed otherwise, and "good-blog" with one readable item
- **When** a refresh runs
- **Then** "stealing-signals" is listed as failing with "Could not connect to the source" and "clouded-judgement" with "The source could not be fetched (relay)"
- **And** the item from "good-blog" is in the feed

#### AC-12: Text the relay sends never becomes a reason

- **Covers:** INV-12, FR-11
- **Given** "stealing-signals" with relay: true, for which the stand-in relay answers 502 naming a failure kind it does not define and a 10,000-character message
- **When** a refresh runs
- **Then** "stealing-signals" is listed as failing with "The source answered with HTTP status 502"
- **And** the reason is one line of at most 300 characters and contains neither the message nor the source's link

#### AC-13: When the relay is down the relayed sources fail and the rest of the feed appears

- **Covers:** FR-11, INV-07
- **Given** "stealing-signals", "clouded-judgement" and "fintech-business-weekly" with relay: true, a relay_url whose stand-in accepts no connection, and "go-long" read directly with one readable item
- **When** the reader runs the refresh command
- **Then** the command ends successfully and the feed file lists the three newsletters as failing, each with "Could not connect to the source"
- **And** the item from "go-long" is in the feed
- **And** none of the three newsletters' hosts was asked directly

#### AC-14: Sources without relay are read directly and the relay is not asked for them

- **Covers:** FR-02
- **Given** "go-long" and "net-interest" without relay, each with one readable item, and "stealing-signals" with relay: true
- **When** a refresh runs
- **Then** the items from "go-long" and "net-interest" are in the feed, read directly from their hosts
- **And** the relay was asked only for "https://bengretch.substack.com/feed"

#### AC-15: The weekly link check checks relayed sources through the relay

- **Covers:** FR-12
- **Given** "stealing-signals" with relay: true, for which the stand-in relay passes back a readable feed, and "clouded-judgement" with relay: true, for which it passes back answer 403
- **When** the weekly link check runs
- **Then** "stealing-signals" is reported as working and "clouded-judgement" as failing with "The source answered with HTTP status 403"
- **And** neither host was asked directly

#### AC-16: The settings check reports a relay setting that is not true or false

- **Covers:** FR-13
- **Given** a source list whose source "stealing-signals" has relay: "sometimes" on line 48
- **When** the settings check runs
- **Then** it reports "feeds.yaml line 48: topics[2].sources[2].relay must be true or false"

#### AC-17: The settings check reports a relayed source with no relay address

- **Covers:** FR-14
- **Given** a source list with no relay_url whose source "stealing-signals" has relay: true on line 48
- **When** the settings check runs
- **Then** it reports "feeds.yaml line 48: source stealing-signals has relay: true but settings.relay_url is not set"

#### AC-18: The settings check reports a relay address it will not use

- **Covers:** FR-15, INV-09
- **Given** source lists whose relay_url on line 21 is "http://feed.example.com/api/relay", "https://feed.example.com/api/relay?key=1", "https://user@feed.example.com/api/relay", "https://feed.example.com/api/relay#top", and an address of 201 characters that starts with "https://"
- **When** the settings check runs on each
- **Then** each is reported as "feeds.yaml line 21: relay_url must be an https address of at most 200 characters with no ?, # or @"

#### AC-19: The settings check refuses the relay for a Reddit source

- **Covers:** FR-16
- **Given** a source list whose Reddit source "reddit-steelers" has relay: true on line 31
- **When** the settings check runs
- **Then** it reports "feeds.yaml line 31: source reddit-steelers is a Reddit source and cannot be read through the relay"

#### AC-20: A refresh with a relay address it will not use keeps the last good settings

- **Covers:** INV-09, FR-14
- **Given** last good settings exist, and the source list now has a relay_url of 5,000 characters
- **When** the reader runs the refresh command
- **Then** the command ends successfully using the last good source list, and the status line ends with " · Using last good config"
- **And** no request was sent to the 5,000-character address

#### AC-21: The project's checks fail when a relayed source is missing from the relay's list

- **Covers:** FR-17
- **Given** the project's source list marks "net-interest" relay: true and the relay's list does not hold "https://www.netinterest.co/feed"
- **When** the project's checks run
- **Then** they fail with "feeds.yaml: source net-interest has relay: true but its link is not on the relay's list of allowed feeds"

#### AC-22: The project's checks fail when the relay's list holds a link no relayed source uses

- **Covers:** FR-18
- **Given** the relay's list holds "https://www.oneusefulthing.org/feed" and no source with relay: true uses it
- **When** the project's checks run
- **Then** they fail with "The relay's list of allowed feeds holds a link no source with relay: true uses: https://www.oneusefulthing.org/feed"

#### AC-23: The three newsletters are relayed and the relay's list matches them exactly

- **Covers:** FR-19, INV-02
- **Given** the project's source list and the relay as this slice leaves them
- **When** the project's checks run
- **Then** exactly "stealing-signals", "clouded-judgement" and "fintech-business-weekly" have relay: true, relay_url is set to an address on Feed's Vercel site that starts with "https://", and the relay's list holds exactly "https://bengretch.substack.com/feed", "https://cloudedjudgement.substack.com/feed" and "https://fintechbusinessweekly.substack.com/feed"
- **And** the checks pass

#### AC-24: Each publish of the site carries the relay

- **Covers:** FR-20, INV-08
- **Given** the refresh workflow and the publish as this slice leaves them
- **When** the deployment the publish sends to Vercel is put together from a built site
- **Then** it holds the site and the relay at the path "/api/relay", in the one Vercel project "feed"
- **And** the relay is given no key, password or stored value of any kind

## Effects on shipped behaviour

| Shipped rule | Effect | In this slice | Note |
|---|---|---|---|
| SLICE-001/FR-04 | kept | AC-13 | A relayed source that cannot be read is still left out with a one-line reason and the feed file is still written from the others. |
| SLICE-014/FR-01 | kept | AC-16 | The new relay settings are checked like every other setting, in plain English naming the line. |
| SLICE-014/FR-02 | kept | AC-20 | A source list with a broken relay setting is broken settings, so the last good settings are used. |
| SLICE-014/FR-04 | kept | AC-15 | The weekly link check still reports which links work and which fail; relayed ones are checked through the relay. |
| SLICE-026/FR-04 | kept | AC-08 | A relayed feed over 5 MB is listed with the same reason as a direct one. |
| SLICE-026/INV-03 | kept | AC-09 | The refresh still reads no more than 5 MB of any answer, the relay's included. |
| SLICE-035/INV-02 | kept | AC-12 | A relayed source's reason is still one line of at most 300 characters with no link and no error text. |
| SLICE-036/INV-01 | kept | AC-01 | The request to the relay carries the reader identity, and the relay asks the host with it too. |
| SLICE-036/FR-01 | kept | AC-01 | A relayed source is still asked for as a feed reader. |
| SLICE-036/INV-02 | kept | AC-02 | The relay uses the same identity and feed formats for every feed, whatever the request or settings say. |
| SLICE-036/INV-03 | kept | AC-05 | A relayed feed is asked for once per refresh, through the relay only. |
| SLICE-036/FR-04 | kept | AC-05 | A host that refuses through the relay is listed with the same reason. |
| SLICE-036/FR-05 | kept | AC-06 | A page that is not a feed is listed with the same reason through the relay. |

## Dependencies and permissions

- **External dependencies:** Feed's relay on its Vercel site, which reads the marked feeds (failure: FR-11); the newsletters' hosts, which the relay asks for their feeds (failure: FR-09)
- **Required permissions:** None. The refresh reads with no sign-in, and the relay only reads a fixed list of public feeds and holds no key, so ADR-0013 asks no passcode of it.

## Assumptions

- The ticket names the three newsletters, says substack.com answers the refresh's servers with a refusal even with the feed-reader request, and says a probe on Vercel on 2026-12-12 read all three; Reddit is out of scope because a probe from Vercel was refused (.factory/tickets/LOCAL-030.md).
- ADR-0012 (accepted) settles the design: one relay function in Feed's own Vercel project, a fixed list of exact links kept in the relay itself, the engine's feed-reader request, the 5 MB and 15-second limits, the feed passed back unchanged with its outcome, every other address refused, no secrets, an opt-in relay: true per source, the answer judged exactly like a direct read, the default vercel.app address, and no relay for Reddit (docs/adr/0012-read-feeds-that-block-github-through-a-small-relay-on-vercel.md).
- ADR-0013 (accepted) puts Feed's site on Vercel as the project "feed" in the team "james-frauens-projects", with server functions under api/ on the same address, the relay as api/relay, and no passcode for read-only functions with a fixed list (docs/adr/0013-publish-on-vercel-and-keep-keys-in-server-functions.md).
- The engine's feed read today sends the reader identity and the feed formats, refuses an answer over 5,000,000 bytes with "The source sent more than 5 MB", times out after 15 seconds with "The source timed out after 15 seconds", gives "Could not connect to the source" for a failed connection and "The source answered with HTTP status <status>" for a refusal (engine/src/feed_engine/fetch.py, `read_feed`, `read_url`, `FEED_HEADERS`, `USER_AGENT`, `MAX_SOURCE_BYTES`).
- The weekly link check reads each feed through the same feed read (engine/src/feed_engine/link_check.py, `LinkFetcher`).
- The settings check reports a wrong kind of value as "<field> must be true or false" after "<file> line <line>: ", with the field written as "topics[<topic>].sources[<source>].<setting>" (engine/src/feed_engine/config_check.py, `_KINDS`, `_field`, `_source_list_problems`); a per-source flag such as paywalled is read in engine/src/feed_engine/config.py (`_RawSource`).
- The three newsletters' links today are "https://bengretch.substack.com/feed", "https://cloudedjudgement.substack.com/feed" and "https://fintechbusinessweekly.substack.com/feed" (feeds.yaml).
- Automated checks never use the network (docs/adr/0004-tests-use-fixtures-never-the-network.md), so every host and relay in the scenarios is a stand-in.
- Decided without a PM: the relay's address is a setting, relay_url, in the source list rather than fixed in the engine, because the production vercel.app address is only known once LOCAL-031 has deployed the project, and a setting lets the owner correct it from the GitHub app without a code change; it is bounded (https, at most 200 characters, no "?", "#" or "@") because it comes from the reader's settings.
- Decided without a PM: relay_url in the project's source list is the production address LOCAL-031 records for the "feed" project; if none is recorded when this slice is built, it is "https://feed-james-frauens-projects.vercel.app/api/relay", and the owner confirms or corrects it after the first deployment. A wrong address only leaves the three newsletters failing as they are today.
- Decided without a PM: the project's checks fail in both directions (a relayed source missing from the relay's list, and a listed link no relayed source uses), the strictest reading of "keep the two consistent", so the relay never allows a feed nobody reads.
- Decided without a PM: a Reddit source may not be marked relay: true, because ADR-0012 excludes Reddit and a refusal is stricter than allowing a route known to fail.
- Decided without a PM: when the relay fails, the refresh does not fall back to reading the host directly, because the host is known to refuse the refresh's servers and a second request would break the one-request-per-feed rule (SLICE-036/INV-03).
- Decided without a PM: the relay stops at 5,000,000 bytes and 15 seconds and tells the refresh which limit was hit, so the reader sees the same reasons as a direct read; any other failure at the relay is listed as "The source could not be fetched (relay)", and the relay's own refusal as "The relay does not allow this source's link", so it is not confused with a newsletter's own refusal.
- Decided without a PM: the relay follows at most 5 redirects, refuses requested links over 2,048 characters, passes back only the outcome, the feed text and its kind, and keeps no copy, the strictest readings of "returns the upstream status and body" and "never an open proxy".
- Decided without a PM: the relay's refusal message is "This feed is not on the relay's list.", written in the product's plain voice.
- Decided without a PM: the relay is written in strict TypeScript on Vercel's Node runtime, because ADR-0001 makes strict TypeScript the project's language outside the Python engine, the project already lints, type-checks and tests strict TypeScript (ADR-0002, ADR-0004), and Vercel runs TypeScript functions under api/ directly; a Python function would need a second Python runtime and dependency set on Vercel.
- Decided without a PM: the risk tier is High, because the relay's list is a permission check on a public server function: it alone decides what anyone on the internet can make Feed's site fetch.

## Accepted defaults

- None.

## Open questions

- None.
