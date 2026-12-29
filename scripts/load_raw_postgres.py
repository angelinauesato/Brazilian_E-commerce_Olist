#!/usr/bin/env python3
"""Load the Olist raw CSVs into a Postgres schema (all columns as text).

Usage:
    python scripts/load_raw_postgres.py --data-dir data --dsn postgresql://user:pass@host:port/db
"""
import argparse
import csv
import os
import sys

import psycopg2

FILES = {
    "olist_orders_dataset.csv": "olist_orders",
    "olist_geolocation_dataset.csv": "olist_geolocation",
    "olist_order_items_dataset.csv": "olist_order_items",
    "olist_order_payments_dataset.csv": "olist_order_payments",
    "olist_order_reviews_dataset.csv": "olist_order_reviews",
    "olist_customers_dataset.csv": "olist_customers",
    "olist_products_dataset.csv": "olist_products",
    "olist_sellers_dataset.csv": "olist_sellers",
    "product_category_name_translation.csv": "product_category_name_translation",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--dsn", default=os.environ.get("OLIST_PG_DSN"))
    ap.add_argument("--schema", default="raw_olist")
    args = ap.parse_args()
    if not args.dsn:
        sys.exit("--dsn or OLIST_PG_DSN is required")

    conn = psycopg2.connect(args.dsn)
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute(f"create schema if not exists {args.schema}")

    for csv_name, table in FILES.items():
        path = os.path.join(args.data_dir, csv_name)
        if not os.path.exists(path):
            sys.exit(f"missing {path}")
        with open(path, newline="", encoding="utf-8-sig") as fh:
            header = [c.strip() for c in next(csv.reader(fh))]
        cols = ", ".join(f'"{c}" text' for c in header)
        cur.execute(f"drop table if exists {args.schema}.{table} cascade")
        cur.execute(f"create table {args.schema}.{table} ({cols})")
        with open(path, encoding="utf-8-sig") as fh:
            cur.copy_expert(
                f"copy {args.schema}.{table} from stdin with (format csv, header true)",
                fh,
            )
        cur.execute(f"select count(*) from {args.schema}.{table}")
        print(f"{table}: {cur.fetchone()[0]} rows")


if __name__ == "__main__":
    main()
