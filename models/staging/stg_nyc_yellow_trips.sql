WITH raw_trips AS (
    SELECT * FROM {{ source('new_york_taxi_trips', 'tlc_yellow_trips_2022') }}
)
SELECT
    pickup_datetime,
    dropoff_datetime,
    EXTRACT(HOUR FROM pickup_datetime) AS pickup_hour,
    CASE WHEN EXTRACT(DAYOFWEEK FROM pickup_datetime) IN (1, 7) THEN 1 ELSE 0 END AS is_weekend,
    CAST(passenger_count AS INT64) AS passenger_count,
    ROUND(trip_distance, 2) AS trip_distance_miles,
    ROUND(TIMESTAMP_DIFF(dropoff_datetime, pickup_datetime, SECOND) / 60.0, 2) AS trip_duration_mins,
    CASE
        WHEN payment_type = '1' THEN 'Credit Card'
        WHEN payment_type = '2' THEN 'Cash'
        WHEN payment_type = '3' THEN 'No Charge'
        WHEN payment_type = '4' THEN 'Dispute'
        ELSE 'Other / Unknown'
    END AS payment_method,
    ROUND(fare_amount, 2) AS fare_amount_usd,
    ROUND(tip_amount, 2) AS tip_amount_usd,
    ROUND(total_amount, 2) AS total_amount_usd
FROM raw_trips
WHERE trip_distance > 0 AND trip_distance < 100
  AND fare_amount > 0 AND fare_amount < 500
  AND total_amount > 0
