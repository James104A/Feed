---
status: proposed
date: 2026-12-22
decision-makers: James (Feed owner)
applies-to:
  - topic:integration
  - path:engine/src/feed_engine/sources/x*
---

# Read X accounts through X's paid API, under a daily limit on posts read

## Context and Problem Statement

The owner wants posts from chosen X accounts in Feed and will spend at most $5 a month. X has no RSS. Its API charges for each post it returns ($0.005 on 2026-12-22, from X's pricing page), and the refresh runs up to 36 times a day.

## Considered Options

- **X's official API, asking only for new posts and keeping them in the engine's state (chosen).**
- The same API with nothing kept. Every refresh would pay again for posts from an earlier UTC day.
- An RSS bridge such as RSSHub or Nitter. These need a signed-in X account or a server, and X blocks them often.

## Decision Outcome

- Each account is one recent search, `from:<handle> -is:retweet -is:reply`, for posts newer than the newest one kept. It asks for no expansions, because X charges for each user or picture added to an answer.
- Posts are kept in `state/items.json` under `x` for 72 hours.
- `settings.x_posts_per_day` (default 32) limits the posts read in one UTC day. A request is made only when the 10 posts it can return still fit. 32 a day is at most 992 posts, or $4.96, in any 31 days, wherever X's billing month starts. The spending limit in X's console is the backstop.
- A read that X may have charged for but that cannot be counted counts as 10 posts.
- When X refuses or cannot be reached, X sources are listed as failing, the posts already kept are still shown, and the rest of the refresh carries on.
- A post is a text item, so a tap opens it inside Feed. "View thread" goes to x.com, which can open the X app.

### Consequences

- The owner needs an X developer account with credits, and the `X_BEARER_TOKEN` secret.
- The text of the kept posts is committed to the `data` branch. The repository is public, so it stays readable in that branch's history after the 72 hours, even if the author deletes the post on X.
- If a refresh reads posts but its state is not saved, those reads are missing from the count. X's own limit covers that case.
- A price change at X needs a new `x_posts_per_day`.

See also: [architecture](../architecture.md).
