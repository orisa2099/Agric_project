import random
from datetime import datetime

def generate_soil_moisture():
    """
    Soil moisture (VWC): 10–45%
    Outliers simulate irrigation spikes or probe errors.
    """

    moisture = random.uniform(10, 45)

    if random.random() < 0.02:
        moisture *= random.uniform(0.4, 1.8)

    return {
        "timestamp": datetime.utcnow().isoformat(),
        "soil_moisture_vwc": round(moisture, 2)
    }
