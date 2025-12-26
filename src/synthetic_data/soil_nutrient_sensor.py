import random
from datetime import datetime

def generate_soil_nutrients():
    """
    N: 5–50 mg/kg
    P: 3–20 mg/kg
    K: 50–200 mg/kg
    Outliers simulate fertilizer application surges.
    """

    n = random.uniform(5, 50)
    p = random.uniform(3, 20)
    k = random.uniform(50, 200)

    if random.random() < 0.03:
        n *= random.uniform(1.5, 4)
        p *= random.uniform(1.5, 3)
        k *= random.uniform(1.3, 2.5)

    return {
        "timestamp": datetime.utcnow().isoformat(),
        "nitrogen_mgkg": round(n, 2),
        "phosphorus_mgkg": round(p, 2),
        "potassium_mgkg": round(k, 2)
    }
