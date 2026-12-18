"""Command line: run the demo pipeline and write the dashboard."""

from __future__ import annotations

import argparse
import os
from datetime import date

import psycopg

from .dashboard import write_dashboard
from .pipeline import RELOAD_DAYS, run
from .sources import FIRST_DAY, DemoAdsApi, DemoShop

DEFAULT_URL = "postgresql://demo:demo@localhost:5432/marketing"


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the marketing pipeline on demo data")
    parser.add_argument("--today", type=date.fromisoformat, default=date(2026, 9, 30))
    parser.add_argument(
        "--backfill", action="store_true", help=f"load everything since {FIRST_DAY}"
    )
    parser.add_argument("--output", default="output/dashboard.html")
    args = parser.parse_args()

    days = (args.today - FIRST_DAY).days + 1 if args.backfill else RELOAD_DAYS
    with psycopg.connect(os.environ.get("DATABASE_URL", DEFAULT_URL), autocommit=True) as conn:
        for warning in run(conn, DemoAdsApi(args.today), DemoShop(), args.today, days=days):
            print(f"Warning: {warning}")
        print(f"Dashboard: {write_dashboard(conn, args.output).resolve()}")


if __name__ == "__main__":
    main()
