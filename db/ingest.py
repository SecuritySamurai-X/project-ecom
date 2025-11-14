import argparse
import sqlite3
from pathlib import Path
from typing import Dict

import pandas as pd

TABLES_SQL: Dict[str, str] = {
    "customers": """
        CREATE TABLE customers (
            customer_id TEXT PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            street TEXT,
            city TEXT,
            state TEXT,
            postal_code TEXT,
            country TEXT,
            signup_date TEXT
        );
    """,
    "products": """
        CREATE TABLE products (
            product_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT,
            price REAL NOT NULL,
            cost REAL NOT NULL,
            is_active INTEGER NOT NULL,
            created_at TEXT
        );
    """,
    "orders": """
        CREATE TABLE orders (
            order_id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL REFERENCES customers(customer_id),
            order_date TEXT NOT NULL,
            status TEXT NOT NULL,
            shipping_cost REAL NOT NULL,
            discount_amount REAL NOT NULL,
            order_total REAL NOT NULL
        );
    """,
    "order_items": """
        CREATE TABLE order_items (
            order_item_id TEXT PRIMARY KEY,
            order_id TEXT NOT NULL REFERENCES orders(order_id),
            product_id TEXT NOT NULL REFERENCES products(product_id),
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            line_total REAL NOT NULL
        );
    """,
    "payments": """
        CREATE TABLE payments (
            payment_id TEXT PRIMARY KEY,
            order_id TEXT NOT NULL REFERENCES orders(order_id),
            payment_method TEXT NOT NULL,
            amount REAL NOT NULL,
            currency TEXT NOT NULL,
            payment_status TEXT NOT NULL,
            processed_at TEXT NOT NULL
        );
    """,
}


def reset_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        PRAGMA foreign_keys = OFF;
        DROP TABLE IF EXISTS payments;
        DROP TABLE IF EXISTS order_items;
        DROP TABLE IF EXISTS orders;
        DROP TABLE IF EXISTS products;
        DROP TABLE IF EXISTS customers;
        PRAGMA foreign_keys = ON;
        """
    )
    for ddl in TABLES_SQL.values():
        conn.execute(ddl)
    conn.commit()


def load_table(conn: sqlite3.Connection, data_dir: Path, table: str) -> int:
    csv_path = data_dir / f"{table}.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"Missing file: {csv_path}")
    df = pd.read_csv(csv_path)
    if table == "products":
        df["is_active"] = df["is_active"].astype(int)
    df.to_sql(table, conn, if_exists="append", index=False)
    conn.commit()
    return len(df.index)


def ingest(data_dir: Path, database_path: Path) -> None:
    data_dir = data_dir.resolve()
    database_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(database_path)
    try:
        reset_schema(conn)
        totals = {}
        for table in ["customers", "products", "orders", "order_items", "payments"]:
            totals[table] = load_table(conn, data_dir, table)
        print(f"Loaded database at {database_path}")
        for name, count in totals.items():
            print(f"- {name}: {count} rows")
    finally:
        conn.close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Ingest ecommerce CSVs into SQLite.")
    parser.add_argument("--data-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--database", type=Path, default=Path("db/ecom.db"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    ingest(args.data_dir, args.database)


if __name__ == "__main__":
    main()

