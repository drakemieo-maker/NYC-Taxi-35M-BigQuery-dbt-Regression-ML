WITH payment_agg AS (
    SELECT
        payment_method,
        COUNT(*) AS total_trips,
        ROUND(SUM(total_amount_usd), 2) AS total_revenue_usd,
        ROUND(SUM(tip_amount_usd), 2) AS total_tips_usd,
        ROUND(AVG(fare_amount_usd), 2) AS avg_base_fare_usd,
        ROUND(AVG(tip_amount_usd), 2) AS avg_tip_usd
    FROM {{ ref('stg_nyc_yellow_trips') }}
    GROUP BY payment_method
)
SELECT
    payment_method,
    total_trips,
    total_revenue_usd,
    total_tips_usd,
    avg_base_fare_usd,
    avg_tip_usd,
    ROUND(total_revenue_usd * 100.0 / SUM(total_revenue_usd) OVER(), 2) AS revenue_share_pct
FROM payment_agg
ORDER BY total_revenue_usd DESC
