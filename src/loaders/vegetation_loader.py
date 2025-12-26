import sys
sys.path.append("/opt/airflow/src")

import os
import glob
import shutil
import pandas as pd
from typing import Union
from datetime import datetime
from psycopg2.extras import execute_batch
from db.postgres_client import get_connection


ARCHIVE_BASE = "/opt/airflow/data/processed/vegetation/archive"


def archive_processed_file(csv_file: str, process_date: str):
    """
    Move processed CSV to archive/<YYYY-MM-DD>/
    """
    archive_dir = os.path.join(ARCHIVE_BASE, process_date)
    os.makedirs(archive_dir, exist_ok=True)

    dest = os.path.join(archive_dir, os.path.basename(csv_file))
    shutil.move(csv_file, dest)

    return dest


def load_vegetation_to_postgres(processed_path: Union[str, os.PathLike]):
    """
    Loads processed vegetation CSV data into Postgres
    and archives files after successful load.
    """

    # Resolve CSV files
    if os.path.isdir(processed_path):
        csv_files = sorted(glob.glob(os.path.join(processed_path, "*.csv")))
        if not csv_files:
            return f"No CSV files found in {processed_path}"
    else:
        csv_files = [processed_path]

    insert_sql = """
        INSERT INTO agri_analytics.vegetation_data
        (
            event_time,
            ndvi,
            crop_health_index,
            location
        )
        VALUES (%s, %s, %s, %s)
        ON CONFLICT DO NOTHING
    """

    conn = get_connection()
    cur = conn.cursor()

    total_rows = 0

    for csv_file in csv_files:
        df = pd.read_csv(csv_file)

        # Validate schema
        required_cols = {"parsed_ts", "ndvi", "evi"}
        missing = required_cols - set(df.columns)
        if missing:
            raise ValueError(
                f"[vegetation_loader] Missing columns {missing} in {csv_file}"
            )

        # Derive process date from first record
        process_date = (
            pd.to_datetime(df["parsed_ts"].iloc[0])
            .date()
            .isoformat()
        )

        records = []
        for _, row in df.iterrows():
            crop_health_index = round(
                (float(row["ndvi"]) + float(row["evi"])) / 2, 3
            )

            records.append(
                (
                    row["parsed_ts"],
                    float(row["ndvi"]),
                    crop_health_index,
                    "farm_001",
                )
            )

        if records:
            execute_batch(cur, insert_sql, records, page_size=100)
            total_rows += len(records)

            # Archive only after successful insert
            archived_path = archive_processed_file(csv_file, process_date)

            print(
                f"[vegetation_loader] Loaded {len(records)} rows "
                f"and archived {os.path.basename(csv_file)} → {archived_path}"
            )

    conn.commit()
    cur.close()
    conn.close()

    return f"Loaded {total_rows} vegetation records into Postgres"
