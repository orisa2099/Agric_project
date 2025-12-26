import sys
sys.path.append("/opt/airflow/src")

import pandas as pd
from datetime import datetime
from psycopg2.extras import execute_batch

from db.postgres_client import get_connection

# --------------------------------------------------
# Domain constants (academically defensible)
# --------------------------------------------------
MAX_YIELD_MAIZE = 7000   # kg/ha
MAX_YIELD_WHEAT = 6000  # kg/ha

MODEL_VERSION = "v1_weighted_index"


def fetch_daily_features(conn) -> pd.DataFrame:
    query = """
        SELECT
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
            avg_crop_health_index
        FROM agri_analytics.daily_features
    """
    return pd.read_sql(query, conn)


def compute_yield_predictions(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # --------------------------------------------------
    # Yield index (explainable weighted model)
    # --------------------------------------------------
    df["yield_index"] = (
        0.25 * df["avg_ndvi"] +
        0.20 * df["avg_crop_health_index"] +
        0.15 * (df["avg_moisture"] / 100) +
        0.15 * (df["avg_nitrogen"] / 100) +
        0.10 * (df["avg_ph"] / 14) +
        0.10 * (1 - df["nitrogen_depletion_rate"])
    ).round(4)

    # --------------------------------------------------
    # Yield estimates
    # --------------------------------------------------
    df["yield_maize_kg_ha"] = (df["yield_index"] * MAX_YIELD_MAIZE).round(2)
    df["yield_wheat_kg_ha"] = (df["yield_index"] * MAX_YIELD_WHEAT).round(2)

    # --------------------------------------------------
    # Yield class
    # --------------------------------------------------
    df["yield_class"] = pd.cut(
        df["yield_index"],
        bins=[-1, 0.4, 0.7, 1.5],
        labels=["LOW", "MEDIUM", "HIGH"],
    )

    # --------------------------------------------------
    # Final projection
    # --------------------------------------------------
    output_df = df[[
        "feature_date",
        "location",
        "yield_index",
        "yield_maize_kg_ha",
        "yield_wheat_kg_ha",
        "yield_class",
    ]].rename(columns={"feature_date": "yield_date"})

    output_df["model_version"] = MODEL_VERSION
    output_df["ingestion_time"] = datetime.utcnow()

    return output_df


def write_predictions(conn, df: pd.DataFrame):
    insert_sql = """
        INSERT INTO agri_analytics.yield_predictions (
            yield_date,
            location,
            yield_index,
            yield_maize_kg_ha,
            yield_wheat_kg_ha,
            yield_class,
            model_version,
            ingestion_time
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT DO NOTHING
    """

    records = list(df.itertuples(index=False, name=None))

    with conn.cursor() as cur:
        execute_batch(cur, insert_sql, records, page_size=100)

    conn.commit()


def main():
    conn = get_connection()

    try:
        features_df = fetch_daily_features(conn)
        predictions_df = compute_yield_predictions(features_df)
        write_predictions(conn, predictions_df)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
