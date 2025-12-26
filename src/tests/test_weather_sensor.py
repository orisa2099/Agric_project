import json
from src.synthetic_data.weather_sensor import generate_weather_data

def test_weather_sensor_output():
    data = generate_weather_data()
    
    # Check JSON validity
    parsed = json.loads(data)
    
    assert "timestamp" in parsed
    assert "temperature_c" in parsed
    assert "humidity_percent" in parsed
    assert "rainfall_mm" in parsed
    assert "wind_speed_ms" in parsed
    
    # Range checks
    assert 10 <= parsed["temperature_c"] <= 80     # Allow + outlier expansion
    assert 0 <= parsed["humidity_percent"] <= 120  # humidity can spike
    assert 0 <= parsed["rainfall_mm"] <= 40
    assert 0 <= parsed["wind_speed_ms"] <= 30

    print("[PASS] Weather sensor produced valid output.", parsed)

if __name__ == "__main__":
    test_weather_sensor_output()
