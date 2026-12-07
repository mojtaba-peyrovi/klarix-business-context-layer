# Data

Source: Olist, via Kaggle.

- [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (`olistbr/brazilian-ecommerce`)
- [Marketing Funnel by Olist](https://www.kaggle.com/datasets/olistbr/marketing-funnel-olist) (`olistbr/marketing-funnel-olist`)

Licence: CC BY-NC-SA 4.0. Credit: Olist. The raw CSVs are not committed to this repo; the scripts download them.

## Download

1. Create a Kaggle API token and save it as `~/.kaggle/kaggle.json`.
2. `uv run python data/download.py` pulls both datasets into `data/raw/`.
3. `uv run python data/load.py` builds `data/olist.duckdb`.
