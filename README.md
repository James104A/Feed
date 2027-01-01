# Feed

A personal, home-screen reading feed that replaces Instagram/Reddit scrolling: the best and newest from sources I trust, reshuffled all day, with a clear bottom.

- **Product docs:** [brief](docs/product-brief.md) · [PRD](docs/prd.md) · [architecture](docs/architecture.md) · [epics](docs/epics.md) · [ADRs](docs/adr/)
- **Edit what you see:** [`feeds.yaml`](feeds.yaml) (sources by topic) and [`interests.md`](interests.md) (your taste, in plain English)
- **How it runs:** GitHub Actions rebuilds the feed about every 30 minutes and publishes it to GitHub Pages. No servers.
- **Refresh on demand:** the "Get new stories" button, once it is [set up](docs/refresh-on-demand.md)

## Layout

| Folder | What |
|---|---|
| `engine/` | Python: fetch → clean → score (Claude) → rank → `feed.json` |
| `web/` | React + Vite + Tailwind + shadcn/ui home-screen web app |
| `contracts/` | `feed.schema.json`, the contract between them |
| `.github/workflows/` | CI, the scheduled refresh, feed validation |

## Developing

```bash
make setup   # install engine (uv) and web (npm) dependencies
make test    # all tests (fixtures only, no network, no secrets)
make lint    # ruff + mypy + eslint + prettier
make build   # compile engine, build web, check the size budget
make e2e     # phone-sized browser smoke test
```

This project is built with the [MACH](https://github.com/swiftj/mach-harness) software factory. See `CLAUDE.md`.
