"""These tests need PostgreSQL. They use their own database and empty it."""

import os
from datetime import date, timedelta
from decimal import Decimal

import psycopg
import pytest
from marketing_pipeline.checks import CheckFailed
from marketing_pipeline.dashboard import write_dashboard
from marketing_pipeline.extract import fetch_ads
from marketing_pipeline.pipeline import run
from marketing_pipeline.sources import CAMPAIGNS, DemoAdsApi, DemoShop, RateLimited

URL = os.environ.get(
    "TEST_DATABASE_URL", "postgresql://demo:demo@localhost:5432/marketing_test"
)
TODAY = date(2026, 8, 15)


def no_wait(_seconds):
    pass


@pytest.fixture
def conn():
    with psycopg.connect(URL, autocommit=True) as connection:
        assert connection.info.dbname.endswith("_test"), "refusing to empty a real database"
        connection.execute("DROP SCHEMA IF EXISTS raw, mart CASCADE")
        yield connection


def go(conn, today=TODAY, days=14, ads=None, shop=None):
    return run(
        conn, ads or DemoAdsApi(today), shop or DemoShop(), today, days=days, sleep=no_wait
    )


def report(conn):
    return conn.execute("SELECT * FROM mart.campaign_daily ORDER BY day, campaign").fetchall()


class FixedAds:
    def __init__(self, *rows):
        self.rows = [
            {"day": d, "campaign": c, "channel": "Meta", "spend": s, "clicks": 10,
             "claimed_revenue": r}
            for d, c, s, r in rows
        ]

    def fetch_page(self, start, end, cursor):
        return {"rows": self.rows, "next_cursor": None}


class FixedShop:
    def __init__(self, *rows):
        self.rows = [
            {"order_id": str(n), "order_date": d, "utm_campaign": c, "status": status,
             "revenue": r, "product_cost": cost}
            for n, (d, c, status, r, cost) in enumerate(rows)
        ]

    def orders(self, start, end):
        return self.rows


# --- reading the API ---------------------------------------------------------


def test_reads_every_page_and_waits_when_limited():
    waits = []
    api = DemoAdsApi(TODAY, rate_limit_every=2)
    rows = fetch_ads(api, TODAY - timedelta(days=39), TODAY, sleep=waits.append)
    assert len(rows) == 40 * len(CAMPAIGNS)
    assert len({(r["day"], r["campaign"]) for r in rows}) == len(rows)
    assert waits


def test_gives_up_after_repeated_limits():
    with pytest.raises(RateLimited):
        fetch_ads(DemoAdsApi(TODAY, rate_limit_every=1), TODAY, TODAY, sleep=no_wait)


# --- loading -----------------------------------------------------------------


def test_running_twice_changes_nothing(conn):
    go(conn)
    first = report(conn)
    go(conn)
    assert report(conn) == first and first


def test_daily_runs_pick_up_late_corrections(conn):
    start = TODAY - timedelta(days=13)
    for n in range(14):
        day = start + timedelta(days=n)
        go(conn, today=day, days=min(n + 1, 7))
    daily = report(conn)

    conn.execute("TRUNCATE raw.ads_daily, raw.orders")
    go(conn, days=14)
    assert daily == report(conn)


# --- the numbers -------------------------------------------------------------


def test_profit_for_a_known_example(conn):
    go(
        conn,
        today=TODAY,
        days=1,
        ads=FixedAds((TODAY, "A", 100, 900), (TODAY, "No sales", 50, 0)),
        shop=FixedShop(
            (TODAY, "A", "completed", 200, 80),
            (TODAY, "A", "completed", 100, 40),
            (TODAY, "A", "refunded", 500, 200),
            (TODAY, None, "completed", 70, 30),
        ),
    )
    rows = conn.execute(
        "SELECT campaign, spend, shop_orders, shop_revenue, gross_profit, profit_after_ads"
        " FROM mart.campaign_daily ORDER BY campaign"
    ).fetchall()
    # Two orders must not double the spend; the refund doesn't count.
    assert rows == [
        ("A", Decimal(100), 2, Decimal(300), Decimal(180), Decimal(80)),
        ("No sales", Decimal(50), 0, Decimal(0), Decimal(0), Decimal(-50)),
    ]
    assert conn.execute("SELECT revenue, revenue_from_ads FROM mart.shop_daily").fetchone() == (
        Decimal(370), Decimal(300),
    )


# --- checks ------------------------------------------------------------------


def test_missing_day_stops_the_run_and_keeps_the_last_report(conn):
    go(conn)
    good = report(conn)
    later = TODAY + timedelta(days=10)  # leaves a gap of three days
    with pytest.raises(CheckFailed, match="days without any ads data"):
        go(conn, today=later, days=7)
    assert report(conn) == good


def test_unknown_campaign_is_a_warning_and_its_sales_are_kept(conn):
    warnings = go(
        conn,
        days=1,
        ads=FixedAds((TODAY, "A", 10, 10)),
        shop=FixedShop((TODAY, "Typo", "completed", 40, 10)),
    )
    assert len(warnings) == 1 and "Typo" in warnings[0]
    assert ("Typo", "Unknown") in {(r[1], r[2]) for r in report(conn)}


# --- dashboard ---------------------------------------------------------------


def test_dashboard_is_one_safe_file(conn, tmp_path):
    name = "</script><b>x"
    go(conn, days=1, ads=FixedAds((TODAY, name, 10, 10)), shop=FixedShop())
    html = write_dashboard(conn, tmp_path / "d.html").read_text(encoding="utf-8")
    assert name not in html and "\\u003c/script>" in html
    assert "__DATA__" not in html
