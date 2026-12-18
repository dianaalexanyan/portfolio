"""Write the report tables into one HTML file that opens in any browser."""

from __future__ import annotations

import json
from importlib.resources import files
from pathlib import Path

import psycopg

CAMPAIGNS = """
SELECT day::text, campaign, channel, spend::float8, claimed_revenue::float8, shop_orders,
       shop_revenue::float8, gross_profit::float8, profit_after_ads::float8
FROM mart.campaign_daily ORDER BY day, campaign
"""
SHOP = """
SELECT day::text, revenue::float8, revenue_from_ads::float8, ad_spend::float8
FROM mart.shop_daily ORDER BY day
"""


def _rows(conn: psycopg.Connection, sql: str) -> list[dict]:
    cursor = conn.execute(sql)
    names = [column.name for column in cursor.description]
    return [dict(zip(names, row)) for row in cursor]


def write_dashboard(conn: psycopg.Connection, path: str | Path) -> Path:
    data = json.dumps({"campaigns": _rows(conn, CAMPAIGNS), "shop": _rows(conn, SHOP)})
    # "<" inside a campaign name must not be able to close the script tag.
    page = (files(__package__) / "dashboard.html").read_text(encoding="utf-8")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(page.replace("__DATA__", data.replace("<", "\\u003c")), encoding="utf-8")
    return path
