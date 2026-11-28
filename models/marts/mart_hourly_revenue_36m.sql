SELECT
    pickup_hour,
    COUNT(*) AS total_trips,
    ROUND(SUM(total_amount_usd), 2) AS total_revenue_usd,
    ROUND(AVG(total_amount_usd), 2) AS avg_total_fare_usd,
    ROUND(AVG(trip_distance_miles), 2) AS avg_distance_miles,
    ROUND(SUM(total_amount_usd) / NULLIF(SUM(trip_distance_miles), 0), 2) AS revenue_per_mile_usd,
    ROUND(AVG(tip_amount_usd) * 100.0 / NULLIF(AVG(fare_amount_usd), 0), 2) AS avg_tip_pct,
    RANK() OVER (ORDER BY SUM(total_amount_usd) DESC) AS revenue_hour_rank
FROM {{ ref('stg_nyc_yellow_trips') }}
GROUP BY pickup_hour
ORDER BY pickup_hour ASC
