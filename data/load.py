"""Build data/olist.duckdb from the raw CSVs, one schema per bounded context."""
from pathlib import Path

import duckdb

HERE = Path(__file__).parent
RAW = HERE / "raw"
DB = HERE / "olist.duckdb"

BR = "brazilian-ecommerce"
MF = "marketing-funnel"

# schema -> {table: csv path relative to data/raw}
LAYOUT = {
    "acquisition": {
        "marketing_qualified_leads": f"{MF}/olist_marketing_qualified_leads_dataset.csv",
        "closed_deals": f"{MF}/olist_closed_deals_dataset.csv",
    },
    "sellers": {"sellers": f"{BR}/olist_sellers_dataset.csv"},
    "catalog": {
        "products": f"{BR}/olist_products_dataset.csv",
        "product_category_name_translation": f"{BR}/product_category_name_translation.csv",
    },
    "ordering": {
        "orders": f"{BR}/olist_orders_dataset.csv",
        "order_items": f"{BR}/olist_order_items_dataset.csv",
        "order_payments": f"{BR}/olist_order_payments_dataset.csv",
        "customers": f"{BR}/olist_customers_dataset.csv",
    },
    "feedback": {"order_reviews": f"{BR}/olist_order_reviews_dataset.csv"},
    "reference": {"geolocation": f"{BR}/olist_geolocation_dataset.csv"},
}


def main() -> None:
    if DB.exists():
        DB.unlink()
    con = duckdb.connect(str(DB))
    for schema, tables in LAYOUT.items():
        con.execute(f"CREATE SCHEMA {schema}")
        for table, rel in tables.items():
            csv = (RAW / rel).as_posix()
            con.execute(
                f"CREATE TABLE {schema}.{table} AS "
                f"SELECT * FROM read_csv('{csv}', header=true, auto_detect=true)"
            )
            n = con.execute(f"SELECT count(*) FROM {schema}.{table}").fetchone()[0]
            print(f"{schema}.{table}: {n:,} rows")
    con.close()


if __name__ == "__main__":
    main()
