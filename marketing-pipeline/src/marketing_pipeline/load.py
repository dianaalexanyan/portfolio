"""Write to PostgreSQL. Loading the same days again updates them."""

from __future__ import annotations

from importlib.resources import files

import psycopg

SQL = files(__package__) / "sql"

UPSERT_ADS = """
INSERT INTO raw.ads_daily (day, campaign, channel, spend, clicks, claimed_revenue)
VALUES (%(day)s, %(campaign)s, %(channel)s, %(spend)s, %(clicks)s, %(claimed_revenue)s)
ON CONFLICT (day, campaign) DO UPDATE SET
    channel = excluded.channel, spend = excluded.spend, clicks = excluded.clicks,
    claimed_revenue = excluded.claimed_revenue, loaded_at = now()
"""

UPSERT_ORDERS = """
INSERT INTO raw.orders (order_id, order_date, utm_campaign, status, revenue, product_cost)
VALUES (%(order_id)s, %(order_date)s, %(utm_campaign)s, %(status)s, %(revenue)s, %(product_cost)s)
ON CONFLICT (order_id) DO UPDATE SET
    order_date = excluded.order_date, utm_campaign = excluded.utm_campaign,
    status = excluded.status, revenue = excluded.revenue,
    product_cost = excluded.product_cost, loaded_at = now()
"""


def create_schema(conn: psycopg.Connection) -> None:
    with conn.transaction():
        conn.execute((SQL / "schema.sql").read_text())


def load_raw(conn: psycopg.Connection, ads: list[dict], orders: list[dict]) -> None:
    with conn.transaction(), conn.cursor() as cursor:
        cursor.executemany(UPSERT_ADS, ads)
        cursor.executemany(UPSERT_ORDERS, orders)


def build_marts(conn: psycopg.Connection) -> None:
    conn.execute((SQL / "marts.sql").read_text())
