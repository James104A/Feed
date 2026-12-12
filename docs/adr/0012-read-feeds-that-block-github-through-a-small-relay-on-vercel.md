---
status: accepted
decision-makers: James (Feed owner)
date: 2026-12-12
applies-to:
  - topic:integration
  - path:api/relay*
  - path:engine/src/feed_engine/fetch*
  - path:engine/src/feed_engine/config*
---

# Read feeds that block GitHub through a small relay on Vercel

## Context and Problem Statement

Some publishers refuse every request from GitHub Actions' servers by address (HTTP 403), whatever the request headers say. On the first live refreshes (Dec 12, 2026) the three substack.com newsletters (stealing-signals, clouded-judgement, fintech-business-weekly) failed this way even after SLICE-036 sent feed-reader headers. A probe deployed on Vercel the same day read all three feeds with status 200. ADR-0013 moves Feed's publishing to Vercel, so the relay can live beside the site.

## Considered Options

- A relay on Vercel (chosen): free, the owner already has the account, deploys from the repository.
- A Cloudflare Worker: equally small and free, but a new account to create.
- A public third-party proxy (rss2json, allorigins): no setup, but reported blocked by Substack too, and an outside party sees and can alter every feed.
- Drop the sources: no work, but loses three wanted newsletters.

## Decision Outcome

Add a feed relay: one Vercel serverless function, api/relay, in the same Vercel project that publishes Feed's site (ADR-0013), on the owner's free Hobby plan. It fetches only feed addresses on a fixed allowlist kept in the relay's code (exact URLs from feeds.yaml), sends the same feed-reader request as the engine (SLICE-036), caps the body at the engine's 5 MB and 15 s limits, and returns the feed unchanged with its status. Any other address gets 403, so it is never an open proxy. It holds no secrets and needs none. In feeds.yaml a source opts in with relay: true; the engine then reads that source's feed through the relay's address on Feed's own Vercel site and treats the answer exactly like a direct read (same parsing, limits and one-line failure reasons). Sources without relay: true are read directly as today. The relay is not used for Reddit: a probe from Vercel got 429, 403 and a sign-in page, so Reddit stays failing until it can be read another way (ADR-0008).

Settled with the engineer:

- Whether the relay's address should be a custom domain or the default vercel.app address (default recommended).: The default *.vercel.app address of Feed's own Vercel project (ADR-0013), as written; James accepted the ADR as written on 2026-12-12.

### Consequences

- Good: the three Substacks come back with no change to how they are parsed or ranked.
- Good: the relay is reusable for any future source that blocks GitHub, by adding its URL to the allowlist.
- Bad: a second host to keep running; if Vercel is down, relayed sources show as failing and the rest of the feed is unaffected.
- Bad: the allowlist must be updated, through the normal review, when a relayed source is added.

## More Information

See also: [ADR-0013](0013-publish-on-vercel-and-keep-keys-in-server-functions.md).
