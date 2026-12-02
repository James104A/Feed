# SLICE-012: My subreddits' best posts are in the feed

> Epic: Reddit, safely (EPIC-004). Slice issue: none.

## Summary

- **Actor:** Reader
- **Trigger:** A feed refresh reaches a Reddit source on the reader's list
- **Outcome:** The day's top posts from each listed subreddit are in the feed, or the source is marked failing without stopping the refresh

## Scope

### In scope

- Fetching each listed subreddit's top posts of the day through Reddit's official access when the reader's Reddit keys are set up
- Taking each post's score, comment count, whether it is a link or text post, its link, its text and its preview picture
- Trying the subreddit's public feed when no keys are set up
- Marking the source failing when both ways are refused

### Out of scope

- Showing text posts in the page without opening Reddit (Deferred to SLICE-013)
- Reddit pictures on cards (Deferred to SLICE-015)

## Preconditions

- The reader's source list names each subreddit as a Reddit source with a topic

## Invariants

- **INV-01:** Automated checks MUST NOT contact Reddit.
- **INV-02:** A Reddit post's text MUST be plain text of at most 4,000 characters.

## Functional requirements

- **FR-01:** [Optional feature] Where the reader's Reddit keys are set up, the system SHALL fetch each listed subreddit's top posts of the day through Reddit's official access.
- **FR-02:** [Ubiquitous] The system SHALL record for each Reddit post its score, comment count, kind, link, text and preview picture.
- **FR-03:** [State-driven] While no Reddit keys are set up, the system SHALL fetch each listed subreddit's public top-of-day feed.
- **FR-04:** [Unwanted behavior] If Reddit refuses or cannot be reached, then the system SHALL mark that subreddit as failing and continue the refresh.

## Acceptance criteria

### Decision matrix

| Rule | Reddit keys set up | Reddit answers | Expected outcome | Side effects | Covers |
|------|--------------------|----------------|------------------|--------------|--------|
| R1   | Yes                | Yes            | Top posts of the day appear with score, comments and kind | Posts added to the feed | FR-01, FR-02 |
| R2   | No                 | Yes            | Top posts of the day appear from the public feed | Posts added to the feed | FR-03 |
| R3   | -                  | No             | Subreddit listed as failing; the rest of the feed appears | Failure recorded | FR-04 |

### Scenarios

#### AC-01: Posts come in with their details

- **Covers:** FR-01, FR-02, INV-02
- **Given** Reddit keys are set up and a saved example of r/steelers holds a link post scoring 812 with 140 comments and a text post with 6,000 characters of text
- **When** a refresh runs
- **Then** both posts appear with their score, comments and kind, and the text post's text is at most 4,000 plain characters

#### AC-02: No keys falls back to the public feed

- **Covers:** FR-03
- **Given** no Reddit keys and a saved example of r/nfl's public feed with 5 posts
- **When** a refresh runs
- **Then** the 5 posts appear

#### AC-03: A refusal does not stop the refresh

- **Covers:** FR-04
- **Given** Reddit refuses every request and a blog source works
- **When** a refresh runs
- **Then** the subreddit is listed as failing and the blog's items still appear

#### AC-04: Checks never contact Reddit

- **Covers:** INV-01
- **Given** the project's automated checks run
- **When** Reddit fetching is exercised
- **Then** saved examples answer and Reddit is never contacted

## Effects on shipped behaviour

None.

## Dependencies and permissions

- **External dependencies:** Reddit, which supplies the posts (failure: FR-04)
- **Required permissions:** None. Reddit keys belong to the reader's own free app.

## Assumptions

- Reddit access choices come from docs/adr/0008-reddit-api-with-rss-fallback-and-escape-proof-links.md.

## Accepted defaults

- Reddit post text capped at 4,000 characters (INV-02).

## Open questions

- None.
