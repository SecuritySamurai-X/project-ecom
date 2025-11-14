# Synthetic E‑commerce project

Develop with Cursor (A-SDLC) exercise by generating synthetic e-commerce CSVs, loading them into SQLite, and running an analytical SQL query.

## Prerequisites

- Python 3.10+
- `pip` for dependency installation
- Optional: `sqlite3` CLI for inspecting the database

Install dependencies once:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 1. Generate Synthetic Data

```
python data/generate_ecom_data.py --customers 500 --products 200 --orders 800
```

CSV files are written under `data/raw/`:

- `customers.csv`
- `products.csv`
- `orders.csv`
- `order_items.csv`
- `payments.csv`

### data/
  raw/
  generate_ecom_data.py
db/
  ingest.py
  ecom.db   (optional – see below)
queries/
  revenue_report.sql
requirements.txt
README.md

### Prompt used in Cursor

```
Create data/generate_ecom_data.py that uses Faker to build five CSVs
(customers, products, orders, order_items, payments). The script should accept
--customers/--products/--orders arguments, ensure referential integrity, keep
data under data/raw/, and print a completion summary.
```

## 2. Ingest CSVs into SQLite

```
python db/ingest.py --data-dir data/raw --database db/ecom.db
```

The script rebuilds the schema, enforces foreign keys, and prints row counts.

### Prompt used in Cursor

```
Create db/ingest.py that connects to SQLite (db/ecom.db), recreates tables for
customers/products/orders/order_items/payments with appropriate types and FKs,
and bulk-loads the CSVs from data/raw. Include CLI args and a friendly summary.
```

## 3. Run the Analytics Query

```
sqlite3 db/ecom.db ".read queries/revenue_report.sql"
```

The query joins all tables to produce per-customer revenue, item counts, and first/last order dates (top 25 customers by gross sales).

### Prompt used in Cursor

```
Write queries/revenue_report.sql that joins customers→orders→order_items→
products→payments and returns customer_id, name, order_count, total_items,
gross_sales, net_paid, first_order_date, last_order_date ordered by gross sales.
```

## 4. Push to GitHub

```
git init
git add .
git commit -m "Add synthetic ecommerce data pipeline"
git remote add origin https://github.com/<user>/synthetic-ecom.git
git push -u origin main
```

## Optional Convenience

- Add `Makefile` targets (`data`, `ingest`, `report`) if desired
- Extend with dashboards or API layer using the same SQLite DB

