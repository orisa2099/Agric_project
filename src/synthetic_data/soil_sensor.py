import json
import random
import time
from datetime import datetime

MOISTURE_RANGE = (10, 55)      # % volumetric water content
N_RANGE = (5, 40)              # mg/kg nitrate
P_RANGE = (3, 20)              # mg/kg phosphate
K_RANGE = (10, 45)             # mg/kg potassium

def add_outlier(value, probability=0.02, factor=1.8):
    if random.random() < probability:
        return value * factor
    return value

def generate_soil_data():
    moisture = add_outlier(random.uniform(*MOISTURE_RANGE))
    nitrogen = add_outlier(random.uniform(*N_RANGE))
    phosphorus = add_outlier(random.uniform(*P_RANGE))
    potassium = add_outlier(random.uniform(*K_RANGE))

    payload = {
        "timestamp": datetime.utcnow().isoformat(),
        "soil_moisture": round(moisture, 2),
        "nitrogen": round(nitrogen, 2),
        "phosphorus": round(phosphorus, 2),
        "potassium": round(potassium, 2)
    }
    return json.dumps(payload)

if __name__ == "__main__":
    while True:
        print(generate_soil_data())
        time.sleep(2)
