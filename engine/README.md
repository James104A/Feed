# feed-engine

The Python half of Feed. It reads `../feeds.yaml` and `../interests.md`, fetches sources, cleans and scores items, and writes `site/data/feed.json` for the web app.

```bash
cd engine
uv sync
uv run pytest           # tests (fixtures only; no network)
uv run ruff check .     # lint
uv run feed-engine --help
```
