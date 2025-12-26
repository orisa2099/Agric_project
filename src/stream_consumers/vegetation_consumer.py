import sys

# Add src folder path so Airflow can find your modules
sys.path.append("/opt/airflow/src")

import json
import os
from datetime import datetime
from kafka import KafkaConsumer

RAW_BASE_PATH = "/opt/airflow/data/raw/vegetation"

def consume_vegetation_messages(batch_size=50):
    """Consume vegetation messages in batch mode for Airflow."""

    consumer = KafkaConsumer(
        "vegetation",
        bootstrap_servers=["kafka:9092"],
        auto_offset_reset="earliest",
        enable_auto_commit=True,
        value_deserializer=lambda v: json.loads(v.decode("utf-8"))
    )

    date_folder = datetime.utcnow().strftime("%Y-%m-%d")
    save_dir = os.path.join(RAW_BASE_PATH, date_folder)
    os.makedirs(save_dir, exist_ok=True)

    count = 0
    for message in consumer:
        print(consumer)
        ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
        file_path = os.path.join(save_dir, f"vegetation_{ts}.json")

        with open(file_path, "w") as f:
            json.dump(message.value, f)

        count += 1
        if count >= batch_size:
            break

        print(message.value)
    consumer.close()
    return f"Consumed {count} vegetation messages."
