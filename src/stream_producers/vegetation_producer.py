import sys

# Add src folder path so Airflow can find your modules
sys.path.append("/opt/airflow/src")


import time
from kafka import KafkaProducer
from synthetic_data.vegetation_sensor import generate_vegetation_data

def get_producer():
    return KafkaProducer(
        bootstrap_servers="kafka:9092",
        value_serializer=lambda v: v.encode("utf-8"),
        retries=3
    )

def start_vegetation_stream():
    producer = get_producer()
    topic = "vegetation"

    print(f"[STARTED] Vegetation producer → Kafka topic: {topic}")

    payload = generate_vegetation_data()
    producer.send(topic, payload)
    producer.flush()

    return payload
    
    print(f"[PUBLISHED] {payload}")
    
    #time.sleep(25)

if __name__ == "__main__":
    start_vegetation_stream()
