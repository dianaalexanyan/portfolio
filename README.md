# Diana Alexanyan: AI, data and code review

[![tests](https://github.com/dianaalexanyan/portfolio/actions/workflows/tests.yml/badge.svg)](https://github.com/dianaalexanyan/portfolio/actions/workflows/tests.yml)

I lead a data analytics team and build tools that connect AI to business data. This repository has small, working examples of what I do.

## Projects

### [Store assistant: an MCP server for Claude](mcp-store-assistant)

Ask an online store's database about sales, profit, ads and stock in plain language. Claude gets read-only access and can't see customer details.

`Python` `MCP` `Claude` `SQL` `pytest`

[![Store assistant](assets/mcp-store-assistant.png)](mcp-store-assistant)

### [Marketing pipeline: do the ads pay off?](marketing-pipeline)

Joins ad spend with shop sales in PostgreSQL and shows the profit each campaign leaves. In the sample data, it finds a campaign that looks good on the ads platform but loses money.

`Python` `PostgreSQL` `SQL` `ETL` `Dashboard`

[![Marketing dashboard](assets/marketing-pipeline.png)](marketing-pipeline)

### [Review assistant: AI drafts, a person decides](review-assistant)

Claude drafts replies to customer reviews. Rules written in code stop promises and risky cases, and a person approves the rest.

`Python` `Claude API` `AI safety checks` `pytest`

[![Review assistant](assets/review-assistant.png)](review-assistant)

### [Code review sample](code-review-sample)

A review of a small ad-reporting script: seven findings in order of priority, the fixed code, and a test for each finding. One of them showed a losing campaign as profitable.

`Python` `SQL` `Security` `Code review`

[![Code review sample](assets/code-review-sample.png)](code-review-sample)

### [Show manager: a REST API](https://github.com/dianaalexanyan/show-manager)

An API and text menu for tracking shows, with suggestions based on what you watched.

`Python` `FastAPI` `SQLAlchemy` `pytest`

## What I can help with

- **AI in business:** connect Claude to your data and tools, automate repetitive work
- **Data and dashboards:** Python pipelines, PostgreSQL, Power BI
- **Code review:** Python, SQL and AI-generated code
- **Security check for small teams:** access, passwords and keys in code, backups

All data here is synthetic. Nothing comes from an employer or a client.
