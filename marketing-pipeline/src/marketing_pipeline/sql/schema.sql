CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS mart;

-- raw: the data as it arrived, one row per natural key.

CREATE TABLE IF NOT EXISTS raw.ads_daily (
    day             date          NOT NULL,
    campaign        text          NOT NULL,
    channel         text          NOT NULL,
    spend           numeric(12,2) NOT NULL CHECK (spend >= 0),
    clicks          integer       NOT NULL CHECK (clicks >= 0),
    claimed_revenue numeric(12,2) NOT NULL CHECK (claimed_revenue >= 0),
    loaded_at       timestamptz   NOT NULL DEFAULT now(),
    PRIMARY KEY (day, campaign)
);

CREATE TABLE IF NOT EXISTS raw.orders (
    order_id     text          PRIMARY KEY,
    order_date   date          NOT NULL,
    utm_campaign text,
    status       text          NOT NULL CHECK (status IN ('completed', 'refunded')),
    revenue      numeric(12,2) NOT NULL CHECK (revenue >= 0),
    product_cost numeric(12,2) NOT NULL CHECK (product_cost >= 0),
    loaded_at    timestamptz   NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS orders_date_idx ON raw.orders (order_date);

-- mart: tables ready for reports.

CREATE TABLE IF NOT EXISTS mart.campaign_daily (
    day              date          NOT NULL,
    campaign         text          NOT NULL,
    channel          text          NOT NULL,
    spend            numeric(12,2) NOT NULL,
    clicks           integer       NOT NULL,
    claimed_revenue  numeric(12,2) NOT NULL,  -- what the ads platform reports
    shop_orders      integer       NOT NULL,  -- what the shop recorded
    shop_revenue     numeric(12,2) NOT NULL,
    gross_profit     numeric(12,2) NOT NULL,  -- shop revenue - product cost
    profit_after_ads numeric(12,2) NOT NULL,  -- gross profit - ad spend
    PRIMARY KEY (day, campaign)
);

CREATE TABLE IF NOT EXISTS mart.shop_daily (
    day              date          PRIMARY KEY,
    revenue          numeric(12,2) NOT NULL,
    revenue_from_ads numeric(12,2) NOT NULL,
    ad_spend         numeric(12,2) NOT NULL
);
