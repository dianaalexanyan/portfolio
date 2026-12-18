"""Questions the data must pass before a report may use it.

Each query returns the rows that are wrong, so an empty result is a pass.
"""

from __future__ import annotations

from datetime import date

import psycopg

ERRORS = {
    "spend in the report differs from the source": """
        SELECT r.total, m.total
        FROM (SELECT coalesce(sum(spend), 0) AS total FROM raw.ads_daily) r,
             (SELECT coalesce(sum(spend), 0) AS total FROM mart.campaign_daily) m
        WHERE r.total <> m.total
    """,
    "revenue in the report differs from the source": """
        SELECT r.total, m.total
        FROM (SELECT coalesce(sum(revenue), 0) AS total
              FROM raw.orders WHERE status = 'completed') r,
             (SELECT coalesce(sum(revenue), 0) AS total FROM mart.shop_daily) m
        WHERE r.total <> m.total
    """,
    "days without any ads data": """
        SELECT d::date
        FROM generate_series((SELECT min(day) FROM raw.ads_daily), %(today)s, '1 day') d
        WHERE NOT EXISTS (SELECT 1 FROM raw.ads_daily a WHERE a.day = d::date)
    """,
}

WARNINGS = {
    "orders name a campaign the ads platform doesn't have": """
        SELECT utm_campaign, count(*) FROM raw.orders o
        WHERE utm_campaign IS NOT NULL
          AND NOT EXISTS (SELECT 1 FROM raw.ads_daily a WHERE a.campaign = o.utm_campaign)
        GROUP BY utm_campaign ORDER BY count(*) DESC
    """,
}


class CheckFailed(Exception):
    pass


def _failures(conn: psycopg.Connection, checks: dict[str, str], today: date) -> list[str]:
    found = []
    for name, sql in checks.items():
        rows = conn.execute(sql, {"today": today}).fetchall()
        if rows:
            example = ", ".join(str(value) for value in rows[0])
            found.append(f"{name} ({len(rows)} found, first: {example})")
    return found


def run_checks(conn: psycopg.Connection, today: date) -> list[str]:
    """Raise CheckFailed on an error. Return warnings, which don't stop the run."""
    errors = _failures(conn, ERRORS, today)
    if errors:
        raise CheckFailed("; ".join(errors))
    return _failures(conn, WARNINGS, today)
