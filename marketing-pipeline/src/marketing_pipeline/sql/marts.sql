TRUNCATE mart.campaign_daily, mart.shop_daily;

-- Orders are added up before the join. Joining first would repeat the ad
-- spend once per order.
INSERT INTO mart.campaign_daily
WITH sales AS (
    SELECT order_date AS day,
           utm_campaign AS campaign,
           count(*) AS orders,
           sum(revenue) AS revenue,
           sum(revenue - product_cost) AS gross_profit
    FROM raw.orders
    WHERE status = 'completed' AND utm_campaign IS NOT NULL
    GROUP BY order_date, utm_campaign
)
SELECT day,
       campaign,
       coalesce(a.channel, 'Unknown'),
       coalesce(a.spend, 0),
       coalesce(a.clicks, 0),
       coalesce(a.claimed_revenue, 0),
       coalesce(s.orders, 0),
       coalesce(s.revenue, 0),
       coalesce(s.gross_profit, 0),
       coalesce(s.gross_profit, 0) - coalesce(a.spend, 0)
-- A full join keeps days with spend but no sales, and sales but no spend.
FROM raw.ads_daily a
FULL JOIN sales s USING (day, campaign);

INSERT INTO mart.shop_daily
SELECT day,
       coalesce(o.revenue, 0),
       coalesce(o.revenue_from_ads, 0),
       coalesce(a.spend, 0)
FROM (
    SELECT order_date AS day,
           sum(revenue) AS revenue,
           coalesce(sum(revenue) FILTER (WHERE utm_campaign IS NOT NULL), 0) AS revenue_from_ads
    FROM raw.orders
    WHERE status = 'completed'
    GROUP BY order_date
) o
FULL JOIN (SELECT day, sum(spend) AS spend FROM raw.ads_daily GROUP BY day) a USING (day);
