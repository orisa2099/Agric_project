CREATE TABLE agri_analytics.yield_predictions (
    id SERIAL PRIMARY KEY,
    yield_date DATE,
    location TEXT,
    yield_index DOUBLE PRECISION,
    yield_maize_kg_ha DOUBLE PRECISION,
    yield_wheat_kg_ha DOUBLE PRECISION,
    yield_class TEXT,
    model_version TEXT,
    ingestion_time TIMESTAMP
);
