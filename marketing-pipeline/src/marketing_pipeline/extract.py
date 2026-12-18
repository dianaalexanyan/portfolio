"""Read every page from the ads API, waiting when it asks us to slow down."""

from __future__ import annotations

import time
from collections.abc import Callable
from datetime import date

from .sources import RateLimited


def fetch_ads(
    api,
    start: date,
    end: date,
    *,
    max_attempts: int = 5,
    sleep: Callable[[float], None] = time.sleep,
) -> list[dict]:
    rows: list[dict] = []
    cursor: int | None = 0
    while cursor is not None:
        for attempt in range(1, max_attempts + 1):
            try:
                page = api.fetch_page(start, end, cursor)
                break
            except RateLimited:
                if attempt == max_attempts:
                    raise
                sleep(0.5 * 2**attempt)  # 1, 2, 4, 8 seconds
        rows.extend(page["rows"])
        cursor = page["next_cursor"]
    return rows
