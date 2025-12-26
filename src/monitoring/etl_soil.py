import sys

# Add src folder path so Airflow can find your modules
sys.path.append("/opt/airflow/src")

import pandas as pd
from datetime import datetime

from .etl_utils import (
    list_raw_files,
    load_json_file,
    save_processed_df,
    archive_raw_file,
    parse_iso_timestamp
)

SENSOR = "soil"

RANGES = {
    "soil_moisture": (0, 100),
    "nitrogen": (0, 1000),
    "phosphorus": (0, 500),
    "potassium": (0, 1000),
}

def _row_from_payload(payload):
    return {
        "timestamp": payload.get("timestamp"),
        "soil_moisture": payload.get("soil_moisture"),
        "nitrogen": payload.get("nitrogen"),
        "phosphorus": payload.get("phosphorus"),
        "potassium": payload.get("potassium"),
        "raw_payload": payload,
    }

def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df["parsed_ts"] = df["timestamp"].apply(lambda s: parse_iso_timestamp(s) if s else None)
    df = df.dropna(subset=["parsed_ts"])

    for c in ["soil_moisture", "nitrogen", "phosphorus", "potassium"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    # Fill missing numerics with median (or zero fallback)
    for c in ["soil_moisture", "nitrogen", "phosphorus", "potassium"]:
        med = df[c].median() if df[c].notna().any() else 0.0
        df[c] = df[c].fillna(med)

    # clamp
    for c, (lo, hi) in RANGES.items():
        df[c] = df[c].clip(lower=lo, upper=hi)

    df["date"] = df["parsed_ts"].dt.date
    df["hour"] = df["parsed_ts"].dt.hour

    cols = ["parsed_ts", "date", "hour", "soil_moisture", "nitrogen", "phosphorus", "potassium", "raw_payload"]
    return df[cols]

def run_soil_etl(process_date: str = None, batch_limit: int = None):
    files = list_raw_files(SENSOR, process_date)
    if batch_limit:
        files = files[:batch_limit]
    if not files:
        return "No soil files to process."

    rows = []
    processed_files = []
    for f in files:
        try:
            payload = load_json_file(f)
            rows.append(_row_from_payload(payload))
            processed_files.append(f)
        except Exception as e:
            print(f"[soil_etl] failed to load {f}: {e}")

    if not rows:
        return "No valid soil records found."

    df = pd.DataFrame(rows)
    df_clean = clean_dataframe(df)

    if process_date:
        out_date = process_date
    else:
        out_date = df_clean["date"].iloc[0].isoformat()

    out_path = save_processed_df(df_clean, SENSOR, out_date)

    for f in processed_files:
        dest = archive_raw_file(f)
        print(f"[soil_etl] archived {f} -> {dest}")

    print(f"[soil_etl] wrote cleaned data to {out_path} (records: {len(df_clean)})")
    return out_path

if __name__ == "__main__":
    today = datetime.utcnow().date().isoformat()
    print(run_soil_etl(process_date=today, batch_limit=200))
