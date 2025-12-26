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

SENSOR = "vegetation"

RANGES = {
    "ndvi": (-1.0, 1.5),
    "evi": (-1.0, 1.5),
    "canopy_temperature_c": (-50, 80),
}

def _row_from_payload(payload):
    return {
        "timestamp": payload.get("timestamp"),
        "ndvi": payload.get("ndvi"),
        "evi": payload.get("evi"),
        "canopy_temperature_c": payload.get("canopy_temperature_c"),
        "raw_payload": payload,
    }

def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df["parsed_ts"] = df["timestamp"].apply(lambda s: parse_iso_timestamp(s) if s else None)
    df = df.dropna(subset=["parsed_ts"])

    for c in ["ndvi", "evi", "canopy_temperature_c"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    for c in ["ndvi", "evi", "canopy_temperature_c"]:
        med = df[c].median() if df[c].notna().any() else 0.0
        df[c] = df[c].fillna(med)

    for c, (lo, hi) in RANGES.items():
        df[c] = df[c].clip(lower=lo, upper=hi)

    df["date"] = df["parsed_ts"].dt.date
    df["hour"] = df["parsed_ts"].dt.hour

    cols = ["parsed_ts", "date", "hour", "ndvi", "evi", "canopy_temperature_c", "raw_payload"]
    return df[cols]

def run_vegetation_etl(process_date: str = None, batch_limit: int = None):
    files = list_raw_files(SENSOR, process_date)
    if batch_limit:
        files = files[:batch_limit]
    if not files:
        return "No vegetation files to process."

    rows = []
    processed_files = []
    for f in files:
        try:
            payload = load_json_file(f)
            rows.append(_row_from_payload(payload))
            processed_files.append(f)
        except Exception as e:
            print(f"[vegetation_etl] failed to load {f}: {e}")

    if not rows:
        return "No valid vegetation records found."

    df = pd.DataFrame(rows)
    df_clean = clean_dataframe(df)

    if process_date:
        out_date = process_date
    else:
        out_date = df_clean["date"].iloc[0].isoformat()

    out_path = save_processed_df(df_clean, SENSOR, out_date)

    for f in processed_files:
        dest = archive_raw_file(f)
        print(f"[vegetation_etl] archived {f} -> {dest}")

    print(f"[vegetation_etl] wrote cleaned data to {out_path} (records: {len(df_clean)})")
    return out_path

if __name__ == "__main__":
    today = datetime.utcnow().date().isoformat()
    print(run_vegetation_etl(process_date=today, batch_limit=10))
