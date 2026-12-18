"""MCP server: the tools Claude can call.

The common business questions have their own tools with fixed, tested SQL, so
"profit" means the same thing every time. `run_select` covers the rest.
"""

from __future__ import annotations

import argparse
import os
from datetime import date
from typing import Any, Literal

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from .database import ALLOWED_COLUMNS, Database, QueryRejected

INSTRUCTIONS = """\
Data about one online store. Call describe_data first: it gives the tables and
the dates covered. Prefer the specific tools over run_select, because their
definitions are fixed. Say which dates an answer covers. If a result has
truncated = true, say that it is incomplete.
"""

READ_ONLY = ToolAnnotations(
    read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=False
)

PERIOD_SQL = {
    "day": "o.order_date",
    "week": "date(o.order_date, 'weekday 0', '-6 days')",  # Monday of that week
    "month": "substr(o.order_date, 1, 7)",
}


def _check_dates(start: date, end: date) -> tuple[str, str]:
    if start > end:
        raise ToolError("start must not be after end")
    return start.isoformat(), end.isoformat()


def create_server(db: Database) -> MCPServer:
    server = MCPServer("store-assistant", instructions=INSTRUCTIONS)

    def query(sql: str, params: tuple[Any, ...] = ()) -> dict[str, Any]:
        try:
            return db.query(sql, params)
        except QueryRejected as error:
            raise ToolError(str(error)) from error

    @server.tool(annotations=READ_ONLY)
    def describe_data() -> dict[str, Any]:
        """List the tables and columns you can use, and the dates covered."""
        dates = query("SELECT MIN(order_date) AS first, MAX(order_date) AS last FROM orders")
        return {
            "tables": {table: sorted(columns) for table, columns in ALLOWED_COLUMNS.items()},
            "dates": dates["rows"][0],
            "notes": "Amounts are in USD. Customer details are not available.",
        }

    @server.tool(annotations=READ_ONLY)
    def sales_summary(
        start: date, end: date, group_by: Literal["day", "week", "month"] = "month"
    ) -> dict[str, Any]:
        """Orders, revenue and refunds per period. Both dates are included.

        Revenue counts completed orders only. Refunded orders are shown apart.
        """
        period = PERIOD_SQL[group_by]  # from a fixed list, never from user text
        return query(
            f"""
            SELECT {period} AS period,
                   COUNT(DISTINCT CASE WHEN o.status = 'completed' THEN o.order_id END)
                       AS completed_orders,
                   ROUND(SUM(CASE WHEN o.status = 'completed'
                                  THEN i.quantity * i.unit_price ELSE 0 END), 2) AS revenue,
                   ROUND(SUM(CASE WHEN o.status = 'refunded'
                                  THEN i.quantity * i.unit_price ELSE 0 END), 2) AS refunded
            FROM orders o JOIN order_items i ON i.order_id = o.order_id
            WHERE o.order_date BETWEEN ? AND ?
            GROUP BY period ORDER BY period
            """,
            _check_dates(start, end),
        )

    @server.tool(annotations=READ_ONLY)
    def product_profit(start: date, end: date) -> dict[str, Any]:
        """Units, revenue and gross profit per product, most profitable first.

        Gross profit = revenue - product cost, for completed orders. It does not
        include advertising, shipping or fees.
        """
        return query(
            """
            SELECT p.name AS product, p.category,
                   SUM(i.quantity) AS units,
                   ROUND(SUM(i.quantity * i.unit_price), 2) AS revenue,
                   ROUND(SUM(i.quantity * (i.unit_price - p.unit_cost)), 2) AS gross_profit,
                   ROUND(100.0 * SUM(i.quantity * (i.unit_price - p.unit_cost))
                         / SUM(i.quantity * i.unit_price), 1) AS margin_percent
            FROM order_items i
            JOIN orders o ON o.order_id = i.order_id
            JOIN products p ON p.product_id = i.product_id
            WHERE o.status = 'completed' AND o.order_date BETWEEN ? AND ?
            GROUP BY p.product_id ORDER BY gross_profit DESC
            """,
            _check_dates(start, end),
        )

    @server.tool(annotations=READ_ONLY)
    def ad_performance(start: date, end: date) -> dict[str, Any]:
        """Spend, clicks, attributed revenue and ROAS per ad campaign.

        ROAS = attributed revenue / spend. Below 1, a campaign brought in less
        revenue than it cost. Attribution comes from the ad platforms, so the
        total can differ from store revenue.
        """
        return query(
            """
            SELECT campaign, channel,
                   ROUND(SUM(spend), 2) AS spend,
                   SUM(clicks) AS clicks,
                   ROUND(SUM(attributed_revenue), 2) AS attributed_revenue,
                   ROUND(SUM(attributed_revenue) / NULLIF(SUM(spend), 0), 2) AS roas
            FROM ad_spend WHERE spend_date BETWEEN ? AND ?
            GROUP BY campaign, channel ORDER BY roas DESC
            """,
            _check_dates(start, end),
        )

    @server.tool(annotations=READ_ONLY)
    def low_stock(days_of_cover: int = 14) -> dict[str, Any]:
        """Products that will sell out within `days_of_cover` days.

        Uses average daily sales over the last 28 days in the data.
        """
        if not 1 <= days_of_cover <= 365:
            raise ToolError("days_of_cover must be between 1 and 365")
        return query(
            """
            WITH recent AS (
                SELECT i.product_id, SUM(i.quantity) / 28.0 AS per_day
                FROM order_items i JOIN orders o ON o.order_id = i.order_id
                WHERE o.status = 'completed'
                  AND o.order_date > (SELECT date(MAX(order_date), '-28 days') FROM orders)
                GROUP BY i.product_id
            )
            SELECT p.name AS product, p.stock,
                   ROUND(r.per_day, 2) AS sold_per_day,
                   ROUND(p.stock / r.per_day, 1) AS days_left
            FROM products p JOIN recent r ON r.product_id = p.product_id
            WHERE p.stock / r.per_day <= ?
            ORDER BY days_left
            """,
            (days_of_cover,),
        )

    @server.tool(annotations=READ_ONLY)
    def run_select(sql: str) -> dict[str, Any]:
        """Run one read-only SQLite SELECT for a question the other tools don't cover.

        Only the tables and columns from describe_data can be used.
        """
        return query(sql)

    return server


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the store assistant over stdio")
    parser.add_argument("--db", default=os.environ.get("STORE_DB", "data/store.db"))
    args = parser.parse_args()
    create_server(Database(args.db)).run("stdio")


if __name__ == "__main__":
    main()
