CREATE TABLE agri_analytics.daily_features (
    feature_date DATE,
    location TEXT,

    -- Weather
    avg_temperature_c DOUBLE PRECISION,
    avg_humidity DOUBLE PRECISION,
    total_rainfall_mm DOUBLE PRECISION,
    avg_wind_speed DOUBLE PRECISION,

    -- Soil
    avg_moisture DOUBLE PRECISION,
    avg_ph DOUBLE PRECISION,
    avg_nitrogen DOUBLE PRECISION,
    avg_phosphorus DOUBLE PRECISION,
    avg_potassium DOUBLE PRECISION,
    nitrogen_depletion_rate DOUBLE PRECISION,

    -- Vegetation
    avg_ndvi DOUBLE PRECISION,
    avg_crop_health_index DOUBLE PRECISION,

    ingestion_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (feature_date, location)
);


-- Weather Aggregation
WITH weather_daily AS (
    SELECT
        DATE(event_time) AS feature_date,
        location,
        AVG(temperature_c) AS avg_temperature_c,
        AVG(humidity_percent) AS avg_humidity,
        SUM(rainfall_mm) AS total_rainfall_mm,
        AVG(wind_speed_ms) AS avg_wind_speed
    FROM agri_analytics.weather_data
    GROUP BY DATE(event_time), location
)


-- Soil aggregation + depletion
, soil_daily AS (
    SELECT
        DATE(event_time) AS feature_date,
        location,
        AVG(moisture) AS avg_moisture,
        AVG(ph) AS avg_ph,
        AVG(nitrogen) AS avg_nitrogen,
        AVG(phosphorus) AS avg_phosphorus,
        AVG(potassium) AS avg_potassium,
        AVG(nitrogen)
          - LAG(AVG(nitrogen)) OVER (
                PARTITION BY location ORDER BY DATE(event_time)
            ) AS nitrogen_depletion_rate
    FROM agri_analytics.soil_data
    GROUP BY DATE(event_time), location
)

-- Vegetation aggregation
, vegetation_daily AS (
    SELECT
        DATE(event_time) AS feature_date,
        location,
        AVG(ndvi) AS avg_ndvi,
        AVG(crop_health_index) AS avg_crop_health_index
    FROM agri_analytics.vegetation_data
    GROUP BY DATE(event_time), location
)


INSERT INTO agri_analytics.daily_features
SELECT
    w.feature_date,
    w.location,

    w.avg_temperature_c,
    w.avg_humidity,
    w.total_rainfall_mm,
    w.avg_wind_speed,

    s.avg_moisture,
    s.avg_ph,
    s.avg_nitrogen,
    s.avg_phosphorus,
    s.avg_potassium,
    s.nitrogen_depletion_rate,

    v.avg_ndvi,
    v.avg_crop_health_index

FROM weather_daily w
JOIN soil_daily s
  ON w.feature_date = s.feature_date
 AND w.location = s.location
JOIN vegetation_daily v
  ON w.feature_date = v.feature_date
 AND w.location = v.location;



-- Allow schema access
GRANT USAGE ON SCHEMA agri_analytics TO airflow;

-- Allow reads on existing tables
GRANT SELECT ON ALL TABLES IN SCHEMA agri_analytics TO airflow;

-- Allow reads on future tables
ALTER DEFAULT PRIVILEGES IN SCHEMA agri_analytics
GRANT SELECT ON TABLES TO airflow;