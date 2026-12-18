![Ask your store's data. Revenue and gross profit for three products](../assets/banner-store-assistant.png)

# Store assistant: an MCP server for Claude

![Python](https://img.shields.io/badge/Python-0a6b4d?style=flat-square&logo=python&logoColor=white) ![Claude](https://img.shields.io/badge/Claude-0a6b4d?style=flat-square&logo=claude&logoColor=white) ![MCP](https://img.shields.io/badge/MCP-0a6b4d?style=flat-square) ![SQLite](https://img.shields.io/badge/SQLite-0a6b4d?style=flat-square&logo=sqlite&logoColor=white) ![pytest](https://img.shields.io/badge/pytest-0a6b4d?style=flat-square&logo=pytest&logoColor=white)

Connects Claude to an online store's database, so people can ask questions in plain language instead of waiting for a report. Claude can read the numbers, but it can't change anything or see customer details.

All data is synthetic and created by a script in this repository.

## Questions it can answer

| Question | Tool |
|---|---|
| How did revenue change month by month? | `sales_summary` |
| Which products make the most profit, not just revenue? | `product_profit` |
| Which ad campaigns cost more than they bring in? | `ad_performance` |
| What will sell out in the next two weeks? | `low_stock` |
| Anything else about the data | `run_select` |

`describe_data` tells Claude which tables and dates exist.

In the sample data, Running shoes have the highest revenue but are only fourth by gross profit, and will sell out in under 10 days. Those are three separate tools, which Claude can combine in one answer.

## What Claude gets back

Three real calls to the server. The last one asks for customer emails and is refused.

![Ad results, products that will sell out soon, and a refused request](../assets/store-assistant-calls.png)

## How it works

```mermaid
flowchart LR
    A[You ask a question] --> B[Claude]
    B -->|calls a tool| C[MCP server]
    C --> D{Allowed?}
    D -->|yes| E[(Store database, read-only)]
    D -->|no| F[Error with the reason]
    E -->|up to 200 rows| B
    F --> B
    classDef step fill:#c9e6d5,stroke:#0a6b4d,color:#10302a,stroke-width:2px
    classDef key fill:#0a6b4d,stroke:#0a6b4d,color:#ffffff
    class A,B,C,E,F step
    class D key
```

## How it is kept safe

Claude writes some of the SQL itself, so the server doesn't trust it:

- **Read-only:** the database file is opened in read-only mode.
- **Allowlist:** only listed tables, columns and SQL functions work. Customer names, emails and IDs are not on the list.
- **Time limit:** a query is stopped after 2 seconds.
- **Row limit:** at most 200 rows are returned, and a cut result is marked as incomplete.

The tests try to break each of these, for example by reading emails through a `UNION`, a subquery or a `WITH` clause.

Common questions have their own tools with fixed SQL, so "profit" always means the same thing.

## Try it

You need Python 3.11 or newer.

```bash
pip install -e ".[dev]"
store-assistant-seed        # creates data/store.db
pytest
```

To use it in Claude Desktop, add this to `claude_desktop_config.json` with your own full paths, then restart the app:

```json
{
  "mcpServers": {
    "store-assistant": {
      "command": "/full/path/to/store-assistant",
      "args": ["--db", "/full/path/to/data/store.db"]
    }
  }
}
```

`which store-assistant` (or `where store-assistant` on Windows) prints the first path.

## What a real project would add

This demo runs on one computer with SQLite. For a company I would add sign-in, a log of who asked what, a read-only PostgreSQL user, and hosting so the whole team can connect.
