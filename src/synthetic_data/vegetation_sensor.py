import json
import random
import time
from datetime import datetime

NDVI_RANGE = (0.3, 0.9)
EVI_RANGE = (0.2, 0.7)
CANOPY_TEMP_RANGE = (24, 40)   # °C

def add_outlier(value, probability=0.015, shift=0.3):
    if random.random() < probability:
        return max(min(value + shift, 1.5), -0.2)
    return value

def generate_vegetation_data():
    ndvi = add_outlier(random.uniform(*NDVI_RANGE))
    evi = add_outlier(random.uniform(*EVI_RANGE))
    canopy_temp = add_outlier(random.uniform(*CANOPY_TEMP_RANGE))

    payload = {
        "timestamp": datetime.utcnow().isoformat(),
        "ndvi": round(ndvi, 3),
        "evi": round(evi, 3),
        "canopy_temperature_c": round(canopy_temp, 2)
    }
    return json.dumps(payload)

if __name__ == "__main__":
    while True:
        print(generate_vegetation_data())
        time.sleep(2)
