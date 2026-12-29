import os
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

import psycopg
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env", encoding="utf-8-sig")
random.seed(42)

PRODUCTS = [
    ("Wireless Mouse", 1999), ("Mechanical Keyboard", 6499),
    ("USB-C Hub", 3499), ("Laptop Stand", 2999),
    ("Webcam", 4599), ("Headphones", 7999),
]
COUNTRIES = ["US", "GB", "DE", "IN", "LK", "AU", "CA", "SG"]

with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
    if conn.execute("select count(*) from customers").fetchone()[0]:
        print("Already seeded")
    else:
        now = datetime.now(timezone.utc)
        products = []
        for name, price in PRODUCTS:
            pid = conn.execute(
                "insert into products (name, price_cents, stock) values (%s, %s, %s) returning id",
                (name, price, 500),
            ).fetchone()[0]
            products.append((pid, price))

        customers = []
        for i in range(1, 201):
            joined = now - timedelta(minutes=random.randint(0, 90 * 24 * 60))
            cid = conn.execute(
                "insert into customers (email, country, created_at) values (%s, %s, %s) returning id",
                (f"customer{i}@example.com", random.choice(COUNTRIES), joined),
            ).fetchone()[0]
            customers.append((cid, joined))

        for _ in range(600):
            cid, joined = random.choice(customers)
            ordered = joined + (now - joined) * random.random()
            items = [(p, price, random.randint(1, 3))
                     for p, price in random.sample(products, random.randint(1, 3))]
            total = sum(price * qty for _, price, qty in items)
            oid = conn.execute(
                "insert into orders (customer_id, total_cents, created_at) values (%s, %s, %s) returning id",
                (cid, total, ordered),
            ).fetchone()[0]
            for pid, price, qty in items:
                conn.execute(
                    "insert into order_items (order_id, product_id, quantity, unit_price_cents) values (%s, %s, %s, %s)",
                    (oid, pid, qty, price),
                )

    for table in ["products", "customers", "orders"]:
        print(table, conn.execute(f"select count(*) from {table}").fetchone()[0])
