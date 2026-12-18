![Diana Alexanyan: AI connected to business data, pipelines, dashboards and code review](assets/banner.png)

# Diana Alexanyan: AI, data and code review

[![tests](https://github.com/dianaalexanyan/portfolio/actions/workflows/tests.yml/badge.svg)](https://github.com/dianaalexanyan/portfolio/actions/workflows/tests.yml)

I lead a data analytics team and build tools that connect AI to business data. This repository has small, working examples of what I do.

## Projects

### Do the ads pay off?

[![Claimed and real revenue for three ad campaigns](assets/banner-marketing-pipeline.png)](marketing-pipeline)

Joins ad spend with shop sales in PostgreSQL and shows the profit each campaign leaves. In the sample data, it finds a campaign that looks good on the ads platform but loses money.

![Python](assets/badges/python-1f45c4.svg) ![PostgreSQL](assets/badges/postgresql-1f45c4.svg) ![Docker](assets/badges/docker-1f45c4.svg) ![pytest](assets/badges/pytest-1f45c4.svg)

[**Live dashboard**](https://dianaalexanyan.github.io/demo/ads-dashboard.html) | [**Project**](marketing-pipeline)

### Ask your store's data

[![Revenue and gross profit for three products](assets/banner-store-assistant.png)](mcp-store-assistant)

An MCP server: ask about sales, profit, ads and stock in plain language. Claude gets read-only access and can't see customer details.

![Python](assets/badges/python-0a6b4d.svg) ![Claude](assets/badges/claude-0a6b4d.svg) ![MCP](assets/badges/mcp-0a6b4d.svg) ![pytest](assets/badges/pytest-0a6b4d.svg)

[**Project**](mcp-store-assistant)

### AI drafts, a person decides

[![Of 24 sample reviews, 8 are approved by the rules and 16 wait for a person](assets/banner-review-assistant.png)](review-assistant)

Claude drafts replies to customer reviews. Rules written in code hold back promises and risky cases, and a person decides on those.

![Python](assets/badges/python-8a2a6b.svg) ![Claude](assets/badges/claude-8a2a6b.svg) ![SQLite](assets/badges/sqlite-8a2a6b.svg) ![pytest](assets/badges/pytest-8a2a6b.svg)

[**Project**](review-assistant)

### The code ran. The answer was wrong.

[![5.25 before the review, 0.59 after](assets/banner-code-review.png)](code-review-sample)

A review of a small ad-reporting script: seven findings in order of priority, the fixed code, and a test for each one.

![Python](assets/badges/python-9b1233.svg) ![SQLite](assets/badges/sqlite-9b1233.svg) ![Security](assets/badges/security-9b1233.svg) ![pytest](assets/badges/pytest-9b1233.svg)

[**Report**](code-review-sample/REVIEW.md) | [**Project**](code-review-sample)

### Show manager

[![Show manager: a REST API and text menu for what to watch next](show-manager/docs/banner.png)](show-manager)

A REST API and text menu for tracking shows: watchlists, ratings and suggestions from the genres you watch.

![Python](show-manager/docs/badges/python-a33a08.svg) ![FastAPI](show-manager/docs/badges/fastapi-a33a08.svg) ![SQLAlchemy](show-manager/docs/badges/sqlalchemy-a33a08.svg) ![pytest](show-manager/docs/badges/pytest-a33a08.svg)

[**Project**](show-manager)

## More to try

| Purchasing board | Stock and profit planner |
|---|---|
| [![Purchasing board](docs/images/purchasing.png)](https://dianaalexanyan.github.io/demo/purchasing.html) | [![Stock and profit planner](docs/images/stock-planner.png)](https://dianaalexanyan.github.io/demo/stock-planner.html) |
| Supplier orders, delays and budgets. [Try it](https://dianaalexanyan.github.io/demo/purchasing.html) | What to reorder and where ads cost too much. [Try it](https://dianaalexanyan.github.io/demo/stock-planner.html) |


## Study projects

| Traffic prediction | Emoji prediction |
|---|---|
| [![Average vehicles by day and hour](study-projects/traffic-prediction/docs/banner.png)](study-projects/traffic-prediction) | [![Right answers for each emoji](study-projects/emoji-prediction/docs/banner.png)](study-projects/emoji-prediction) |
| A decision tree that predicts how heavy traffic will be | A small neural network that picks an emoji for a sentence |

## What I can help with

- **AI in business:** connect Claude to your data and tools, automate repetitive work
- **Data and dashboards:** Python pipelines, PostgreSQL, Power BI
- **Code review:** Python, SQL and AI-generated code
- **Security check for small teams:** access, passwords and keys in code, backups

The business data here is synthetic, and nothing comes from an employer or a client. The website is in [`docs`](docs).
