import sys

# Add src folder path so Airflow can find your modules
sys.path.append("/opt/airflow/src")

import os
import json
import shutil
from datetime import datetime
from typing import List
import pandas as pd

RAW_BASE = "/opt/airflow/data/raw"
PROCESSED_BASE = "/opt/airflow/data/processed"
ARCHIVE_FOLDER = "archive"

# --------------------------------------------------
# PROCESSED SENSOR DIRECTORIES (ALIASES)
# --------------------------------------------------

PROCESSED_WEATHER_DIR = os.path.join(PROCESSED_BASE, "weather")
PROCESSED_SOIL_DIR = os.path.join(PROCESSED_BASE, "soil")
PROCESSED_VEGETATION_DIR = os.path.join(PROCESSED_BASE, "vegetation")


def list_raw_files(sensor: str, process_date: str = None) -> List[str]:
    """
    Return list of raw JSON files for a sensor. If process_date provided (YYYY-MM-DD),
    only files in that date folder are returned. Otherwise returns all files across dates.
    """
    base = os.path.join(RAW_BASE, sensor)
    if not os.path.isdir(base):
        return []
    files = []
    if process_date:
        folder = os.path.join(base, process_date)
        if os.path.isdir(folder):
            for f in sorted(os.listdir(folder)):
                if f.endswith(".json"):
                    files.append(os.path.join(folder, f))
    else:
        for date_folder in sorted(os.listdir(base)):
            folder = os.path.join(base, date_folder)
            if os.path.isdir(folder):
                for f in sorted(os.listdir(folder)):
                    if f.endswith(".json"):
                        files.append(os.path.join(folder, f))
    return files

def load_json_file(path: str) -> dict:
    with open(path, "r") as f:
        return json.load(f)

def ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)

def save_processed_df(df: pd.DataFrame, sensor: str, process_date: str):
    """
    Save processed dataframe to CSV under processed/<sensor>/<YYYY-MM-DD>/cleaned_<timestamp>.csv
    """
    out_folder = os.path.join(PROCESSED_BASE, sensor, process_date)
    ensure_dir(out_folder)
    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    out_path = os.path.join(out_folder, f"cleaned_{ts}.csv")
    # Use index=False for portability
    df.to_csv(out_path, index=False)
    return out_path

def archive_raw_file(path: str):
    """
    Move a raw file to an archive subfolder in the same date directory.
    """
    folder = os.path.dirname(path)
    archive_dir = os.path.join(folder, ARCHIVE_FOLDER)
    ensure_dir(archive_dir)
    base = os.path.basename(path)
    dest = os.path.join(archive_dir, base)
    shutil.move(path, dest)
    return dest

def parse_iso_timestamp(s: str) -> datetime:
    # Try multiple fallbacks; expects ISO format from generators
    try:
        return datetime.fromisoformat(s)
    except Exception:
        try:
            return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S.%f")
        except Exception:
            return None
