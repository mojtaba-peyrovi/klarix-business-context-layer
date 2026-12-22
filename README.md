<p align="center">
  <a href="https://klarix.consulting"><img src="docs/assets/klarix_logo.png" alt="Klarix: Data &amp; AI Consulting" width="300"></a>
</p>

# Klarix Business Context Layer

An AI agent with access to a warehouse can write valid SQL and still give the wrong answer, because nobody told it how the business works. It doesn't know that the sales team says "customer" when it means the seller, that `customer_id` changes with every order, or that a review score belongs to an order and not to a seller. Rules like these usually live in people's heads, chat threads and a few dashboards. This series writes them down in a form an agent can read and a test can check.

It is built on the public Olist datasets from a Brazilian e-commerce marketplace, covering seller acquisition, the catalog, orders and payments, fulfilment and customer reviews. Part 1 models the domain: an EventStorming board, a context map, canvases for six bounded contexts, a glossary that resolves ambiguous terms, a hotspot register, and a `business-map.yaml` whose rules are backed by measured data. Parts 2 to 5 build on that map: context engineering, an MCP server, identity, and a scorecard that tests an agent against it.

> **Want an AI agent to answer questions about your business without guessing?** I'm Mojtaba Peyrovi,
> and this is the kind of work I do at Klarix: modernizing BI stacks and giving them AI that
> understands the business. If you want to know which business rules your own data is missing
> before an agent starts answering from it, start with a free Gap Review.
>
> <a href="https://klarix.consulting"><img src="https://img.shields.io/badge/klarix.consulting-3d5afe?style=for-the-badge" alt="Visit klarix.consulting"></a>
> <a href="https://klarix.consulting/pricing#gap-review"><img src="https://img.shields.io/badge/Book_a_free_Gap_Review-0f1b2d?style=for-the-badge" alt="Book a free Gap Review"></a>
> <a href="https://klarix.consulting/readiness-check"><img src="https://img.shields.io/badge/Take_the_Readiness_Check-dce2ff?style=for-the-badge" alt="Take the Readiness Check"></a>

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
