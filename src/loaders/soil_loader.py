import sys
sys.path.append("/opt/airflow/src")

import os
import glob
import shutil
import pandas as pd
from typing import Union
from psycopg2.extras import execute_batch
from db.postgres_client import get_connection


ARCHIVE_BASE = "/opt/airflow/data/processed/soil/archive"


def archive_processed_file(csv_file: str, process_date: str):
    """
    Move processed CSV to archive/<YYYY-MM-DD>/
    """
    archive_dir = os.path.join(ARCHIVE_BASE, process_date)
    os.makedirs(archive_dir, exist_ok=True)

    dest = os.path.join(archive_dir, os.path.basename(csv_file))
    shutil.move(csv_file, dest)
    return dest


def load_soil_to_postgres(processed_path: Union[str, os.PathLike]):
    """
    Load processed soil CSV(s) into Postgres
    and archive files after successful load.
    """

    # Resolve CSV files
    if os.path.isdir(processed_path):
        csv_files = sorted(glob.glob(os.path.join(processed_path, "*.csv")))
        if not csv_files:
            return f"No CSV files found in {processed_path}"
    else:
        csv_files = [processed_path]

    insert_sql = """
        INSERT INTO agri_analytics.soil_data
        (
            event_time,
            moisture,
            ph,
            nitrogen,
            phosphorus,
            potassium,
            location
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT DO NOTHING
    """

    conn = get_connection()
    cur = conn.cursor()

    total_rows = 0

    for csv_file in csv_files:
        df = pd.read_csv(csv_file)

        # Defensive schema validation
        required_cols = {
            "parsed_ts",
            "soil_moisture",
            "nitrogen",
            "phosphorus",
            "potassium",
        }
        missing = required_cols - set(df.columns)
        if missing:
            raise ValueError(
                f"[soil_loader] Missing columns {missing} in {csv_file}"
            )

        # Derive process date
        process_date = (
            pd.to_datetime(df["parsed_ts"].iloc[0])
            .date()
            .isoformat()
        )

        records = [
            (
                row["parsed_ts"],                 # event_time
                float(row["soil_moisture"]),      # moisture
                None,                              # ph (not available yet)
                float(row["nitrogen"]),
                float(row["phosphorus"]),
                float(row["potassium"]),
                "farm_001",                        # static location
            )
            for _, row in df.iterrows()
        ]

        if records:
            execute_batch(cur, insert_sql, records, page_size=100)
            total_rows += len(records)

            archived = archive_processed_file(csv_file, process_date)
            print(
                f"[soil_loader] Loaded {len(records)} rows "
                f"and archived {os.path.basename(csv_file)} → {archived}"
            )

    conn.commit()
    cur.close()
    conn.close()

    return f"Loaded {total_rows} soil records into Postgres"
