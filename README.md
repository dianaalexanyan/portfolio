![Diana Alexanyan: AI connected to business data, pipelines, dashboards and code review](assets/banner.png)

# Diana Alexanyan: AI, data and code review

[![tests](https://img.shields.io/github/actions/workflow/status/dianaalexanyan/portfolio/tests.yml?style=flat-square&label=tests)](https://github.com/dianaalexanyan/portfolio/actions/workflows/tests.yml)

I lead a data analytics team and build tools that connect AI to business data. This repository has small, working examples of what I do.

## Projects

### Do the ads pay off?

[![Claimed and real revenue for three ad campaigns](assets/banner-marketing-pipeline.png)](marketing-pipeline)

Joins ad spend with shop sales in PostgreSQL and shows the profit each campaign leaves. In the sample data, it finds a campaign that looks good on the ads platform but loses money.

![Python](https://img.shields.io/badge/Python-1f45c4?style=flat-square&logo=python&logoColor=white) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-1f45c4?style=flat-square&logo=postgresql&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-1f45c4?style=flat-square&logo=docker&logoColor=white) ![pytest](https://img.shields.io/badge/pytest-1f45c4?style=flat-square&logo=pytest&logoColor=white)

[**Live dashboard**](https://dianaalexanyan.github.io/demo/ads-dashboard.html) | [**Project**](marketing-pipeline)

### Ask your store's data

[![Revenue and gross profit for three products](assets/banner-store-assistant.png)](mcp-store-assistant)

An MCP server: ask about sales, profit, ads and stock in plain language. Claude gets read-only access and can't see customer details.

![Python](https://img.shields.io/badge/Python-0a6b4d?style=flat-square&logo=python&logoColor=white) ![Claude](https://img.shields.io/badge/Claude-0a6b4d?style=flat-square&logo=claude&logoColor=white) ![MCP](https://img.shields.io/badge/MCP-0a6b4d?style=flat-square) ![pytest](https://img.shields.io/badge/pytest-0a6b4d?style=flat-square&logo=pytest&logoColor=white)

[**Project**](mcp-store-assistant)

### AI drafts, a person decides

[![Of 24 sample reviews, 8 are approved by the rules and 16 wait for a person](assets/banner-review-assistant.png)](review-assistant)

Claude drafts replies to customer reviews. Rules written in code hold back promises and risky cases, and a person decides on those.

![Python](https://img.shields.io/badge/Python-8a2a6b?style=flat-square&logo=python&logoColor=white) ![Claude](https://img.shields.io/badge/Claude-8a2a6b?style=flat-square&logo=claude&logoColor=white) ![SQLite](https://img.shields.io/badge/SQLite-8a2a6b?style=flat-square&logo=sqlite&logoColor=white) ![pytest](https://img.shields.io/badge/pytest-8a2a6b?style=flat-square&logo=pytest&logoColor=white)

[**Project**](review-assistant)

### The code ran. The answer was wrong.

[![5.25 before the review, 0.59 after](assets/banner-code-review.png)](code-review-sample)

A review of a small ad-reporting script: seven findings in order of priority, the fixed code, and a test for each one.

![Python](https://img.shields.io/badge/Python-9b1233?style=flat-square&logo=python&logoColor=white) ![SQLite](https://img.shields.io/badge/SQLite-9b1233?style=flat-square&logo=sqlite&logoColor=white) ![Security](https://img.shields.io/badge/Security-9b1233?style=flat-square) ![pytest](https://img.shields.io/badge/pytest-9b1233?style=flat-square&logo=pytest&logoColor=white)

[**Report**](code-review-sample/REVIEW.md) | [**Project**](code-review-sample)

## More to try

| Purchasing board | Stock and profit planner |
|---|---|
| [![Purchasing board](https://raw.githubusercontent.com/dianaalexanyan/dianaalexanyan.github.io/main/images/purchasing.png)](https://dianaalexanyan.github.io/demo/purchasing.html) | [![Stock and profit planner](https://raw.githubusercontent.com/dianaalexanyan/dianaalexanyan.github.io/main/images/stock-planner.png)](https://dianaalexanyan.github.io/demo/stock-planner.html) |
| Supplier orders, delays and budgets. [Try it](https://dianaalexanyan.github.io/demo/purchasing.html) | What to reorder and where ads cost too much. [Try it](https://dianaalexanyan.github.io/demo/stock-planner.html) |

Also see [Show manager](https://github.com/dianaalexanyan/show-manager), a REST API built with FastAPI.

## What I can help with

- **AI in business:** connect Claude to your data and tools, automate repetitive work
- **Data and dashboards:** Python pipelines, PostgreSQL, Power BI
- **Code review:** Python, SQL and AI-generated code
- **Security check for small teams:** access, passwords and keys in code, backups

All data here is synthetic. Nothing comes from an employer or a client.
