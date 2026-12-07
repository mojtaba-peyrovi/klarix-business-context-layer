# Klarix Business Context Layer

A series on giving agents the business context they need, built on the public Olist e-commerce datasets.

| Part | Topic | Status |
|---|---|---|
| [01 Domain model](01-domain-model/) | EventStorming, context map, canvases, glossary, `business-map.yaml` | In progress |
| [02 Context engineering](02-context-engineering/) | | Not started |
| [03 MCP server](03-mcp-server/) | | Not started |
| [04 Identity](04-identity/) | | Not started |
| [05 Scorecard](05-scorecard/) | | Not started |

## Setup

```bash
uv sync
git config core.hooksPath .githooks   # enables the commit-msg hook
uv run python data/download.py
uv run python data/load.py
```

## Data

The Olist datasets are not included. See [data/README.md](data/README.md) for source, licence and download steps.

## Licence

Code: MIT. Data: CC BY-NC-SA 4.0 (Olist), not redistributed here.
