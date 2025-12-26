import sys

# Add src folder path so Airflow can find your modules
sys.path.append("/opt/airflow/src")

import psycopg2
from psycopg2.extras import execute_batch

POSTGRES_CONFIG = {
    "host": "postgres",
    "dbname": "agri_db",
    "user": "airflow",
    "password": "airflow",
    "port": 5432,
}

def get_connection():
    return psycopg2.connect(**POSTGRES_CONFIG)
