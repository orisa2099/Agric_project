import json
from synthetic_data.soil_sensor import generate_soil_data

def test_soil_sensor_output():
    data = generate_soil_data()
    parsed = json.loads(data)

    assert "timestamp" in parsed
    assert "soil_moisture" in parsed
    assert "nitrogen" in parsed
    assert "phosphorus" in parsed
    assert "potassium" in parsed

    # Value ranges (with margin for outliers)
    assert 5 <= parsed["soil_moisture"] <= 100
    assert 1 <= parsed["nitrogen"] <= 80
    assert 1 <= parsed["phosphorus"] <= 50
    assert 1 <= parsed["potassium"] <= 90

    print("[PASS] Soil sensor produced valid output.", parsed)

if __name__ == "__main__":
    test_soil_sensor_output()
