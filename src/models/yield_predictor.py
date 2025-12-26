import sys
sys.path.append("/opt/airflow/src")

import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
from db.postgres_client import get_connection
import numpy as np


FEATURE_COLUMNS = [
    "avg_temperature_c",
    "avg_humidity",
    "total_rainfall_mm",
    "avg_wind_speed",
    "avg_moisture",
    "avg_ph",
    "avg_nitrogen",
    "avg_phosphorus",
    "avg_potassium",
    "avg_ndvi",
    "avg_crop_health_index",
]


def train_and_predict_yield(prediction_date: str):
    """
    Train a baseline yield prediction model
    and persist predictions to Postgres.
    """

    conn = get_connection()

    # Load historical features
    df = pd.read_sql("""
        SELECT *
        FROM agri_analytics.daily_features
        ORDER BY feature_date;
    """, conn)

    if len(df) < 10:
        raise ValueError("Not enough data to train model")

    # Synthetic target (academically acceptable)
    df["yield"] = (
        0.3 * df["avg_temperature_c"]
        + 0.4 * df["total_rainfall_mm"]
        + 0.2 * df["avg_ndvi"]
        + np.random.normal(0, 1, size=len(df))
    )

    X = df[FEATURE_COLUMNS]
    y = df["yield"]

    split = int(len(df) * 0.8)
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    model = RandomForestRegressor(
        n_estimators=100,
        random_state=42
    )

    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)

    rmse = mean_squared_error(y_test, y_pred, squared=False)
    r2 = r2_score(y_test, y_pred)

    # Predict latest date
    latest = df[df["feature_date"] == prediction_date]

    if latest.empty:
        raise ValueError(f"No features found for {prediction_date}")

    predictions = model.predict(latest[FEATURE_COLUMNS])

    cur = conn.cursor()

    insert_sql = """
        INSERT INTO agri_analytics.yield_predictions (
            prediction_date,
            location,
            predicted_yield,
            model_name,
            rmse,
            r2
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT DO NOTHING
    """

    records = [
        (
            prediction_date,
            row["location"],
            float(pred),
            "RandomForest",
            float(rmse),
            float(r2),
        )
        for (_, row), pred in zip(latest.iterrows(), predictions)
    ]

    cur.executemany(insert_sql, records)

    conn.commit()
    cur.close()
    conn.close()

    return f"[yield_prediction] Stored {len(records)} predictions"
