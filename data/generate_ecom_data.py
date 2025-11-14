import argparse
import csv
import random
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Iterable, List, Sequence

from faker import Faker


faker = Faker()


def _write_csv(path: Path, headers: Sequence[str], rows: Iterable[Dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=headers)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def _generate_customers(count: int) -> List[Dict[str, object]]:
    customers = []
    for idx in range(1, count + 1):
        first_name = faker.first_name()
        last_name = faker.last_name()
        customers.append(
            {
                "customer_id": f"C{idx:06d}",
                "first_name": first_name,
                "last_name": last_name,
                "email": faker.unique.safe_email(),
                "phone": faker.phone_number(),
                "street": faker.street_address(),
                "city": faker.city(),
                "state": faker.state_abbr(),
                "postal_code": faker.postcode(),
                "country": faker.country(),
                "signup_date": faker.date_between(start_date="-3y", end_date="today").isoformat(),
            }
        )
    return customers


def _generate_products(count: int) -> List[Dict[str, object]]:
    categories = [
        "Electronics",
        "Home",
        "Kitchen",
        "Outdoors",
        "Sports",
        "Automotive",
        "Beauty",
        "Toys",
    ]
    products = []
    for idx in range(1, count + 1):
        price = round(random.uniform(5, 500), 2)
        cost = round(price * random.uniform(0.4, 0.8), 2)
        products.append(
            {
                "product_id": f"P{idx:06d}",
                "name": faker.catch_phrase(),
                "category": random.choice(categories),
                "price": price,
                "cost": cost,
                "is_active": random.choice([True, True, True, False]),
                "created_at": faker.date_between(start_date="-4y", end_date="today").isoformat(),
            }
        )
    return products


def _generate_orders(count: int, customers: Sequence[Dict[str, object]]) -> List[Dict[str, object]]:
    statuses = ["pending", "processing", "shipped", "delivered", "cancelled", "returned"]
    orders = []
    for idx in range(1, count + 1):
        customer = random.choice(customers)
        order_date = faker.date_time_between(start_date="-2y", end_date="now")
        shipping_cost = round(random.uniform(0, 25), 2)
        discount_amount = round(random.choice([0, 0, 5, 10, 15, 20]), 2)
        orders.append(
            {
                "order_id": f"O{idx:06d}",
                "customer_id": customer["customer_id"],
                "order_date": order_date.isoformat(timespec="seconds"),
                "status": random.choices(statuses, weights=[4, 5, 6, 8, 1, 1])[0],
                "shipping_cost": shipping_cost,
                "discount_amount": discount_amount,
                "order_total": 0.0,  # updated after generating line items
            }
        )
    return orders


def _generate_order_items(
    orders: Sequence[Dict[str, object]],
    products: Sequence[Dict[str, object]],
    min_items: int = 1,
    max_items: int = 5,
) -> List[Dict[str, object]]:
    product_lookup = {p["product_id"]: p for p in products}
    items: List[Dict[str, object]] = []
    totals = defaultdict(float)

    for order in orders:
        num_items = random.randint(min_items, max_items)
        for line_num in range(1, num_items + 1):
            product = random.choice(products)
            quantity = random.randint(1, 4)
            unit_price = product["price"]
            line_total = round(quantity * unit_price, 2)
            totals[order["order_id"]] += line_total
            items.append(
                {
                    "order_item_id": f"OI{order['order_id'][1:]}{line_num:02d}",
                    "order_id": order["order_id"],
                    "product_id": product["product_id"],
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "line_total": line_total,
                }
            )

    for order in orders:
        merchandise_total = totals[order["order_id"]]
        order["order_total"] = round(
            merchandise_total + order["shipping_cost"] - order["discount_amount"], 2
        )

    return items


def _generate_payments(orders: Sequence[Dict[str, object]]) -> List[Dict[str, object]]:
    payments: List[Dict[str, object]] = []
    for order in orders:
        order_total = max(order["order_total"], 0)
        if order_total == 0:
            continue
        paid_amount = round(order_total * random.uniform(0.6, 1.0), 2)
        status = "paid" if paid_amount >= order_total else random.choice(["partial", "refunded"])
        payments.append(
            {
                "payment_id": f"PM{order['order_id'][1:]}",
                "order_id": order["order_id"],
                "payment_method": random.choice(["card", "paypal", "bank_transfer", "gift_card"]),
                "amount": paid_amount,
                "currency": "USD",
                "payment_status": status,
                "processed_at": (
                    datetime.fromisoformat(order["order_date"]) + timedelta(hours=random.randint(1, 72))
                ).isoformat(timespec="seconds"),
            }
        )
    return payments


def generate_dataset(
    output_dir: Path,
    num_customers: int,
    num_products: int,
    num_orders: int,
) -> None:
    customers = _generate_customers(num_customers)
    products = _generate_products(num_products)
    orders = _generate_orders(num_orders, customers)
    order_items = _generate_order_items(orders, products)
    payments = _generate_payments(orders)

    files = {
        "customers.csv": (
            [
                "customer_id",
                "first_name",
                "last_name",
                "email",
                "phone",
                "street",
                "city",
                "state",
                "postal_code",
                "country",
                "signup_date",
            ],
            customers,
        ),
        "products.csv": (
            ["product_id", "name", "category", "price", "cost", "is_active", "created_at"],
            products,
        ),
        "orders.csv": (
            ["order_id", "customer_id", "order_date", "status", "shipping_cost", "discount_amount", "order_total"],
            orders,
        ),
        "order_items.csv": (
            ["order_item_id", "order_id", "product_id", "quantity", "unit_price", "line_total"],
            order_items,
        ),
        "payments.csv": (
            ["payment_id", "order_id", "payment_method", "amount", "currency", "payment_status", "processed_at"],
            payments,
        ),
    }

    for filename, (headers, rows) in files.items():
        _write_csv(output_dir / filename, headers, rows)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate synthetic ecommerce CSV files.")
    parser.add_argument("--customers", type=int, default=500)
    parser.add_argument("--products", type=int, default=200)
    parser.add_argument("--orders", type=int, default=800)
    parser.add_argument("--output", type=Path, default=Path("data/raw"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    generate_dataset(args.output, args.customers, args.products, args.orders)
    print(
        f"Synthetic ecommerce data created in {args.output.resolve()} "
        f"({args.customers} customers, {args.products} products, {args.orders} orders)"
    )


if __name__ == "__main__":
    main()

