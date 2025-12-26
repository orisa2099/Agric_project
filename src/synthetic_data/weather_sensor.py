import json
import random
import time
from datetime import datetime

# Real-world inspired ranges
TEMP_RANGE = (22, 38)          # °C typical tropical farm range
HUMIDITY_RANGE = (40, 95)      # %
RAINFALL_RANGE = (0, 20)       # mm/hr
WIND_RANGE = (1, 14)           # m/s

def add_outlier(value, probability=0.02, factor=2):
    if random.random() < probability:
        return value * factor
    return value

def generate_weather_data():
    temperature = add_outlier(random.uniform(*TEMP_RANGE))
    humidity = add_outlier(random.uniform(*HUMIDITY_RANGE))
    rainfall = add_outlier(random.uniform(*RAINFALL_RANGE))
    wind_speed = add_outlier(random.uniform(*WIND_RANGE))

    payload = {
        "timestamp": datetime.utcnow().isoformat(),
        "temperature_c": round(temperature, 2),
        "humidity_percent": round(humidity, 2),
        "rainfall_mm": round(rainfall, 2),
        "wind_speed_ms": round(wind_speed, 2)
    }
    return json.dumps(payload)

if __name__ == "__main__":
    while True:
        print(generate_weather_data())
        time.sleep(2)
