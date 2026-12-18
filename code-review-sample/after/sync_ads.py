"""Load daily ad statistics into SQLite and report return on ad spend (ROAS)."""

from __future__ import annotations

import os
import sqlite3
from contextlib import closing
from datetime import date

import requests

API_URL = "https://ads.example.com/v1/stats"
TIMEOUT_SECONDS = 30

SCHEMA = """
CREATE TABLE IF NOT EXISTS stats (
    date     TEXT NOT NULL,
    campaign TEXT NOT NULL,
    spend    REAL NOT NULL CHECK (spend >= 0),
    revenue  REAL NOT NULL CHECK (revenue >= 0),
    PRIMARY KEY (date, campaign)
)
"""

UPSERT = """
INSERT INTO stats (date, campaign, spend, revenue)
VALUES (:date, :campaign, :spend, :revenue)
ON CONFLICT (date, campaign) DO UPDATE SET
    spend = excluded.spend,
    revenue = excluded.revenue
"""


def get_stats(day: date) -> list[dict]:
    response = requests.get(
        API_URL,
        params={"date": day.isoformat()},
        headers={"Authorization": f"Bearer {os.environ['ADS_API_KEY']}"},
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json()["data"]


def save(db_path: str, rows: list[dict]) -> None:
    """Save all rows or none. Loading the same day again updates it."""
    with closing(sqlite3.connect(db_path)) as conn, conn:
        conn.execute(SCHEMA)
        conn.executemany(UPSERT, rows)


def roas(db_path: str, campaign: str) -> float | None:
    """Total revenue / total spend, or None if the campaign has no spend."""
    with closing(sqlite3.connect(db_path)) as conn:
        spend, revenue = conn.execute(
            "SELECT SUM(spend), SUM(revenue) FROM stats WHERE campaign = ?", (campaign,)
        ).fetchone()
    return revenue / spend if spend else None


def run(db_path: str, day: date) -> None:
    save(db_path, get_stats(day))
