INSERT INTO select * from agri_analytics.daily_features (
    feature_date,
    location,
    avg_temperature_c,
    avg_humidity,
    total_rainfall_mm,
    avg_wind_speed,
    avg_moisture,
    avg_ph,
    avg_nitrogen,
    avg_phosphorus,
    avg_potassium,
    nitrogen_depletion_rate,
    avg_ndvi,
    avg_crop_health_index,
    ingestion_time
)
SELECT
    d::date AS feature_date,

    'farm001' AS location,

    -- Temperature (22 – 38 °C)
    round((22 + random() * 16)::numeric, 2) AS avg_temperature_c,

    -- Humidity (45 – 90 %)
    round((45 + random() * 45)::numeric, 2) AS avg_humidity,

    -- Rainfall (0 – 120 mm, zero-heavy)
    round(
        (
            CASE
                WHEN random() < 0.6 THEN 0
                ELSE random() * 120
            END
        )::numeric
    , 2) AS total_rainfall_mm,

    -- Wind speed (1 – 9 m/s)
    round((1 + random() * 8)::numeric, 2) AS avg_wind_speed,

    -- Soil moisture (18 – 60 %, influenced by rain)
    round(
        (
            LEAST(
                60,
                GREATEST(
                    18,
                    22 + random() * 25
                    + CASE
                        WHEN random() < 0.35 THEN random() * 12
                        ELSE 0
                      END
                )
            )
        )::numeric
    , 2) AS avg_moisture,

    -- Soil pH (5.6 – 7.4)
    round((5.6 + random() * 1.8)::numeric, 2) AS avg_ph,

    -- Nitrogen (12 – 48)
    round((12 + random() * 36)::numeric, 2) AS avg_nitrogen,

    -- Phosphorus (6 – 28)
    round((6 + random() * 22)::numeric, 2) AS avg_phosphorus,

    -- Potassium (14 – 58)
    round((14 + random() * 44)::numeric, 2) AS avg_potassium,

    -- Nitrogen depletion rate (-0.03 → 0.10)
    round((-0.03 + random() * 0.13)::numeric, 4)
      AS nitrogen_depletion_rate,

    -- NDVI (0.25 – 0.85)
    round(
        (
            LEAST(
                0.85,
                GREATEST(
                    0.25,
                    0.35 + random() * 0.45
                )
            )
        )::numeric
    , 4) AS avg_ndvi,

    -- Crop health index (derived proxy)
    round(
        (
            LEAST(
                0.90,
                GREATEST(
                    0.30,
                    0.50 + random() * 0.35
                )
            )
        )::numeric
    , 4) AS avg_crop_health_index,

    -- Ingestion time = same day, random ingestion hour (01:00–23:00)
    (
        d
        + make_interval(
            hours => (1 + floor(random() * 22))::int,
            mins  => (floor(random() * 59))::int
          )
    )::timestamp AS ingestion_time

FROM generate_series(
    date '2025-01-01',
    current_date,
    interval '1 day'
) AS g(d);
