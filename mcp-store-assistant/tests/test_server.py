import asyncio
import hashlib
import json
import sqlite3
import sys

import pytest
from mcp import Client, StdioServerParameters
from store_assistant.database import Database, QueryRejected
from store_assistant.seed import create_database
from store_assistant.server import create_server

PERIOD = {"start": "2026-07-01", "end": "2026-09-30"}


@pytest.fixture(scope="session")
def db_path(tmp_path_factory):
    return create_database(tmp_path_factory.mktemp("data") / "store.db")


@pytest.fixture
def db(db_path):
    return Database(db_path)


def call(db, tool, **arguments):
    """Call a tool the way a real client does, through the MCP protocol."""

    async def run():
        async with Client(create_server(db)) as client:
            return await client.call_tool(tool, arguments)

    return asyncio.run(run())


def data(result):
    assert not result.is_error, result.content
    return json.loads(result.content[0].text)


# --- answers are right -------------------------------------------------------


def test_revenue_matches_a_separate_calculation(db, db_path):
    conn = sqlite3.connect(db_path)
    completed = {i for (i,) in conn.execute("SELECT order_id FROM orders WHERE status='completed'")}
    expected = sum(
        q * p
        for o, q, p in conn.execute("SELECT order_id, quantity, unit_price FROM order_items")
        if o in completed
    )
    conn.close()

    sales = data(call(db, "sales_summary", **PERIOD))["rows"]
    products = data(call(db, "product_profit", **PERIOD))["rows"]
    assert [r["period"] for r in sales] == ["2026-07", "2026-08", "2026-09"]
    assert sum(r["revenue"] for r in sales) == pytest.approx(expected)
    assert sum(r["revenue"] for r in products) == pytest.approx(expected)


def test_weeks_start_on_monday(db):
    rows = data(call(db, "sales_summary", start="2026-07-06", end="2026-07-13", group_by="week"))
    # 6 July 2026 is a Monday; 12 July is the Sunday of the same week.
    assert [r["period"] for r in rows["rows"]] == ["2026-07-06", "2026-07-13"]


def test_roas_is_revenue_divided_by_spend(db):
    for row in data(call(db, "ad_performance", **PERIOD))["rows"]:
        assert row["roas"] == pytest.approx(row["attributed_revenue"] / row["spend"], abs=0.01)


def test_low_stock_respects_the_limit(db):
    rows = data(call(db, "low_stock", days_of_cover=30))["rows"]
    assert rows and all(r["days_left"] <= 30 for r in rows)


# --- limits hold -------------------------------------------------------------


@pytest.mark.parametrize(
    "sql",
    [
        "DELETE FROM orders",
        "UPDATE products SET price = 0",
        "DROP TABLE orders",
        "INSERT INTO products VALUES (99, 'x', 'x', 1, 1, 1)",
        "CREATE TEMP TABLE t (x)",
        "ATTACH DATABASE '/tmp/other.db' AS other",
        "PRAGMA table_info(customers)",
        "SELECT 1; DROP TABLE orders",
        "SELECT load_extension('evil')",
        "SELECT zeroblob(1000000000)",
    ],
)
def test_dangerous_sql_is_rejected_and_changes_nothing(db, db_path, sql):
    before = hashlib.sha256(db_path.read_bytes()).hexdigest()
    with pytest.raises(QueryRejected):
        db.query(sql)
    assert hashlib.sha256(db_path.read_bytes()).hexdigest() == before


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT * FROM customers",
        "SELECT COUNT(*) FROM customers",
        "SELECT name FROM products UNION SELECT email FROM customers",
        "SELECT (SELECT email FROM customers LIMIT 1) FROM products",
        "WITH c AS (SELECT email FROM customers) SELECT * FROM c",
        "SELECT customer_id FROM orders",
        "SELECT * FROM orders",
        "SELECT sql FROM sqlite_master",
    ],
)
def test_personal_data_cannot_be_read(db, sql):
    with pytest.raises(QueryRejected, match="Not allowed"):
        db.query(sql)


def test_endless_query_is_stopped(db_path):
    db = Database(db_path, timeout_seconds=0.2)
    with pytest.raises(QueryRejected, match="longer than"):
        db.query(
            "WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n) SELECT MAX(x) FROM n"
        )


def test_large_result_is_cut_and_marked(db_path):
    db = Database(db_path, max_rows=10)
    result = db.query("SELECT order_id FROM orders")
    assert len(result["rows"]) == 10 and result["truncated"] is True
    assert db.query("SELECT product_id FROM products")["truncated"] is False


# --- protocol ----------------------------------------------------------------


def test_errors_reach_the_client_as_tool_errors(db):
    blocked = call(db, "run_select", sql="SELECT email FROM customers")
    assert blocked.is_error and "customers.email" in blocked.content[0].text
    assert call(db, "sales_summary", start="2026-09-01", end="2026-07-01").is_error
    assert call(db, "sales_summary", start="not a date", end="2026-07-01").is_error


def test_server_works_over_stdio(db_path):
    """Start the real process, as Claude Desktop does."""

    async def run():
        params = StdioServerParameters(
            command=sys.executable, args=["-m", "store_assistant.server", "--db", str(db_path)]
        )
        async with Client(params) as client:
            return await client.list_tools(), await client.call_tool("describe_data", {})

    tools, described = asyncio.run(run())
    assert {t.name for t in tools.tools} == {
        "describe_data", "sales_summary", "product_profit",
        "ad_performance", "low_stock", "run_select",
    }
    assert all(t.annotations.read_only_hint for t in tools.tools)
    assert "customers" not in data(described)["tables"]
