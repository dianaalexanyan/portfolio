"""One run: read the last days, save them, rebuild the report tables, check."""

from __future__ import annotations

from datetime import date, timedelta

import psycopg

from .checks import run_checks
from .extract import fetch_ads
from .load import build_marts, create_schema, load_raw

# Ads platforms keep correcting recent days, so every run reads a week again.
RELOAD_DAYS = 7


def run(
    conn: psycopg.Connection, ads_api, shop, today: date, *, days: int = RELOAD_DAYS, **options
) -> list[str]:
    """Process `days` days up to `today` and return any warnings.

    `conn` must be in autocommit mode, so each block below is its own transaction.
    """
    start = today - timedelta(days=days - 1)
    create_schema(conn)
    load_raw(conn, fetch_ads(ads_api, start, today, **options), shop.orders(start, today))
    # If a check fails, this block is undone and the last good report stays.
    with conn.transaction():
        build_marts(conn)
        return run_checks(conn, today)
