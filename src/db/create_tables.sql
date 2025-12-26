CREATE SCHEMA IF NOT EXISTS agri_analytics;

CREATE TABLE IF NOT EXISTS agri_analytics.weather_data (
    id SERIAL PRIMARY KEY,
    event_time TIMESTAMP,
    temperature FLOAT,
    humidity FLOAT,
    rainfall FLOAT,
    location TEXT,
    ingestion_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS agri_analytics.soil_data (
    id SERIAL PRIMARY KEY,
    event_time TIMESTAMP,
    moisture FLOAT,
    ph FLOAT,
    nitrogen FLOAT,
    phosphorus FLOAT,
    potassium FLOAT,
    location TEXT,
    ingestion_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS agri_analytics.vegetation_data (
    id SERIAL PRIMARY KEY,
    event_time TIMESTAMP,
    ndvi FLOAT,
    crop_health_index FLOAT,
    location TEXT,
    ingestion_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
