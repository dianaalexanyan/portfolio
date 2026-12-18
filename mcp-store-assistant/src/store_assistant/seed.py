"""Create a synthetic store database. Everything in it is invented.

The generator uses a fixed random seed, so every run gives the same data and
the numbers in the README can be reproduced.
"""

from __future__ import annotations

import argparse
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

START = date(2026, 7, 1)
DAYS = 92  # 1 July - 30 September 2026

# name, category, price, unit cost, units in stock, relative demand
PRODUCTS = [
    ("Linen shirt", "Clothing", 49.0, 21.0, 140, 9),
    ("Denim jacket", "Clothing", 89.0, 47.0, 35, 5),
    ("Cotton T-shirt", "Clothing", 19.0, 7.5, 60, 16),
    ("Wool sweater", "Clothing", 79.0, 38.0, 210, 2),
    ("Canvas sneakers", "Shoes", 65.0, 36.0, 48, 8),
    ("Leather boots", "Shoes", 139.0, 88.0, 90, 3),
    ("Running shoes", "Shoes", 99.0, 71.0, 22, 7),
    ("Tote bag", "Accessories", 29.0, 9.0, 300, 7),
    ("Leather belt", "Accessories", 35.0, 12.0, 75, 4),
    ("Sunglasses", "Accessories", 45.0, 14.0, 18, 6),
]

# name, channel, daily budget, revenue earned per 1 of spend (average)
CAMPAIGNS = [
    ("Summer prospecting", "Meta Ads", 120.0, 1.3),
    ("Cart retargeting", "Meta Ads", 45.0, 5.2),
    ("Brand search", "Google Ads", 30.0, 6.4),
    ("Influencer video", "TikTok Ads", 80.0, 0.7),
]

SCHEMA = """
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY,
    name       TEXT NOT NULL,
    category   TEXT NOT NULL,
    price      REAL NOT NULL,
    unit_cost  REAL NOT NULL,
    stock      INTEGER NOT NULL
);
CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    full_name   TEXT NOT NULL,
    email       TEXT NOT NULL
);
CREATE TABLE orders (
    order_id    INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers,
    order_date  TEXT NOT NULL,
    status      TEXT NOT NULL CHECK (status IN ('completed', 'refunded'))
);
CREATE TABLE order_items (
    order_id   INTEGER NOT NULL REFERENCES orders,
    product_id INTEGER NOT NULL REFERENCES products,
    quantity   INTEGER NOT NULL,
    unit_price REAL NOT NULL,
    PRIMARY KEY (order_id, product_id)
);
CREATE TABLE ad_spend (
    spend_date         TEXT NOT NULL,
    campaign           TEXT NOT NULL,
    channel            TEXT NOT NULL,
    spend              REAL NOT NULL,
    clicks             INTEGER NOT NULL,
    attributed_revenue REAL NOT NULL,
    PRIMARY KEY (spend_date, campaign)
);
CREATE INDEX idx_orders_date ON orders (order_date);
"""


def create_database(path: str | Path) -> Path:
    """Build the database at `path`, replacing any file already there."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)
    rng = random.Random(7)

    conn = sqlite3.connect(path)
    try:
        conn.executescript(SCHEMA)
        conn.executemany(
            "INSERT INTO products VALUES (?, ?, ?, ?, ?, ?)",
            [(i, *p[:5]) for i, p in enumerate(PRODUCTS, start=1)],
        )
        conn.executemany(
            "INSERT INTO customers VALUES (?, ?, ?)",
            [(i, f"Customer {i}", f"customer{i}@example.com") for i in range(1, 401)],
        )

        order_id = 0
        weights = [p[5] for p in PRODUCTS]
        for offset in range(DAYS):
            day = START + timedelta(days=offset)
            weekend = 1.35 if day.weekday() >= 5 else 1.0
            for _ in range(round(rng.uniform(7, 14) * weekend)):
                order_id += 1
                status = "refunded" if rng.random() < 0.07 else "completed"
                conn.execute(
                    "INSERT INTO orders VALUES (?, ?, ?, ?)",
                    (order_id, rng.randint(1, 400), day.isoformat(), status),
                )
                picked = set(
                    rng.choices(range(len(PRODUCTS)), weights, k=rng.choice([1, 1, 2, 3]))
                )
                for index in sorted(picked):
                    conn.execute(
                        "INSERT INTO order_items VALUES (?, ?, ?, ?)",
                        (order_id, index + 1, rng.choice([1, 1, 1, 2]), PRODUCTS[index][2]),
                    )

            for name, channel, budget, multiple in CAMPAIGNS:
                spend = round(budget * rng.uniform(0.85, 1.1), 2)
                conn.execute(
                    "INSERT INTO ad_spend VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        day.isoformat(),
                        name,
                        channel,
                        spend,
                        round(spend / rng.uniform(0.35, 0.7)),
                        round(spend * multiple * rng.uniform(0.6, 1.4), 2),
                    ),
                )
        conn.commit()
    finally:
        conn.close()
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default="data/store.db")
    print(f"Created {create_database(parser.parse_args().path)}")


if __name__ == "__main__":
    main()
