"""Database access with the safety limits in one place.

An AI model decides which queries to send, so the database layer must not
trust them. Four independent limits apply to every query:

1. The file is opened read-only, so nothing can be changed.
2. An allowlist says which tables and SQL functions a query may use.
   The `customers` table (names, emails) is not on it.
3. A time limit stops slow or endless queries.
4. A row limit keeps answers small.
"""

from __future__ import annotations

import sqlite3
import time
from collections.abc import Sequence
from pathlib import Path
from typing import Any

ALLOWED_COLUMNS: dict[str, set[str]] = {
    "products": {"product_id", "name", "category", "price", "unit_cost", "stock"},
    # orders.customer_id is left out on purpose: it identifies a person.
    "orders": {"order_id", "order_date", "status"},
    "order_items": {"order_id", "product_id", "quantity", "unit_price"},
    "ad_spend": {
        "spend_date", "campaign", "channel", "spend", "clicks", "attributed_revenue",
    },
}

ALLOWED_FUNCTIONS = {
    "abs", "avg", "coalesce", "count", "date", "ifnull", "iif", "julianday",
    "lower", "max", "min", "nullif", "round", "strftime", "substr", "sum",
    "total", "trim", "upper", "dense_rank", "rank", "row_number", "lag", "lead",
}


class QueryRejected(Exception):
    """The query broke a rule. The message is safe to show to the model."""


class Database:
    def __init__(
        self, path: str | Path, *, max_rows: int = 200, timeout_seconds: float = 2.0
    ) -> None:
        self.path = Path(path).resolve()
        if not self.path.is_file():
            raise FileNotFoundError(
                f"No database at {self.path}. Create one with: store-assistant-seed"
            )
        self.max_rows = max_rows
        self.timeout_seconds = timeout_seconds

    def query(self, sql: str, params: Sequence[Any] = ()) -> dict[str, Any]:
        """Run one SELECT and return its rows as dictionaries."""
        denied: list[str] = []

        def authorize(action: int, arg1: str | None, arg2: str | None, *_: Any) -> int:
            if action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_RECURSIVE):
                return sqlite3.SQLITE_OK
            if action == sqlite3.SQLITE_READ:
                columns = ALLOWED_COLUMNS.get(arg1 or "")
                # SQLite reports an empty column name for e.g. COUNT(*).
                if columns is not None and (not arg2 or arg2 in columns):
                    return sqlite3.SQLITE_OK
                denied.append(f"{arg1}.{arg2}" if arg2 else str(arg1))
                return sqlite3.SQLITE_DENY
            if action == sqlite3.SQLITE_FUNCTION:
                if (arg2 or "").lower() in ALLOWED_FUNCTIONS:
                    return sqlite3.SQLITE_OK
                denied.append(f"function {arg2}()")
                return sqlite3.SQLITE_DENY
            denied.append("anything except SELECT")
            return sqlite3.SQLITE_DENY

        conn = sqlite3.connect(f"{self.path.as_uri()}?mode=ro", uri=True)
        try:
            conn.row_factory = sqlite3.Row
            conn.set_authorizer(authorize)
            deadline = time.monotonic() + self.timeout_seconds
            conn.set_progress_handler(lambda: time.monotonic() > deadline, 1000)
            cursor = conn.execute(sql, params)
            # Read one extra row to learn whether the result was cut.
            rows = cursor.fetchmany(self.max_rows + 1)
        except (sqlite3.Error, sqlite3.Warning) as error:
            if denied:
                raise QueryRejected(f"Not allowed: {denied[0]}") from error
            if "interrupted" in str(error):
                raise QueryRejected(
                    f"Query took longer than {self.timeout_seconds:g} seconds"
                ) from error
            raise QueryRejected(f"SQL error: {error}") from error
        finally:
            conn.close()

        return {
            "rows": [dict(row) for row in rows[: self.max_rows]],
            "truncated": len(rows) > self.max_rows,
        }
