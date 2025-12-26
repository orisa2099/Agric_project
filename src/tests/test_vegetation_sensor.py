import json
from synthetic_data.vegetation_sensor import generate_vegetation_data

def test_vegetation_sensor_output():
    data = generate_vegetation_data()
    parsed = json.loads(data)
    
    assert "timestamp" in parsed
    assert "ndvi" in parsed
    assert "evi" in parsed
    assert "canopy_temperature_c" in parsed
    
    # Check ranges (NDVI/EVI outliers allowed)
    assert -0.2 <= parsed["ndvi"] <= 1.5
    assert -0.2 <= parsed["evi"] <= 1.5
    assert 10 <= parsed["canopy_temperature_c"] <= 80

    print("[PASS] Vegetation sensor produced valid output.", parsed)

if __name__ == "__main__":
    test_vegetation_sensor_output()
