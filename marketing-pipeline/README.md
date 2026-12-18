![Do the ads pay off? Claimed and real revenue for three campaigns](../assets/banner-marketing-pipeline.png)

# Marketing pipeline: do the ads pay off?

![Python](https://img.shields.io/badge/Python-1f45c4?style=flat-square&logo=python&logoColor=white) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-1f45c4?style=flat-square&logo=postgresql&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-1f45c4?style=flat-square&logo=docker&logoColor=white) ![pytest](https://img.shields.io/badge/pytest-1f45c4?style=flat-square&logo=pytest&logoColor=white)

Ads platforms report their own success, and several of them can claim the same sale. This pipeline puts ad spend next to what the shop really sold, and shows the profit each campaign leaves.

[**Open the live dashboard**](https://dianaalexanyan.github.io/demo/ads-dashboard.html)

[![Dashboard](../assets/marketing-pipeline.png)](https://dianaalexanyan.github.io/demo/ads-dashboard.html)

In the sample data, the campaign "New customers video" claims $3.80 of revenue for each $1 spent. The shop recorded $1.60, and after product costs the campaign loses money.

All data is synthetic. No real company is shown.

## How it works

```mermaid
flowchart LR
    A[Ads API] -->|pages, retries| C[(PostgreSQL: raw data)]
    B[Shop orders] --> C
    C --> D[Report tables]
    D --> E{Checks pass?}
    E -->|yes| F[Dashboard]
    E -->|no| G[Stop and keep the last good report]
    classDef step fill:#cfe0f7,stroke:#1f45c4,color:#14213d,stroke-width:2px
    classDef key fill:#1f45c4,stroke:#1f45c4,color:#ffffff
    class A,B,C,D,G step
    class E,F key
```

## Problems it handles

| Problem | What the pipeline does |
|---|---|
| The API says "too many requests" | Waits a little longer each time, then tries again |
| Platforms correct recent days | Reads the last 7 days again on every run |
| The job runs twice | Updates the same rows, so nothing is counted twice |
| One campaign has many orders | Adds up orders before joining, so ad spend isn't multiplied |
| A day is missing | Stops, and the last good report stays |
| An order names an unknown campaign | Keeps the sale in the report and prints a warning |

Each of these has a test.

## Run it

You need Python 3.11 or newer, and Docker for PostgreSQL.

```bash
docker compose up -d
pip install -e ".[dev]"
marketing-pipeline --backfill      # all demo days, then open output/dashboard.html
marketing-pipeline                 # a normal daily run
```

To run the tests, create a separate database first:

```bash
docker compose exec postgres createdb -U demo marketing_test
pytest
```

## What a real project would add

- A connection to the real ads platform. It replaces `DemoAdsApi` and needs one method, `fetch_page`.
- A schedule, for example in Airflow, with a message when a run stops.
- Power BI on top of the `mart` tables, if the team already uses it.

Sales are matched to campaigns by the link a customer clicked (UTM). Customers who see an ad and come back later on their own are not counted, so the real effect of an ad can be higher.
