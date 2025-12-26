import sys

# Add src folder path so Airflow can find your modules
sys.path.append("/opt/airflow/src")

import os
from datetime import datetime
import pandas as pd

from .etl_utils import (
    list_raw_files,
    load_json_file,
    save_processed_df,
    archive_raw_file,
    parse_iso_timestamp,
    ensure_dir,
)

SENSOR = "weather"

# Basic expected schema and sensible clamps (adapt if you change generators)
RANGES = {
    "temperature_c": (-50, 60),
    "humidity_percent": (0, 120),
    "rainfall_mm": (0, 1000),
    "wind_speed_ms": (0, 60),
}

def _row_from_payload(payload):
    # Standardize keys and provide safe defaults
    return {
        "timestamp": payload.get("timestamp"),
        "temperature_c": payload.get("temperature_c"),
        "humidity_percent": payload.get("humidity_percent"),
        "rainfall_mm": payload.get("rainfall_mm"),
        "wind_speed_ms": payload.get("wind_speed_ms"),
        "raw_payload": payload,  # keep for traceability if needed
    }

def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    # Parse timestamp
    df["parsed_ts"] = df["timestamp"].apply(lambda s: parse_iso_timestamp(s) if s else None)
    df = df.dropna(subset=["parsed_ts"])  # drop rows without valid timestamp

    # cast numeric
    for c in ["temperature_c", "humidity_percent", "rainfall_mm", "wind_speed_ms"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    # handle missing values: fill numeric with median
    for c in ["temperature_c", "humidity_percent", "rainfall_mm", "wind_speed_ms"]:
        if df[c].notna().any():
            med = df[c].median()
        else:
            med = 0.0
        df[c] = df[c].fillna(med)

    # clamp to sensible ranges
    for c, (lo, hi) in RANGES.items():
        df[c] = df[c].clip(lower=lo, upper=hi)

    # add derived features
    df["date"] = df["parsed_ts"].dt.date
    df["hour"] = df["parsed_ts"].dt.hour

    # reorder and return
    cols = ["parsed_ts", "date", "hour", "temperature_c", "humidity_percent", "rainfall_mm", "wind_speed_ms", "raw_payload"]
    return df[cols]

def run_weather_etl(process_date: str = None, batch_limit: int = None):
    """
    Run ETL for weather.
    - process_date: 'YYYY-MM-DD' or None for processing all
    - batch_limit: limit number of raw files to process (useful in testing)
    """
    files = list_raw_files(SENSOR, process_date)
    if batch_limit:
        files = files[:batch_limit]
    if not files:
        return "No weather files to process."

    rows = []
    processed_files = []
    for f in files:
        try:
            payload = load_json_file(f)
            rows.append(_row_from_payload(payload))
            processed_files.append(f)
        except Exception as e:
            # skip malformed file but log (Airflow will capture prints)
            print(f"[weather_etl] failed to load {f}: {e}")

    if not rows:
        return "No valid weather records found."

    df = pd.DataFrame(rows)
    df_clean = clean_dataframe(df)

    # determine output date (use process_date or today's date from parsed_ts)
    if process_date:
        out_date = process_date
    else:
        out_date = df_clean["date"].iloc[0].isoformat()

    out_path = save_processed_df(df_clean, SENSOR, out_date)

    # archive processed raw files
    for f in processed_files:
        dest = archive_raw_file(f)
        print(f"[weather_etl] archived {f} -> {dest}")

    print(f"[weather_etl] wrote cleaned data to {out_path} (records: {len(df_clean)})")
    return out_path

if __name__ == "__main__":
    # quick local run for today
    today = datetime.utcnow().date().isoformat()
    print(run_weather_etl(process_date=today, batch_limit=200))
